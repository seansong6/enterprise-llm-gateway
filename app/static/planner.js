// Finds the best routing plan for any mix of tasks, from saved benchmark scores. The same steps as advise()
// in exam/strategies.py, for people who set a budget or a quality limit. tests/test_planner.py checks that they agree.
const UNSURE = 'unsure';
const mean = values => values.reduce((a, b) => a + b, 0) / values.length;
const round = (v, places) => Math.round(v * 10 ** places) / 10 ** places;

// Every plan worth considering: no other plan is at least as good and cheaper.
function frontier(options, start) {
  let kept = [{...start, plan: {}}];
  for (const [task, models] of Object.entries(options)) {
    const combined = kept.flatMap(k => Object.entries(models).map(([m, t]) => ({cost: k.cost + t.cost, quality: k.quality + t.quality, plan: {...k.plan, [task]: m}})));
    combined.sort((a, b) => a.cost - b.cost || b.quality - a.quality);
    let best = -Infinity;
    kept = combined.filter(row => row.quality > best + 1e-12 && ((best = row.quality), true));
  }
  return kept;
}

// data: {baseline, tasks: {task: [prompts]}, scores: {model: {prompt: [score, dollars]}},
//   label_sets: [{tasks: [task], labels: {name: {by, cost, labels: {prompt: label}}}}]}
// mix: {task: how common}. budget: dollars per 1,000 prompts or null. within: points below `against`, or null.
export function planFor(data, {mix, models, budget, within, against}) {
  const tasks = Object.keys(data.tasks).filter(t => mix[t] > 0), whole = tasks.reduce((sum, t) => sum + mix[t], 0);
  if (!tasks.length || !models.length) return null;
  const share = Object.fromEntries(tasks.map(t => [t, mix[t] / whole]));
  const score = (t, m) => mean(data.tasks[t].map(p => data.scores[m][p][0])), price = (t, m) => mean(data.tasks[t].map(p => data.scores[m][p][1]));
  const single = m => ({kind: 'single', model: m, quality: tasks.reduce((s, t) => s + share[t] * score(t, m), 0), cost: tasks.reduce((s, t) => s + share[t] * price(t, m), 0), plan: Object.fromEntries(tasks.map(t => [t, m]))});
  const singles = models.map(single), yard = single(against);
  const unsure = models.includes(data.baseline) ? data.baseline : singles.reduce((a, b) => b.quality > a.quality || (b.quality === a.quality && b.model > a.model) ? b : a).model;

  // A labeller does better with a short list of tasks, so use the shortest tested list that covers this mix.
  const labelSet = data.label_sets.filter(s => tasks.every(t => s.tasks.includes(t))).reduce((a, b) => b.tasks.length < a.tasks.length ? b : a);
  const routed = Object.entries(labelSet.labels).filter(([, l]) => !l.by || models.includes(l.by)).flatMap(([name, {by, cost, labels}]) => {
    const start = {cost, quality: 0}, reached = new Set();
    let unsureShare = 0;
    const totals = Object.fromEntries(tasks.map(t => [t, Object.fromEntries(models.map(m => [m, {cost: 0, quality: 0}]))]));
    for (const t of tasks) for (const p of data.tasks[t]) {
      const weight = share[t] / data.tasks[t].length, label = tasks.includes(labels[p]) ? labels[p] : UNSURE;  // no route for that label here
      if (label === UNSURE) unsureShare += weight; else reached.add(label);
      for (const m of label === UNSURE ? [unsure] : models) {
        const total = label === UNSURE ? start : totals[label][m], [s, c] = data.scores[m][p];
        total.quality += weight * s; total.cost += weight * c;
      }
    }
    for (const t of tasks) if (!reached.has(t)) {  // no label ever leads here, so use the model that is best at it
      const best = models.reduce((a, b) => score(t, b) > score(t, a) ? b : a);
      totals[t] = {[best]: totals[t][best]};
    }
    return frontier(totals, start).map(f => ({kind: 'route', labeller: name, by, unsureShare, ...f}));
  });

  const floor = within === null ? null : yard.quality - within / 100;
  const fits = o => (budget === null || o.cost * 1000 <= budget + 1e-9) && (floor === null || o.quality >= floor - 1e-9);
  // With a quality limit, the cheapest that meets it. Otherwise the best score. On a tie, the simpler one.
  const rank = o => { const q = -round(o.quality, 9), c = round(o.cost, 12); return [...(floor === null ? [q, c] : [c, q]), o.kind === 'route' ? 1 : 0]; };
  const better = (a, b) => { const x = rank(a), y = rank(b), i = x.findIndex((v, n) => v !== y[n]); return i >= 0 && x[i] < y[i]; };
  const top = options => options.reduce((a, b) => a === null || better(b, a) ? b : a, null);
  // A plan that only ever uses one model is that model with a labelling bill.
  const routes = routed.filter(r => new Set([...Object.values(r.plan), ...(r.unsureShare ? [unsure] : [])]).size > 1);
  return {best: top([...singles, ...routed].filter(fits)), route: top(routes.filter(fits)), singles, yard, floor, share, unsure, score, price,
    cheapest: [...singles, ...routes].reduce((a, b) => b.cost < a.cost ? b : a), finest: [...singles, ...routes].reduce((a, b) => b.quality > a.quality + 1e-12 ? b : a)};
}
