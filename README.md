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

- Saved songs (the crate), studio loops, Pip's love count and settings live in each phone's `localStorage`. They stay on that device and browser. So do stickers (`lofi.stickers`), room decorations (`lofi.decor`), friend hearts (`lofi.bonds`), the mixer (`lofi.mix`), today's goals (`lofi.daily`), whether the tour was seen (`lofi.intro`) and which sections are folded open or shut (`lofi.fold`).
- **Sharing needs no server.** A share link has the whole song encoded after `#s=`. A radio song is a station plus a random seed, about 80 characters. A studio loop is its notes, usually a few hundred characters. If friends were over when the song was saved, they ride along as `g` (their station numbers) and walk in when the song is played.
- Tapes (recorded audio) and postcards (pictures) stay in memory until the page is closed. Save or share them before closing.
- A studio loop can carry its own drum beat: `beat` in the crate, `b` in a share link (three rows of 16 steps for kick, snare and hat).

## Phone notes

- iPhone: open the link in Safari, then **Share → Add to Home Screen** to get an app icon and fullscreen mode.
- Android/Chrome: use **Install app** from the menu.
- Audio starts after the first tap; browsers require a tap before playing sound. On iOS the app asks for "playback" audio so it plays even with the silent switch on.

## Graphics

The scene is 320 x 180 pixel art. `present()` samples an oversized painting once per art pixel, so edges stay hard, then enlarges it by a whole number. Use `R()` for boxes and `pat()` for sprites. Keep it pixel art: no smooth vector look.

## Adding a station or character

Add the new station at the **end** of `STATIONS`, `SCENES`, `CAST`, `POOLS3`, `MIX3`, `SPOTS` and `FAV`, in the same order. Saved songs remember a station by its position, so never insert or reorder. `ORDER` keeps the Studio last on the dial.

- `SCENES[i].friend` is the character who lives there. `spots` are the four places guests stand. Add one more number to `SPOT5` for the fifth guest (unlocked at 75 love), and one line to `YUM` for what the character says when they get a fish.
- `CAST[i]` holds a character's name, personality (`trait`, lines, favorite `moves`, walking `pace`, dance size `amp`) and music (`inst`, `role`, `reg` = lowest note, `sig` = a two-bar signature tune where digits are steps up the song's scale and `-` holds; bar one is also their hello and bar two, which should end on 0, their goodbye; `gain` is an optional boost for a thin sound). `DUOS` holds lines two friends trade.
- `chat(ci, text)` makes a character talk: it fills the panel and shows a speech bubble above them (`placeBubble()`), one speaker at a time.
- `gangPlays()` adds guests on top of any song without using its random draws, so saved songs don't change. `friendTurn()` decides once per bar who is in front: every eight bars belong to a pair of friends, who first play their own tunes for two bars each (the radio's tune steps back, `turnHush()`) and then harmonize with it. `waves` holds friends who still have to say hello or goodbye. Loudness is set in `GANG`; it was measured so that whoever is in front is about as loud as the radio's own tune.
- `askSolo(ci)` queues a two-bar solo for a character (tapping them in the picture does this). `playSolo()` writes it with `Math.random` only, so it never touches a song's own random draws.
- `SPOTS[i]` lists the three things to tap in a room: a name, a box in the picture (`b`, or a function of time for things that move) and what happens (`go`). Each is one sticker. `FAV[i]` is the room that character likes best; it must not be their own.
- A duet is `startDuet(a, b)`: a four-bar solo the two trade bar by bar (`soloQ.duet`).
- While a character is a guest, `AWAY` is true: their draw function should skip bulky props and must not call `spawn()`.

## Around the music

