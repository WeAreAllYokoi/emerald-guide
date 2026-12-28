# SPDX-License-Identifier: MIT
"""Builds the guide's wiki pages: the text in pages/, then the lists of what each place has, from the game's own data.

usage: python build.py <Emerald Expansion checkout>
"""

import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).parent
# In the mod's package, so players have the pages with the mod
WIKI = HERE / "mod" / "wiki"
# If you make a guide of your own from this one, keep this line and add that you changed it
CREDIT = (
    "This is the [player guide](https://github.com/WeAreAllYokoi/emerald-guide) by WeAreAllYokoi, under "
    "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)."
)
CC = "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)"
TIMES = ("Morning", "Day", "Evening", "Night")
OUTDOORS = ("MAP_TYPE_ROUTE", "MAP_TYPE_TOWN", "MAP_TYPE_CITY", "MAP_TYPE_OCEAN_ROUTE")


def words(symbol: str, prefix: str = "") -> str:
    return " ".join(word.capitalize() for word in symbol.removeprefix(prefix).split("_"))


class Game:
    """The game's data, as its source has it."""

    def __init__(self, root: Path):
        self.root = root
        self.items = dict(
            re.findall(r'\[(ITEM_\w+)\]\s*=\s*\{\s*\.name = ITEM_NAME\("([^"]+)"\)', self.read("src/data/items.h"))
        )
        machines = self.read("include/constants/tms_hms.h")
        for kind in ("TM", "HM"):
            moves = machines.split(f"FOREACH_{kind}(F)")[1].split("#define")[0]
            for number, move in enumerate(re.findall(r"F\((\w+)\)", moves), 1):
                self.items[f"ITEM_{kind}_{move}"] = f"{kind}{number:02} {words(move)}"
        # Some items have an older name too, which the game doesn't show
        aliases = re.findall(r"(ITEM_\w+)\s*=\s*(ITEM_\w+)", self.read("include/constants/items.h"))
        self.items = {old: self.items[new] for old, new in aliases if new in self.items} | self.items
        self.classes = dict(re.findall(r'\[TRAINER_CLASS_(\w+)\] = \{ _\("([^"]+)"\)', self.read("src/battle_main.c")))
        self.berries = dict(re.findall(r"setberrytree\s+(\w+),\s*(\w+)", self.read("data/scripts/new_game.inc")))
        party = self.read("src/data/trainers.party")
        self.parties = dict(re.findall(r"=== (TRAINER_\w+) ===\n(.*?)(?=\n=== |\Z)", party, re.S))
        group = json.loads(self.read("src/data/wild_encounters.json"))["wild_encounter_groups"][0]
        self.rates = {field["type"]: field for field in group["fields"]}
        self.encounters = {}
        for entry in group["encounters"]:
            label, _, time = entry["base_label"].rpartition("_")
            if time not in TIMES:
                label, time = entry["base_label"], TIMES[0]
            # Where a map has several, the game starts with the first
            first, times = self.encounters.setdefault(entry["map"], (label, {}))
            if label == first:
                times.setdefault(time, {}).update(entry)
        self.species = {}
        for file in sorted((root / "src/data/pokemon/species_info").glob("*.h")):
            for symbol, body in re.findall(
                r"\[(SPECIES_\w+)\]\s*=\s*\{(.*?)(?=\n    \[SPECIES_|\Z)", file.read_text(encoding="utf-8"), re.S
            ):
                if name := re.search(r'\.speciesName = _\("([^"]+)"\)', body):
                    self.species[symbol] = name[1]

    def read(self, path: str) -> str:
        return (self.root / path).read_text(encoding="utf-8")

    def map(self, name: str) -> dict:
        return json.loads(self.read(f"data/maps/{name}/map.json"))

    def script(self, name: str) -> str:
        path = self.root / f"data/maps/{name}/scripts.inc"
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def item(self, symbol: str) -> str:
        return self.items.get(symbol, words(symbol, "ITEM_")).replace("{POKEBLOCK}", "Pokéblock")

    def pokemon(self, symbol: str) -> str:
        return self.species.get(symbol) or words(symbol, "SPECIES_")


