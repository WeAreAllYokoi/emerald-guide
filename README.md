# Player guide

A guide to Hoenn for Emerald Expansion on ADMG-101, for reading while you play. It covers the story from Littleroot Town to the
Battle Frontier: where to go, what each place has and how to win the hard battles. To open it, install the mod from ADMG Exchange,
then choose Wiki in the game's menu. You can also read it on [GitHub](https://github.com/WeAreAllYokoi/emerald-guide/wiki).

Found a mistake? Please [open an issue](https://github.com/WeAreAllYokoi/emerald-guide/issues).

## What it shows

This is a working example for romhackers: a guide your players read inside the game. It needs no C# and no SDK.

- **A folder of text becomes a menu page.** The mod is `mod/mod.json` and the Markdown pages in `mod/wiki`. ADMG-101 offers
  the `wiki` folder of any mod in the game's menu, with no connection and nothing public.
- **Help reads it too.** On a game server with [Trainer Companion](https://github.com/WeAreAllYokoi/trainer-companion),
  players ask in the chat, and it answers from these pages with a link to the right one. "Good to Know" has what it
  tells players who ask something general, such as how rare shinies are.
- **Lists that come from the game's source.** `build.py`, the place to look first, reads the wild Pokémon, trainers, items
  and shops, and writes them into `mod/wiki` with the text from `pages`.
- **Releases made by GitHub.** `.github/workflows/release.yml` builds the mod from a version tag, ready for ADMG Exchange.

The lists match build 49 of Emerald Expansion. They come from the source, so they don't show what a mod changes while the
game runs.

## Changing the guide

The text of each page is in `pages`. The lists of wild Pokémon, trainers, items and shops come from the game's source, so
they stay right when you build the pages again for a new version of the game. The text has to be checked by hand. You need
Python and a checkout of [the game's source](https://github.com/WeAreAllYokoi/pokeemerald-expansion):

```powershell
python build.py C:\path\to\pokeemerald-expansion
```

The finished pages are in `mod/wiki`, and go into the mod's package with the next release. Copy them to the
[GitHub wiki](https://github.com/WeAreAllYokoi/emerald-guide/wiki) too, for people who read them there. `pages.json` has
the order of the pages, the game maps each one covers and where its text came from.

## Making a guide for your own game

If your game is built from a changed copy of Emerald Expansion's source, this guide can be the start of your own.
`build.py` reads your source, so your wild Pokémon, trainers, items and shops go into the lists. The walkthrough text is
yours to check and change. Nothing has to be public: the pages travel inside a mod, and your source never leaves your PC.

1. Copy this repository's files into a new folder.
2. Make it yours:
   - In `mod/mod.json`, change `id`, the name, the authors and the descriptions. Set `game_id` to your hack's permanent id,
     the `id` line in its
     [`admg-meta.txt`](https://github.com/WeAreAllYokoi/pokeemerald-expansion/blob/admg-101/tools/admg101/admg-meta.example.txt).
     If you leave `emerald-expansion` there, the guide is for Emerald Expansion, and it loads in your hack only if the
     hack's ROM describes its build.
   - In `.admg/exchange.json`, set `modId` and `gameId` to the same two ids, change `asset` (it's there twice), and change the
     project's `id`, `title` and `summary`. The packaging below needs them even if you never publish.
   - In `build.py`, keep the line in `CREDIT` and add that you changed the guide. It shows on the front page.
3. Make `pages.json` match your maps:
   - For a new place, add a line with its `title`, `"sources": []` and its `maps`, which are folder names in `data/maps`.
     Then write its text in `pages`, in a file named after the title with hyphens for spaces, such as `My-Island.md`.
   - If you removed a map, take its name out, or the build stops with an error that names the map. If you take out a whole
     page, delete its file from `pages` and `mod/wiki`, and the links to it, such as `[[Route 102]]`, from the other pages.
4. Build the pages with your own source:

   ```powershell
   python build.py C:\path\to\your-game
   ```

5. Read the pages in `mod/wiki`, and correct the text in `pages` wherever your game differs. `Good-to-Know.md` needs it
   too: its odds, gifts and Pokédex sizes were checked by hand. Build again after each change.
6. Package it, with the version that `mod/mod.json` has. The zip is in `dist`:

   ```powershell
   python .admg/package.py build --version 1.1.0
   ```

7. Give your players the zip. They install it in the launcher, in your game's Mods tab, and open it from the game's menu,
   under Wiki. Or publish it on ADMG Exchange, as below.

A [game server for your
hack](https://github.com/ADMG-101/ADMG-101/wiki/Hosting-more-servers#a-server-for-your-rom-hack) sends your guide to
its players. Put the zip in the server's `mods` folder and start the server again.

If you already have a mod, you can put the `wiki` folder in its package instead of making another one.

`build.py` only sees the source. If a mod changes wild Pokémon, trainers or shops while the game runs, write those changes
into the page's text, because the lists won't have them.

The [license](LICENSE) asks you to keep the credits on each page and on the front page, to say that you changed the guide,
and to keep your version under CC BY-SA 4.0.

### Publishing it on ADMG Exchange

This part does need a public GitHub repository. Your game's source still doesn't have to be in it.

1. Put your guide in a repository. In `.admg/exchange.json`, the first part of the project's `id` has to be your GitHub name
   in lowercase.
2. Run `python .admg/package.py check`. When it says `ok: ready to release`, make the repository public. The release needs
   that: GitHub signs packages of private repositories only on Enterprise plans.
3. Push a tag that matches the version in `mod/mod.json`, such as `v1.0.0`. GitHub builds the release from it.
4. In the launcher, open Exchange, then Creator Hub, then Submit Project.

The repository has to stay public after that, because players download the mod from it. If you make it private again,
they can't, and GitHub erases its stars and watchers.

A GitHub wiki is optional. With one, people can also read the guide on GitHub and on its Exchange page. Create its first
page on the website, clone it, copy in everything from `mod/wiki` and push. Without one, change `"wiki": true` to `false` in
`.admg/exchange.json`.

## License

The guide is under [CC BY-SA 4.0](LICENSE). It's adapted from StrategyWiki's guides to Pokémon Ruby and Sapphire and to Pokémon
Emerald, and each page adapted from one links to it. `build.py` is under the [MIT license](LICENSE-MIT).

Pokémon is a trademark of Nintendo, and this project isn't affiliated with Nintendo, Game Freak or The Pokémon Company.
