# Fonts

| Font | Files | Licence | In this repository |
|---|---|---|---|
| LT Superior, by Daniel Lyons (LyonsType) | `lt-superior-400/500/600/700.otf` | SIL Open Font License 1.1, stated inside each font file. Full text in `OFL-LT-Superior.txt`. "LT Superior" is a Reserved Font Name, so a modified version must be renamed. | Yes |
| Nouvelle Grotesquerie, by Guillaume Lelong (X Cicéro, ESAD Valence) | `nouvelle-grotesquerie-400.woff2` | Not confirmed. The font file carries no licence, and the publisher's page (https://xcicero.esad-gv.net/page/nouvellegrotesquerie/index.php) states none. Third-party font sites list it as OFL, but that was not checked against the publisher. | No, left out until the licence is confirmed |

Without the Nouvelle Grotesquerie file, the GENRE wordmark in `sphere-build/*/index.html` falls back to a system font. To see it as designed, download the font from the publisher's page and put `nouvelle-grotesquerie-400.woff2` in `sphere-build/550-songs/fonts/` and `sphere-build/99-songs/fonts/` locally. `.gitignore` keeps it out of commits.
