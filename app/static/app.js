import {planFor} from './planner.js';

const $ = id => document.getElementById(id);
const NAMES = {'gpt-5': 'GPT-5', 'deepseek-r1-0528': 'DeepSeek R1', 'qwen3-235b-a22b-2507': 'Qwen3', 'gemma-4-31b': 'Gemma 4'};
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

// The hosted copy has no server, so what the pages read is saved in one file.
const HOSTED = document.documentElement.dataset.hosted !== undefined;
let saved;

async function call(path, data) {
  if (HOSTED) return (saved ??= await fetch('saved.json').then(r => r.json()))[path];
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
  if (selected === 'Always GPT-5') return `GPT-5 alone is the baseline. It gets ${(100 * b.quality).toFixed(1)}% right ${where}.`;
  const points = 100 * (a.quality - b.quality), change = 100 * (1 - a.cost_per_1000 / b.cost_per_1000);
  const size = Math.abs(change) > 99 && Math.abs(change) < 100 ? 'over 99' : Math.round(Math.abs(change));
  const q = Math.abs(points) < 0.05 ? 'the same quality' : `${Math.abs(points).toFixed(1)} points ${points > 0 ? 'higher' : 'lower'}`;
  const cost = Math.abs(change) < 0.5 ? 'the same cost' : `${size}% ${change > 0 ? 'cheaper' : 'dearer'}`;
  const range = study.quality_difference_95_range.map(v => (v > 0 ? '+' : '') + (100 * v).toFixed(1));
  return `${selected}, compared with always using GPT-5: ${q} ${where}, and ${cost}.`
    + (selected === 'Our gateway' && view === 'average' ? ` The true difference in quality is likely between ${range[0]} and ${range[1]} points, so the two are level.` : '');
}
function notes() {
  const right = study.right_labels;
  return el('div', {className: 'notes'},
    el('div', {}, el('h2', {textContent: 'Keyword labels'}), el('p', {textContent: "Free keyword labels also met the quality limits, at a lower cost. The Qwen3 labels remain the official result because they were chosen before these scores were seen."})),
    el('div', {}, el('h2', {textContent: 'Limitations'}), el('p', {textContent: `These are ${study.questions.toLocaleString('en')} academic questions, scored once. They differ from everyday work prompts. Qwen3's labels matched for ${Math.floor(100 * right.code)}% of code, ${Math.round(100 * right.factual)}% of factual and ${Math.round(100 * right.knowledge)}% of knowledge questions.`})));
}
async function openResults() {
  if (!study) {
    try { study = await call('/api/results'); } catch (e) { return problem(e); }
  }
  drawResults();
}

/* ---------- Planner ---------- */
const TASKS = {write: ['Write code', 'New code from a description'], debug: ['Debug code', 'Find and fix what is wrong'], explain: ['Explain code', 'Understand code without changing it'],
  calculate: ['Calculations', 'Engineering and science sums'], tables: ['Tables', 'Counts, totals and lookups in data'], documents: ['Documents', 'Questions about company documents']};
const AMOUNTS = [[1, 'A little'], [2, 'Some'], [3, 'A lot']];
let bench, mix, allowed, budget = null, within = 2, against;
// An even split reads better as "Some" for each task than "A little". Only the proportions matter.
const teamMix = shares => new Set(Object.values(shares)).size > 1 ? {...shares} : Object.fromEntries(Object.keys(shares).map(t => [t, 2]));
const whole = v => `${Math.round(100 * v)}%`, per1000 = cost => `$${(1000 * cost).toFixed(2)}`, points = n => `${n} point${n === 1 ? '' : 's'}`;

