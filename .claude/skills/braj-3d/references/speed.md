# Keeping it fast on a phone

Measure first: `app.js load kusum,bihari,shriji` gives draw calls, triangles and the heaviest meshes, for an ordinary frame and for one that also redraws the shadows. The headless browser has no graphics chip, so its milliseconds are only good for comparing two builds, run one after the other and never side by side.

## What made the biggest difference: cut the big meshes into pieces
Everything used to be merged into a few huge meshes, or put in instanced meshes with culling switched off. That keeps draw calls low, but the whole town is then drawn even when it is behind you, and again for the shadows.

`cutUp(scene)` runs once, at the end of loading. It splits every heavy mesh by place on the map into pieces of about 15,000 triangles, each with its own bounding sphere, so three.js can skip what is out of view. `cutSee()` hides pieces that are too small to see at their distance, or lost in the haze.

| Place | Triangles before | After | With shadows before | After |
|---|---|---|---|---|
| Kusum Sarovar | 1,696k | 479k | 3,201k | 1,083k |
| Daan Ghati | 1,626k | 354k | 3,041k | 1,150k |
| Bankey Bihari | 1,377k | 382k | 2,704k | 947k |
| Shriji, Barsana | 1,203k | 581k | 2,350k | 1,328k |

Draw calls rose from about 90 to about 130, which is a good trade. Loading takes about 0.3 s longer. Twelve views compared pixel by pixel differed by at most 0.17%.

Details that matter:
- Aim for pieces by weight, not by a fixed grid. A fixed grid gives hundreds of nearly empty pieces, and draw calls go through the roof.
- For merged meshes, sort the triangles once and let every piece draw its own range of the same buffers. Copying the points for each piece doubles the memory. Let go of each old buffer as soon as it is cut, or loading briefly needs both.
- The original mesh stays in the scene with nothing to draw. Code that hides or moves it still works, because the pieces are its children.
- Never cut a mesh that changes every frame. Mark those `DynamicDrawUsage`, or `userData.mv`. Make them after `cutUp` runs, or mark them before.
- Code that searches the scene for instanced meshes (the story scenes hide today's houses this way) must run after the cut and work on the pieces.

## Opening the page
Run `opening.js time old.html new.html` before every release. A check of what is drawn says nothing about it: filling the towns with houses drew no more than before, but the page took twice as long to open (16.5 s against 8.3 s on a slow machine) and every other test was happy.

`opening.js lines` names the lines that cost the time. What helped, with the finished world unchanged to the last corner (`opening.js same`):
- **Ask the cheap question first.** "Is there room for a house here?" is a look at a grid. "How far is it from every garden, pond and road?" is thousands of sums. Asked in the wrong order, the second one ran for every square metre of three towns. This alone saved six seconds.
- **Do not copy a shape to place it.** `Bat.add` made two copies of a shape's points for each of the many thousands of parts. It now reads the shape and writes the result. Memory while opening fell from 1,070 MB to 624 MB, which matters more than the time: phones close pages that need too much.
- In sums that run a million times, use squares and one `Math.sqrt` at the end. `Math.hypot`, spreading into arrays and text keys such as `x+','+z` are each several times slower.
- What is the same for a whole square of the grid (how built-up it is, which houses are near) is worked out once for that square.

## Other things that hold
- Shadows are redrawn every third frame, and only near the visitor. Do not put them on every frame.
- Sharpness drops when frames take over 30 ms, and is tried again up to twice after 25 s of running freely. Without the second half, one busy moment left the picture blurred for the whole visit.
- Detail that is only visible nearby (window ledges, balconies) is a fixed set of instances dealt out again as you walk, to the nearest 60 houses. The cost is then the same in a village and a city.
- Trees further than about 35 units use a light version: the trunk and every second spray of leaves, drawn 1.4 times larger (`TG[k].userData.far`; `cutSee` swaps the shape of the whole piece). 242 triangles become 82 and it cannot be told apart at that distance. Do not use the light tree close by. It is a post with leaves floating above it. A heavy shape that is repeated often can be given a `far` version the same way.
- When a place got heavier and it is not clear why, run `app.js parts <id>` before changing anything. At Shriji Temple the new forest was blamed. The real cost was three small side towers, each covered in tiny towers nobody could see (`shk(...,{plain:1})` leaves them off), and full trees far away.
- Small domes and finials (under .9 units) use shapes with half the sides.
- Prefer working a surface out in the shader to adding triangles. Prefer a small shared noise picture to working noise out for every dot.
