# The animal: from photos to `film.json`

```json
"colors": {"paper": "#c9935a"},
"animal": {
  "species": "labrador",
  "ears": "fold", "snout": 1.1, "legs": 0.9,
  "eye_color": "#6b4a24", "nose_color": "#2a2024",
  "collar": "collar", "collar_color": "#2f62d9",
  "marks": [
    {"on": "chest", "color": "#efe0c4"},
    {"on": "eyepatch", "side": "left", "color": "#6b4526"},
    {"on": "patch", "part": "body", "t": 0.35, "a": 60, "r": 0.11, "color": "#6b4526"}
  ]
}
```

Start from the nearest `species`, then override only what is different in this one.

## Species

- Dogs: `caniche` (curly, woolly), `perro` (any mixed breed), `labrador`, `pastor`, `husky`, `galgo`, `salchicha`, `carlino` (flat face), `chihuahua`, `lanudo` (long hair, drop ears)
- Cats: `gato`, `gato persa` (long hair)
- Small: `conejo`, `hamster`, `cobaya`, `huron`, `nutria`, `raton`, `erizo`
- Farm: `caballo`, `burro`, `cabra`, `oveja`, `cerdo`, `vaca`
- Birds: `loro`, `periquito`, `cacatua`, `canario`, `buho`, `gallina`, `pato`
- Others: `tortuga`, `lagarto`, `rana`, `pez`, `serpiente`

English names work too (poodle, cat, parrot, otter…). For an animal not listed, take the closest body and change its proportions: a fox is a `pastor` with a bigger tail; a capybara is a `cobaya` with longer legs.

## Shape

Each species already has its own numbers, and what you write replaces them. 1 is a medium dog. Change one or two at a time and look at the drawing again.

| field | what it does |
|---|---|
| `ears` | `floppy` (woolly, hanging), `drop` (hanging), `fold` (half up, tip falls), `pointy`, `round`, `long` (rabbit), `none` |
| `ear_size` | |
| `muzzle` | length of the muzzle: .3 flat, 1 medium, 1.5 long |
| `snout` | thickness of the muzzle |
| `legs`, `length`, `body`, `neck`, `head` | leg length, back length, girth, neck length, head size |
| `tail` | `stub`, `long`, `bushy`, `curl`, `horse`, `pom`, `fan`, `short`, `none`; `tail_size` |
| `coat` | `smooth`, `fluffy`, `curly`, `bare`, `spines`, `feathers`, `scales` |
| `eye_size`, `eye_color`, `nose_color`, `beak_color` | |
| `beak` | `hooked`, `small`, `flat` |
| `topknot` | loose strands standing up on the head: 0 none, .5 a few, 1 very messy |
| `thin` | 1 if its old coat got thin and the pink skin shows in the last scenes |
| `whiskers`, `horns`, `mane`, `shell`, `crest` | true or false; a hen's crest is `"comb"` |
| `collar` | `harness`, `collar`, `none`; `collar_color`. It disappears in the last scenes |
| `bandana` | a colour, if it wore one |

## Marks

Each is `{"on": where, "color": "#…"}`. They are painted in order, so later ones cover earlier ones.

- Whole parts: `head`, `ears`, `muzzle`, `neck`, `body`, `legs`, `tail`, `wings`, `beak`, `mane`, `shell`, `fins`, `horns`
- Areas: `back` (saddle), `belly`, `chest`, `feet` (socks), `tail_tip`, `cap` (top of the head), `blaze` (line down the forehead), `lips` (stain round the mouth), `mask` (round both eyes), `eyepatch` (`side`: left or right, the animal's own), `collar_ring`
- Patterns: `stripes`, `spots` (`density`, `size`), `patches` (random blotches; change `seed` until they fall like the real ones)
- `patch`: one spot exactly where the photo shows it. `part` is body, neck, head or tail; `t` runs along it, 0 at the rump and 1 at the front; `a` goes round it in degrees, 0 on the spine, 90 on its right side, -90 on its left, 180 underneath; `r` is the size (.05 small, .12 large)

`muzzle` colours the whole snout. For a stain use `lips`.

In most scenes we see the animal's right side. If the mark that makes it recognisable is on its left, tell the user it will show less, or put the spot on both sides if they prefer it.

Marks nearly the same colour as the paper disappear; push them a little darker or lighter than measured.

## Colours

`paper`: the main coat colour, slightly cleaner and lighter than measured, because a photo is always a bit dirty: a white dog measures #cbb9b1 under a lamp and its paper is #f3ede0. Ink is chosen by itself, dark on light paper and cream on dark paper, and so are the two accent colours. Override with `ink`, `accent`, `accent2`: for example the real colour of its harness or its blanket.

`fur` paints the whole animal in another colour, for when the user wants a paper that is not the coat.
