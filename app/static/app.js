const $ = id => document.getElementById(id);
const NAMES = {'gpt-5': 'GPT-5', 'deepseek-r1-0528': 'DeepSeek R1', 'qwen3-235b-a22b-2507': 'Qwen3', 'gemma-4-31b': 'Gemma 4', 'deepseek-v4.1-flash': 'DeepSeek Flash'};
const KINDS = ['code', 'knowledge', 'factual', 'advice', 'unsure'];
const EXAMPLES = [
  ['code', 'Code', 'Write a function that removes duplicates from a list but keeps the order'],
  ['knowledge', 'Knowledge', 'Explain why ice floats on water'],
  ['factual', 'Factual', 'Who painted the ceiling of the Sistine Chapel?'],
  ['advice', 'Advice', "Should we split our app into microservices? We're 3 engineers with 500 users."],
  ['unsure', 'Something private', 'Should I email jo@example.com about the launch?'],
];
const nameOf = m => NAMES[m] || m;
const title = s => s[0].toUpperCase() + s.slice(1);
const dollars = v => v > 0 && v < 0.01 ? 'under 1¢' : `$${v.toFixed(2)}`;

// Text only ever goes in as text, never as HTML.
function el(tag, props = {}, ...kids) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) k.startsWith('data-') || k.startsWith('aria-') ? node.setAttribute(k, v) : node[k] = v;
  node.append(...kids);
  return node;
}

async function call(path, data) {
  const reply = await fetch(path, data && {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)});
  const body = await reply.json();
  if (!reply.ok) throw new Error(body.error);
  if ('spent' in body && !state?.demo) { $('money').hidden = false; $('money').textContent = `$${body.spent.toFixed(3)} of $${body.cap.toFixed(2)} spent`; }
  return body;
}
function problem(error) {
  $('problem').hidden = !error;
  $('problem').textContent = !error ? '' : error instanceof TypeError ? "Can't reach the app. Start it again in the terminal." : error.message;
}
let state;

/* ---------- Try it ---------- */
let turn = 0, timer, lastPick;
const labeller = () => document.querySelector('[name=labeller]:checked').value;

function inputs() {
  const limit = $('max-cost').value;
  return {prompt: $('prompt').value, labeller: labeller(), restricted: $('restricted').checked, max_cost: limit === '' ? null : Number(limit)};
}
function grow() { const p = $('prompt'); p.style.height = 'auto'; p.style.height = p.scrollHeight + 2 + 'px'; }

// Keywords are free and stay on this computer, so the route follows the typing. Qwen3 waits for the button.
function changed() {
  turn++; clearTimeout(timer); problem(); grow();
  const live = labeller() === 'keywords', empty = !$('prompt').value.trim();
  $('hint').textContent = live ? 'Free. The route updates as you type, and nothing is sent.' : 'Qwen3 reads the prompt when you press the button. It costs a tiny fraction of a cent.';
  $('show').hidden = live; $('show').disabled = empty;
  $('answer').replaceChildren();
  if (empty || !live) { $('result').replaceChildren(); lastPick = null; $('result').classList.remove('waiting'); return; }
  $('result').classList.add('waiting');
  $('result').querySelectorAll('button, select').forEach(b => b.disabled = true);
  timer = setTimeout(() => route(inputs()), 180);
}

async function route(sent) {
  const mine = ++turn;
  problem(); $('answer').replaceChildren(); $('show').disabled = true; $('result').classList.add('waiting');
  try { const body = await call('/api/route', sent); if (mine === turn) drawRoute(sent, body); }
  catch (e) { if (mine === turn) { $('result').replaceChildren(); problem(e); } }
  finally { if (mine === turn) { $('show').disabled = false; $('result').classList.remove('waiting'); } }
}

