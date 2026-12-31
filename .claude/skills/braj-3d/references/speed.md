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

## Other things that hold
- Shadows are redrawn every third frame, and only near the visitor. Do not put them on every frame.
- Sharpness drops when frames take over 30 ms, and is tried again up to twice after 25 s of running freely. Without the second half, one busy moment left the picture blurred for the whole visit.
- Detail that is only visible nearby (window ledges, balconies) is a fixed set of instances dealt out again as you walk, to the nearest 60 houses. The cost is then the same in a village and a city.
- Prefer working a surface out in the shader to adding triangles. Prefer a small shared noise picture to working noise out for every dot.
