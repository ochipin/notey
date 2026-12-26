// Checklists written in Markdown (- [x] / - [ ]): the marks, where they stand, and that
// they can be read on every background. Ordinary items keep the marks they had.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { chromium } = require(process.env.NOTEY_PLAYWRIGHT || 'playwright');

const theme = path.resolve(__dirname, '..');
const work = fs.mkdtempSync(path.join(os.tmpdir(), 'notey-tasklist-'));
const output = path.join(work, 'public');
const origin = 'https://notey.test';
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml' };
const check = '"\ue903"'; // icon-checkbox-on, the mark of the checklist shortcode

function write(name, front, body) {
  const file = path.join(work, 'content', name);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, '---\n' + front + '\n---\n' + body + '\n');
}
const tasks = '- [x] Done\n- [ ] Open\n- Plain';
const inside = name => '{{< ' + name + ' >}}\n' + tasks + '\n{{< /' + name + ' >}}';
write('article.md', 'title: Article', [
  '- [x] Done ' + 'with a text that is long enough to wrap '.repeat(6) + '\n- [ ] Open with `code`\n  - [x] Done\n  - [ ] Open\n  - Plain\n- Plain',
  'Loose:', '- [x] Done\n\n- [ ] Open\n\n  A second paragraph.\n\n- Plain',
  'Numbered:', '1. [x] Done\n2. [ ] Open',
  'Ordinary:', '- Plain\n- Plain',
  ...['info', 'tips', 'warning', 'danger', 'checklist'].map(inside)
].join('\n\n'));
write('_index.md', 'title: Home', '{{< news section="/news" >}}');
write('news/_index.md', 'title: News\nlayout: news', '');
write('news/first.md', 'title: First\ndate: 2026-01-02', tasks + '\n\n' + inside('checklist') + '\n\n<!--more-->\n\nMore');
fs.writeFileSync(path.join(work, 'hugo.json'), JSON.stringify({
  baseURL: origin + '/', title: 'Checklists', theme: path.basename(theme), themesDir: path.dirname(theme),
  params: { fonts: { google: false } }
}));