function drawRoute(sent, body) {
  const d = body.decision, refocus = document.activeElement?.id === 'change';
  const how = sent.label ? 'You chose this.' : body.labeller_failed ? "Qwen3 didn't reply, so this counts as unsure."
    : d.clue === 'the LLM labeller' ? 'Labelled by Qwen3.' : d.clue ? `Because of "${d.clue}".` : 'No keywords matched.';
  const change = el('select', {id: 'change'}, ...KINDS.map(k => el('option', {value: k, textContent: title(k), selected: k === d.label})));
  change.onchange = () => route({...sent, label: change.value});
  const kind = el('div', {className: 'kind', 'data-kind': d.label}, el('strong', {textContent: title(d.label)}), el('p', {textContent: how}));
  if (d.private_signs.length) kind.append(el('p', {className: 'private', textContent: `Treated as restricted: found ${d.private_signs.join(', ')}.`}));
  kind.append(el('label', {}, 'Not right? Change it', change));

  const picks = el('div', {className: 'picks'}, ...d.models.map(m => pickCard(m, d, sent, body)));
  if (!d.chosen) picks.append(el('p', {className: 'refused', textContent: body.answer === undefined ? 'No model is allowed to see this, so nothing would be sent.' : 'No model could answer this.'}));
  const wires = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  wires.setAttribute('aria-hidden', 'true');
  $('result').replaceChildren(wires, kind, picks);
  drawWires(d.chosen !== lastPick);
  lastPick = d.chosen;
  if (refocus) change.focus();
  if (body.answer && d.chosen) drawAnswer(d, body.answer);
}

const isBlocked = m => /^(blocked|skipped|call failed)/.test(m.result);

function pickCard(m, d, sent, body) {
  const chosen = m.model === d.chosen;
  const reason = !chosen ? title(m.result) : m === d.models[0] ? title(d.why) : 'The first choice was blocked or failed, so this one is next';
  const card = el('div', {className: 'pick' + (chosen ? ' chosen' : isBlocked(m) ? ' blocked' : '')},
    el('div', {}, el('h3', {textContent: nameOf(m.model)}), el('p', {textContent: reason + '.'})),
    el('div', {className: 'stat num'}, ...(m.quality === null ? ['No scores yet'] : [el('b', {textContent: `${Math.round(m.quality * 100)}%`}), ' correct', el('br'),
      m.typical_cost < 0.0001 ? 'under $0.0001' : `about $${m.typical_cost.toFixed(4)}`])));
  if (chosen && !body.answer) {
    const go = el('button', {id: 'get-answer', className: 'pill primary', textContent: 'Get the answer'});
    go.onclick = () => answer({...sent, label: d.label}, go);
    const most = d.max_cost < 0.01 ? d.max_cost : d.max_cost.toFixed(2);
    card.append(el('div', {className: 'go'}, go, state.demo ? 'Demo: made up and free' : `Sends the prompt. At most $${most} for each model tried.`));
  }
  return card;
}

function drawWires(fresh) {
  const box = $('result'), svg = box.querySelector('svg'), kind = box.querySelector('.kind');
  if (!svg) return;
  const at = box.getBoundingClientRect(), from = kind.getBoundingClientRect();
  const x1 = from.right - at.left, y1 = from.top + from.height / 2 - at.top;
  // The picked line goes last, so it sits on top.
  const cards = [...box.querySelectorAll('.pick')].sort((a, b) => a.classList.contains('chosen') - b.classList.contains('chosen'));
  svg.replaceChildren(...cards.map(card => {
    const to = card.getBoundingClientRect(), x2 = to.left - at.left, y2 = to.top + to.height / 2 - at.top, mid = (x1 + x2) / 2;
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', `M${x1} ${y1}C${mid} ${y1} ${mid} ${y2} ${x2} ${y2}`);
    if (card.classList.contains('chosen')) path.setAttribute('pathLength', '1');
    path.setAttribute('class', 'wire' + (card.classList.contains('chosen') ? ' picked' + (fresh ? ' fresh' : '') : card.classList.contains('blocked') ? ' blocked' : ''));
    return path;
  }));
}
new ResizeObserver(() => drawWires(false)).observe($('result'));

async function answer(sent, button) {
  const mine = ++turn, start = Date.now(), change = $('change');
  problem(); button.disabled = change.disabled = $('show').disabled = true; button.textContent = 'Waiting...';
  const tick = setInterval(() => button.textContent = `Waiting... ${Math.round((Date.now() - start) / 1000)}s`, 1000);
  try { const body = await call('/api/answer', sent); if (mine === turn) drawRoute(sent, body); }
  catch (e) { if (mine === turn) { problem(e); button.disabled = change.disabled = false; button.textContent = 'Get the answer'; } }
  finally { clearInterval(tick); if (mine === turn) $('show').disabled = false; }
}

