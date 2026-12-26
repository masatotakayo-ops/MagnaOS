# The film at the end of a run

Every run ends with one animated explainer film: what the experiment was, how it worked, what it found, what is
not proven, and the next step. It is made for the person who asked for the run, who was not watching it.
It is an animated explainer, never a recording of slides. About three to five minutes, 1920 x 1080, narrated, with captions.

Make it when the last gate has passed or the run was stopped by a kill criterion, after the final report is written.
The film says what the report says, in the same order. Nothing appears in it that the report does not hold.

## What is ready and what you write

| Part | Where it comes from |
|---|---|
| The question, cells, rounds | `facts.json`, written by `swarm.py film RUN` from the run folder |
| How a round works: cells, whiteboard, referee, counts | Ready scene, numbers from `facts.json` |
| How the cells specialised | Ready scene, the real cells and their earned roles |
| The seven gates and their exam scores | Ready scene, from the gate reviews in `log.md` |
| The findings, the numbers, the catches, the next step, the close | You write them, from the final report |

`segs.json` is the narration, one sentence per entry: `{"id", "say", "grp"}`. Sentences with the same `grp` are spoken in
one take. The sentences of the ready scenes are already written from the facts; leave their ids alone and keep their cue
words (`identical`, `rounds`, `calculation`, `simulation`, `wrote`, `referee`, `ran`, `stayed`, `thrown`, `submitted`,
the role words, the seven gate words, `exam`, `passed`). `story.js` is the picture: one scene per group of sentences.

## Steps

1. `python3 scripts/swarm.py film RUN` creates `RUN/film/` with the kit, `facts.json`, a starter `segs.json` and a starter `story.js`.
2. Write the script: replace every `REPLACE` in `segs.json`. Add, remove or rename the finding sentences as the story needs; ids are yours after `gates.end`.
3. Write the scenes: replace every `REPLACE` in `story.js`. Read `story.example.js` first: it is the complete film of one run.
4. `bash RUN/film/build.sh setup` once per machine, then `bash RUN/film/build.sh voice`. Reword any sentence the speech check heard wrongly (numbers heard as digits are fine) and run `voice` again.
5. `bash RUN/film/build.sh stills`, then open every still in `RUN/film/stills/` at full size. Fix overlaps, text that leaves its card and empty scenes, and take the stills again. Do this before any render: a render keeps the person waiting.
6. `bash RUN/film/build.sh render`. Look at `RUN/film/sheet.jpg`. To redo one scene after a fix, re-render only its chunks: `CHUNKS=16,17 python3 render.py 0 1` with the page served, then the join and sound lines of `build.sh`.
7. Attach the MP4 itself with the final report. Say the running time, the voice, and what was checked. Never say the audio was listened to: it is checked by level and by speech recognition only, and the person's ear is the test.

## The script

- Write like a person talking to someone who was not there. Full sentences, one idea each, plain words. Explain any term the first time it is said.
- Order: the question; how the experiment worked; what it found; the numbers; the three pillars of the purpose test with the verdict on each (met, not met or open, and why, in one sentence each); the pathways: which ways to the outcome were tried, which failed by method and which by a law of nature, which are alive; the catches; the next step; two short closing sentences.
- Every number comes from the final report or the package, with its unit. Spell numbers the way they are said ("forty-two", "ninety-five percent").
- Say plainly what was only calculated or simulated and what nobody has built or measured. A run that was stopped is told as a result, not as a failure.
- Keep internal run words out of the speech and off the screen: no cell ids, entry ids, round numbers of single events, check lists or file paths.
- One sentence per picture change. If a scene needs more than four sentences, it is two scenes.

## The scenes

