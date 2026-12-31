# Making it look better

These were compared with photographs and measured. In order of gain for the cost:

1. **Leaves.** Balls of green were the weakest thing in every view. A tree is now a trunk with limbs and 50 to 65 flat sprays of leaves (`TG[0]` broad, `TG[1]` tall, `TG[2]` bush, material `leafC`). It is lighter than the balls were.
   - Fill the empty part of the leaf picture with the average leaf colour, not black. Otherwise trees turn dark as soon as the picture is shrunk in the distance.
   - Give the leaves the crown's rounded normals, so the light wraps round the whole tree and not each card.
   - Drop cards seen edge-on. They look like lines.
2. **Ground, stone and hill.** `grain()` adds bumps that catch the light, worn joints, stains and pebbles, with no extra triangles. `GND` is the extra for open ground. Let pebbles gather in patches with bare ground between, because an even sprinkle looks like wallpaper. Put the same extra on lanes and on the ground beside them, or the edge between them shows.
3. **Houses.** Sills, shutters, panelled doors and patches of bare brick are painted in the shader. Real ledges and balconies are added to the nearest 60. The sum that places a window must be the same in the page and in the shader, or the ledges miss the windows. Keep bare brick rare.
4. **Daylight.** Less fill light and a paler sky than you would think. Purple skies look like a game.

People, faces and cloth keep the plain finish (`grain0`, for anything fainter than .14). The rough one puts specks on skin.

Tried and left out: darkening corners across the whole screen. It put dots on the Shriji stairs and smudges round faces, and it is the kind of work phones are slowest at.

## When you arrive somewhere
The first view of a place is the one people remember. `app.js camera` lists places where the camera is squeezed. Radha Kund used to open on the back of a pillar. Now you arrive through a gate with the water before you. The camera behind the visitor looks over low walls (`hgAdd(..., 1)` marks a low one) and moves in for tall ones.

After any change to a shared surface, take a picture of all the places and look at every one:
`app.js view <ids>` in two halves, then lay them out on a sheet. It is the only check that finds an ugly view.