function drawAnswer(d, a) {
  const copy = el('button', {className: 'pill', textContent: 'Copy'});
  copy.onclick = async () => {
    try { await navigator.clipboard.writeText(a.text); copy.textContent = 'Copied'; } catch { copy.textContent = "Couldn't copy"; }
    setTimeout(() => copy.textContent = 'Copy', 1500);
  };
  const cost = a.cost === undefined ? 'cost not reported' : a.cost && a.cost < 0.0001 ? 'under $0.0001' : `$${a.cost.toFixed(4)}`;
  $('answer').replaceChildren(el('article', {className: 'answer'},
    el('header', {}, el('b', {textContent: nameOf(d.chosen)}), el('span', {className: 'num', textContent: `${a.seconds.toFixed(1)}s, ${cost}${a.status === 'cut_off' ? ', cut off at the length limit' : ''}`}), copy),
    el('div', {className: 'text'}, ...formatted(a.text))));
  $('answer').scrollIntoView({block: 'nearest', behavior: 'smooth'});
}

// A small reader for the Markdown models usually write: headings, lists, bold and code.
function inline(text) {
  return text.split(/(`[^`]+`|\*\*[^*]+\*\*)/).filter(Boolean).map(part =>
    part.length > 2 && part[0] === '`' ? el('code', {textContent: part.slice(1, -1)}) : part.length > 4 && part.startsWith('**') ? el('strong', {textContent: part.slice(2, -2)}) : part);
}
function formatted(text) {
  const out = []; let list, para;
  const lines = text.split('\n');
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i], item = line.match(/^\s*(?:[-*•]|(\d+)[.)])\s+(.*)/), head = line.match(/^#{1,6}\s+(.*)/);
    if (/^\s*```/.test(line)) {
      const code = [];
      while (++i < lines.length && !/^\s*```/.test(lines[i])) code.push(lines[i]);
      out.push(el('pre', {}, el('code', {textContent: code.join('\n')}))); list = para = null;
    } else if (!line.trim() || /^\s*([-*_])\1{2,}\s*$/.test(line)) para = null;
    else if (head) { out.push(el('h3', {}, ...inline(head[1].replace(/\*\*/g, '')))); list = para = null; }
    else if (item) {
      const tag = item[1] ? 'OL' : 'UL';
      if (list?.tagName !== tag) { list = el(tag, item[1] ? {start: Number(item[1])} : {}); out.push(list); }
      list.append(el('li', {}, ...inline(item[2]))); para = null;
    } else if (para) para.append(el('br'), ...inline(line));
    else { para = el('p', {}, ...inline(line)); out.push(para); list = null; }
  }
  return out;
}

/* ---------- Rules ---------- */
let before, saving = Promise.resolve(), toastTimer;

function save(rules, message, focus) {
  before = state.rules; state.rules = rules;  // show it at once, then save in order
  drawRules(focus);
  saving = saving.then(async () => {
    try { await call('/api/rules', rules); problem(); toast(message); changed(); }
    catch (e) { problem(e); try { state = await call('/api/state'); drawRules(); } catch {} }
  });
}
function toast(message) {
  clearTimeout(toastTimer); $('toast').hidden = false; $('toast').firstElementChild.textContent = message;
  $('undo').hidden = !before; toastTimer = setTimeout(() => $('toast').hidden = true, 6000);
}
function moved(kind, model, to) {
  const order = state.rules.routes[kind].filter(m => m !== model);
  order.splice(to, 0, model);
  return {...state.rules, routes: {...state.rules.routes, [kind]: order}};
}

function drawRules(focus) {
  const {enabled, routes} = state.rules, all = Object.keys(state.profiles);
  drawEstimate();
  $('models').replaceChildren(...all.map(m => {
    const on = enabled.includes(m), box = el('input', {type: 'checkbox', id: 'on-' + m, checked: on});
    box.onchange = () => save({...state.rules, enabled: all.filter(x => x === m ? box.checked : enabled.includes(x))}, `${nameOf(m)} is ${box.checked ? 'on' : 'off'}.`, box.id);
    const p = state.profiles[m];
    return el('label', {className: 'model' + (on ? '' : ' off')}, el('span', {}, el('b', {textContent: nameOf(m)}),
      el('span', {className: 'quiet num', textContent: `$${p.usd_per_million_in.toFixed(2)} in, $${p.usd_per_million_out.toFixed(2)} out`})), el('span', {className: 'switch'}, box, el('i')));
  }));
  $('orders').replaceChildren(...KINDS.map(kind => el('div', {className: 'order'},
    el('div', {}, el('span', {className: 'tag', 'data-kind': kind, textContent: title(kind)})), el('ol', {}, ...routes[kind].map((m, i) => chip(kind, m, i))))));
  if (focus) $(focus)?.focus();
}

