# Player guide

A guide to Hoenn for Emerald Expansion on ADMG-101, for reading while you play. It covers the story from Littleroot Town to the
Battle Frontier: where to go, what each place has and how to win the hard battles. To open it, install the mod from ADMG Exchange,
then choose Wiki in the game's menu. You can also read it on [GitHub](https://github.com/WeAreAllYokoi/emerald-guide/wiki).

Found a mistake? Please [open an issue](https://github.com/WeAreAllYokoi/emerald-guide/issues).

## What it shows

This is a working example for romhackers: a guide your players read inside the game. It needs no C# and no SDK.

- **A GitHub wiki becomes a menu page.** `mod/mod.json` is the whole mod. In `.admg/exchange.json`, `wiki` and `wikiInGame`
  tell ADMG-101 to offer this repository's wiki in the game's menu, once the mod is installed from ADMG Exchange.
- **Lists that come from the game's source.** `build.py`, the place to look first, reads the wild Pokémon, trainers, items
  and shops, and writes them into `wiki` with the text from `pages`.
- **Releases made by GitHub.** `.github/workflows/release.yml` builds the mod from a version tag, ready for ADMG Exchange.

The lists match build 47 of Emerald Expansion. They come from the source, so they don't show what a mod changes while the
game runs.

ADMG-101 and ADMG Exchange aren't public yet, so for now you can read the guide on GitHub but not in the game. `build.py`
works today.

## Changing the guide

The text of each page is in `pages`. The lists of wild Pokémon, trainers, items and shops come from the game's source, so
they stay right when you build the pages again for a new version of the game. The text has to be checked by hand. You need Python and a checkout of
[the game's source](https://github.com/WeAreAllYokoi/pokeemerald-expansion):

```powershell
python build.py C:\path\to\pokeemerald-expansion
```

The finished pages are in `wiki`. Copy them to the [GitHub wiki](https://github.com/WeAreAllYokoi/emerald-guide/wiki) to publish them. `pages.json` has the order of the pages, the game maps
each one covers and where its text came from.

## License

The guide is under [CC BY-SA 4.0](LICENSE). It's adapted from StrategyWiki's guides to Pokémon Ruby and Sapphire and to Pokémon
Emerald, and each page adapted from one links to it. `build.py` is under the [MIT license](LICENSE-MIT).

Pokémon is a trademark of Nintendo, and this project isn't affiliated with Nintendo, Game Freak or The Pokémon Company.
