// Links to a heading or a code line (#id): where they land, that a reload keeps the
// reader's place, and that a page shown in a frame moves only itself.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { chromium } = require(process.env.NOTEY_PLAYWRIGHT || 'playwright');

const theme = path.resolve(__dirname, '..');
const work = fs.mkdtempSync(path.join(os.tmpdir(), 'notey-fragment-'));
const output = path.join(work, 'public');
const origin = 'https://notey.test';
// Another site that shows the article in a frame, as the preview of an editor does.
// Its body hides the scrollbar, but the page is longer than the window.
const editor = 'https://editor.test';
const article = origin + '/article/';
const ids = ['first', 'in-tab', 'tab-code-6', 'in-details', 'code-6', 'last'];
const text = (name, count) => Array.from({ length: count }, (_, i) => name + ' ' + i + ': Enough article content to exercise page scrolling.').join('\n\n');
const code = anchors => '```text {linenos=table,anchorlinenos=true,lineanchors=' + anchors + '}\n' + Array.from({ length: 12 }, (_, i) => 'line ' + (i + 1) + ' long'.repeat(60)).join('\n') + '\n```';
const body = [
  ids.map(id => '[' + id + '](#' + id + ')').join(' '),
  text('Intro', 14), '## First', text('First', 14),
  '{{< tab title="A" >}}\n' + text('A', 4) + '\n{{< /tab >}}',
  '{{< tab title="B" >}}\n' + text('B', 4) + '\n\n### In tab\n\n' + text('Tab', 4) + '\n\n' + code('tab-code') + '\n{{< /tab >}}',
  '{{< details summary="More" >}}\n' + text('D', 6) + '\n\n### In details\n\n' + text('Details', 4) + '\n{{< /details >}}',
  code('code'),
  text('Middle', 14),
  // A table wider than the page, with a footnote in its last column.
  '| ' + Array.from({ length: 14 }, (_, i) => 'Column number ' + i).join(' | ') + ' |\n|' + ' --- |'.repeat(14) + '\n| ' + 'cell | '.repeat(13) + 'note[^1] |',
  '## Last', text('Last', 40), '[^1]: The note.'
].join('\n\n');
fs.mkdirSync(path.join(work, 'content'), { recursive: true });
fs.writeFileSync(path.join(work, 'content', 'article.md'), '---\ntitle: Article\n---\n' + body + '\n');
fs.writeFileSync(path.join(work, 'hugo.json'), JSON.stringify({
  baseURL: origin + '/', title: 'Fragments', theme: path.basename(theme), themesDir: path.dirname(theme),
  params: { fonts: { google: false } }, markup: { highlight: { noClasses: false } }
}));
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml' };
const frame = '<!doctype html><body style="margin:0;height:3000px;overflow:hidden"><div style="height:120px">Editor</div>'
  + '<iframe src="' + article + '#last" style="width:900px;height:500px;border:0"></iframe></body>';

// How far the target is from the place its scroll-margin asks for, beneath the header.
const place = id => {
  const target = document.getElementById(id);
  const margin = parseFloat(getComputedStyle(target).scrollMarginTop) || 0;
  return { visible: !!target.getClientRects().length, margin, off: Math.abs(target.getBoundingClientRect().top - margin) };
};
const settle = view => view.evaluate(async () => {
  await document.fonts.ready;
  if (document.readyState !== 'complete') await new Promise(resolve => addEventListener('load', resolve, { once: true }));
  // Revealing a hash runs on requestAnimationFrame, also after the load event.
  for (let i = 0; i < 6; i++) await new Promise(resolve => requestAnimationFrame(resolve));
});
async function follow(view, id) {
  await view.evaluate(id => document.querySelector('.prose a[href="#' + id + '"]').click(), id);
  await settle(view);
  const state = await view.evaluate(place, id);
  assert(state.visible, '#' + id + ' is shown');
  assert(state.margin > 0, '#' + id + ' has a scroll-margin');
  assert(state.off <= 1, '#' + id + ' lands beneath the header ' + JSON.stringify(state));
}