function chip(kind, m, i) {
  const {enabled, routes} = state.rules, first = routes[kind].find(x => enabled.includes(x)) === m, score = state.profiles[m].tasks[kind];
  const earlier = el('button', {id: `up-${kind}-${m}`, textContent: '←', disabled: i === 0, 'aria-label': `Move ${nameOf(m)} earlier for ${kind}`});
  earlier.onclick = () => save(moved(kind, m, i - 1), `${nameOf(m)} moved up for ${kind}.`, i === 1 ? `drag-${kind}-${m}` : earlier.id);
  const node = el('li', {id: `drag-${kind}-${m}`, tabIndex: -1, draggable: true, className: 'chip' + (first ? ' first' : '') + (enabled.includes(m) ? '' : ' off')},
    el('span', {textContent: nameOf(m)}), el('small', {className: 'num', textContent: score ? `${Math.round(score.quality * 100)}%` : ''}), earlier);
  node.ondragstart = e => { e.dataTransfer.setData('text/plain', `${kind} ${m}`); e.dataTransfer.effectAllowed = 'move'; dragged = {kind, m}; requestAnimationFrame(() => node.classList.add('dragging')); };
  node.ondragend = () => { dragged = null; node.classList.remove('dragging'); };
  node.ondragover = e => { if (dragged?.kind === kind) { e.preventDefault(); node.classList.toggle('over', dragged.m !== m); } };
  node.ondragleave = () => node.classList.remove('over');
  node.ondrop = e => {
    e.preventDefault(); node.classList.remove('over');
    if (dragged?.kind === kind && dragged.m !== m) save(moved(kind, dragged.m, i), `New order for ${kind}.`);
  };
  return node;
}
let dragged;

// What these rules would score on the practice questions if every label were right.
function drawEstimate() {
  const {enabled, routes} = state.rules, scored = KINDS.filter(k => state.profiles['gpt-5'].tasks[k]);
  const total = pick => scored.reduce((sum, k) => { const p = state.profiles[pick(k)], t = p.tasks[k];
    return {quality: sum.quality + t.quality / scored.length, cost: sum.cost + t.average_tokens_out * p.usd_per_million_out / 1000 / scored.length}; }, {quality: 0, cost: 0});
  if (!enabled.length) return $('estimate').replaceChildren(el('p', {textContent: 'Every model is off, so every prompt would be refused.'}));
  const now = total(k => routes[k].find(m => enabled.includes(m))), strong = total(() => 'gpt-5');
  const points = Math.round(100 * (now.quality - strong.quality)), saved = Math.round(100 * (1 - now.cost / strong.cost));
  const quality = !points ? 'the same quality' : `${Math.abs(points)} point${Math.abs(points) === 1 ? '' : 's'} ${points > 0 ? 'better' : 'worse'}`;
  $('estimate').replaceChildren(el('div', {}, el('b', {className: 'num', textContent: `${Math.round(100 * now.quality)}%`}), el('span', {textContent: 'correct'})),
    el('div', {}, el('b', {className: 'num', textContent: `$${now.cost.toFixed(2)}`}), el('span', {textContent: 'for 1,000 answers'})),
    el('p', {textContent: `Against always using GPT-5: ${quality}, ${saved ? `${Math.abs(saved)}% ${saved > 0 ? 'cheaper' : 'dearer'}` : 'the same cost'}. An estimate from the practice questions, assuming every label is right.`}));
}

/* ---------- Results ---------- */
const ABOUT = {'Our gateway': 'Qwen3 labels, best route', 'Always GPT-5': 'The strongest model', 'Always Qwen3': 'The cheapest model', 'Keyword labels': 'Free labels, same routes', 'Perfect labels': "For comparison, can't be built"};
let study, view = 'average', selected = 'Our gateway';