- The findings get their own diagrams, drawn for this idea: the mechanism, a scale, a before and after, the test rig. Do not reuse the pictures of `story.example.js` for another idea; reuse its method.
- Build each picture on the words: a part appears when the narrator names it (`show(part, W('find.a', 'coil') - 0.3)`).
- Times come from `T('id')` and `W('id', 'word')`, never from typed seconds. A script change then moves every cue with it.
- Canvas 1920 x 1080. Headline zone above y 180, drawing between y 200 and y 930, captions below. Text on a card stays inside it: number up to 9 characters, label up to 30, sub-line up to 36.
- Colour by meaning: blue for the subject, green for passed or kept, red for failed, refused or a risk, grey for the rest. One accent per scene where the content is one thing.
- A number that counts up stays hidden until it starts (`count(el, value, t, duration, format, 1)`), so the card never shows a zero.
- Templates: `sceneStats` (three to six number cards), `sceneRows` (two to four wide rows, used for the catches), `closeOverlay` (the closing card). Everything else is drawn with `shot`, `S`, `tx`, `H`, `icon`, `arrow`, `show`, `fade`, `draw`, `count`.
- Icons are the Lucide line icons, by name (`icon(d, 'magnet', x, y, size, colour)`).
- The film is unbranded: light canvas, flat colour, sentence case. Use a brand's look only when the person says the work belongs to that brand and gives its rules.
- No text smaller than 26 px on the 1920 x 1080 canvas: the film is watched on a phone.
- To scale an SVG item, use `show(el, t, { sc: ... })` or give `svgOrigin` in canvas units. A percentage `transformOrigin` leaves an SVG item shifted by a few pixels after the tween.

## One film for two runs, and a run closed by decision

- `swarm.py film RUN` reads one run folder. When the report covers two runs on the same idea, edit `facts.json` by hand before the voice step: a short `title`, `rounds`, `submitted`, `kept`, `rejected` and `replaced` as the sums of both runs (count each run's `board.json` by status: kept is canon plus active). Put the same sums in the final report first, so the film says nothing the report does not hold. Say "the two runs" in `title.setup` and `method.count`, and "the second run" in the roles and gates sentences, whose pictures come from the folder the film was made in. Give the first run's exam results one sentence of their own.
- A run closed with `close` has outcome `closed` in `facts.json`: the gates scene then says "The run was closed at gate N" in plain ink, not in red, and the starter sentence says so. Set `closedWhy` in `facts.json` to one short line with the reason (up to 60 characters). Tell it as a result: what was found, why it was closed, what would reopen it.
- A mark that belongs on a card (a cross, a tick, a badge) must be an HTML child of that card. Cards are HTML and sit above the SVG layer, so an SVG mark drawn at a card's position is hidden behind it and the still looks finished without it.
- Keep a large number clear of any line that crosses the scene: place it, take the still, and move it before rendering.

## Voice and sound

- Default voice: Kokoro `am_michael` (speaker 16), speed 0.9, a calm American male read. Change with `VOICE=<speaker number> SPEED=<0.88 to 1.0>`. If the person has picked a voice before, use that one.
- The bed is a quiet pad with no pulse. Voice near -16 LUFS, bed far under it.
- No voice model (no network, no library): `SILENT=1 bash build.sh voice` gives a film of captions over the bed. Say so on delivery.
- The voice model skips, without warning, any word that is not in its word list. `build.sh voice` runs `lexcheck.py` first: it builds missing plurals, possessives, -ed and -ing forms and joined words from words that are there, and stops on a word it cannot build. Add that word to `lexicon-extra.txt` (word, then its sounds, copied from a similar word) or reword the sentence. Read the list of words it built; a wrong guess is spoken wrongly.

## Checks before delivery

1. Every render chunk ended with `rc 0`; the file decodes; the duration matches the narration plus about four seconds.
2. Stills viewed at full size at the busiest moment of every scene, and the contact sheet of the finished film viewed.
3. No text over other text, off a card or off the frame. No scene left empty. No `REPLACE` left.
4. Every number on screen and in speech matches the final report.
5. Speech check of the finished soundtrack printed; loudness near -16 LUFS.
6. The MP4 is attached, not linked.
7. `lexcheck.py` passed, so no narration word was skipped by the voice.

## Requirements

ffmpeg, Node with npm, Python 3 with numpy, scipy and playwright (Chromium), and for the voice `sherpa-onnx==1.10.46`
plus two model archives from GitHub releases (about 530 MB). `build.sh setup` installs what is missing.

## Files

`engine.js` ready scenes, templates and helpers · `story.starter.js` the skeleton copied to `story.js` · `story.example.js` and
`segs.example.json` a finished film (telekinesis) · `film.html` the page · `narrate.py` voice, timings and sentence check ·
`mkdata.mjs` builds `data.js` · `peek.py` stills · `render.py` frames to video · `sound.py` soundtrack ·
`check_audio.py` speech check of the finished film · `build.sh` runs the steps · `tts_setup.sh` voice models.