(async () => {
  let browser;
  try {
    execFileSync(process.env.NOTEY_HUGO || 'hugo', ['--source', work, '--cacheDir', path.join(work, 'cache'), '--minify', '--panicOnWarning'], { stdio: 'pipe' });
    browser = await chromium.launch(process.env.NOTEY_BROWSER ? { executablePath: process.env.NOTEY_BROWSER } : {});
    const context = await browser.newContext({ viewport: { width: 1000, height: 700 }, reducedMotion: 'reduce' });
    const errors = [], missing = [];
    await context.route('**/*', route => {
      const url = new URL(route.request().url());
      if (url.origin === editor) return route.fulfill({ body: frame, contentType: 'text/html' });
      let file = path.join(output, decodeURIComponent(url.pathname));
      if (url.pathname.endsWith('/')) file = path.join(file, 'index.html');
      if (url.origin !== origin || !fs.existsSync(file)) { missing.push(url.href); return route.abort(); }
      return route.fulfill({ path: file, contentType: mime[path.extname(file)] || 'application/octet-stream' });
    });
    const page = await context.newPage();
    page.on('pageerror', error => errors.push(error.message));

    await page.goto(article);
    await settle(page);
    for (const id of ids) await follow(page, id);
    // A line in a code block the reader has scrolled sideways, in a tab closed since:
    // the tab opens and the start of the line comes into view.
    const lineStart = () => page.evaluate(() => {
      const line = document.getElementById('tab-code-6');
      return line.getBoundingClientRect().left - line.closest('.highlight').getBoundingClientRect().left;
    });
    await page.evaluate(() => { document.getElementById('tab-code-6').closest('.highlight').scrollLeft = 300; });
    assert(await lineStart() < -1, 'The code block is scrolled sideways');
    await page.evaluate(() => document.querySelector('.tabs-bar button').click());
    await follow(page, 'tab-code-6');
    assert(await lineStart() > -1, 'The start of the line is shown');

    // A target in a table that is wider than the page (the way back from a footnote):
    // the table scrolls sideways until the target is in view.
    const inTable = () => page.evaluate(() => {
      const mark = document.getElementById('fnref:1').getBoundingClientRect();
      const box = document.getElementById('fnref:1').closest('.table-wrap').getBoundingClientRect();
      return mark.left >= box.left && mark.right <= box.right;
    });
    assert(!(await inTable()), 'The table is wider than the page');
    await page.evaluate(() => document.querySelector('.prose a.footnote-backref').click());
    await settle(page);
    assert(await inTable(), 'The target in the wide table is in view');

    // A reload (F5, or the live reload while writing) must not pull the reader back to
    // the heading, and must open again what the link had opened. The exact offset is the
    // browser's: it may shift a little when tabs and details above the reader change.
    for (const id of ['first', 'in-tab', 'in-details']) {
      await page.goto('about:blank');
      await page.goto(article + '#' + id);
      await settle(page);
      await page.evaluate(() => scrollBy(0, 2000));
      await settle(page);
      for (let i = 0; i < 3; i++) {
        await page.reload();
        await settle(page);
        const state = await page.evaluate(place, id);
        assert(state.off > 1000, 'Reload ' + (i + 1) + ' does not go back to #' + id + ' ' + JSON.stringify(state));
        assert(state.visible, 'Reload keeps #' + id + ' open');
      }
      // Links still work on a page that was reloaded: the one in the address bar, and
      // one to a heading in a tab that is hidden again.
      await follow(page, id);
      await page.evaluate(() => document.querySelector('.tabs-bar button').click());
      for (const next of ids) await follow(page, next);
    }

    // In a frame, only the framed page moves.
    await page.goto(editor + '/');
    const inner = page.frames().find(item => item.url().startsWith(article));
    assert(inner, 'The article is shown in the frame');
    await settle(inner);
    assert.equal(await page.evaluate(() => scrollY), 0, 'Opening #last in a frame leaves the page around it alone');
    for (const id of ids) {
      await follow(inner, id);
      assert.equal(await page.evaluate(() => scrollY), 0, 'Following #' + id + ' in a frame leaves the page around it alone');
    }
    assert.deepEqual(errors, []);
    assert.deepEqual(missing, []);
    console.log('Fragment checks passed');
  } finally {
    if (browser) await browser.close();
    fs.rmSync(work, { recursive: true, force: true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