function drawResults(focus) {
  const pick = name => view === 'average' ? study.players[name] : study.players[name].tasks[view];
  const names = Object.keys(study.players), most = Math.max(...names.map(n => pick(n).cost_per_1000));
  const tabs = el('fieldset', {className: 'segments tabs'}, el('legend', {className: 'sr', textContent: 'Kind of question'}), ...['average', 'code', 'knowledge', 'factual'].map(v => {
    const input = el('input', {type: 'radio', name: 'view', id: 'view-' + v, checked: v === view});
    input.onchange = () => { view = v; drawResults(input.id); };
    return el('label', {}, input, el('span', {textContent: title(v)}));
  }));
  const track = (share, text) => { const fill = el('i'); fill.style.width = `calc((100% - 70px) * ${share})`; return el('div', {className: 'track'}, fill, text); };
  const rows = names.map((n, i) => {
    const row = el('button', {id: 'row-' + i, className: 'bar-row' + (n === 'Our gateway' ? ' ours' : ''), 'aria-pressed': String(n === selected)},
      el('span', {}, el('b', {textContent: n}), el('small', {textContent: ABOUT[n] || ''})),
      track(pick(n).quality, `${(100 * pick(n).quality).toFixed(1)}%`), track(pick(n).cost_per_1000 / most, dollars(pick(n).cost_per_1000)));
    row.onclick = () => { selected = n; drawResults(row.id); };
    return row;
  });
  $('study').replaceChildren(tabs, el('div', {className: 'heads'}, el('span', {textContent: 'Choose one to compare'}), el('span', {textContent: 'Correct answers'}), el('span', {textContent: 'Cost for 1,000 questions'})),
    ...rows, el('p', {className: 'compare', textContent: comparison(pick), 'aria-live': 'polite'}), notes());
  if (focus) $(focus).focus({preventScroll: true});
}
function comparison(pick) {
  const a = pick(selected), b = pick('Always GPT-5'), where = view === 'average' ? 'on average' : `on ${view} questions`;
  if (selected === 'Always GPT-5') return `Always using GPT-5 is the one to beat. It gets ${(100 * b.quality).toFixed(1)}% right ${where}.`;
  const points = 100 * (a.quality - b.quality), change = 100 * (1 - a.cost_per_1000 / b.cost_per_1000);
  const size = Math.abs(change) > 99 && Math.abs(change) < 100 ? 'over 99' : Math.round(Math.abs(change));
  const q = Math.abs(points) < 0.05 ? 'the same quality' : `${Math.abs(points).toFixed(1)} points ${points > 0 ? 'higher' : 'lower'}`;
  const cost = Math.abs(change) < 0.5 ? 'the same cost' : `${size}% ${change > 0 ? 'cheaper' : 'dearer'}`;
  const range = study.quality_difference_95_range.map(v => (v > 0 ? '+' : '') + (100 * v).toFixed(1));
  return `${selected}, compared with always using GPT-5: ${q} ${where}, and ${cost}.`
    + (selected === 'Our gateway' && view === 'average' ? ` The true difference in quality is likely between ${range[0]} and ${range[1]} points, so call it a match, not a win.` : '');
}
function notes() {
  const right = study.right_labels;
  return el('div', {className: 'notes'},
    el('div', {}, el('h2', {textContent: 'Free keywords passed too'}), el('p', {textContent: "They cost less than our gateway and stayed inside the quality limits. We kept the Qwen3 labels as the official result, because switching after seeing these scores would defeat the point of hiding them."})),
    el('div', {}, el('h2', {textContent: 'How far to trust this'}), el('p', {textContent: `These are ${study.questions.toLocaleString('en')} academic questions, scored once. Real prompts are messier. Qwen3's labels matched for ${Math.floor(100 * right.code)}% of code, ${Math.round(100 * right.factual)}% of factual and ${Math.round(100 * right.knowledge)}% of knowledge questions.`})));
}
async function openResults() {
  if (!study) {
    try { study = await call('/api/results'); } catch (e) { return problem(e); }
    const a = study.players['Our gateway'], b = study.players['Always GPT-5'];
    $('headline').replaceChildren('Matched ', el('span', {className: 'whole', textContent: 'GPT-5'}), ` for ${Math.round(100 * (1 - a.cost_per_1000 / b.cost_per_1000))}% less`);
    $('finding').textContent = `Version 1, tested on ${study.questions.toLocaleString('en')} questions kept aside until the end.`;
  }
  drawResults();
}

/* ---------- What if ---------- */
const BUDGETS = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, null], DROPS = [0, 1, 2, 3, 4, 5, 7, 10, 15, null];  // null: no limit
let exam, team, allowed, budget = null, within = null, against, asked = 0;

