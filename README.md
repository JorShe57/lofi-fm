# LO-FI.FM · Pip's Radio

A pixel-art lo-fi radio with 17 generative stations, Pip the penguin, 17 friends you can invite to hang out, a studio where you jam with Pip, a record crate for saving songs, and share links.

It is a static site with no build step and no server code. Everything runs in the browser.

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole app (HTML, CSS and JS in one file) |
| `manifest.webmanifest` | Lets phones install it as an app ("Add to Home Screen") |
| `sw.js` | Service worker: offline play and fast reloads |
| `icons/` | App icons (Pip) |
| `og-image.png` | Preview image shown when a link is shared in iMessage, Discord, etc. |
| `make-artifact.py` | Rebuilds the Claude artifact copy in `artifact import for claude/` (local only) |
| `index-v*.html` | Older versions, kept locally and not deployed (see `.gitignore`) |

## Hosting: GitHub Pages

1. Push this folder to a GitHub repo (for example `lofi-fm`).
2. Turn on Pages: **Settings → Pages → Deploy from branch → `main` / root**.
3. The site goes live at `https://<user>.github.io/lofi-fm/`.

After deploying, change the `og:image` tag in `index.html` to the full URL (`https://<user>.github.io/lofi-fm/og-image.png`). Link previews in iMessage and other apps need an absolute image URL.

## Shipping an update

1. Edit `index.html`.
2. Bump `VERSION` in `sw.js`, for example `lofi-fm-v4` → `lofi-fm-v5`, so installed copies refresh.
3. `git commit -am "update" && git push`. GitHub Pages republishes in about a minute.

## Changing the music

A saved radio song is only a station, a seed and a recipe number, so the code has to rebuild the same notes from them forever.

- Recipe 1: the original songs (one chord progression per station). Saves and links without a recipe number use it.
- Recipe 2: `compose()` and `POOLS` in `index.html`. The seed picks chords, beat, bass, instruments, key, tempo and layout.
- Recipe 3 (current): `compose3()`, `POOLS3`, `CELLS`, `FORMS3` and `scheduleBar3()`. Drums, bass and chord hits are written together as one groove, swing uses exact ratios, melodies are four-bar phrases, and `MIX3` holds measured levels per station.

Don't edit the pools or the order of random draws in an existing recipe, or everyone's saved songs will change. Add a recipe 4 instead.

## Where saved data lives

- Saved songs (the crate), studio loops, Pip's love count and settings live in each phone's `localStorage`. They stay on that device and browser.
- **Sharing needs no server.** A share link has the whole song encoded after `#s=`. A radio song is a station plus a random seed, about 80 characters. A studio loop is its notes, usually a few hundred characters. If friends were over when the song was saved, they ride along as `g` (their station numbers) and walk in when the song is played.
- Tapes (recorded audio) stay in memory until the page is closed. Save or share them before closing.

## Phone notes

- iPhone: open the link in Safari, then **Share → Add to Home Screen** to get an app icon and fullscreen mode.
- Android/Chrome: use **Install app** from the menu.
- Audio starts after the first tap; browsers require a tap before playing sound. On iOS the app asks for "playback" audio so it plays even with the silent switch on.

## Graphics

The scene is 320 x 180 pixel art. `present()` samples an oversized painting once per art pixel, so edges stay hard, then enlarges it by a whole number. Use `R()` for boxes and `pat()` for sprites. Keep it pixel art: no smooth vector look.

## Adding a station or character

Add the new station at the **end** of `STATIONS`, `SCENES`, `CAST`, `POOLS3` and `MIX3`, in the same order. Saved songs remember a station by its position, so never insert or reorder. `ORDER` keeps the Studio last on the dial.

- `SCENES[i].friend` is the character who lives there. `spots` are the four places guests stand. Add one more number to `SPOT5` for the fifth guest (unlocked at 75 love), and one line to `YUM` for what the character says when they get a fish.
- `CAST[i]` holds a character's name, personality (`trait`, lines, favorite `moves`, walking `pace`, dance size `amp`) and music (`inst`, `role`, `reg` = lowest note, `part` = a two-bar rhythm where digits are steps up the current chord and `-` holds). `DUOS` holds lines two friends trade.
- `chat(ci, text)` makes a character talk: it fills the panel and shows a speech bubble above them (`placeBubble()`), one speaker at a time.
- `gangPlays()` adds guests on top of any song without using its random draws, so saved songs don't change.
- `askSolo(ci)` queues a two-bar solo for a character (tapping them in the picture does this). `playSolo()` writes it with `Math.random` only, so it never touches a song's own random draws.
- While a character is a guest, `AWAY` is true: their draw function should skip bulky props and must not call `spawn()`.

## Around the music

- **Phone layout.** Under 760 px wide the picture sticks to the top (`.stage`) and the panels become four tabs. Each panel carries `data-tab="radio|friends|pip|crate"`; `setTab()` switches. On wide screens every panel shows.
- **The picture.** `pointerdown/move/up` on the canvas handle swipes (change station) and dragging a guest; the `click` handler handles taps. A tap on a character picks them (`pickFriend`): they solo, and the next fish goes to them.
- **Love unlocks.** `UNLOCKS` lists what each love level opens: hats (`drawHat`, worn through Pip's closet), dances (also in `MOVES` with a `need`), and the fifth guest spot (`maxGuests()`).
- **After dark.** `NIGHT` gives the daylight rooms (Bossa Beach, Zen Garden, Cloud Nine) a night version by the clock: a tint, stars, and what should still glow. Every other room is already set at night.
- **Sleep timer.** `setSleep(minutes)` sets the time; `setVol()` writes the 30 second fade onto the audio clock so it still happens when a phone slows the page down.
- **First visit.** `TIPS` are three one-line tips under the picture. Each disappears when the listener does it; `lofi.tips` in `localStorage` remembers what is left.
