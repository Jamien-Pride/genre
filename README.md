# GENRE

A way to turn a person's music taste into a visual mark, like a fingerprint, and to share that mark and the music behind it.

## What this is

Three goals, in order:

1. **Create your musical identity visually.**
2. **Share that identity and the music connected to it**, so other people can hear your taste and see how it is like or unlike theirs.
3. **Let people connect through that**, by passing the mark and the music between each other. Not a social network.

What it is not:

- **Not a streaming service.** It links out to Spotify, Apple Music and Tidal. It should make sharing, receiving and listening as easy as possible without hosting music.
- **Not a ranking.** The mark is not measured against "all music" or against other people. A fingerprint simply belongs to one person. Everyone's comes out different, from the same visual rules.
- **Not one-dimensional.** It should show both how wide a taste is and how deep it goes.

Who it is for: people who love music and want to nerd out over taste, and people who don't know where to start and want a way in through someone else's taste.

Order of work:

1. One year (2026) as a mark, shared with the friend who asked for it.
2. A whole Spotify history (ten years plus), to see how taste changed.
3. Other people making their own mark from their own music.
4. Much later: artists' catalogues and how genres descend from each other.

## The data

**What exists**

- **550 songs**, **278 subgenres**, **11 main genres**.
- Sources: the original 99 most-played songs (these have Tidal ids), plus every song added to Spotify Liked Songs in 2026 (pulled through Playlistation; 521 songs).
- 518 songs have a Spotify track id. 99 have a Tidal id.
- 110 songs had no genre from the source and were filled in by hand. One was marked do-not-include.
- 35 subgenres sit under a second main genre.

**Songs per main genre** (a song counts in every genre it touches, so these add up to more than 550):

| Main genre | Songs | Subgenres |
|---|---|---|
| R&B | 175 | 11 |
| Soul & Funk | 165 | 34 |
| Electronic | 139 | 47 |
| Jazz | 136 | 30 |
| Afropop | 133 | 28 |
| Hip-Hop | 101 | 40 |
| Amapiano | 92 | 8 |
| Pop | 71 | 25 |
| Ambient | 62 | 14 |
| Rock | 54 | 45 |
| Other | 28 | 33 |

Worth knowing about the shape:

- It is uneven. Rock is 45 subgenres across 54 songs (wide, thin). R&B is 11 subgenres across 175 songs (narrow, deep).
- Three subgenres drive a lot of the counts: afro R&B (66 songs), afro soul (61), ambient jazz (39).
- 79 of Amapiano's 92 songs also appear under Afropop, through shared tags.
- Placement of subgenres into main genres is a first pass with hand corrections. Some are debatable: neo soul and trap soul sit in Soul & Funk; folk and country sit inside Rock; Latin and reggae sit in Other.
- The hand-typed genres were not looked up against any source.

**What is missing**

- **Full Spotify history.** Spotify's "extended streaming history" covers the whole life of the account and can take up to 30 days to arrive. It is the only route to real play counts and the ten-year view. Whether it includes genres is not confirmed. ([source](https://freeyourmusic.com/blog/spotify-extended-streaming-history))
- **Other people signing in with Spotify.** Since February 2026 a hobby-tier Spotify app is capped at five approved users and needs a Premium account behind it, so a beta probably means people bring their own exported file. Not decided. ([source](https://developer.spotify.com/blog/2026-02-06-update-on-developer-access-and-platform-security))

## What is in this repository

```
data/
  songs.json              all 550 songs, readable: title, artist, Spotify id, Tidal id,
                          subgenres by name, main genres by name
  genres.json             the 11 main genres, each with its subgenres, song counts,
                          and which subgenres are shared in from another genre
  songs.csv               the same songs as a spreadsheet
  engine/                 the raw files the sphere build reads and writes
sphere-build/
  550-songs/index.html    the latest sphere build (open in a browser; fonts beside it)
  99-songs/index.html     the original 99-song piece
source/                   the scripts and engine that produce the sphere builds
sketches/
  renders/                pictures of every sketch made on 10 December
  canvas/                 the sketch files and the scripts that made them
fonts/                    LT Superior and Nouvelle Grotesquerie (see fonts/README.md)
```

- **Start with `data/songs.json` and `data/genres.json`.** They are the durable part. Everything else is tied to the sphere, which was set aside on 10 December 2026.
- The sphere builds are kept as reference for interactions already tuned: the genre bar, the subgenre row, the song card with Listen links, one genre open at a time.
- No script in this repository writes `songs.json`, `genres.json` or `songs.csv`. They were exported once, by hand, from `data/engine/data.json`.

### Rebuilding

Needs Python 3 with numpy and scipy (`pip install -r requirements.txt`). Paths are relative to the repository, so the scripts run from any folder.

```sh
python source/big/make_data.py     # data/engine/*  ->  data/engine/data.json  (~25 s)
python source/big/build.py         # data.json      ->  sphere-build/550-songs/index.html
python source/shells/build.py      # 99-song data   ->  sphere-build/99-songs/index.html
python source/big/filled.py        # optional: report on the hand-filled genres
```

Checked on 11 December 2026 with Python 3.13, numpy 2.5.5 and scipy 1.18.1: all three outputs come out byte-for-byte the same as the committed files.

The sketch scripts run from inside their folder and write into `sketches/canvas/project/`:

```sh
cd sketches/canvas
python gen.py && python gen2.py && python gen3.py
python gen4.py --heights && python gen5.py --heights   # --heights reads heights.json / heights5.json
```

`heights.json` and `heights5.json` were not in the original build. They were rebuilt on 11 December 2026 from the preview heights in the committed sketch pages, so the scripts can reproduce them.

These also reproduce the committed sketch pages exactly, with one exception: `gen.py` rewrites `project/canvas.json` with row 1 only (A, B, C). The later rows were added to that file outside the scripts, so restore it with `git checkout sketches/canvas/project/canvas.json` after running `gen.py`.
