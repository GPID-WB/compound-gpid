// Kilo's real panel in VS Code, on a Mac: node kilo_panel.mjs <empty work folder> <toy project> "<message>" ...
// One separate window with an empty profile and Kilo alone, typed into through VS Code's own test port, and closed at
// the end. It uses Kilo's sign-in and the `openai` models alone. Pictures and answers go to <work folder>/seen.
// With LOOK=1 it opens the panel, reads the chosen model and sends nothing.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const [,, base, project, ...prompts] = process.argv;
const model = process.env.MODEL ?? 'gpt-6.3-astra', shown = new RegExp(model.replace(/^gpt-/, '').replace(/[-.]/g, '.'), 'i');
const port = 9300 + Math.floor(Math.random() * 500), sleep = ms => new Promise(r => setTimeout(r, ms));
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
const app = spawn('/Applications/Visual Studio Code.app/Contents/MacOS/Code',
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
    return new Promise(ok => { this.wait.set(id, ok); this.ws.send(JSON.stringify({id, method, params})); });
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
const say = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
let failed = false;
try {
  const main = await find(t => t.type === 'page' && t.url.includes('workbench'));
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
  await until(view, `${shown}.test(${chosen})`, 25);
  await main.shot('panel.png');
  const line = await view.js(chosen) ?? '';
  say('model:', line);
  if (!shown.test(line)) throw Error('the wanted model is not chosen, so nothing is sent');
  for (const [i, prompt] of (process.env.LOOK ? [] : prompts).entries()) {
    await view.js(`${box}.focus()`);
    await view.send('Input.insertText', {text: prompt});
    await sleep(1200);
    await main.shot(`${i + 1}-typed.png`);
    await view.key('Escape', 27);  // the menu of skills
    await sleep(300);
    await view.js(`${box}.focus()`);
    await view.key('Enter', 13);
    say('sent', JSON.stringify(prompt).slice(0, 80));
    let last = '', still = 0;
    for (let s = 0; s < 900 && still < 45; s += 3) {  // the panel says no end of a turn: 45 seconds with no change
      await sleep(3000);
      const now = await view.js(text) ?? '';
      still = now === last ? still + 3 : 0;
      last = now;
    }
    say('ended after', last.length, 'characters');
    fs.writeFileSync(path.join(seen, `${i + 1}-answer.txt`), last);
    await main.shot(`${i + 1}-answer.png`);
  }
} catch (error) {
  failed = true;
  say('stopped:', error.message);
} finally {
  try {
    const about = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json();
    await Promise.race([new Page(about.webSocketDebuggerUrl).send('Browser.close'), sleep(4000)]);
  } catch { /* it is closed already */ }
  for (let i = 0; i < 20 && app.exitCode === null; i++) await sleep(500);
  if (app.exitCode === null) app.kill();
  say('window closed');
  process.exit(failed ? 1 : 0);
}
