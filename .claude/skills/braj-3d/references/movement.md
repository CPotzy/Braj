# Walking and controls

What people complained about was "very stuttery" walking round the lakes and "spazzy" walking. The measured causes, and what fixed each:

## 1. Push to the nearest edge, not away from the centre
The old code stopped you entering water by stepping you away from the middle of the lake in 0.4 unit jumps. Along a straight bank that throws you sideways and back again, dozens of times a side.

Find the nearest point on the outline and put the walker a hair outside it (`rim`). Movement along the bank is then untouched, and corners are handled by the same few lines. Repeat up to three times, because leaving one shape can put you inside its neighbour. Stop when nothing moves.

After: jumps 0% and backward steps 0% round every lake tried.

## 2. If straight on is blocked, try a little to each side
`glide` tries the step straight, then turned by about 30 and 60 degrees each way, and takes the first that makes real headway. A step is refused if it moves further than asked (that is a jump) or ends somewhere blocked. If the walker already starts somewhere blocked, any step out is allowed, otherwise they are stuck for good.

From a standstill the first step is tiny (0.03 units). Close to a wall the push outward is larger than that, so the step was refused, speed never built up, and the walker was held fast with the way ahead clear. If a tiny step fails, try one of normal size (0.15).

Where houses overlap there are slits that hold a walker for good. If someone pushes for a whole second without getting anywhere and two or fewer of twelve directions lead out, they are put back where they last walked freely. An ordinary dead end leaves four or more ways out, so this never fires against a plain wall.

When a wall takes part of the speed, set the stored speed to what was really covered. Otherwise it builds up and flings the walker out at the corner.

## 3. The same speed on every phone
Time per frame was cut to a twentieth of a second, so slow phones walked in slow motion. Allow up to 0.16 s and split it into steps of at most 0.034 s for the collision work. `app.js pace` covers the same 2 seconds at 60, 30, 15 and 10 frames a second. The distances should agree within 1% (now 11.74 to 11.79).

## 4. Starting, stopping and the thumb stick
- Speed up at 27 units/s² and slow down at 42. Stopping must be quicker than starting, or people overshoot what they walked up to.
- Ignore the first 13% of the stick, because a resting thumb is never quite still. Then use a power of 1.3, so a small push is a slow walk.
- On a phone, pushing sideways mostly turns you (45% stays as a sidestep). One thumb is then enough to follow a curved bank.
- Straight ahead for 1.5 s becomes a run of 1.7 times the speed. The view widens by 4 degrees. No extra button is needed.
- A flick to look round carries on and dies away in about a third of a second.
- For people who ask their phone for less motion (`calm`), leave out the easing, widening and carry-on.

## 5. Shapes for blocking
- Houses and **long walls** are turned boxes (`hgAdd`), kept in a 20-unit grid so only the nearby ones are looked at.
- Trees, posts and people are circles (`blk`). Never build a wall from a row of circles: it feels like corrugated iron, and people squeeze through the gaps.
- Water is its real outline.
- Follow the ground height smoothly, but jump straight to it if it differs by more than 1.5 units (stairs, a bridge).

## 6. The camera behind you
Test the spot where the camera will really be, including its step to one side, not only the line behind the visitor. Low walls are looked over (it rises and tilts down). Tall things bring it closer. Ease every change, or it flickers as you pass posts.

## 7. Checking
`app.js lap` walks round a lake. The walker is simple: where a palace comes down to the water, as at Kusum Sarovar, it stays pressed against it and reports stalls. Jumps and backward steps should be 0%. Look at `walkable` to tell a building from a real dead end.

## 8. Traps
- Do not start a new visitor against the water or facing a wall. The first push of the stick must walk. Start 5 units back.
- Do not let two helpers speak at once. A question that waited for "no hint on screen" slipped into the gap between two hints. Wait for a second of real quiet.
- Legs must keep time with the ground. Tie the step rate to real speed, not to the stick.
- **An arrival spot inside something.** Keshi Ghat's arrival spot is a boat on the river, which the walking rule treats as water, so nobody could leave it, for months. Any exception in the walking rules needs a way out. `app.js free` tries every place.

## 9. Somebody who walks with a party (Deena Bandhu Prabhu in front of the harinam)
- Give him a short list of spots, as distance and angle from the way the party is heading, best first. Keep the last spot while it is free and only choose again after a second or so; choosing afresh every frame makes him dart from side to side.
- When no spot is free (stairs, narrow lanes) put him back on the trail the visitor has just walked: it is always walkable.
- Move him elsewhere only while he is off the screen.
- Keep out of the middle of the picture: a leader straight ahead hides the way. About 0.15 of a radian to the side, 3.3 units ahead, reads as "in front".
- When everybody stands still he turns round to face them.
- One figure, one owner per frame. The tour, the party and the close-up all move the same figure: each returns true when it has placed him, and the first one wins. The one that lets go must also put back what it changed (tilt, arm).
- **Test the end of a mode, not only the middle.** The first version ran perfectly and crashed the moment the harinam stopped, because the goodbye still asked for the beat.
