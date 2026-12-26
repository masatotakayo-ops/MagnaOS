// story.js: the film of this run. Read FILM.md first.
// Times never come from typed seconds: T('id') is the start of a narration sentence (ids are in segs.json),
// W('id', 'word') is the moment a word of it is spoken. Canvas 1920 x 1080; keep drawings between y 200 and y 930.
// Helpers (engine.js): shot, show, fade, hide, draw, count, S (svg element), tx (svg text), H (html box), icon, arrow, cell, badge,
// sceneStats, sceneRows, closeOverlay, colours C.ink C.mute C.blue C.green C.red C.line C.soft.

// 1 to 3: ready scenes, filled from the run's own records (facts.json). Give the title its own picture if the idea has an obvious one:
//   sceneTitle({ art: (d, cv, t1) => { /* draw between x 1150 and x 1820 */ } });
sceneTitle();
sceneMethod();
sceneRoles();
sceneGates({ next: 'find.ask' });

// 4: the main finding. This scene is drawn for this idea and no other: a diagram of the mechanism, a scale, a before and after.
// story.example.js shows two such scenes (a force scale and a machine diagram). Build the picture step by step on the words.
{
  const { d, cv } = shot('04 &nbsp;·&nbsp; What it found', 'REPLACE: the main finding as a headline', T('find.ask'), T('num.intro') - 0.1);
  // REPLACE this line with the idea's own diagram: each part appears with show(..., W('find.a', 'word')) as the narrator names it.
}

// 5: the numbers that matter, each from the final report, each with its unit. Three to six cards.
sceneStats({ kick: '05 &nbsp;·&nbsp; The numbers', head: 'REPLACE: headline for the numbers', t0: T('num.intro'), t1: T('catch.intro') - 0.1, cards: [
  { icon: 'gauge', num: 'REPLACE', label: 'REPLACE (up to 30 characters)', sub: 'REPLACE (up to 36 characters)', at: T('num.a') },
  { icon: 'timer', num: 'REPLACE', label: 'REPLACE', sub: 'REPLACE', at: T('num.b') },
  { icon: 'banknote', num: 'REPLACE', label: 'REPLACE', sub: 'REPLACE', at: T('num.c') },
] });

// 6: the catches. What is not proven, what was only calculated or simulated, what the last exam still found wrong.
sceneRows({ kick: '06 &nbsp;·&nbsp; The catches', head: 'What is not proven yet', t0: T('catch.intro'), t1: T('next.step') - 0.1, rows: [
  { icon: 'hammer', title: 'REPLACE', sub: 'REPLACE', at: T('catch.a') },
  { icon: 'triangle-alert', title: 'REPLACE', sub: 'REPLACE', at: T('catch.b') },
] });

// 7: the one next step, then the closing card over it.
{
  const { d, cv } = shot('07 &nbsp;·&nbsp; The next step', 'REPLACE: the next step as a headline', T('next.step'), null);
  // REPLACE this line with a drawing of the next step (the test, what it costs, the line that decides pass or stop).
  closeOverlay(d, { at: T('close') - 0.45, lines: [{ text: 'REPLACE: first closing sentence', at: T('close') - 0.05 }, { text: 'REPLACE: second closing sentence', at: T('close') + 1.2, color: C.blue }],
    credit: FACTS.title + ' think tank run &nbsp;·&nbsp; ' + FACTS.cells + ' cells &nbsp;·&nbsp; ' + FACTS.rounds + ' rounds' });
}
finish();