- **Phone layout.** Under 760 px wide the picture sticks to the top (`.stage`) and the panels become five tabs. Each panel carries `data-tab="radio|dj|friends|pip|crate"` (more than one is allowed); `setTab()` switches. On wide screens every panel shows.
- **Fitting one screen.** Every section under the picture is a `.fold`: a bar with its name, a one-line summary of what it is set to (`.fs`) and an arrow, over a body (`.fb`). `FOLDS` lists them and `foldTap()` opens and shuts one. The ones marked `data-music` (Stations, DJ booth, Mixer and the Studio's three) fold everywhere; the rest fold wherever they share a column, so not on a phone. `layout()` names the three arrangements:
  - `shell` (a wide window, 820 px or more and landscape): the picture and buttons sit on the left and the sections form a rail on the right. The page itself never scrolls. Open sections share the rail's height and scroll inside themselves; when a new one needs room, `fitRail()` shuts the ones opened longest ago and brings them back when it closes.
  - `stack` (tablet-shaped): one page with the sections in two columns (`.dcol`: the music, then Pip's world). The picture is capped by the window's height (`--cut`) so that everything fits while the bars are shut.
  - `phone`: the five tabs. The buttons take three rows and the picture gives a little on short screens.
  In the Studio the keyboard (`#piano`) and the record row (`#recbar`) sit right under the picture in every arrangement. `FOLD_OPEN` says what starts open in each. On wide screens the keyboard shortcuts live behind the Keys button.
- **The picture.** `pointerdown/move/up` on the canvas handle swipes (change station), dragging a guest (onto another one starts a duet), dragging a decoration, flicking the fish, rubbing Pip, press-and-hold (tape stop) and, with a mouse, dragging up or down (tone). The `click` handler handles taps: a decoration, a room spot, a character (`pickFriend`: they solo, and the next fish goes to them), or the beat (`beatTap`).
- **Love unlocks.** `UNLOCKS` lists what each love level opens: hats (`drawHat`, worn through Pip's closet), dances (also in `MOVES` with a `need`), and the fifth guest spot (`maxGuests()`).
- **After dark.** `NIGHT` gives the daylight rooms (Bossa Beach, Zen Garden, Cloud Nine) a night version by the clock: a tint, stars, and what should still glow. Every other room is already set at night.
- **Keeping time in the background.** Browsers slow a page's timers when it is in a background tab, a hidden pane or frame, or on a locked phone, and `document.hidden` does not always say so. `ticks()` drives `scheduler()` from a small worker where the browser allows one (the plain 80 ms timer stays as a backup), and the scheduler takes the second longest of its last six gaps between runs (`slow`) and writes that much further ahead (normally 0.4 s, up to 30 s), so one long pause such as the computer sleeping changes nothing. `watchClock()` looks for two faults while the radio is on. The audio clock stands still: it asks the engine to resume, and after about 3.5 s `rebuildAudio()` makes a fresh one and starts the song over. Or what reaches the speakers is not a number (`badOutput()`): one such sample stays in the echo and the filters for good, so the radio is silent while its clock and picture carry on and pause and play change nothing; the engine is rebuilt after about a second. At most three rebuilds in five minutes. A phone only lets sound start from a touch, so an engine whose clock has stood still for 2.5 s is marked `sick`, and the next tap, key press or press of Power builds the new one right then. `__lofi.engine` shows the state.
- **Sleep timer.** `setSleep(minutes)` sets the time; `setVol()` writes the 30 second fade onto the audio clock so it still happens when a phone slows the page down.
- **First visit.** `SLIDES` is the tour: seven slides, each with a picture painted by the room code itself (`introShot`). It opens once (`lofi.intro` holds `INTRO_V`; raise that number to show it to everybody again) and Guide in the header reopens it. While it is open the rest of the page is inert and the keyboard belongs to it.

## Playing with it

None of this touches a song's own random draws, so saved songs stay the same.

- **Mixer.** Every part plays through its own volume (`sess.part`: kick, hats + snare, bass, chords, melody). `setMix()` moves it at once and remembers it.
- **DJ booth.** `djDrop()`, `djBreak()` and `djFill()` set `djOver`, which swaps the section from the next bar; `tapeStop()` slides the whole mix down through a delay line; `setFilter()` is the muffle/bright control. All of it sits after the music, on the way to the speakers.
- **Tap to the beat.** `beatTap()` scores a tap against the beat clock; a streak makes everybody dance bigger (`tapB.boost`).
- **Beat maker.** In Pip's Studio, `studio.beat` replaces the backing's drums (`effStation`).
- **Decorations.** `DECOR` lists what love can buy. Spending never lowers `pet.love`; the wallet is love minus what is placed (`wallet()`), and putting a thing away gives it back.
- **Fish and pats.** `tossFish()` puts a fish in hand; `throwFish()` lets it fly and whoever is nearest goes for it. `patPip()` is the rub.
- **Friendships.** `bond(ci, n)` adds hearts; `RANKS` names the levels. `wishTick()` now and then has a guest ask for something (a room, a fish, a solo, a duet); `wish()` grants it.
- **Goals.** `GOALS` and `GOAL_SETS`: three a day, picked from the date. `goal(id)` counts.
- **Postcards.** `postcard()` copies the picture as painted and adds the song's name; the artifact copy saves it through Claude's download feature, like tapes.
