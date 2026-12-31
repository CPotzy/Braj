# The file, editing it, and publishing

## Layout of index.html
Styles, then the page, then one `<script>` whose code all sits inside a function, so nothing is global. Useful names:

- `st` where the visitor is: `x, z, yaw, a` (0 on the ground, more is higher up), `look`.
- `LM` all landmarks by id. Each has `s` (where you stand), `c` (what you look at), `reg` (`bar`, `vri` or none for Govardhan).
- `KU` the kunds of Govardhan, with centre `c`, radius `r`, water outline `p`.
- `Bat` collects many small shapes into one mesh: `b.box(colour,x,y,z,w,h,d,turn)` stands on `y`; `b.cyl`, `b.add(geometry,...)` are centred; `b.at(x,z,turn,scale,y)` moves the origin; `b.quad` takes world points; `b.mesh(material)` ends it.
- `RGN.bar`, `RGN.vri`, `RGN.nan` the groups of the other towns. `RGN.nan` exists only after somebody has gone there.
- `// ---------- frame` marks the start of the frame loop. Tests hook in just before it.

Units: 1 unit is 10 m. People are about 1.7 units tall, far larger than life, so Govardhan's lakes are drawn about twice their size and the two towns 2.5 times. Keep shape, angle, sides and neighbours true. Do not "correct" the enlargement.

## Editing safely
Write a small Python script that replaces an exact piece of text and stops if it is not there exactly once. A silent miss or a double hit in a file this size is found much later, by a visitor.

```python
def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)
```

Keep each group of changes as its own script until it is shipped, so one can be taken out without undoing the rest. When searching, always cut the output (`grep -o ".\{80\}word.\{80\}"`), because the file holds recordings and map data as long text.

## Publishing
1. `BUILD=+'...'` in index.html and `v` in `version.json` must be the same number (seconds since 1970), and higher than the last. Installed apps compare the two to offer the update. If they differ, people are told of an update that never arrives, or are not told at all.
2. Commit both files together and push to `main`.
3. Check that the Pages run succeeded, then that the live `version.json` shows the new number.
4. Visible changes get a line in What's New (`NOW`, `NEWSn`): what is different for the visitor, in one or two short sentences.

## Which tests to run
Testing is slow, so match it to the change:

- Every build: `quick`.
- A place or lake changed: `view`, `walkable` and `lap` there.
- Walking or collision code: `lap` in all three towns and `pace`.
- Drawing code: `load` before and after, and the same views compared pixel by pixel.
- Shared code (loading, screens, saved settings), or a big batch: everything, once, on the final file.

A first visit (nothing saved) and a returning visit behave differently. Test a first visit after touching hints, the avatar or the guide.