function situations() {
  const all = exam.models, no = all.filter(m => !m.startsWith('deepseek'));
  return [['Everything allowed', all, null, null], ["Can't use DeepSeek", no, null, null], ["Can't use DeepSeek, $5 budget", no, 5, null], ["Can't use DeepSeek, within 5 points", no, null, 5]];
}
const sameModels = (a, b) => a.length === b.length && a.every(m => b.includes(m));
const points = n => `${n} point${n === 1 ? '' : 's'}`;

function drawLimits(focus) {
  const shown = exam.published.find(p => p.id === team);
  $('exam-view').hidden = Boolean(shown); $('published').hidden = !shown;
  $('presets').replaceChildren(...exam.presets.map(p => {
    const b = el('button', {id: 'preset-' + p.id, disabled: !p.ready, 'aria-pressed': String(p.id === team)}, el('b', {textContent: p.name}), el('small', {textContent: p.about}), ...(p.ready ? [] : [el('em', {textContent: 'Not tested yet'})]));
    b.onclick = () => { team = p.id; ask(b.id); };
    return b;
  }), ...exam.published.map(p => {
    const b = el('button', {id: 'preset-' + p.id, className: 'outside', 'aria-pressed': String(p.id === team)}, el('b', {textContent: p.name}), el('small', {textContent: p.about}), el('em', {textContent: 'Our exam comes next'}));
    b.onclick = () => { team = p.id; asked++; problem(); drawLimits(b.id); drawPublished(p); };
    return b;
  }));
  $('situations').replaceChildren(el('span', {textContent: 'Try'}), ...situations().map(([name, models, money, drop], i) => {
    const on = money === budget && drop === within && sameModels(models, allowed);
    const b = el('button', {id: 'situation-' + i, className: 'tag', textContent: name, 'aria-pressed': String(on)});
    b.onclick = () => { allowed = models; budget = money; within = drop; against = exam.baseline; ask(b.id); };
    return b;
  }));
  $('allowed').replaceChildren(...exam.models.map(m => {
    const box = el('input', {type: 'checkbox', id: 'allow-' + m, checked: allowed.includes(m)});
    box.onchange = () => { allowed = exam.models.filter(x => x === m ? box.checked : allowed.includes(x)); ask(box.id); };
    return el('label', {className: 'switch'}, box, el('i'), nameOf(m));
  }));
  const slider = (id, steps, value, text) => { $(id).max = steps.length - 1; $(id).value = steps.indexOf(value); $(id + '-text').textContent = text; $(id).setAttribute('aria-valuetext', text); };
  slider('budget', BUDGETS, budget, budget === null ? 'No limit' : `Up to $${budget < 1 ? budget.toFixed(2) : budget}`);
  slider('within', DROPS, within, within === null ? 'Not set' : within ? `Up to ${points(within)}` : 'None');
  $('against').value = against;
  if (focus) $(focus)?.focus();
}

async function ask(focus) {
  const mine = ++asked;
  drawLimits(focus); problem();
  if (!allowed.length) { drawAdvice(null); return; }
  try { const body = await call('/api/whatif', {preset: team, models: allowed, budget, within, against}); if (mine === asked) drawAdvice(body); }
  catch (e) { if (mine === asked) problem(e); }
}

// Other people's results. They never mix with our scores.
function drawPublished(p) {
  const bar = (invalid, overlap, label) => { const fill = el('i'), built = 100 - invalid; fill.style.width = `calc((100% - 130px) * ${built / 100})`; return el('div', {}, el('span', {className: 'phone', textContent: label}), el('div', {className: 'track'}, fill, `${Math.round(built)}%`, el('small', {className: 'quiet', textContent: `overlap ${overlap.toFixed(2)}`}))); };
  const link = el('a', {href: p.source.url, textContent: p.source.title, target: '_blank', rel: 'noreferrer'});
  $('published').replaceChildren(el('div', {className: 'published'}, el('h2', {textContent: p.title}), el('p', {textContent: p.summary}), el('p', {className: 'theirs', textContent: p.warning}),
    el('div', {className: 'heads'}, el('span'), ...p.measures.map(m => el('span', {textContent: m}))),
    ...p.rows.map(([name, a, b, c, d]) => el('div', {className: 'option'}, el('b', {textContent: name}), bar(a, b, p.measures[0]), bar(c, d, p.measures[1]))),
    el('p', {className: 'quiet', textContent: p.note}), el('p', {className: 'quiet'}, 'Source: ', link, ` (${p.source.licence}). ${p.source.where}`)));
}

