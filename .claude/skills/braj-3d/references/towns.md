# Towns, roads between them, rides, altars and acted stories

## A new town
Towns after Vrindavan are **not** part of opening the page. `TOWN.<id>` holds a generator that makes one piece, yields, and goes on. `TWN` runs it for a few milliseconds a frame when somebody comes within 650 units, looks from high up, or flies there. Nandagram (5,000 houses, 1.1 million triangles, 0.7 s of work) added nothing to the opening time or to the memory kept after opening. Do the same with the next one.

- `townBase(k, data, options)` makes what every town has: hills, houses, lanes, ponds, ground, fields. The town's own generator adds the landmarks after it.
- Keep a single step under about 100 ms. Steps longer than that are felt as a hitch. `scripts/town.js page out port id time` lists the slow ones.
- `R()` is the shared list of random numbers. Anything made while the page opens must take exactly as many as before, or every tree after it moves. Things made later must not use it at all: use `hash()` or a generator with its own seed.
- Distances between the towns are true, the towns themselves are drawn 2.5 times larger about their own centre. Two neighbours can therefore overlap or have the same main road twice, a few units apart. Look straight down at the seam, and let one town own the road.
- A lane under a pond shines through the water, because lanes are lifted in the depth test. Cut lanes at the ponds (`dry()`), do not lower them.
- Ids are shared by all towns. `lalita` and `sanatan` were already Govardhan's.

## Roads and rides
- `ROAD` in the ride block holds each road as steps of a fifth of a unit. `w` is where the open country begins, where it is at full width, and where it ends. `o:1` means the towns already draw this road, so only signs, trees, wires and traffic are added.
- Test each road both ways to the end: seconds, any crawling, any house touched, and that you can walk away where it stops. Every road so far first had a corner that went through a house. Print the blocked ground round that corner as a small grid of letters and move the points into the gap.
- Whatever moves needs `userData.mv=1`, or the step that cuts large models into pieces (so that unseen parts are not drawn) leaves them standing where they were first.
- Sitting figures: legs and cloth are bent at hip and knee from the standing model (`bend`), and put back afterwards. Check that the numbers are the same again when they stand up.

## Altars
`DX.A`, `DX.V` and `DX.T` give the figures, small objects and cloth used for the older altars. Build a new room from them, but look at a photo of that very altar first: who stands where, colours, frame, floor, what lies in front. After building, put all rooms of the town side by side on one sheet. If two can be confused, one is wrong. Look at the phone shape too, and let the full aarti run on every new altar.

## Acted stories
`KB.add({id, ch, pl, at, r, sky, steps, area, view, make})`. `make(S)` builds the figures and returns `(part, seconds) => {...}`, which places everybody for that moment. Nothing is remembered between frames, so any moment can be shown at once and a picture of it is easy to take: `scripts/scene.js page out port kbcows:0:2,9`.

- Look for open, dry ground first. A town made later may have a pond the general `wet()` does not know.
- The lower half of the picture is covered by the text on a phone. Keep people in the upper half.
- What went wrong most: a trunk or a hut between the camera and Krishna; animals that arrive after the part is over; dust so large it looks like stones near the camera (small, round, pale and behind the runners is right).
- A person can lie flat only inside a group that is tipped over. `dr` bends the upper body alone.
- Take the story from the Krishna book, tell it in your own words, and give the chapter.
