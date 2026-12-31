# Making a place match the real one

## 1. Get the real outline
`scripts/maps.py fetch DIR` reads the open Overture map (buildings, water, roads, names) for the three areas. It took under four minutes. Behind a proxy that checks traffic, set `SSL_CERT_FILE` to the proxy's certificate file. It fetches only our areas from very large files, so silence for a minute is normal.

`outline` prints a shape as offsets from its centre, in app units and app directions:

```
python3 -I scripts/maps.py outline DIR bar --name "Prem Sarovar"
python3 -I scripts/maps.py outline DIR gov --near=-269,227 --within 12 --kind water,bld
```

Longitude and latitude to app units: `x = (lon - 77.463) * 9870`, `z = -(lat - 27.488) * 11080`. North is minus z. Barsana and Vrindavan are then drawn 2.5 times larger about their own centre (`app()` in maps.py does it all).

The streets and ordinary houses of all three towns already come from this data. Only the landmarks modelled by hand can be out of place.

Write a place with a minus sign as `--near=-269,227`, with the equals sign. Without it the minus is taken for an option.

### Then look at the real thing from above, and from the side
The open map gives outlines. It does not show what a building *is*. Two more sources do, and both are for looking at only: never copy these pictures, or anything measured by a program from them, into the app.

- **Satellite picture.** `maps.py sat TILES SHOTS out.jpg shriji,kirti` puts our view from above beside the real one at the same scale. `maps.py sat TILES SHOTS out.jpg --at bar,-890,-1765,60` shows any square. The detail is about half a metre. This is what showed that Shriji Temple faced the wrong way, Kushal Bihari was one wing of four, Narada Kund was square, and Barsana's hills were bare.
- **Stills from drone films.** `stills.py out.jpg VIDEO_ID VIDEO_ID` lays out the four preview pictures of each film. Search for "<place> drone view". They show what a satellite cannot: which side is the front, how many floors, where the stairs arrive, what is painted. Twenty seconds of looking at four stills of Shriji Temple settled what the plan could not.

Read the plan off the satellite picture as a list of app coordinates (corners, gate, stairs, towers), work out the angle of the front, and only then write any code.

## 2. What to read from it, in this order
1. **Angle.** Almost nothing in Braj lines up with north. A lake 22 degrees out is wrong at first sight from above, and every neighbour looks wrong with it.
2. **Outline.** Five sides, an L, a stepped cross, a long oval. Do not settle for a rectangle or a circle.
3. **Which side things stand on.** The palace at Kusum Sarovar is on the west bank. Signs, steps and gates belong on the side people arrive from.
4. **Neighbours**, and the road between them.
5. **Size** against its neighbours. Metres come last, because the app is enlarged on purpose.

The map does not know heights, stairs or which side is the front. Take those from photographs. If neither shows it, say so in the notes. Do not guess and present it as fact.

## 3. Build it
Work in the place's own turned frame, so that its walls are straight lines in the code, and turn the whole thing once.

Work from the plan outwards: the levelled ground or base first, then walls, then what stands on it, then domes. A closed court with a real gate you can walk through is worth more than any carving on a flat front.

Keep the real proportion between a building and its open ground, even where the building has to be drawn larger than life for people to fit. Kirti Mandir was twice too big for its plaza and looked wrong for that reason alone.

Things that cost a second try:
- An arrival spot worked out as "so far in front of the building" lands in a house or below the wall when the building turns. Set it by hand on the stairs or in the yard, and try others with `app.js view shriji@-841/-1847`.
- A yard on a hill needs its own stairs down to the path. Check that you can walk it, from the path to the door.
- The juice cart picks its own place near the arrival spot and will choose a staircase. Give it one in `spots`.

## Filling a town
The open map misses many houses, and a town with gaps looks like a building site. `FILL` marks the lanes and the houses that are known on a fine grid, puts new houses in the gaps at the angle of their neighbours, and lets houses grow out to the edge of the lane. The real towns are wall to wall. It must be told what to keep free: lanes, the pilgrims' path, ponds, parks, steep ground, temples and the way up to their fronts.

Place anything new with `hash()` of its position, never with `R()`. `R()` is one long sequence, so one more call moves every tree and pilgrim after it.

Draw forest where there is forest. Barsana's ridge has thick trees on the side away from the town and thin scrub on the town side. It changed the look of the place more than the temples did.

When a landmark moves or changes shape, these must follow, and are easily forgotten:
- the water outline used for blocking, and the walls (as boxes)
- where the visitor stands (`s`) and what they look at (`c`)
- trees, houses and pilgrims that now stand inside it (`clearP` keeps ground free)
- the measured floor heights
- signs, and the pin on the map

## 4. Check it
- Open **every** place, not only the one that changed, and look at all the arrival pictures on one sheet. Raghunath Das Goswami's samadhi had stood behind a house for many versions, and no test could notice it. Houses come from more than one list (`houses`, `RH` round Radha Kund, `hs` in Barsana and Vrindavan), and each needs to be told what to keep clear.
- `app.js top` and then `maps.py compare` put our view from above beside the real map at the same scale, with the real water in red. Remember the enlargement: compare shape and angle, not size.
- `app.js walkable` paints blocked ground red. Look for paths that are closed and walls that leak.
- `maps.py sat` once more. It is the honest check.
- `app.js view` from the bank and from 60 units away. Look for steps buried in the ground, bastions on the wrong side of the edge, and signs in front of the view.
- `app.js lap` round every lake that changed.

## Measured floors
Stairs and terraces are walkable because their heights were measured from the finished model and stored in the page. After changing anything people walk on, measure that town again with `node scripts/floors.js bar` (or `gov`, `vri`). It says how the result compares with what is stored. Add `--write` when it looks right.

If the result is much shorter than before, do not store it: everyone would sink into the stairs. That happened when a town was measured from a page that already held its heights, because they are kept as a difference from the ground. The tool now measures from a page with that town's heights taken out.

## Credits
Overture Maps Foundation, OpenStreetMap contributors (ODbL), Google Open Buildings and Microsoft are named in the app's credits. Keep them there.