const strategyName = n => n.startsWith('Always ') ? `Always ${nameOf(n.slice(7))}` : n.replace('Perfect labels + exam routes', 'Route, if every label were right').replace('Perfect pick', 'Best model for every prompt')
  .replace('Keywords + exam routes', 'Route, sorted by keywords').replace(/^(\S+) labels \+ exam routes$/, (_, m) => `Route, sorted by ${nameOf(m)}`);
const whole = v => `${Math.round(100 * v)}%`;

function drawAdvice(body) {
  const best = body?.recommended;
  if (!best) {
    const real = body ? body.strategies.filter(s => s.usable && s.cost_per_1000 !== null) : [];
    const cheapest = [...real].sort((a, b) => a.cost_per_1000 - b.cost_per_1000)[0], finest = [...real].sort((a, b) => b.quality - a.quality)[0];
    const why = [];
    if (body && budget !== null) why.push(`The cheapest option is ${strategyName(cheapest.name)}, at $${cheapest.cost_per_1000.toFixed(2)} for 1,000 prompts.`);
    if (body && within !== null) why.push(`You asked for at least ${whole(body.floor)}. The best score here is ${whole(finest.quality)}, for $${finest.cost_per_1000.toFixed(2)}.`);
    $('advice').replaceChildren(el('div', {className: 'advice none'}, el('div', {}, el('h2', {textContent: !body ? 'No models allowed' : budget !== null && within !== null ? "Can't have both" : 'Nothing fits those limits'}),
      el('p', {textContent: body ? why.join(' ') : 'Allow at least one model to see a recommendation.'}))));
    $('options').replaceChildren(); return;
  }
  const single = best.name.startsWith('Always '), models = [...new Set(Object.values(body.use))];
  const text = el('div', {}, el('h2', {textContent: single ? `Use ${nameOf(models[0])} for everything` : 'Send each task to its own model'}));
  if (single) text.append(el('p', {textContent: allowed.length === 1 ? "It's the only model allowed." : within !== null ? "It's the cheapest option that keeps enough quality, so routing isn't needed." : budget !== null ? "Routing isn't needed. No mix that fits the budget scores higher." : "Routing isn't needed here. Nothing else is worth the extra cost."}));
  else {
    text.append(el('ul', {}, ...Object.entries(body.use).map(([task, m]) => el('li', {}, el('span', {className: 'tag', 'data-kind': task, textContent: title(task)}), nameOf(m)))));
    const sent = Object.entries(body.sent).sort((a, b) => b[1] - a[1]).map(([m, s]) => `${whole(s)} went to ${nameOf(m)}`).join(', ');
    text.append(el('p', {textContent: `Labels aren't perfect, so in the exam ${sent}. Prompts that can't be labelled go to ${nameOf(body.unsure_goes_to)}.`}));
  }
  if (within !== null) {
    const gap = Math.round(1000 * (best.quality - body.against.quality)) / 10;
    text.append(el('p', {textContent: `That's ${Math.abs(gap) < 0.05 ? 'level with' : `${Math.abs(gap).toFixed(1)} points ${gap > 0 ? 'above' : 'below'}`} always using ${nameOf(body.against.model)}, which costs $${body.against.cost_per_1000.toFixed(2)}.`}));
  }
  const simple = within === null && !single && body.strategies.filter(s => s.name.startsWith('Always ') && s.cost_per_1000 !== null && s.cost_per_1000 < best.cost_per_1000 / 2 && best.quality - s.quality < 0.035).sort((a, b) => a.cost_per_1000 - b.cost_per_1000)[0];
  if (simple) text.append(el('p', {}, el('b', {textContent: 'Worth asking: '}), `${strategyName(simple.name)} is simpler and scores ${whole(simple.quality)} for $${simple.cost_per_1000.toFixed(2)}. This exam is too small to prove the gap is real.`));
  $('advice').replaceChildren(el('div', {className: 'advice'}, text, el('div', {className: 'figures num'},
    el('div', {}, el('b', {textContent: whole(best.quality)}), el('span', {textContent: 'exam score'})), el('div', {}, el('b', {textContent: `$${best.cost_per_1000.toFixed(2)}`}), el('span', {textContent: 'for 1,000 prompts'})))));

  const rows = body.strategies.filter(s => s.cost_per_1000 !== null).sort((a, b) => b.usable - a.usable || b.quality - a.quality || a.cost_per_1000 - b.cost_per_1000);
  const most = Math.max(...rows.map(s => s.cost_per_1000));
  const track = (share, label) => { const fill = el('i'); fill.style.width = `calc((100% - 70px) * ${share})`; return el('div', {className: 'track'}, fill, label); };
  $('options').replaceChildren(el('h2', {textContent: 'Everything it compared'}), el('div', {className: 'heads'}, el('span'), el('span', {textContent: 'Exam score'}), el('span', {textContent: 'Cost for 1,000 prompts'})),
    ...rows.map(s => {
      const limits = [budget !== null && s.cost_per_1000 > budget + 1e-6 && 'Over the budget', body.floor !== null && s.quality < body.floor - 1e-9 && 'Below your quality'].filter(Boolean).join('. ');
      return el('div', {className: 'option' + (s.name === best.name ? ' picked' : '')}, el('span', {}, el('b', {textContent: strategyName(s.name)}),
        el('small', {textContent: s.name === best.name ? 'Recommended' : !s.usable ? "For comparison, can't be built" : limits})), track(s.quality, whole(s.quality)), track(s.cost_per_1000 / most, `$${s.cost_per_1000.toFixed(2)}`));
    }));
}

