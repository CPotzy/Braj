# Games, music and dandavats: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax.

**Goal:** make the existing games varied and worth replaying, replace the looped music, and let the pilgrim offer dandavats.

**Architecture:** everything stays in the one `index.html`, in the existing modules. One new module, `RAAG`, takes over `sound()`. `FUN`, `HARI`, `RIDE` and `ME` are changed in place. Each part is one Python script of exact replacements, each asserted to match once, so a part can be taken out again.

**Tech stack:** three.js r147, WebAudio, localStorage. No build step, no new files to download.

**Spec:** `docs/superpowers/specs/2027-01-02-games-music-dandavats-design.md`

## Global constraints

- No commit and no push. No change to `BUILD` or `version.json`.
- Nothing added to opening time or memory: figures, textures and sounds are made when first needed.
- Later-made things use `hash()` or `Math.random()`, never the shared `R()`.
- `calm` (reduced motion) drops easing and sway, never a step of the game.
- Every game can be played with the sound off, one-handed, left-handed, and with the keyboard.
- No computer voice for the holy names. No points on them.
- Facts from scripture carry their source on the screen.
- `gov-fun` saves from today keep working: `f best cows fed cowb hari`.

## Review focus

1. Phone locked or tab hidden while music plays: on return there is no burst of late notes. (Task 1)
2. Leaving half-way through a hold, a tune or a dandavat (×, another place, a talk): no stuck button, arm, pose or sound. (Tasks 2, 3, 6)
3. An old or damaged save: the menu and every game still open. (Task 2)
4. Sound off: puris, laddus, cow tunes and kartals can all be followed by eye. (Tasks 2, 3, 4)
5. Slow phones, 10 to 15 frames a second: timing windows are measured in time, not frames. (Tasks 2, 4)

## Tasks

Each task: write its check, see it fail on the page as it is, build, see it pass, look at pictures, then run `app.js quick`.

### Task 1: `RAAG`, the music

**Produces:** `RAAG.step(dt)`, `RAAG.mode` (0 off, 1 nature, 2 music and nature), `RAAG.set(mode)`, `RAAG.render(seconds, ti, seed)` → `Promise<AudioBuffer>` by the same code path, for clips and checks. `sound()` calls `RAAG.step`.

- [ ] Check: for each of the four hours, notes stay inside the raga's own notes (up and down separately); two seeds differ; at least a third of the time has no flute; peak below 0.9; no gap of silence filled by a burst after 60 s hidden.
- [ ] Build, render four clips, look at their spectrograms, send the clips to the owner.
- [ ] Menu row with three choices; kept in `gov-snd`.

### Task 2: the feast

**Produces:** `F.flower(kind)`; hold support on `#act` (`S.press(a)`, `S.release()`); `sv.ga` (flowers), `sv.fl` (times finished).

- [ ] Check: each of four skills finished by a player with human timing (±60 ms) and not by blind tapping ten times a second; each leaves no state when left half-way; old and damaged saves open; whole feast finished by script at 60 and 12 frames a second.
- [ ] Build the four skills, dishes by round, orders of 1, 2, 3, sharing of prasadam.

### Task 3: the cows

- [ ] Check: two games have different cows and tunes; no tune is another's beginning; each level can be finished; the wrong cow is told apart; nothing left behind after ×.
- [ ] Build the twenty cows, Krishna's tune from the tree, three levels, 108 beads (`sv.bd`).

### Task 4: kartals and the temple

- [ ] Check: steady taps with a constant lateness of 120 ms still count; random taps do not; with good playing people tire more slowly than without; slider and button do not overlap on 360, 412 and 1280 wide, either hand.
- [ ] Build.

### Task 5: garlands by scooter, clues, monkeys

- [ ] Check: a run is finished on each road; a bump bruises flowers; being late still ends kindly; every hidden thing has a clue that does not name its place; each monkey trick ends and gives back what it took.
- [ ] Build.

### Task 6: dandavats and the garland

**Produces:** `ME.dv` with `start()`, `stop()`, `on`; `sv.dv` (count), `sv.dm` (distance on the Govardhan path).

- [ ] Check: every build, clothing and size lies on the ground and not in it, also on a slope; the pose is fully handed back; walking away stops it; the camera sees it in a lane.
- [ ] Build full length and kneeling, going on from where the hands reached, bowing in the temple, offering the garland.

### Task 7: the whole

- [ ] `app.js quick view walkable lap load pace free camera`, `opening.js time`, against the numbers from before. What's New entry drafted. Report what has not been listened to or tried on a real phone.
