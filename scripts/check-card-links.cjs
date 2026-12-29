// A card that is a link (href) with another link in its text.
//
// Until 2026-12-28 such a card was an <a> around everything. A link inside a
// link is not valid HTML: the browser closed the card before the inner link and
// put the text of the card outside it, so one card looked like several boxes.
// Now the card stays an <article>; its title is the link, and the clickable area
// of that link is stretched over the whole card. This check builds a small site
// and looks at it in a browser:
//
//   - the generated HTML has no link inside a link;
//   - every card is one box and holds its own text and links;
//   - a click on the text of the card opens the page of the card, a click on
//     the inner link opens the page of that link;
//   - the same holds for the items of a list, their bullets, badges and headings
//     inside the card; a card with a button is no link as a whole, and only
//     its button opens the page;
//   - the card can be reached with the keyboard and shows where the focus is;
//   - a card without a title still has a link with a name;
//   - a card without href, and the cards of a section's list, are as before.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { chromium } = require(process.env.NOTEY_PLAYWRIGHT || 'playwright');

const theme = path.resolve(__dirname, '..');
const work = fs.mkdtempSync(path.join(os.tmpdir(), 'notey-card-links-'));
const output = path.join(work, 'public');
const origin = 'https://notey.test';
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml' };

function write(name, front, body) {
  const file = path.join(work, 'content', name);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, '---\n' + front + '\n---\n' + body + '\n');
}
const card = (args, text) => '{{< card' + args + ' >}}\n' + text + '\n{{< /card >}}';
write('article.md', 'title: Article', [
  '{{< card-grid >}}',
  card(' title="Linked" icon="book" href="/target/"', 'Text of linked.\n\n{{< badge text="New" kind="new" >}}\n\n[Inner of linked](/inner/)'),
  card(' title="Simple" href="/target/"', 'Text of simple.'),
  card(' title="Plain"', 'Text of plain with [inner of plain](/inner/).'),
  card(' href="/target/"', 'Text of bare with [inner of bare](/inner/).'),
  '{{< /card-grid >}}',
  '{{< card-grid variant="feature" >}}',
  card(' title="Feature" icon="tips" href="/target/"', 'Text of feature with [inner of feature](/inner/).'),
  card(' title="Feature plain"', 'Text of feature-plain.'),
  '{{< /card-grid >}}'
].join('\n'));
// Lists, headings and badges inside cards that are links. The items of a list are
// positioned (their bullets hang on them), so they used to lie above the link of
// the card: a click on an item did nothing, while a click on a paragraph of the
// same card opened its page (found 2026-12-29).
write('lists.md', 'title: Lists', [
  '{{< card-grid >}}',
  card(' title="Listed" icon="book" href="/target/"', 'Text of listed.\n\n- Item one\n- Item with [inner of listed](/inner/)\n- Item with {{< badge "Tag" >}}\n\n1. Step one\n2. Step two\n   - Nested item\n\n#### Heading of listed'),
  card(' title="Action" icon="book" href="/target/" button="Open"', '- Item of action\n- Item with [inner of action](/inner/)'),
  card(' href="/target/"', '- Item of bare\n- Item with [inner of bare](/inner/)'),
  card(' title="Unlinked"', '- Item of unlinked\n- Item with [inner of unlinked](/inner/)'),
  '{{< /card-grid >}}',
  '{{< card-grid variant="feature" >}}',
  card(' title="Feature list" href="/target/"', '- Item of feature\n- Item with [inner of feature](/inner/)'),
  '{{< /card-grid >}}'
].join('\n'));
write('_index.md', 'title: Home', 'Home.');
write('target.md', 'title: Target', 'Target.');
write('inner.md', 'title: Inner', 'Inner.');
write('docs/_index.md', 'title: Docs', '');
write('docs/one.md', 'title: One', 'One.');
fs.writeFileSync(path.join(work, 'hugo.json'), JSON.stringify({
  baseURL: origin + '/', title: 'Cards', theme: path.basename(theme), themesDir: path.dirname(theme),
  params: { fonts: { google: false } }
}));

// No <a> opens while another one is open.
function nested(html) {
  let open = 0;
  for (const tag of html.match(/<a[\s>]|<\/a>/g) || []) {
    if (tag === '</a>') open--;
    else if (++open > 1) return true;
  }
  return false;
}