async function openWhatIf() {
  if (!exam) {
    try { exam = await call('/api/exam'); } catch (e) { return problem(e); }
    allowed = [...exam.models]; against = exam.baseline; team = exam.presets.find(p => p.ready).id;
    $('against').replaceChildren(...exam.models.map(m => el('option', {value: m, textContent: nameOf(m)})));
    $('exam-about').textContent = 'A demonstration, not a ranking of models. These scores are real, even in demo mode. They come from 20 saved exam prompts for each task, so nothing is sent and it\'s free. Code was graded by running it, and exact answers by checking them. Explanations were graded by an AI judge that no person has checked. These are the prompts used for choosing, so a real decision still needs the check on unseen ones. A real company should use its own prompts and the strongest judge it can.';
  }
  ask();
}
$('budget').oninput = () => { budget = BUDGETS[$('budget').value]; ask(); };
$('within').oninput = () => { within = DROPS[$('within').value]; ask(); };
$('against').onchange = () => { against = $('against').value; ask(); };

/* ---------- Pages ---------- */
const PAGES = ['whatif', 'results', 'try', 'rules'];  // the first is the landing page
function open(first) {
  const page = PAGES.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'whatif';
  for (const p of PAGES) $('page-' + p).hidden = p !== page;
  document.querySelectorAll('nav a').forEach(a => a.hash === '#' + page ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  problem(); $('toast').hidden = true;
  if (page === 'results') openResults();
  if (page === 'whatif') openWhatIf();
  if (page === 'try') { grow(); drawWires(false); }
  if (!first) { scrollTo(0, 0); $('page-' + page).querySelector('h1').focus({preventScroll: true}); }
}

$('examples').append(...EXAMPLES.map(([kind, name, text]) => {
  const b = el('button', {className: 'tag', 'data-kind': kind, textContent: name});
  b.onclick = () => { $('prompt').value = text; changed(); };
  return b;
}));
$('prompt').value = EXAMPLES[0][2];
$('form').onsubmit = e => { e.preventDefault(); clearTimeout(timer); route(inputs()); };
$('prompt').onkeydown = e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); $('form').requestSubmit(); } };
for (const id of ['prompt', 'max-cost', 'restricted']) $(id).addEventListener('input', changed);
document.querySelectorAll('[name=labeller]').forEach(r => r.onchange = changed);
$('reset').onclick = () => save(state.default_rules, 'Back to the version 1 rules.');
$('undo').onclick = () => { const old = before; if (old) { save(old, 'Undone.'); } };
addEventListener('hashchange', () => open());

call('/api/state').then(s => {
  state = s;
  if (s.demo) { $('money').hidden = false; $('money').classList.add('demo'); $('money').replaceChildren('Demo', el('span', {textContent: ': answers are made up'})); }
  else $('money').textContent = `$${s.spent.toFixed(3)} of $${s.cap.toFixed(2)} spent`;
  drawRules(); open(true); changed();
}).catch(problem);
