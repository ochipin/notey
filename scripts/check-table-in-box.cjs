// Tables inside colored boxes: a note (> [!TIP] …), a quote, a card, and the dark
// panel of the latest news. The rows of a table are painted with the page
// background, so that the color of a note does not show through them; in the
// dark panel a table keeps the panel's colors. Every cell can be read.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { chromium } = require(process.env.NOTEY_PLAYWRIGHT || 'playwright');

const theme = path.resolve(__dirname, '..');
const work = fs.mkdtempSync(path.join(os.tmpdir(), 'notey-table-'));
const output = path.join(work, 'public');
const origin = 'https://notey.test';
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml' };

function write(name, front, body) {
  const file = path.join(work, 'content', name);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, '---\n' + front + '\n---\n' + body + '\n');
}
const table = '| Head | Second |\n|:--|:--|\n| Cell | `code` and [a link](/news/) |\n| Last | Row |';
const inside = (prefix, text) => text.split('\n').map(line => (prefix + line).trimEnd()).join('\n');
const notes = ['NOTE', 'TIP', 'IMPORTANT', 'WARNING', 'CAUTION'];
write('article.md', 'title: Article', [
  table,
  ...notes.map(name => '> [!' + name + ']\n> Text\n>\n' + inside('> ', table)),
  '> [!TIP]\n> Text\n>\n' + inside('>> ', 'Quoted\n\n' + table),
  inside('> ', 'Quoted\n\n' + table),
  '{{< card title="Card" >}}\n\n' + table + '\n\n{{< /card >}}'
].join('\n\n'));
write('_index.md', 'title: Home', '{{< news section="/news" >}}');
write('news/_index.md', 'title: News\nlayout: news', '');
write('news/first.md', 'title: First\ndate: 2026-01-02', table + '\n\n> [!NOTE]\n> Text\n>\n' + inside('> ', table) + '\n\n<!--more-->\n\nMore');
fs.writeFileSync(path.join(work, 'hugo.json'), JSON.stringify({
  baseURL: origin + '/', title: 'Tables', theme: path.basename(theme), themesDir: path.dirname(theme),
  params: { fonts: { google: false } }
}));

// What a reader sees of every table: where it stands, the color painted behind its
// cells, and the contrast of their texts.
const read = () => {
  const paint = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  // The colors of the theme are written in oklch, some of them translucent: let the
  // browser paint them over each other, from the page up to the element.
  const behind = element => {
    const layers = [];
    for (let node = element; node; node = node.parentElement) {
      const color = getComputedStyle(node).backgroundColor;
      if (color !== 'rgba(0, 0, 0, 0)') layers.unshift(color);
    }
    paint.globalAlpha = 1; paint.fillStyle = '#fff'; paint.fillRect(0, 0, 1, 1);
    for (const color of layers) { paint.fillStyle = color; paint.fillRect(0, 0, 1, 1); }
    return [...paint.getImageData(0, 0, 1, 1).data].slice(0, 3);
  };
  const over = (color, background) => {
    paint.globalAlpha = 1; paint.fillStyle = 'rgb(' + background.join(',') + ')'; paint.fillRect(0, 0, 1, 1);
    paint.fillStyle = color; paint.fillRect(0, 0, 1, 1);
    return [...paint.getImageData(0, 0, 1, 1).data].slice(0, 3);
  };
  const luminance = rgb => {
    const [r, g, b] = rgb.map(v => v / 255 <= 0.04045 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4);
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const contrast = (element) => {
    const background = behind(element);
    const [dark, light] = [luminance(over(getComputedStyle(element).color, background)), luminance(background)].sort((a, b) => a - b);
    return (light + 0.05) / (dark + 0.05);
  };
  const page = behind(document.body);
  return [...document.querySelectorAll('.table-wrap')].map(wrap => {
    const box = wrap.closest('.news-feature') ? 'feature' : wrap.closest('.note') ? 'note' : wrap.closest('.card') ? 'card' : wrap.closest('blockquote') ? 'quote' : 'page';
    const cell = wrap.querySelector('tbody td'), head = wrap.querySelector('th');
    const texts = [head, ...wrap.querySelectorAll('tbody td'), ...wrap.querySelectorAll('td code, td a')];
    return {
      box, kind: (wrap.closest('.note') || document.body).className,
      rows: behind(cell).join(','), around: behind(wrap.parentElement).join(','), page: page.join(','),
      contrast: Math.min(...texts.map(contrast)), weakest: texts.map(element => [element.tagName, contrast(element).toFixed(2)].join(' ')).join(', ')
    };
  });
};

function verify(tables, expected) {
  const count = box => tables.filter(item => item.box === box).length;
  assert.deepEqual({ page: count('page'), note: count('note'), quote: count('quote'), card: count('card'), feature: count('feature') }, expected);
  for (const item of tables) {
    const about = ' ' + JSON.stringify(item);
    assert(item.contrast >= 4.5, 'Every cell of a table can be read' + about);
    if (item.box === 'feature') {
      assert.notEqual(item.rows, item.page, 'In the dark panel a table keeps the colors of the panel' + about);
      continue;
    }
    assert.equal(item.rows, item.page, 'The rows of a table are painted with the page background' + about);
    if (item.box === 'note') assert.notEqual(item.rows, item.around, 'The color of the note does not show through the rows' + about);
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
      for (const [address, expected] of [
        ['/article/', { page: 1, note: notes.length + 1, quote: 1, card: 1, feature: 0 }],
        ['/', { page: 0, note: 0, quote: 0, card: 0, feature: 2 }]
      ]) {
        await page.goto(origin + address);
        await page.evaluate(() => document.fonts.ready);
        assert.equal(await page.locator('html').getAttribute('data-theme'), colorScheme);
        verify(await page.evaluate(read), expected);
      }
      assert.deepEqual(errors, []);
      assert.deepEqual(missing, []);
      await context.close();
    }
    console.log('Table checks passed');
  } finally {
    if (browser) await browser.close();
    fs.rmSync(work, { recursive: true, force: true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