// The cards of the page as a reader meets them.
const read = () => [...document.querySelectorAll('.cards > *, .lp-features > *')].map(box => {
  const cover = box.querySelector('.card-cover');
  const center = element => { const r = element.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
  const text = box.querySelector('.card-body p, .lp-feature-body p');
  const inner = box.querySelector('.card-body a, .lp-feature-body a');
  const at = (point, element) => { const hit = document.elementFromPoint(...point); return !!hit && (hit === element || element.contains(hit)); };
  return {
    tag: box.tagName, name: (box.textContent.match(/Text of ([a-z-]+)/) || [])[1] || '',
    link: !!cover, label: cover ? (cover.getAttribute('aria-label') || cover.textContent).trim() : '',
    textPoint: text ? center(text).map((v, i) => i ? v : text.getBoundingClientRect().left + 4) : null,
    innerPoint: inner ? center(inner) : null,
    innerOnTop: inner ? at(center(inner), inner) : null,
    innerInside: inner ? box.contains(inner) : null,
    innerHref: inner ? inner.getAttribute('href') : null
  };
});

// The points of the page with lists: where to click, and whether the click is on a link of its own.
const readLists = () => [...document.querySelectorAll('.cards > *, .lp-features > *')].flatMap(box => {
  const linked = !!box.querySelector('.card-cover');
  // a card with a button is no link as a whole: only its button opens the page
  const kind = linked ? '' : box.querySelector('a.card-btn') ? ' (button only)' : ' (no link)';
  const name = (box.querySelector('.card-title, h3') || box).textContent.trim().split('\n')[0].slice(0, 24) + kind;
  const points = [];
  for (const element of box.querySelectorAll('.card-title, :scope > h3, li, .badge, :is(.card-body, .lp-feature-body) :is(h2, h3, h4, h5), .card-btn')) {
    const r = element.getBoundingClientRect();
    const own = [...element.childNodes].filter(n => n.nodeType === 3).map(n => n.nodeValue.trim()).join(' ') || element.textContent.trim().split('\n')[0];
    points.push({ card: name, linked, what: element.tagName.toLowerCase() + ' "' + own.slice(0, 24) + '"', point: [r.left + 4, r.top + Math.min(r.height / 2, 11)], inner: false, button: element.classList.contains('card-btn') });
    // the bullet of an item hangs to the left of it
    if (element.tagName === 'LI' && element.parentElement.tagName === 'UL') points.push({ card: name, linked, what: 'the bullet of "' + own.slice(0, 24) + '"', point: [r.left - 11, r.top + Math.min(r.height / 2, 11)], inner: false });
  }
  for (const element of box.querySelectorAll(':is(.card-body, .lp-feature-body) a:not(.anchor-link)')) {
    const r = element.getBoundingClientRect();
    points.push({ card: name, linked, what: 'a "' + element.textContent.trim() + '"', point: [r.left + r.width / 2, r.top + r.height / 2], inner: true });
  }
  return points;
});

(async () => {
  let browser;
  try {
    execFileSync(process.env.NOTEY_HUGO || 'hugo', ['--source', work, '--cacheDir', path.join(work, 'cache'), '--panicOnWarning'], { stdio: 'pipe' });
    let checks = 0;
    for (const file of ['article/index.html', 'lists/index.html', 'docs/index.html', 'index.html']) {
      assert(!nested(fs.readFileSync(path.join(output, file), 'utf8')), 'No link inside a link: ' + file);
      checks++;
    }

    browser = await chromium.launch(process.env.NOTEY_BROWSER ? { executablePath: process.env.NOTEY_BROWSER } : {});
    const context = await browser.newContext({ viewport: { width: 1000, height: 900 }, reducedMotion: 'reduce' });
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
    const open = async () => { await page.goto(origin + '/article/'); await page.evaluate(() => document.fonts.ready); return page.evaluate(read); };
    const clickTo = async (point) => {
      await page.mouse.click(...point);
      await page.waitForTimeout(250); // a click that opens a page starts loading it a moment later
      await page.waitForLoadState('load');
      return new URL(page.url()).pathname;
    };

    let cards = await open();
    // One box for each card, in the order of the page: nothing has fallen out of a card.
    assert.deepEqual(cards.map(c => [c.tag, c.name, c.link]), [
      ['ARTICLE', 'linked', true], ['ARTICLE', 'simple', true], ['ARTICLE', 'plain', false], ['ARTICLE', 'bare', true],
      ['ARTICLE', 'feature', true], ['ARTICLE', 'feature-plain', false]
    ]);
    checks++;
    for (const item of cards) {
      const about = ' ' + JSON.stringify(item);
      if (item.innerPoint) {
        assert(item.innerInside, 'The inner link is inside its card' + about);
        assert(item.innerOnTop, 'The inner link is not covered by the link of the card' + about);
        assert.equal(item.innerHref, '/inner/', 'The inner link leads where it says' + about);
        checks += 3;
      }
      if (item.link) {
        assert(item.label, 'The link of the card has a name' + about);
        checks++;
      }
    }
    assert.equal(cards[0].label, 'Linked');
    assert.equal(cards[3].label, 'Text of bare with inner of bare .', 'A card without a title is named by its text');
    checks += 2;

    // Clicks: the text of a card opens the page of the card, the inner link its own page.
    for (let index = 0; index < cards.length; index++) {
      const item = cards[index], about = ' ' + JSON.stringify(item);
      assert.equal(await clickTo(item.textPoint), item.link ? '/target/' : '/article/', 'A click on the text of the card' + about);
      checks++;
      cards = await open();
      if (item.innerPoint) {
        assert.equal(await clickTo(cards[index].innerPoint), '/inner/', 'A click on the inner link' + about);
        checks++;
        cards = await open();
      }
    }

    // Keyboard: the card and its inner link are both reached, and the card shows the focus around itself.
    const reached = [];
    let ring = null;
    for (let step = 0; step < 60; step++) {
      await page.keyboard.press('Tab');
      const now = await page.evaluate(() => {
        const element = document.activeElement;
        if (!element || !element.closest('.cards, .lp-features')) return null;
        const cover = element.classList.contains('card-cover');
        const style = getComputedStyle(element, cover && !element.classList.contains('card-cover--bare') ? '::after' : null);
        return { text: (element.getAttribute('aria-label') || element.textContent).trim(), cover, outline: style.outlineStyle + ' ' + style.outlineWidth };
      });
      if (!now) { if (reached.length) break; continue; }
      reached.push(now.text);
      if (now.cover && ring === null) ring = now.outline;
    }
    assert.deepEqual(reached, [
      'Linked', 'Inner of linked', 'Simple', 'inner of plain', 'inner of bare', 'Text of bare with inner of bare .',
      'Feature', 'inner of feature'
    ], 'The order of the Tab key');
    assert.equal(ring, 'solid 2px', 'A card with the focus has an outline');
    checks += 2;

    // A section lists its pages as cards that are links: one link each, as before.
    await page.goto(origin + '/docs/');
    const listed = await page.evaluate(() => [...document.querySelectorAll('.card--link')].map(box => [box.tagName, box.getAttribute('href'), box.querySelectorAll('a').length]));
    assert.deepEqual(listed, [['A', '/docs/one/', 0]]);
    checks++;

    // Lists inside cards: a click on the title, an item, its bullet, a badge or a heading opens the
    // page of the card, a click on a link inside an item opens the page of that link. A card
    // with a button is no link as a whole: there only the button opens the page.
    const openLists = async () => { await page.goto(origin + '/lists/'); await page.evaluate(() => document.fonts.ready); return page.evaluate(readLists); };
    let points = await openLists();
    assert.deepEqual([...new Set(points.map(p => p.card))], ['Listed', 'Action (button only)', 'Item of bare', 'Unlinked (no link)', 'Feature list']);
    assert.equal(points.filter(p => p.inner).length, 5, 'One link inside an item in each card');
    assert(points.filter(p => !p.inner).length >= 25, 'The items, bullets, badge, heading and button are found: ' + points.length);
    checks += 3;
    for (let index = 0; index < points.length; index++) {
      const item = points[index];
      const want = item.inner ? '/inner/' : item.linked || item.button ? '/target/' : '/lists/';
      assert.equal(await clickTo(item.point), want, 'A click on ' + item.what + ' in the card "' + item.card + '"');
      checks++;
      points = await openLists();
    }

    assert.deepEqual(errors, []);
    assert.deepEqual(missing, []);
    await context.close();
    console.log('PASS card links: ' + checks + ' checks');
  } finally {
    if (browser) await browser.close();
    fs.rmSync(work, { recursive: true, force: true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
