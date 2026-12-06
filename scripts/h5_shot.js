// Mobile-emulated screenshots of the H5 bundle, taken through a headless Chrome that is started
// separately (Bash):
//   google-chrome --headless=new --remote-debugging-port=9333 --user-data-dir=/tmp/xj-chrome \
//     --no-first-run --hide-scrollbars about:blank
//
// usage (Node 22, nothing else needed):
//   node scripts/h5_shot.js <outDirName> name=url[@height] ...
//     url must be on http://127.0.0.1:8000..8009; @height sets the viewport height (default 844)
//     the picture is written to ~/.cache/xj-shots/<outDirName>/<name>.png at 390 px wide, 2x
//
// Why not `google-chrome --screenshot`: a plain --window-size run is clamped to a ~500 px window and
// lays the pages out wrongly (it hid a tab of a home floor and stretched the tab row).
const fs = require('fs');
const path = require('path');

const OUT_ROOT = '/home/bruceleeu/.cache/xj-shots';
const CDP = 'http://127.0.0.1:9333';
const URL_OK = /^http:\/\/127\.0\.0\.1:800[0-9]\/[!-~]*$/;
const NAME_OK = /^[a-z0-9_-]{1,60}$/;
const WIDTH = 390;
const STEP_MS = 30000;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// A picture is only ever written below OUT_ROOT; a path that would resolve elsewhere is refused.
function outFile(outDir, name) {
  const dir = path.resolve(OUT_ROOT, outDir);
  const file = path.resolve(dir, name + '.png');
  if (!(dir.startsWith(OUT_ROOT + path.sep) && file.startsWith(dir + path.sep))) {
    throw new Error('refused to write outside ' + OUT_ROOT);
  }
  return { dir, file };
}

function limited(promise, label) {
  return Promise.race([promise, new Promise((_r, rej) => setTimeout(() => rej(new Error(`${label} timed out after ${STEP_MS} ms`)), STEP_MS))]);
}

// One long-lived connection to the browser's page target: every step has a deadline, so a step that
// never answers fails loudly instead of hanging.
function connect(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    const pending = new Map();
    const listeners = [];
    let seq = 0;
    ws.onopen = () => resolve({
      send(method, params = {}) {
        const id = ++seq;
        const reply = new Promise((res, rej) => pending.set(id, { res, rej }));
        ws.send(JSON.stringify({ id, method, params }));
        return limited(reply, method);
      },
      on(fn) { listeners.push(fn); },
      off(fn) { const i = listeners.indexOf(fn); if (i >= 0) listeners.splice(i, 1); },
      close() { ws.close(); },
    });
    ws.onerror = () => reject(new Error('cannot reach Chrome on ' + CDP + ' (start it with --remote-debugging-port=9333)'));
    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && pending.has(msg.id)) {
        const p = pending.get(msg.id);
        pending.delete(msg.id);
        if (msg.error) p.rej(new Error(msg.error.message)); else p.res(msg.result);
      } else if (msg.method) {
        for (const fn of listeners) fn(msg);
      }
    };
  });
}

async function shot(page, outDir, name, url, height) {
  const { dir, file } = outFile(outDir, name);
  const problems = new Set();
  const debug = process.env.H5_SHOT_DEBUG ? (label) => console.log(`    .. ${name} ${label} at ${Date.now() - t0} ms`) : () => {};
  const t0 = Date.now();
  let inFlight = 0;
  let loaded = false;
  const onEvent = (msg) => {
    const p = msg.params;
    if (msg.method === 'Network.requestWillBeSent' && !p.request.url.startsWith('data:')) {
      inFlight += 1;
    } else if (msg.method === 'Network.loadingFinished' || msg.method === 'Network.loadingFailed') {
      inFlight = Math.max(0, inFlight - 1);
    } else if (msg.method === 'Page.loadEventFired') {
      loaded = true;
    } else if (msg.method === 'Runtime.exceptionThrown') {
      const d = p.exceptionDetails;
      problems.add('exception: ' + String((d.exception && d.exception.description) || d.text).split('\n')[0].slice(0, 160));
    } else if (msg.method === 'Runtime.consoleAPICalled' && p.type === 'error') {
      problems.add('console.error: ' + p.args.map((a) => (a.value !== undefined ? String(a.value) : (a.description || a.type))).join(' ').slice(0, 160));
    } else if (msg.method === 'Log.entryAdded' && p.entry.level === 'error') {
      problems.add('log: ' + String(p.entry.text || '').slice(0, 110) + ' ' + String(p.entry.url || '').slice(-50));
    }
  };
  page.on(onEvent);
  await page.send('Page.bringToFront');
  await page.send('Emulation.setDeviceMetricsOverride', { width: WIDTH, height, deviceScaleFactor: 2, mobile: true });
  // through about:blank, so every page is a fresh document load with its own load event
  await page.send('Page.navigate', { url: 'about:blank' });
  await sleep(300);
  await page.send('Page.navigate', { url });
  debug('navigated');
  // wait for the load event and then until the page's own requests have been silent for 1.2 s (bounded)
  let quiet = 0;
  for (let i = 0; i < 75 && quiet < 3; i += 1) {
    await sleep(400);
    quiet = loaded && inFlight === 0 ? quiet + 1 : 0;
  }
  debug(`settled (loaded ${loaded}, open ${inFlight})`);
  await sleep(800);
  const state = await page.send('Runtime.evaluate', {
    expression: 'JSON.stringify({ready: document.readyState, route: location.hash.slice(0, 60), height: document.documentElement.scrollHeight})',
    returnByValue: true,
  });
  debug('evaluated');
  const png = await page.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  debug('captured');
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(file, Buffer.from(png.data, 'base64'));
  console.log(`${name}: ${state.result.value}${loaded ? '' : '  [load event not seen]'}${inFlight ? `  [${inFlight} request(s) still open]` : ''}  -> ${file}`);
  for (const p of problems) console.log('    ! ' + p);
  page.off(onEvent);
}

(async () => {
  const outDir = process.argv[2];
  if (!outDir || !NAME_OK.test(outDir)) {
    console.log('usage: node scripts/h5_shot.js <outDirName> name=url[@height] ...');
    process.exit(2);
  }
  const jobs = [];
  for (const arg of process.argv.slice(3)) {
    const eq = arg.indexOf('=');
    const name = arg.slice(0, eq);
    let url = arg.slice(eq + 1);
    let height = 844;
    const at = url.indexOf('@');
    if (at > 0) {
      height = Number(url.slice(at + 1));
      url = url.slice(0, at);
    }
    if (!NAME_OK.test(name) || !URL_OK.test(url) || !(200 <= height && height <= 6000)) {
      console.log(`refused ${arg}`);
      process.exit(2);
    }
    jobs.push([name, url, height]);
  }
  const targets = await (await fetch(CDP + '/json/list')).json();
  const target = targets.find((t) => t.type === 'page');
  if (!target) {
    console.log('Chrome has no page target');
    process.exit(1);
  }
  const page = await connect(target.webSocketDebuggerUrl);
  await page.send('Page.enable');
  await page.send('Runtime.enable');
  await page.send('Log.enable');
  await page.send('Network.enable');
  await page.send('Emulation.setTouchEmulationEnabled', { enabled: true });
  for (const [name, url, height] of jobs) {
    await shot(page, outDir, name, url, height);
  }
  page.close();
})().catch((e) => {
  console.error(String(e && e.message ? e.message : e));
  process.exit(1);
});