def wild_list(game: Game, kind: str, table: dict, rod: str | None = None) -> str:
    """The Pokémon in one of a map's tables, or the ones a rod catches there, the likeliest first."""
    mons, rates = table["mons"], game.rates[kind]
    if any("chance" in mon for mon in mons):
        # In hundredths, as the game keeps them, so that equal chances also round the same
        slots = [(mon, round(100 * mon["chance"])) for mon in mons if "chance" in mon and mon.get("rod") == rod]
    else:
        places = rates["groups"][rod] if rod else range(len(mons))
        slots = [(mons[at], rates["encounter_rates"][at]) for at in places if at < len(mons)]
    slots = [(mon, chance) for mon, chance in slots if mon["species"] != "SPECIES_NONE"]
    total = sum(chance for _, chance in slots)
    found = {}
    for mon, slot_chance in slots:
        chance, low, high = found.get(mon["species"], (0, 100, 0))
        found[mon["species"]] = (chance + slot_chance, min(low, mon["min_level"]), max(high, mon["max_level"]))
    lines = []
    for species, (chance, low, high) in sorted(found.items(), key=lambda pair: -pair[1][0]):
        levels = f"level {low}" if low == high else f"levels {low} to {high}"
        lines.append(f"- {game.pokemon(species)}: {round(100 * chance / total) or 'under 1'}%, {levels}")
    return "\n".join(lines)


def timed_lists(game: Game, times: dict, kind: str, rod: str | None = None) -> list[tuple[str, str]]:
    """A map's lists for one way of finding Pokémon, each with the times it's used, or no times if that's all day."""
    same = {}
    for time in TIMES:
        # The game uses the morning's list at a time that has none of its own
        entry = times[time] if kind in times.get(time, {}) else times.get(TIMES[0], {})
        if kind in entry:
            same.setdefault(wild_list(game, kind, entry[kind], rod), []).append(time.lower())
    return [
        ("" if len(used) == len(TIMES) else " and ".join(filter(None, (", ".join(used[:-1]), used[-1]))), text)
        for text, used in same.items()
    ]


def place(name: str, title: str) -> str:
    """What to call a map on the page for `title`: its floor, after its own name when that isn't the page's."""
    area, _, part = name.partition("_")
    letters = re.sub(r"\W", "", title).lower()
    own = area == "Underwater" or area.lower() in letters
    return re.sub(r"(?<=[a-z])(?=[A-Z0-9])", " ", part if own else name).replace("_", " ")


def wild_sections(game: Game, title: str, maps: list[str]) -> list[tuple[str, str]]:
    """Each way of finding wild Pokémon, naming the floors when they differ and any place that isn't the page's own."""
    places = {}
    for name in maps:
        data = game.map(name)
        _, times = game.encounters.get(data["id"], ("", {}))
        ways = [
            ("In the grass" if data["map_type"] in OUTDOORS else "Walking", "land_mons", None),
            ("Underwater" if data["map_type"] == "MAP_TYPE_UNDERWATER" else "Surfing", "water_mons", None),
            ("Rock Smash", "rock_smash_mons", None),
        ]
        ways += [(words(rod), "fishing_mons", rod) for rod in game.rates["fishing_mons"]["groups"]]
        for way, kind, rod in ways:
            for time, text in timed_lists(game, times, kind, rod):
                places.setdefault((way, time, text), []).append(name)
    floors = {}
    for (way, _, _), names in places.items():
        floors.setdefault(way, set()).add(tuple(names))
    sections = []
    for (way, time, text), names in places.items():
        elsewhere = any(place(name, title) == place(name, "") for name in names if "Underwater" not in name)
        where = ", ".join(filter(None, (place(name, title) for name in names)))
        heading = f"Wild Pokémon: {way}, {time}" if time else f"Wild Pokémon: {way}"
        sections.append((f"{heading} ({where})" if where and (len(floors[way]) > 1 or elsewhere) else heading, text))
    return sections


def trainer(game: Game, symbol: str) -> str | None:
    party = game.parties.get(symbol)
    if not party:
        return None

    def field(name: str) -> str:
        found = re.search(rf"^{name}: (.*)$", party, re.M)
        return found[1] if found else ""

    team = []
    for block in party.split("\n\n")[1:]:
        first = block.strip().split("\n")[0]
        if first and not first.startswith("/*"):
            level = re.search(r"^Level: (\d+)", block, re.M)
            team.append(f"{re.sub(r' *(@|[(]).*', '', first)} (level {level[1] if level else '?'})")
    if not team:
        return None
    job = field("Class")
    job = (
        game.classes.get(job.upper().replace(" ", "_"), job)
        .replace("{PKMN}", "POKéMON")
        .title()
        .replace(" And ", " and ")
    )
    starter = re.search(r"_(TREECKO|TORCHIC|MUDKIP)$", symbol)
    chosen = f" (if you chose {starter[1].capitalize()})" if starter else ""
    return f"{job} {field('Name').title()}{chosen}: {', '.join(team)}"


