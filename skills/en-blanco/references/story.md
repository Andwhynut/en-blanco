# The story: everything that can be theirs

```json
{
  "name": "Canela",
  "title": "EN CANELA",
  "dedication": "PARA CANELA",
  "shout": "¡GUAU!",
  "colors": {"paper": "#c9935a"},
  "animal": {"species": "labrador"},
  "people": [{"hair": "rizado"}, {"hair": "moño", "kind": "kid"}],
  "friends": [{"species": "gato", "color": "#3a3640"}],
  "story": {
    "now": "gone",
    "place": "montaña",
    "moments": ["playa", "otoño", "nieve"],
    "beats": [
      {"type": "llegada", "from": "caja"},
      {"type": "travesura", "thing": "jamon", "caption": "LA NAVIDAD DEL JAMÓN"}
    ]
  }
}
```

Only `name` and `animal` are needed. Write all texts in the user's language. The hand lettering has A-Z, accents, Ñ, digits and basic punctuation.

## The film, scene by scene

| id | what happens |
|---|---|
| 01 | All ink. A drop falls and it is born from the paper. It shakes: the title (EN CANELA). It shakes again: the name |
| 02 | A hand, and trust |
| n1 | First night, asleep on someone |
| 03-06 | Running through the three `moments` of its life; at 04 it calls, with the `shout` |
| 07 | It leaps, with open arms waiting |
| 08, 09 | A storm; it stands between the storm and its person |
| 10 | The years pass while it walks, and it gets old |
| 11 | The embrace |
| n2 | Now they carry it |
| 12-14 | The door, and letting go |
| n3 | What stays |
| 15 | It is a cloud, with its person on top; other people arrive on theirs. The dedication |

## `story`

- `now`: `gone` (all scenes), `old` (no farewell: up to being carried, then the clouds as a dream), `young` (no old age either). **Never `gone` unless they told you.**
- `scenes`: to choose by hand, any of `noche`, `tormenta`, `anos`, `abrazo`, `llevar`, `puerta`, `huella`. The rest is always there. For a happy film of a living animal, `["noche", "abrazo"]` is enough.
- `place`: the horizon of its life: `ciudad`, `pueblo`, `campo`, `montaña`, `bosque`, `mar`, `casa`
- `moments`: three of `lluvia`, `tormenta`, `noche`, `nieve`, `playa`, `mar`, `verano`, `sol`, `primavera`, `flores`, `jardin`, `hogar`, `sofa`, `otoño`

## `beats`: scenes only it lived

Two to four, in the order they happened. All accept `caption`, `place`, `when` (`primero` before the hand, `pronto` after the first night, `vida` in the good years, `mayor` when old, `final`) and `mood` for the music (`tierno`, `alegre`, `triste`).

| type | what happens | options |
|---|---|---|
| `llegada` | how it came | `from`: `caja`, `cesta`, `jaula`, `refugio`, `calle` (rain and an umbrella); `"puppy": true` draws it smaller |
| `juego` | its favourite game, brought back proudly | `thing`, `thing_color` |
| `viaje` | a trip with the wind in its face | `vehicle`: `coche`, `barco`, `bici` |
| `espera` | it waits by the window until they come home | |
| `travesura` | it steals something from the table | `thing`: a food |
| `agua` | it jumps in and swims | `place` |
| `amigo` | meeting another animal, ending asleep together | `friend`: `{"species", "color", "size"}` |
| `baile` | it dances | |

`thing`: `pelota`, `palo`, `hueso`, `peluche`, `hilo`, `raton`, `zapatilla`, `calcetin`, `zanahoria`, `pescado`, `salchicha`, `galleta`, `jamon`, `pollo`, `tarta`, `pan`, `queso`. Anything else becomes a ball, so for another object draw it in an own scene.

Choose scenes the animal can do: no swimming for a hamster, unless it did.

## People and friends

- `people`: the first is the person in the film. `hair`: `corto`, `largo`, `moño`, `coleta`, `rizado`, `gorra`, `sombrero`. The others share its cloud at the end; `kind`: `sit`, `stand`, `kid`, `old`, `lie`, `pair`
- `friends`: animals that appear as clouds around it at the end, each with its colour. Good for those who went before.

## Words

- `dedication`: PARA + name if you leave it out
- `shout`: what it says, in their language or the family's own joke: ¡GUAU!, ¡MIAU!, HOLA GUAPO
- `captions`: `{"n1": "LA PRIMERA NOCHE"}` puts a line on any scene. The film is stronger with few.
