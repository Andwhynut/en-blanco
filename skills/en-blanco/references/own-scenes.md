# Drawing a scene from zero: `P/scenes.py`

For the detail no ready scene covers. Everything from the engine is already imported. A scene is a function of time (seconds) that returns a picture; its ids are `x1`, `x2`… in the order written.

```python
@scene('piano', 5, when='vida', mood='tierno', caption='DORMÍA EN EL PIANO')
def piano_nap(t):
    pg = P(t)                                        # a sheet of paper, 1920 x 1080
    floor_(pg)                                       # a floor line at y = GR (880)
    sees(pg, box_(420, 430, 1500, GR, 3, 1), 'K')    # an object in ink
    for i in range(22):                              # keys: holes in the ink with a contour
        x = 470 + i*45
        sees(pg, [(x, 600), (x+42, 600), (x+42, 690), (x, 690)], None, 1, 4)
    p = dict(sleep(), sq=1 + .015*math.sin(t*2.2))   # asleep, breathing
    D.draw(pg, at(p, 960, 420, 430), p)              # the animal: x, y of its feet, and its scale
    return post(pg.render(), 1 + .06*ease(t/5))      # a slow approach
```

`scene(name, seconds, when, mood, step=2, caption=None)`. `when`: `primero`, `pronto`, `vida`, `mayor`, `final`. `mood`: `tierno`, `alegre`, `triste`; the music follows it. `step=1` for fast movement. Four to seven seconds is right.

## The sheet

Layers of `pg`, each an array 0..1: `K` ink, `G` grey wash, `O` accent, `M` second accent, `fine` thin ink lines. What nobody draws on is paper, that is, the animal's colour.

- `mask()` empty array; `poly(m, points)` fills; `circ(x, y, r)` points of a circle; `smooth(points, 8, closed)` curve through points
- `sees(pg, points, layer, 1, line_width, colour)` puts an object in front of what is behind it. Layer `None` leaves it as paper; `colour` (`'#2f62d9'`) paints it any colour
- `pg.knock(m)` erases with a mask, so white can be drawn on black
- `stroke(pg.K, points, width, 'flat'|'in'|'both')` a brush line; `dry(...)` a dry brush; `splat(pg.K, x, y, r, seed)` a blot
- `sun(pg, x, y, r)` the accent disc; `bg(pg, {}, X)` its place on the horizon, X slides it; `rain(pg, t, 90, 1, 3.)`
- `thing(pg, 'pelota', x, y, size, angle, colour)` the objects of story.md
- `skyline(pg, off, base, scale, seed, pg.G, .5)` the horizon alone; `streaks(pg, y0, y1, n, seed)` speed lines; `bg(pg, {'place': 'casa'}, 200, GR)` another place than its own
- Night or a dark room: `pg.K[:] = 1`, then take out of the ink with `pg.knock(m)` whatever is lit; `sees(..., None)` also opens a hole
- A caption covers y 930 to 1030, so keep that strip quiet
- `words(pg.K, 'TEXT', x, y, height, stroke_width)` hand lettering

## The animal

- `D.draw(pg, at(p, x, y, size), p, harness=1, age=0)`; `harness=0` takes the collar off, `age` 0..1 makes it old
- The scale is pixels per unit, not height. At 430 an average animal is about 430 tall standing, 560 sitting (1.3 times the scale), and asleep 300 tall and 690 long. Leave air above the head
- The feet are drawn a little under `y`: on top of furniture give 14 pixels less than its edge
- Poses: `stand()`, `sit()`, `sleep()`, `bow()` (wants to play), `walk(phase)`, `gallop(phase)`. Birds fly and fish swim with `gallop`
- Change a pose with `dict(sit(), neck=1.3, head=.2)`: `neck`, `head` up and down; `turn` looks at us with **negative** values (-.8; positive ones turn its face away); `tilt` head to one side; `ear`; `mouth` 0..1.4; `blink` 0..1; `y` jumps; `pitch`, `roll`; `yaw=math.pi` faces left
- `lerp(a, b, k)` between two poses
- To hold something in its mouth: `c = at(p, x, y, s); q, _ = c(D.face_pt(D.at['nose'][0] + .03, -.10, 0))` gives the pixel of the mouth; draw the object there, after the animal, a little below
- Another animal: `F = other({'species': 'gato', 'color': '#3a3640'})`, then `F.draw(...)`

## People

`owner_walk(pg, x, y, size, phase, direction)`, `owner_sit(pg, x, y, size, direction, breath)`, `owner_open(pg, x, y, size, 1)` from behind with open arms. `y` is the ground. Size about 600 for a person standing beside an animal of 470.

## Time

`seg(t, a, b)` goes 0..1 between two moments; `ease`, `eout`, `ein` shape it. Use steps, pauses and one clear action: anticipation, action, reaction. `shake(t, t0, strength)` for an impact: `post(img, zoom, *shake(t, 1.7, 8))`.

Use `np.random.default_rng(number)` with a fixed number for anything random, or it will flicker. Look at your scene at three or four moments with `make.py preview P x1:0.5 x1:2 x1:4` before going on.
