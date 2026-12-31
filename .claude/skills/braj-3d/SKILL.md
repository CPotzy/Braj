---
name: braj-3d
description: How to build, map, light, speed up and test the Braj in 3D app (one three.js index.html of Govardhan, Barsana, Nandagram and Vrindavan). Use this skill for any change to the app, and before writing three.js code for it - adding or fixing a temple, kund, lake, street, landmark, altar, town, road or acted story, tracing a place from a real map, satellite view or drone picture, fixing walking, stutter, controls or collisions, making it look better or run faster on phones, or testing and publishing a new version - even when the request only says something like "this place looks wrong" or "walking feels jumpy". Also useful for other single-file three.js worlds that people walk around on a phone.
---

# Braj in 3D

A walkable model of Braj for ISKCON devotees, used mostly on phones, often installed as an app. Everything is in one `index.html` (three.js r147, no build step). Whatever is pushed to `main` is live on GitHub Pages a few minutes later.

Every technique here was tried in this app, measured, and kept because it worked. Add to it the same way: prove it in the app first, then write down what to do, why, and the numbers. If something here turns out wrong, correct it rather than adding a second opinion.

## Read what the job needs

| Job | Read |
|---|---|
| A place is wrong, missing, or should match the real one | `references/maps.md` |
| Walking, stutter, controls, collisions, camera | `references/movement.md` |
| A new town, a road or ride between towns, an altar, an acted story | `references/towns.md` |
| Slow, hot phone, too many triangles | `references/speed.md` |
| Trees, ground, houses, light, the first view of a place | `references/looks.md` |
| Finding things in the file, editing it, publishing | `references/app.md` |
| Which outside guides were studied, and recordings: checking, crediting, changing speed | `references/sources.md` |

## How to work

1. **Look before you change.** Take a picture of the place from the ground and from above with `scripts/app.js`. Compare with real photos and the real map, not with memory.
2. **Make the change with an exact-once replacement** (see `app.md`). The file is about 3 MB with very long lines, so never print it whole and never edit it by hand from line numbers.
3. **Look again, from where a pilgrim stands.** Most mistakes found so far (steps buried in the bank, a sign in front of the water, walls you could squeeze through) were invisible in the numbers and obvious in a picture.
4. **Measure what you claim.** `lap` for walking, `load` for drawing, `walkable` for blocked ground.
5. **Run only the tests the change can break**, on a file that will not change again.

## Tools

`scripts/app.js` drives the page in a headless phone-sized browser. `scripts/maps.py` fetches and compares real map shapes. `scripts/stills.py` lays out preview pictures of drone films, to see how a real place looks. `scripts/floors.js` measures where people can stand after a place was reshaped. Each explains itself at the top of the file.

```
npm pack three@0.147.0 && tar xf three-0.147.0.tgz          # once, outside the repo
export THREE_JS=$PWD/package/build/three.min.js
node scripts/app.js quick                                    # every build: all places open, no errors
node scripts/app.js view kusum kusum:200:60:25 --out pics    # as a pilgrim sees it; bearing : distance : height
node scripts/app.js walkable shyam --out pics                # blocked ground in red
node scripts/app.js lap kusum,sarov                          # jumps, backward steps, stalls
node scripts/app.js load kusum,bihari,shriji                 # draw calls and triangles
node scripts/app.js parts shriji                             # what those triangles are spent on
node scripts/opening.js time old.html new.html               # how long the page takes to open, and memory
node scripts/app.js free 0/3                                 # places you cannot walk away from (then 1/3, 2/3)
node scripts/sound.js loop.mp3:44.65                         # does a loop decode, start on its mark and last long enough
node scripts/town.js index.html pics 8881 nan time reach      # a town that is built later: slow steps, and whether you can get about
node scripts/scene.js index.html pics 8882 kbcows:0:2,9      # stills of an acted story: id, part, seconds
node scripts/app.js camera                                   # places where you arrive with the camera squeezed
```

Run one or two browsers at a time. More than that slows them all until they time out, and the failures look like bugs.

## Things people using the app have asked for

- Only places that matter to Gaudiya Vaishnavas and ISKCON. Other landmarks may stay if they are explained from a Krishna conscious point of view, tastefully.
- Each shila, deity, altar and pilgrim is an individual. Do not copy one model and recolour it.
- Stories come from Srila Prabhupada's books or a named source, retold in our own words, with the source shown.
- No computer voice for the holy names. Publish a recording only when its source and terms allow it.
- Photos, satellite pictures and video stills are for looking at only. Never put them in the app.
- Plain words on every screen, and big enough to tap while walking.
