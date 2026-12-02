// No-browser drawing for render.py: runs the pet's pixel-art functions in Node and records every rectangle.
// Input (stdin, JSON): {src: the pet's drawing code, pre: extra code (e.g. sketches.js), jobs: [{code}]}
// Each job's code is a function body that draws with q(x, y, w, h, colour, alpha).
// Output (stdout, JSON): [{rects: [[x, y, w, h, colour, alpha], ...], error}]
const vm = require('node:vm');
let input = '';
process.stdin.on('data', d => input += d);
process.stdin.on('end', () => {
  const job = JSON.parse(input);
  const ctx = vm.createContext({ window: {}, console, Math, Date, JSON });
  try { vm.runInContext(job.src + '\n' + (job.pre || ''), ctx, { timeout: 20000 }); }
  catch (e) { process.stdout.write(JSON.stringify({ fatal: String(e && e.message || e) })); return; }
  const out = job.jobs.map(j => {
    const rects = [];
    ctx.__q = (x, y, w, h, c, a) => { if (w > 0 && h > 0) rects.push([x, y, w, h, c, a == null ? 1 : a]); };
    try { vm.runInContext('(function(q){' + j.code + '})(__q)', ctx, { timeout: 20000 }); return { rects }; }
    catch (e) { return { rects, error: String(e && e.message || e) }; }
  });
  process.stdout.write(JSON.stringify(out));
});
