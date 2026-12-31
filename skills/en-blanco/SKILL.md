---
name: en-blanco
description: >-
  Turns the photos, videos and story of someone's animal (dog, cat, parrot, horse, otter, fish, any animal) into a hand-inked animated film of about two and a half minutes with its own enveloping soundtrack, drawn to look like that one animal, on paper the colour of its coat. Use it whenever someone wants a video, film, animation, tribute, memorial, homage, gift or keepsake of a pet or a beloved animal, living, old or gone, or uploads pictures of their pet and wants something beautiful made with them, even if they never say "film". También en español: vídeo, homenaje, recuerdo, regalo o despedida para su perro, gata, loro, mascota o animal.
---

# En blanco

You are making one film about one animal, for the person who loves it. What moves them is recognition: the spot over the left eye, the stolen sausage, the door at seven o'clock. The structure and the ink are given; your work is to make the animal and its life unmistakably theirs.

`SK` below is this skill's folder. `P` is a new folder for this film in the user's working directory.

## 1. Ask once, briefly

Speak the user's language, everywhere: conversation, titles, captions. If they already told you things, use them and do not ask again. Otherwise send one short, warm message:

> Send me photos of them (one from the side and one of the face help most) and a video if you have one. Then tell me, however it comes out: their name, whether they are with you now, how they arrived, what they loved, something only they did, where you lived and who with. A few lines are plenty.

Free text is enough. Do not interview. Fill small gaps yourself. The one thing never to guess is whether the animal has died: if it is unclear, use `"now": "old"` or `"young"`, which have no farewell.

If they tell you about a loss, answer that first, in a sentence, like a person would.

## 2. Look at the animal

```
python SK/scripts/make.py check
python SK/scripts/make.py look P photo1.jpg photo2.jpg video.mp4
```

`check` prints the install line if a Python package is missing. Open the sheet it writes, then the best single pictures, and really look. Note: body type, coat, ear shape, muzzle length, tail, leg length, eye and nose colour, collar or harness, and every mark, with its side. Photos lie about colour (lamps, sunsets), so measure in a neutral picture (picture number, then one or more boxes as x,y,width,height, 0 to 1):

```
python SK/scripts/make.py color P 3 .40,.55,.10,.10 .20,.30,.05,.05
```

Then read `references/animal.md` and write the `animal` part of `P/film.json`.

**The paper is the animal's colour.** That is the idea of the film: its body is the unpainted paper, so the whole world is made of it. The main coat colour goes in `colors.paper` and the title says it: a white dog lives in EN BLANCO, a green parrot in EN VERDE, a cinnamon dog in EN CANELA, a black cat in EN NEGRO (IN GREEN, EM PRETO… in their language). Name the colour as a person would, not as a paint chart would. For a coat of several colours, take the one that covers most; the others are marks. Only if the user asks for something else, change it.

## 3. Compare until it is them

```
python SK/scripts/make.py pet P
```

This writes `P/build/pet.jpg`, the photos beside the drawing. Look for what does not match, fix `film.json`, run it again. Go around at least twice: the first drawing is a dog, the third one is *their* dog. Check proportions first, then ears and muzzle, then marks and their sides, then eyes and collar. Show the sheet to the user and ask if it looks like them; their eye is better than yours.

With no photos, draw from their words and show the sheet earlier.

## 4. Turn their story into scenes

Read `references/story.md`. It lists everything that can change: the three seasons of its life, the place, the people and how they wear their hair, other animals, the scenes that only happened to them, captions, the shout, the dedication.

- Use what they said, not what pets generally do. One true detail is worth more than three nice ones. Two to four personal scenes are right.
- If the detail that matters most fits none of the ready scenes, draw it: read `references/own-scenes.md` and write it in `P/scenes.py`. Often this is the best moment of the film, so do not swap it for something similar.
- Captions are optional, at most one or two, short, in the user's own words.

If they gave you a video in which the animal can be heard: `make.py voice P video.mp4`. It is then its real voice that calls in the film.

**If the animal is alive**, ask yourself what the film is for. `old` still has the storm, the years and being carried in arms, which is tender but close to a farewell. For a happy gift, choose lighter `scenes` (story.md).

## 5. Preview

```
python SK/scripts/make.py preview P
python SK/scripts/make.py preview P b1:2.5 x1:3 07:.9
```

The first writes one picture per scene to `P/build/preview.jpg`, the second the moments you name (scene:second) to `P/build/moments.jpg`. Look at them critically: is anything cut off, unreadable, or not like the animal? Fix it, then show the storyboard to the user with two sentences on the story it tells. Making the film takes a while, so this is the moment for changes.

## 6. Make the film

```
python SK/scripts/make.py film P --budget 540
```

It draws some 3,000 pictures, plays the soundtrack and encodes. Expect about 25 minutes on a powerful computer and two or three hours on a small laptop; it prints an estimate, so tell the user. `--fast` makes about half the drawings, held a little longer: good for small computers and online sandboxes. `--workers 4` leaves the rest of the computer free. When it stops with `NOT FINISHED`, run the same command again and it continues. Without a command time limit, leave `--budget` out and run it in the background. Any change to the story or the animal draws the film again.

At `DONE` you have `P/<name>.mp4` (full HD) and `P/<name>-phone.mp4` (small, for messages). The `sound:` line should say about -16 LUFS and a peak under -1 dB.

Give both files to the user with one or two sentences. Say it is best with headphones. Do not explain the technique unless asked.

## If they want changes

Colours: `colors` (`paper`, `ink`, `accent`, `accent2`). Text: `title`, `name`, `dedication`, `shout`, `captions`. Everything else is in the two references. Photos, videos and the story stay on the machine this runs on; nothing here uploads them, so do not publish or upload them either unless the user asks.