function drawInputs(result, focus) {
  $('teams').replaceChildren(el('span', {textContent: 'Examples'}), ...bench.teams.map((team, i) => {
    const same = Object.keys(TASKS).every(t => (mix[t] || 0) === (teamMix(team.shares)[t] || 0));
    const b = el('button', {id: 'team-' + i, type: 'button', className: 'tag', textContent: team.name, 'aria-pressed': String(same)});
    b.onclick = () => { mix = teamMix(team.shares); plan(b.id); };
    return b;
  }));
  $('tasks').replaceChildren(...Object.entries(TASKS).map(([task, [name, about]]) => {
    const on = mix[task] > 0, box = el('input', {type: 'checkbox', id: 'task-' + task, checked: on});
    box.onchange = () => { mix[task] = box.checked ? 2 : 0; plan(box.id); };
    const card = el('div', {className: 'task' + (on ? ' on' : '')}, el('label', {}, box, el('span', {}, el('b', {textContent: name}), el('small', {textContent: about}))));
    if (on) {
      const amount = el('select', {id: 'amount-' + task, 'aria-label': `How much of your work is ${name.toLowerCase()}`}, ...AMOUNTS.map(([v, text]) => el('option', {value: v, textContent: text, selected: v === mix[task]})));
      amount.onchange = () => { mix[task] = Number(amount.value); plan(amount.id); };
      card.append(el('div', {className: 'amount'}, amount, el('span', {className: 'num', textContent: result ? whole(result.share[task]) : ''})));
    }
    return card;
  }));
  $('allowed').replaceChildren(...Object.keys(bench.scores).map(m => {
    const box = el('input', {type: 'checkbox', id: 'allow-' + m, checked: allowed.includes(m)});
    box.onchange = () => { allowed = Object.keys(bench.scores).filter(x => x === m ? box.checked : allowed.includes(x)); plan(box.id); };
    return el('label', {className: 'switch'}, box, el('i'), nameOf(m));
  }));
  const slider = (id, steps, value, text) => { $(id).max = steps.length - 1; $(id).value = steps.indexOf(value); $(id + '-text').textContent = text; $(id).setAttribute('aria-valuetext', text); };
  slider('budget', bench.budgets, budget, budget === null ? 'No limit' : `Up to $${budget < 1 ? budget.toFixed(2) : budget}`);
  slider('within', bench.drops, within, within === null ? 'Any amount' : within ? `Up to ${points(within)}` : 'None');
  $('against').value = against;
  if (focus) $(focus)?.focus();
}

function plan(focus) {
  const result = planFor(bench, {mix, models: allowed, budget, within, against});
  drawInputs(result, focus); drawPlan(result);
}

function noPlan(heading, text) {
  $('routing').replaceChildren(el('div', {className: 'advice none'}, el('div', {}, el('h2', {textContent: heading}), el('p', {textContent: text}))));
  $('options').replaceChildren();
}

function drawPlan(result) {
  $('about').hidden = !result;
  if (!result) return allowed.length ? noPlan('Pick some work first', 'Choose at least one kind of task to get a plan.') : noPlan('No models allowed', 'Allow at least one model to get a plan.');
  const {best, yard, cheapest, finest} = result;
  if (!best) return noPlan(budget !== null && within !== null ? 'No plan meets both limits' : 'No plan fits these limits',
    [budget !== null && `The cheapest option costs ${per1000(cheapest.cost)} per 1,000 requests.`, result.floor !== null && `Your quality limit needs a score of ${(100 * result.floor).toFixed(1)}%. The highest-scoring option gets ${(100 * finest.quality).toFixed(1)}% and costs ${per1000(finest.cost)}.`].filter(Boolean).join(' '));

  const routed = best.kind === 'route', table = el('table', {}, el('thead', {}, el('tr', {}, ...['Task', 'Send to', 'Task score', 'Cost per 1,000'].map(h => el('th', {textContent: h, scope: 'col'})))),
    el('tbody', {}, ...Object.entries(best.plan).map(([t, m]) => el('tr', {}, el('td', {textContent: TASKS[t][0]}), el('td', {}, el('b', {textContent: nameOf(m)})), el('td', {textContent: whole(result.score(t, m))}), el('td', {textContent: per1000(result.price(t, m))})))));
  const gap = 100 * (best.quality - yard.quality), saving = 1 - best.cost / yard.cost;
  const size = Math.abs(gap) < 0.05 ? 'the same score' : `${Math.abs(gap).toFixed(1)} points ${gap > 0 ? 'higher' : 'lower'}`;
  const money = Math.abs(saving) < 0.005 ? 'the same cost' : saving > 0 ? `${saving > 0.99 ? 'over 99' : Math.round(100 * saving)}% cheaper` : `${per1000(best.cost - yard.cost)} dearer per 1,000 requests`;
  const how = !routed ? 'No labelling step is needed, because everything goes to one model.'
    : `${best.by ? `${nameOf(best.by)} reads each request and labels its task` : 'Keyword rules label each request for free'}. Anything unclear goes to ${nameOf(result.unsure)}. The totals include labelling costs and mistakes.`;
  const copy = el('button', {type: 'button', className: 'pill', textContent: 'Copy plan as JSON'});
  copy.onclick = async () => {
    const text = JSON.stringify(routed ? {labeller: best.by || 'keywords', routes: best.plan, unsure: result.unsure} : {model: best.model}, null, 2);
    try { await navigator.clipboard.writeText(text); copy.textContent = 'Copied'; } catch { copy.textContent = "Couldn't copy"; }
    setTimeout(() => copy.textContent = 'Copy plan as JSON', 1500);
  };
  const self = !routed && best.model === against;
  $('routing').replaceChildren(el('div', {className: 'advice'}, el('div', {}, el('h2', {textContent: routed ? 'Route by task' : `Use ${nameOf(best.model)} for everything`}), el('div', {className: 'scroll'}, table), el('p', {textContent: how}), copy),
    el('div', {className: 'figures num'}, el('div', {}, el('b', {textContent: `${(100 * best.quality).toFixed(1)}%`}), el('span', {textContent: 'overall score'})), el('div', {}, el('b', {textContent: per1000(best.cost)}), el('span', {textContent: 'per 1,000 requests'})),
      ...(self ? [] : [el('p', {textContent: `Against ${nameOf(against)} only: ${size}, ${money}.`})]))));

  const rows = [...new Set([best, result.route, ...result.singles])].filter(Boolean).sort((a, b) => b.quality - a.quality || a.cost - b.cost), most = Math.max(...rows.map(o => o.cost));
  const track = (share, label) => { const fill = el('i'); fill.style.width = `calc((100% - 70px) * ${share})`; return el('div', {className: 'track'}, fill, label); };
  $('options').replaceChildren(el('h2', {textContent: 'Compared with'}), el('div', {className: 'heads'}, el('span'), el('span', {textContent: 'Overall score'}), el('span', {textContent: 'Cost per 1,000 requests'})),
    ...rows.map(o => {
      const why = o === best ? 'Best fit' : [budget !== null && 1000 * o.cost > budget + 1e-9 && 'Over the budget', result.floor !== null && o.quality < result.floor - 1e-9 && 'Below your quality limit'].filter(Boolean).join('. ');
      return el('div', {className: 'option' + (o === best ? ' picked' : '')}, el('span', {}, el('b', {textContent: o.kind === 'single' ? `${nameOf(o.model)} only` : 'Route by task'}), el('small', {textContent: why})),
        track(o.quality, `${(100 * o.quality).toFixed(1)}%`), track(o.cost / most, per1000(o.cost)));
    }));
}

