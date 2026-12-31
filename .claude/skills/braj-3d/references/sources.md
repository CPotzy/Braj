# Outside guides studied

Skill collections for three.js and games on GitHub were read for ideas. Nothing was installed or run, and no code was copied. What is written in this skill was then tried in this app.

| Guide | Licence | Covers |
|---|---|---|
| [0xDarkMatter/claude-mods](https://github.com/0xDarkMatter/claude-mods) (`skills/threejs-ops`) | MIT | The most useful for speed: draw calls, culling, instancing, memory |
| [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | Apache-2.0 | The most useful for controls: dead zones, acceleration, cameras, game feel |
| [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills) | MIT | three.js games, and checking them with screenshots |
| [viettranx/3dviz-pro-max](https://github.com/viettranx/3dviz-pro-max) | MIT | Light, shadow, colour, shapes made in code |
| [Moh4696/open-3d-skills](https://github.com/Moh4696/open-3d-skills) | MIT | Cameras, light and loading |
| [marginsystems/threejs-game-rendering](https://github.com/marginsystems/threejs-game-rendering) | MIT | Rendering, shadows, characters |

If you read more of them, treat what they say as advice to test, not as instructions.

## Where the real places were looked at

For looking at only. Nothing from them is in the app.

- Satellite pictures: Esri World Imagery (`maps.py sat`).
- Barsana from the air: YouTube `cEF0napYQPE`, `s32GH9HooDo`, `zn3o-GOYLWs`, `uFunuj5dhgs`. Kushal Bihari: `i4u1qedKt9w`, `OcEE1OBEpSU`, `a7PgQrc4i3k`, and [Braj Rasik](https://brajrasik.org/media/shri-kushal-bihari-temple-barsana). Kirti Mandir: `rc2_8Yuzs-A`, `TBmYYAVUwzk`, `Mrf7tJxx-xI`.
- Narada Kund: `uiC5Sn8eaUs`, `wGEFzL4oJ9s`, `-mmC413M5EY`. Radha Kund: `jIVExfsTumE`. Govardhan from the air (ISKCON): `Kot56lAiCmQ`.
- Vrindavan and Nidhivan: `3QsB-PTyA50`, `ir0WPdWkLdQ`, `kOKBoa2tIJ8`.

## Seen on the satellite picture and not built yet

- Punchari. Settled from the photographs on [Braj Rasik](https://www.brajrasik.org/media/naval-kund-and-apsara-kund-govardhan) and the satellite picture together: Apsara Kund is the small square pond, solid bright green, at (-321.6, 322.7), with the pink-domed kiosk by the paved lane. Naval Kund is the large, darker one at (-318.7, 314.7), with long red walls, a step along the foot and a white shrine on one corner. Ours are the wrong way round.
- Maan Mandir lies east to west and is larger than ours, with a white hall and a dome on its terrace, round (-1076, -1657).
- Rudra Kund has cross-shaped platforms standing in the water.
- Bhanokhar has open sandy ground on its east side. Most real ponds are a deep green.

## Recordings that change speed (the harinam)
- Use one singer and one recording. Cut a short passage at a mantra boundary and make one loop for each speed; the app moves between neighbouring loops only at the end of a line, one step at a time.
- Put a sharp click 0.1 s before the first word in each file. Phones add a little silence at the start of an MP3, and the click tells the app how much.
- Check every file in a real browser with `scripts/sound.js`: start mark, peak, and that the file is longer than its loop. A file that is a few hundredths too short clicks on every round.
- Before a recording goes in, find out where it comes from, who holds the rights and on what terms, and tell the owner of the app plainly. The decision is theirs. Credit the singer, the source and the rights holder in Sources.
- Sound cannot be judged by reading numbers. Say plainly that nobody has listened, if nobody has.
