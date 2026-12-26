// Kilo's real panel in VS Code, on a Mac: node kilo_panel.mjs <empty work folder> <toy project> "<message>" ...
// One separate window with an empty profile and Kilo alone, typed into through VS Code's own test port, and closed at
// the end. It uses Kilo's sign-in and the `openai` models alone. Pictures and answers go to <work folder>/seen.
// With LOOK=1 it opens the panel, reads the chosen model and sends nothing. Kilo's own record says when an answer has
// ended and which model gave it. Without that end, or with another model, nothing more is sent and the exit code is 1.
import {execFileSync, spawn} from 'node:child_process';
import fs from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import {DatabaseSync} from 'node:sqlite';

const [,, base, project, ...prompts] = process.argv;
const model = process.env.MODEL ?? 'gpt-6.3-astra', shown = new RegExp(model.replace(/^gpt-/, '').replace(/[-.]/g, '.'), 'i');
const sleep = ms => new Promise(r => setTimeout(r, ms));
// A port that nobody listens on, so that what answers there is the window this script opens.
const port = await new Promise(ok => {
  const server = net.createServer().listen(0, '127.0.0.1', () => { const free = server.address().port; server.close(() => ok(free)); });
});
const home = process.env.HOME, seen = path.join(base, 'seen');
const profile = path.join(base, 'profile'), exts = path.join(base, 'ext'), conf = path.join(base, 'config', 'kilo');
for (const d of [path.join(profile, 'User'), exts, conf, seen]) fs.mkdirSync(d, {recursive: true});
const installed = path.join(home, '.vscode/extensions');
const kilo = fs.readdirSync(installed).filter(f => f.startsWith('kilocode.kilo-code-'))
  .sort((a, b) => a.localeCompare(b, 'en', {numeric: true})).pop();
if (!fs.existsSync(path.join(exts, kilo))) fs.symlinkSync(path.join(installed, kilo), path.join(exts, kilo));
fs.writeFileSync(path.join(profile, 'User/settings.json'), JSON.stringify({
  'kilo-code.new.autoApprove.enabled': true, 'telemetry.telemetryLevel': 'off', 'update.mode': 'none',
  'extensions.autoUpdate': false, 'workbench.startupEditor': 'none', 'chat.disableAIFeatures': true}));
fs.writeFileSync(path.join(conf, 'AGENTS.md'), '');
const skills = Object.keys(JSON.parse(fs.readFileSync(path.join(home, '.cg/installed.json'), 'utf8')).skills ?? {});
const allowed = Object.fromEntries([['*', skills.length ? 'deny' : 'allow'], ...skills.map(s => [s, 'allow'])]);
fs.writeFileSync(path.join(conf, 'kilo.json'), JSON.stringify(
  {enabled_providers: ['openai'], model: `openai/${model}`, permission: {skill: allowed}}));
const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !/(_API_KEY|_TOKEN)$/.test(k)));
const record = new DatabaseSync(path.join(home, '.local/share/kilo/kilo.db'), {readOnly: true});
const began = Date.now(), app = spawn('/Applications/Visual Studio Code.app/Contents/MacOS/Code',
  ['--user-data-dir', profile, '--extensions-dir', exts, `--remote-debugging-port=${port}`, '--disable-workspace-trust',
   '--use-inmemory-secretstorage', '--skip-welcome', '--skip-release-notes', '--new-window', project],
  {stdio: 'ignore', env: {...env, XDG_CONFIG_HOME: path.join(base, 'config'), KILO_DISABLE_SHARE: '1',
                          KILO_DISABLE_SESSION_INGEST: '1'}});

class Page {
  constructor(url) {
    this.n = 0;
    this.wait = new Map();
    this.ws = new WebSocket(url);
    this.ready = new Promise((ok, no) => { this.ws.onopen = ok; this.ws.onerror = no; });
    this.ws.onmessage = m => { const d = JSON.parse(m.data); this.wait.get(d.id)?.(d); this.wait.delete(d.id); };
  }
  async send(method, params = {}) {
    await this.ready;
    const id = ++this.n;
    return Promise.race([new Promise(ok => { this.wait.set(id, ok); this.ws.send(JSON.stringify({id, method, params})); }),
      sleep(30000).then(() => { throw Error('the window does not answer'); })]);
  }
  async js(expression) {
    return (await this.send('Runtime.evaluate', {expression, returnByValue: true, awaitPromise: true})).result?.result?.value;
  }
  async shot(name) {
    const data = (await this.send('Page.captureScreenshot')).result?.data;
    if (data) fs.writeFileSync(path.join(seen, name), Buffer.from(data, 'base64'));
  }
  async key(key, code) {
    const press = {key, code: key, windowsVirtualKeyCode: code};
    await this.send('Input.dispatchKeyEvent', {type: 'rawKeyDown', ...press});
    if (key === 'Enter') await this.send('Input.dispatchKeyEvent', {type: 'char', text: '\r', ...press});
    await this.send('Input.dispatchKeyEvent', {type: 'keyUp', ...press});
  }
}

