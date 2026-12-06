# Player guide

A guide to Hoenn for Emerald Expansion on ADMG-101, for reading while you play. It covers the story from Littleroot Town to the
Battle Frontier: where to go, what each place has and how to win the hard battles, and how to play on a game server. To open it, install the mod from ADMG Exchange,
then choose Wiki in the game's menu. You can also read it on [GitHub](https://github.com/WeAreAllYokoi/emerald-guide/wiki).

Found a mistake? Please [open an issue](https://github.com/WeAreAllYokoi/emerald-guide/issues).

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