async function openPlanner() {
  if (!bench) {
    try { bench = await call('/api/benchmark'); } catch (e) { return problem(e); }
    allowed = Object.keys(bench.scores); against = bench.baseline; mix = teamMix(bench.teams.find(t => t.name === 'Software team').shares);
    $('against').replaceChildren(...allowed.map(m => el('option', {value: m, textContent: nameOf(m)})));
  }
  plan();
}
$('budget').oninput = () => { budget = bench.budgets[$('budget').value]; plan(); };
$('within').oninput = () => { within = bench.drops[$('within').value]; plan(); };
$('against').onchange = () => { against = $('against').value; plan(); };

/* ---------- Pages ---------- */
const PAGES = HOSTED ? ['plan', 'report', 'benchmark', 'results'] : ['plan', 'report', 'benchmark', 'results', 'try', 'rules'];  // the first is the landing page
function open(first) {
  const hash = location.hash.slice(1), cited = /^ref-\d+$/.test(hash);
  const page = cited || hash === 'design' ? 'report' : hash === 'exam' ? 'benchmark' : PAGES.includes(hash) ? hash : 'plan';  // #design and #exam are old addresses
  for (const p of PAGES) $('page-' + p).hidden = p !== page;
  document.querySelectorAll('nav a').forEach(a => a.hash === '#' + page ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  problem(); $('toast').hidden = true;
  if (page === 'results') openResults();
  if (page === 'plan') openPlanner();
  if (page === 'try') { grow(); drawWires(false); }
  if (cited) $(hash).scrollIntoView({block: 'center'});
  else if (!first) { scrollTo(0, 0); $('page-' + page).querySelector('h1').focus({preventScroll: true}); }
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

if (HOSTED) open(true);
else call('/api/state').then(s => {
  state = s;
  if (s.demo) { $('money').hidden = false; $('money').classList.add('demo'); $('money').replaceChildren('Demo', el('span', {textContent: ': answers are made up'})); }
  else $('money').textContent = `$${s.spent.toFixed(3)} of $${s.cap.toFixed(2)} spent`;
  drawRules(); open(true); changed();
}).catch(problem);
