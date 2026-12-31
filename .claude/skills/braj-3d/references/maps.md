# Making a place match the real one

## 1. Get the real outline
`scripts/maps.py fetch DIR` reads the open Overture map (buildings, water, roads, names) for the three areas. It took under four minutes. Behind a proxy that checks traffic, set `SSL_CERT_FILE` to the proxy's certificate file. It fetches only our areas from very large files, so silence for a minute is normal.

`outline` prints a shape as offsets from its centre, in app units and app directions:

```
python3 -I scripts/maps.py outline DIR bar --name "Prem Sarovar"
python3 -I scripts/maps.py outline DIR gov --near -269,227 --within 12 --kind water,bld
```

Longitude and latitude to app units: `x = (lon - 77.463) * 9870`, `z = -(lat - 27.488) * 11080`. North is minus z. Barsana and Vrindavan are then drawn 2.5 times larger about their own centre (`app()` in maps.py does it all).

The streets and ordinary houses of all three towns already come from this data. Only the landmarks modelled by hand can be out of place.

## 2. What to read from it, in this order
1. **Angle.** Almost nothing in Braj lines up with north. A lake 22 degrees out is wrong at first sight from above, and every neighbour looks wrong with it.
2. **Outline.** Five sides, an L, a stepped cross, a long oval. Do not settle for a rectangle or a circle.
3. **Which side things stand on.** The palace at Kusum Sarovar is on the west bank. Signs, steps and gates belong on the side people arrive from.
4. **Neighbours**, and the road between them.
5. **Size** against its neighbours. Metres come last, because the app is enlarged on purpose.

The map does not know heights, stairs or which side is the front. Take those from photographs. If neither shows it, say so in the notes. Do not guess and present it as fact.

## 3. Build it
Work in the place's own turned frame, so that its walls are straight lines in the code, and turn the whole thing once.

When a landmark moves or changes shape, these must follow, and are easily forgotten:
- the water outline used for blocking, and the walls (as boxes)
- where the visitor stands (`s`) and what they look at (`c`)
- trees, houses and pilgrims that now stand inside it (`clearP` keeps ground free)
- the measured floor heights
- signs, and the pin on the map

## 4. Check it
- `app.js top` and then `maps.py compare` put our view from above beside the real map at the same scale, with the real water in red. Remember the enlargement: compare shape and angle, not size.
- `app.js walkable` paints blocked ground red. Look for paths that are closed and walls that leak.
- `app.js view` from the bank and from 60 units away. Look for steps buried in the ground, bastions on the wrong side of the edge, and signs in front of the view.
- `app.js lap` round every lake that changed.

## Measured floors
Stairs and terraces are walkable because their heights were measured from the finished model and stored in the page. After changing anything people walk on, measure that town again with `node scripts/floors.js bar` (or `gov`, `vri`). It says how the result compares with what is stored. Add `--write` when it looks right.

If the result is much shorter than before, do not store it: everyone would sink into the stairs. That happened when a town was measured from a page that already held its heights, because they are kept as a difference from the ground. The tool now measures from a page with that town's heights taken out.

## Credits
Overture Maps Foundation, OpenStreetMap contributors (ODbL), Google Open Buildings and Microsoft are named in the app's credits. Keep them there.