// What a reader sees of every item: its mark, the lines of its text, and their contrast.
const read = () => {
  const paint = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  // The colors of the theme are written in oklch: let the browser turn them into sRGB.
  const luminance = (color, opacity, background) => {
    paint.globalAlpha = 1; paint.fillStyle = background; paint.fillRect(0, 0, 1, 1);
    paint.globalAlpha = opacity; paint.fillStyle = color; paint.fillRect(0, 0, 1, 1);
    const [r, g, b] = [...paint.getImageData(0, 0, 1, 1).data].map(v => v / 255 <= 0.04045 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4);
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const contrast = (color, opacity, background) => {
    const [dark, light] = [luminance(color, opacity, background), luminance(background, 1, background)].sort((a, b) => a - b);
    return (light + 0.05) / (dark + 0.05);
  };
  const word = li => (li.textContent.trim().match(/^(Done|Open|Plain)/) || [])[0];
  const items = [...document.querySelectorAll('.prose li')].filter(word);
  const lists = [...new Set(items.map(li => li.parentElement))];
  return items.map(li => {
    const holder = li.querySelector(':scope > p:first-child') || li;
    const input = holder.querySelector(':scope > input[type="checkbox"]');
    const range = document.createRange();
    range.selectNodeContents([...holder.childNodes].find(node => node.nodeType === 3 && node.data.trim()));
    const lines = [...range.getClientRects()].map(line => ({ left: line.left, middle: line.top + line.height / 2 }));
    const bullet = getComputedStyle(li, '::before'), mark = input ? getComputedStyle(input, '::before') : bullet;
    const box = input && input.getBoundingClientRect();
    let surface = li;
    while (getComputedStyle(surface).backgroundColor === 'rgba(0, 0, 0, 0)') surface = surface.parentElement;
    const background = getComputedStyle(surface).backgroundColor;
    return {
      word: word(li), list: lists.indexOf(li.parentElement), numbered: li.parentElement.tagName === 'OL',
      part: li.parentElement.parentElement.className === 'checklist', input: input && { checked: input.checked, disabled: input.disabled },
      bullet: bullet.content, mark: mark.content, ring: mark.borderTopStyle === 'solid' && mark.borderTopLeftRadius === '50%',
      box: box && { left: box.left, right: box.right, middle: box.top + box.height / 2 }, lines,
      edge: li.parentElement.getBoundingClientRect().left,
      markContrast: contrast(mark.color, Number(mark.opacity), background), textContrast: contrast(getComputedStyle(li).color, 1, background)
    };
  });
};

function verify(items, expected) {
  const count = word => items.filter(item => item.word === word).length;
  assert.deepEqual({ done: count('Done'), open: count('Open'), plain: count('Plain') }, expected);
  for (const item of items) {
    const about = ' ' + JSON.stringify(item);
    const first = items.find(other => other.list === item.list).lines[0].left;
    for (const line of item.lines) assert(Math.abs(line.left - first) <= 1, 'The texts of a list line up' + about);
    assert(item.textContrast >= 4.5, 'The text can be read' + about);
    if (item.word === 'Plain') {
      assert.equal(item.input, null);
      assert.equal(item.bullet, item.part ? check : '""', 'An ordinary item keeps its mark' + about);
      continue;
    }
    const done = item.word === 'Done';
    assert.deepEqual(item.input, { checked: done, disabled: true }, 'Hugo writes a box that readers cannot change' + about);
    assert.equal(item.mark, done ? check : '""', 'The mark' + about);
    assert.equal(item.ring, !done, 'An empty circle for an open item, and only there' + about);
    assert(item.markContrast >= 3, 'The mark can be seen' + about);
    if (!item.numbered) {
      assert.equal(item.bullet, 'none', 'The mark stands in place of the bullet' + about);
      assert(Math.abs(item.box.left - item.edge) <= 1, 'The marks start at the edge of the list' + about);
    }
    assert(item.box.right + 2 <= item.lines[0].left + (item.numbered ? 3 : 0), 'The mark does not touch the text' + about);
    assert(Math.abs(item.box.middle - item.lines[0].middle) <= 4, 'The mark is beside the first line' + about);
  }
}

(async () => {
  let browser;
  try {
    execFileSync(process.env.NOTEY_HUGO || 'hugo', ['--source', work, '--cacheDir', path.join(work, 'cache'), '--minify', '--panicOnWarning'], { stdio: 'pipe' });
    browser = await chromium.launch(process.env.NOTEY_BROWSER ? { executablePath: process.env.NOTEY_BROWSER } : {});
    for (const colorScheme of ['light', 'dark']) {
      const context = await browser.newContext({ viewport: { width: 1000, height: 900 }, reducedMotion: 'reduce', colorScheme });
      const errors = [], missing = [];
      await context.route('**/*', route => {
        const url = new URL(route.request().url());
        let file = path.join(output, decodeURIComponent(url.pathname));
        if (url.pathname.endsWith('/')) file = path.join(file, 'index.html');
        if (url.origin !== origin || !fs.existsSync(file)) { missing.push(url.href); return route.abort(); }
        return route.fulfill({ path: file, contentType: mime[path.extname(file)] || 'application/octet-stream' });
      });
      const page = await context.newPage();
      page.on('pageerror', error => errors.push(error.message));
      for (const [address, expected] of [['/article/', { done: 9, open: 9, plain: 10 }], ['/', { done: 2, open: 2, plain: 2 }]]) {
        await page.goto(origin + address);
        await page.evaluate(() => document.fonts.ready);
        assert.equal(await page.locator('html').getAttribute('data-theme'), colorScheme);
        const items = await page.evaluate(read);
        verify(items, expected);
        if (address === '/article/') assert(items[0].lines.length > 1, 'The first text wraps');
      }
      assert.deepEqual(errors, []);
      assert.deepEqual(missing, []);
      await context.close();
    }
    console.log('Checklist checks passed');
  } finally {
    if (browser) await browser.close();
    fs.rmSync(work, { recursive: true, force: true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