def shop_items(script: str) -> list[str]:
    stock = []
    for label in re.findall(r"^\s+pokemart\s+(\w+)", script, re.M):
        shelf = script.split(label + ":")[-1].split("pokemartlistend")[0]
        stock += [item for item in re.findall(r"\.4byte (ITEM_\w+)", shelf) if item != "ITEM_NONE"]
    return stock


def gifts(game: Game, script: str) -> list[str]:
    given = re.findall(r"^\s+giveitem\s+(ITEM_\w+)", script, re.M)
    # An e-Reader's items can't be had any more
    return [game.item(item) for item in given if not item.endswith("_E_READER")]


def place_lists(game: Game, page: dict) -> dict[str, list[str]]:
    lists = {
        name: []
        for name in ("Trainers", "Items on the ground", "Hidden items", "Items from people", "Berry trees", "Shop")
    }
    for name in page["maps"]:
        data, script = game.map(name), game.script(name)
        battles = re.findall(r"trainerbattle_(?!rematch)\w+\s+(TRAINER_\w+)", script)
        for pair in re.findall(r"multi_2_vs_2 (TRAINER_\w+), \w+, (TRAINER_\w+)", script):
            battles += pair
        teams = (trainer(game, symbol) for symbol in battles if not re.search(page.get("without", "^$"), symbol))
        lists["Trainers"] += filter(None, teams)
        for thing in data.get("object_events", []):
            value = thing.get("trainer_sight_or_berry_tree_id", "")
            if thing.get("graphics_id") == "OBJ_EVENT_GFX_ITEM_BALL" and value.startswith("ITEM_"):
                lists["Items on the ground"].append(game.item(value))
            if thing.get("graphics_id") == "OBJ_EVENT_GFX_BERRY_TREE" and value in game.berries:
                lists["Berry trees"].append(words(game.berries[value], "BERRY_ID_") + " Berry")
        hidden = (sign["item"] for sign in data.get("bg_events", []) if sign["type"] == "hidden_item")
        lists["Hidden items"] += map(game.item, hidden)
        lists["Items from people"] += gifts(game, script)
        lists["Shop"] += map(game.item, shop_items(script))
    for path in page.get("scripts", []):
        lists["Items from people"] += gifts(game, game.read(path))
    return lists


def build(game: Game) -> int:
    pages = json.loads((HERE / "pages.json").read_text(encoding="utf-8"))
    for page in pages:
        file = page["title"].replace(" ", "-") + ".md"
        sections = wild_sections(game, page["title"], page["maps"])
        for name, rows in place_lists(game, page).items():
            if rows:
                sections.append((name, "\n".join(f"- {row}" for row in dict.fromkeys(rows))))
        if page["sources"]:
            sources = " and ".join(
                f"[{source}](https://strategywiki.org/wiki/{quote(source.replace(' ', '_'), safe='/')})"
                for source in page["sources"]
            )
            credit = f"This page's walkthrough is adapted from StrategyWiki's {sources} under {CC}."
            sections.append(("Credits", credit))
        text = (HERE / "pages" / file).read_text(encoding="utf-8").strip()
        text += "".join(f"\n\n## {name}\n{body}" for name, body in sections)
        write(file, text)
    # Pages about playing rather than about a place come first, ahead of the places in story order.
    # When there are none, they add nothing, so no empty lines are left where their list would be.
    others = "\n".join(f"- [[{page['title']}]]" for page in pages if not page["maps"])
    places = "\n".join(f"- [[{page['title']}]]" for page in pages if page["maps"])
    write("_Sidebar.md", "- [[Home]]\n" + (f"{others}\n" if others else "") + places)
    intro = (
        "Places are listed in roughly the order the story reaches them. "
        "The lists of wild Pokémon, trainers, items and shops come from the game itself."
    )
    write("Home.md", (f"{others}\n\n" if others else "") + f"{intro}\n\n{places}\n\n## Credits\n{CREDIT}")
    return len(pages)


def write(file: str, text: str) -> None:
    WIKI.mkdir(exist_ok=True)
    (WIKI / file).write_text(text + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(build(Game(Path(sys.argv[1]))), "pages")