const targets = async () => {
  try { return await (await fetch(`http://127.0.0.1:${port}/json`)).json(); } catch { return []; }
};
async function find(test) {
  for (let i = 0; i < 120; i++, await sleep(500)) {
    const target = (await targets()).find(test);
    if (target) return new Page(target.webSocketDebuggerUrl);
  }
  throw Error('the window or the panel did not open');
}
async function until(page, expression, seconds) {
  for (let i = 0; i < seconds * 2; i++, await sleep(500)) if (await page.js(expression)) return;
}
const doc = `(document.getElementById('active-frame')?.contentDocument ?? document)`;
const box = `${doc}.querySelector('textarea, [contenteditable="true"]')`, text = `${doc}.body.innerText`;
// The messages of this window's conversation, as Kilo records them: the first one of this project since the window opened.
let talk;
function messages() {
  talk ??= record.prepare('select id from session where directory = ? and parent_id is null and time_created >= ? '
    + 'order by time_created').get(fs.realpathSync(project), began);
  return talk ? record.prepare('select data from message where session_id = ? order by time_created, id').all(talk.id)
    .map(row => JSON.parse(row.data)) : [];
}
const say = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
let failed = false, mine = false;
try {
  const main = await find(t => t.type === 'page' && t.url.includes('workbench'));
  if (execFileSync('/usr/sbin/lsof', ['-t', `-iTCP:${port}`, '-sTCP:LISTEN']).toString().trim() !== `${app.pid}`)
    throw Error('another program answers on the port, so nothing is typed');
  mine = true;
  const icon = `[...document.querySelectorAll('.activitybar a.action-label')].find(a => /kilo/i.test(a.ariaLabel ?? ''))`;
  await until(main, `!!${icon}`, 30);
  await sleep(1500);
  const [x, y] = await main.js(`(r => [r.x + r.width / 2, r.y + r.height / 2])(${icon}.getBoundingClientRect())`);
  for (const type of ['mousePressed', 'mouseReleased'])
    await main.send('Input.dispatchMouseEvent', {type, x, y, button: 'left', clickCount: 1});
  const view = await find(t => t.url.startsWith('vscode-webview://') && /kilocode/i.test(t.url));
  await until(view, `!!${box}`, 60);
  // The first start asks how you want to work.
  const choice = `[...${doc}.querySelectorAll('*')].filter(e => /^HIGH AUTONOMY/i.test(e.innerText?.trim() ?? '')).pop()`;
  await until(view, `!!${choice}`, 10);
  await view.js(`${choice}?.click()`);
  const chosen = `${text}.split('\\n').slice(-6).join(' | ')`;
  const wanted = async () => {
    await until(view, `${shown}.test(${chosen})`, 25);
    const line = await view.js(chosen) ?? '';
    say('model:', line);
    if (!shown.test(line)) throw Error('the wanted model is not chosen, so nothing more is sent');
  };
  await wanted();
  await main.shot('panel.png');
  for (const [i, prompt] of (process.env.LOOK ? [] : prompts).entries()) {
    if (i) await wanted();
    await view.js(`${box}.focus()`);
    await view.send('Input.insertText', {text: prompt});
    await sleep(1200);
    await main.shot(`${i + 1}-typed.png`);
    await view.key('Escape', 27);  // the menu of skills
    await sleep(300);
    await view.js(`${box}.focus()`);
    await view.key('Enter', 13);
    say('sent', JSON.stringify(prompt).slice(0, 80));
    let end;
    for (let s = 0; s < 900 && !end; s += 3) {
      await sleep(3000);
      const all = messages(), last = all.at(-1);
      if (all.filter(m => m.role === 'user').length > i && last.role === 'assistant' && last.time?.completed
          && last.finish !== 'tool-calls') end = last.error ? `error ${last.error.name}` : last.finish ?? 'no finish';
    }
    await sleep(1500);
    fs.writeFileSync(path.join(seen, `${i + 1}-answer.txt`), await view.js(text) ?? '');
    await main.shot(`${i + 1}-answer.png`);
    const used = [...new Set(messages().filter(m => m.role === 'assistant').map(m => `${m.providerID}/${m.modelID}`))];
    say('ended:', end ?? 'not within 15 minutes', '| model:', used.join(', '));
    if (end !== 'stop') throw Error('the answer has no end, so it counts for nothing and nothing more is sent');
    if (used.join() !== `openai/${model}`) throw Error('another model answered, so nothing more is sent');
  }
} catch (error) {
  failed = true;
  say('stopped:', error.message);
} finally {
  try {
    const about = mine && await (await fetch(`http://127.0.0.1:${port}/json/version`)).json();
    if (mine) await Promise.race([new Page(about.webSocketDebuggerUrl).send('Browser.close'), sleep(4000)]);
  } catch { /* it is closed already */ }
  const open = () => app.exitCode === null && app.signalCode === null;
  for (const signal of [null, 'SIGTERM', 'SIGKILL']) {
    if (signal && open()) app.kill(signal);
    for (let i = 0; i < 20 && open(); i++) await sleep(500);
  }
  failed ||= open();
  say(open() ? `THE WINDOW IS STILL OPEN: process ${app.pid}` : 'window closed');
  process.exit(failed ? 1 : 0);
}
