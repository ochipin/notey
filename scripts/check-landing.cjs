// A page that uses the whole width ("layout: landing"), with groups of large
// cards: the heading of a group as a colored band (section variant="band"),
// and a button at the bottom right of every card (card button="…").
//
// check-landing.py reads the generated HTML. This check builds a small site
// and looks at it in a browser, in the light and the dark theme:
//
//   - the page has no sidebar and no table of contents and uses the width of
//     the home page; an ordinary page beside it keeps its sidebar;
//   - the breadcrumbs stand between the header and the text, start where the
//     text starts, and look as on an ordinary page; a click on one of them
//     opens that page. On a page that starts with the hero they stand above
//     the hero. The home page has none (2026-12-30; until then such a page
//     had none either). On every page their words can be read on the page
//     behind them (4.5:1 or more; until 2026-12-30 the links stood at 4.2:1
//     in the light theme), and the page itself stands out from the links;
//   - the icon, the heading and the link of a band stand on one line, the link
//     at the right end, and the band is painted in another color than the page;
//   - the cards of a row are equally high, and their buttons stand at the
//     bottom right, level with each other, however much text a card has;
//   - the icon of such a card stands at the left of its title and its text;
//   - a card with a button is no link as a whole: only a click on the button
//     opens the page, a click on the title, the text or the edge of the card
//     does nothing; a link in the text and the link of the band open their own
//     pages; the Tab key stops at the links and at the buttons;
//   - the words of the button, the heading of the band and the labels can be
//     read on what is painted behind them;
//   - on a narrow screen the cards stand below each other, nothing is wider
//     than the screen, and the menu button opens the list of the site.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { chromium } = require(process.env.NOTEY_PLAYWRIGHT || 'playwright');

const theme = path.resolve(__dirname, '..');
const work = fs.mkdtempSync(path.join(os.tmpdir(), 'notey-landing-'));
const output = path.join(work, 'public');
const origin = 'https://notey.test';
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff': 'font/woff', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json' };

function write(name, front, body) {
  const file = path.join(work, 'content', name);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, '---\n' + front + '\n---\n' + body + '\n');
}
const card = (args, text) => '{{< card' + args + ' >}}\n' + text + '\n{{< /card >}}';
write('menu.md', 'title: Menu\nlayout: landing', [
  '# Procedures',
  '',
  'Choose what you want to do.',
  '',
  '{{< section title="Accounts" icon="user" variant="band" >}}',
  '{{< card-grid >}}',
  // The first card has the most text: the others must still keep their buttons at the bottom.
  card(' title="New account" icon="user-add" href="/target/" button="Apply"', 'Text of long.\n\n{{< badge "For newcomers" >}} {{< badge text="Open" kind="new" >}}\n\n[Inner of long](/inner/)\n\nOne more line of text.'),
  card(' title="Renewal" icon="calendar" href="/target/" button="Apply"', 'Text of short.'),
  card(' href="/target/" button="Apply"', 'Text of bare.'),
  '{{< /card-grid >}}',
  '{{< /section >}}',
  '',
  '{{< section title="Storage" icon="database" variant="band" more="/more/" moreText="See the limits" >}}',
  '{{< card-grid >}}',
  card(' title="Quota" icon="database" href="/target/" button="Apply"', 'Text of quota.\n\n{{< badge "For members" >}}'),
  card(' title="No icon" href="/target/" button="Apply"', 'Text of no-icon.'),
  '{{< /card-grid >}}',
  '{{< /section >}}',
  '',
  '{{< card-grid variant="feature" >}}',
  card(' title="Feature" icon="tips" href="/target/" button="Open"', 'Text of feature.\n\nA second paragraph.'),
  card(' title="Feature short" href="/target/" button="Open"', 'Text of feature-short.'),
  '{{< /card-grid >}}'
].join('\n'));
write('_index.md', 'title: Home', 'Home.');
write('target.md', 'title: Target', 'Target.');
write('inner.md', 'title: Inner', 'Inner.');
write('more.md', 'title: More', 'More.');
write('docs/_index.md', 'title: Docs', '');
write('docs/one.md', 'title: One', '## Part\n\nOne.');
// A page with the layout in a folder, which starts with the hero.
write('docs/gate.md', 'title: Gate\nlayout: landing', '{{< hero >}}\n{{< actions >}}\n{{< button href="/target/" primary=true >}}Start{{< /button >}}\n{{< /actions >}}\n{{< /hero >}}\n\nText of gate.');
fs.writeFileSync(path.join(work, 'hugo.json'), JSON.stringify({
  baseURL: origin + '/', title: 'Landing', theme: path.basename(theme), themesDir: path.dirname(theme),
  params: { fonts: { google: false } }
}));

// What a reader sees of the page.
const read = () => {
  const paint = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  // The colors of the theme are written in oklch: let the browser paint them.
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
  const contrast = element => {
    const background = behind(element);
    const [dark, light] = [luminance(over(getComputedStyle(element).color, background)), luminance(background)].sort((a, b) => a - b);
    return +((light + 0.05) / (dark + 0.05)).toFixed(2);
  };
  const box = element => { const r = element.getBoundingClientRect(); return { left: r.left, right: r.right, top: r.top, bottom: r.bottom, width: r.width, height: r.height, middle: r.top + r.height / 2 }; };
  const center = element => { const r = element.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
  // On a narrow screen the sidebar is the drawer: it is there, hidden until the menu button opens it.
  const shown = element => !!element && getComputedStyle(element).display !== 'none' && getComputedStyle(element).visibility !== 'hidden' && element.getClientRects().length > 0;
  const content = document.querySelector('.lp-content') || document.querySelector('.prose');
  const crumbs = document.querySelector('.crumbs'), hero = document.querySelector('.lp-hero');
  return {
    sidebar: shown(document.querySelector('#sidebar')), toc: shown(document.querySelector('.toc-col')),
    width: document.documentElement.clientWidth, overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    content: box(content), first: box(content.firstElementChild), header: box(document.querySelector('.hdr')), hero: hero ? box(hero) : null,
    crumbs: crumbs && shown(crumbs) ? {
      box: box(crumbs), inFrame: crumbs.parentElement.classList.contains('lp'),
      items: [...crumbs.querySelectorAll('li')].map(item => item.textContent.trim()),
      links: [...crumbs.querySelectorAll('a')].map(link => ({ href: link.getAttribute('href'), point: center(link), right: box(link).right })),
      contrast: Math.min(...[...crumbs.querySelectorAll('a, [aria-current]')].map(contrast)),
      linkColors: [...new Set([...crumbs.querySelectorAll('a')].map(link => getComputedStyle(link).color))],
      pageColor: getComputedStyle(crumbs.querySelector('[aria-current]')).color
    } : null,
    page: behind(document.body).join(','),
    bands: [...document.querySelectorAll('.lp-head--band')].map(band => {
      const icon = band.querySelector('.lp-head-icon'), title = band.querySelector('h2'), more = band.querySelector('.lp-head-more');
      return {
        box: box(band), color: behind(band).join(','), icon: box(icon), title: box(title), more: more ? box(more) : null,
        morePoint: more ? center(more) : null, padding: parseFloat(getComputedStyle(band).paddingRight),
        contrast: Math.min(contrast(title), contrast(icon), more ? contrast(more) : 99)
      };
    }),
    grids: [...document.querySelectorAll('.cards, .lp-features')].map(grid => ({
      // The columns that hold a card: a grid that fits its columns to the width also names the empty ones, as 0px.
      columns: getComputedStyle(grid).gridTemplateColumns.split(' ').filter(track => parseFloat(track) > 0).length,
      cards: [...grid.children].map(node => {
        const foot = node.querySelector('.card-foot'), button = node.querySelector('.card-btn');
        const icon = node.querySelector('.card-head > .icon'), title = node.querySelector('.card-title'), body = node.querySelector('.card-body, .lp-feature-body');
        const text = body.querySelector('p'), inner = body.querySelector('a');
        const style = getComputedStyle(node);
        return {
          name: (node.textContent.match(/Text of ([a-z-]+)/) || [])[1] || '', action: node.classList.contains('card--action') || node.classList.contains('lp-feature--action'),
          box: box(node), padding: [parseFloat(style.paddingRight), parseFloat(style.paddingBottom)], button: box(button),
          icon: icon ? box(icon) : null, title: title ? box(title) : null, body: box(body),
          buttonPoint: center(button), textPoint: [text.getBoundingClientRect().left + 4, center(text)[1]],
          textBottom: text.getBoundingClientRect().bottom,
          edgePoint: [node.getBoundingClientRect().left + 5, node.getBoundingClientRect().bottom - 5],
          innerPoint: inner ? center(inner) : null,
          titlePoint: node.querySelector('.card-title, h3') ? center(node.querySelector('.card-title, h3')) : null,
          cover: !!node.querySelector('.card-cover'), linked: node.classList.contains('card--link') || node.classList.contains('lp-feature--link'),
          color: behind(node).join(',') + ' / ' + style.borderTopColor, cursor: style.cursor,
          buttonTag: button.tagName, buttonFocusable: button.tabIndex >= 0, buttonHref: button.getAttribute('href'),
          contrast: Math.min(...[...body.querySelectorAll('.badge--default')].map(contrast), 99), buttonContrast: contrast(button),
          buttonColor: behind(button).join(',')
        };
      })
    }))
  };
};

const near = (a, b, about, tolerance = 1) => assert(Math.abs(a - b) <= tolerance, about + ': ' + a + ' and ' + b);

(async () => {
  let browser;
  try {
    execFileSync(process.env.NOTEY_HUGO || 'hugo', ['--source', work, '--cacheDir', path.join(work, 'cache'), '--minify', '--panicOnWarning'], { stdio: 'pipe' });
    browser = await chromium.launch(process.env.NOTEY_BROWSER ? { executablePath: process.env.NOTEY_BROWSER } : {});
    let checks = 0;
    for (const colorScheme of ['light', 'dark']) {
      // High enough to show the whole page: the places to click are read from the page as it stands.
      const context = await browser.newContext({ viewport: { width: 1280, height: 1500 }, reducedMotion: 'reduce', colorScheme });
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
      const open = async (address = '/menu/') => {
        await page.goto(origin + address);
        await page.evaluate(() => document.fonts.ready);
        assert.equal(await page.locator('html').getAttribute('data-theme'), colorScheme);
        return page.evaluate(read);
      };
      const clickTo = async point => {
        await page.mouse.click(...point);
        await page.waitForTimeout(250); // a click that opens a page starts loading it a moment later
        await page.waitForLoadState('load');
        return new URL(page.url()).pathname;
      };

      // The frame: the whole width, nothing beside the text. An ordinary page keeps its sidebar.
      let seen = await open();
      assert(!seen.sidebar && !seen.toc, 'No sidebar and no table of contents');
      assert.equal(seen.overflow, 0, 'Nothing is wider than the window');
      assert(seen.content.width > 1000, 'The text uses the width of the home page: ' + seen.content.width);
      const home = await open('/');
      near(home.content.width, seen.content.width, 'As wide as the home page');
      const article = await open('/docs/one/');
      assert(article.sidebar && article.content.width < seen.content.width, 'An ordinary page keeps its sidebar');
      checks += 5;

      // The breadcrumbs: between the header and the text, starting where the text starts. The home page has none.
      assert(seen.crumbs && seen.crumbs.inFrame, 'The page has its breadcrumbs');
      assert.deepEqual(seen.crumbs.items, ['Home', 'Menu']);
      assert(seen.crumbs.box.top > seen.header.bottom && seen.crumbs.box.bottom <= seen.first.top, 'The breadcrumbs stand between the header and the text ' + JSON.stringify([seen.header, seen.crumbs.box, seen.first]));
      assert(seen.first.top - seen.crumbs.box.bottom <= 32, 'The text starts close below the breadcrumbs: ' + (seen.first.top - seen.crumbs.box.bottom));
      near(seen.crumbs.box.left, seen.content.left, 'The breadcrumbs start where the text starts');
      // The colors are those of the breadcrumbs of every page. Small text needs 4.5:1 against the page (until
      // 2026-12-30 the links stood at 4.2:1 in the light theme); the page itself stands out from the way to it.
      near(seen.crumbs.contrast, article.crumbs.contrast, 'The breadcrumbs look as on an ordinary page', 0.05);
      for (const [name, crumbs] of [['a page with the layout', seen.crumbs], ['an ordinary page', article.crumbs]]) {
        assert(crumbs.contrast >= 4.5, 'The breadcrumbs of ' + name + ' can be read: ' + crumbs.contrast);
        assert(crumbs.linkColors.length === 1 && crumbs.linkColors[0] !== crumbs.pageColor, 'The page stands out from the links in the breadcrumbs of ' + name + ': ' + JSON.stringify([crumbs.linkColors, crumbs.pageColor]));
      }
      assert.equal(home.crumbs, null, 'The home page has no breadcrumbs');
      assert(article.crumbs && !article.crumbs.inFrame, 'An ordinary page keeps its breadcrumbs where they were');
      // A page that starts with the hero: the breadcrumbs stand above it, and name the folder of the page.
      let gate = await open('/docs/gate/');
      assert.deepEqual(gate.crumbs.items, ['Home', 'Docs', 'Gate']);
      assert(gate.hero && gate.crumbs.box.top > gate.header.bottom && gate.crumbs.box.bottom <= gate.hero.top, 'The breadcrumbs stand above the hero ' + JSON.stringify([gate.header, gate.crumbs.box, gate.hero]));
      near(gate.crumbs.box.left, seen.crumbs.box.left, 'The breadcrumbs start at the same place on every such page');
      assert.deepEqual(gate.crumbs.links.map(link => link.href), ['/', '/docs/']);
      assert.equal(await clickTo(gate.crumbs.links[1].point), '/docs/', 'A click on a folder in the breadcrumbs opens it');
      gate = await open('/docs/gate/');
      assert.equal(await clickTo(gate.crumbs.links[0].point), '/', 'A click on the house in the breadcrumbs opens the home page');
      checks += 17;

      // The bands.
      seen = await open();
      assert.equal(seen.bands.length, 2);
      for (const band of seen.bands) {
        const about = ' ' + JSON.stringify(band);
        assert.notEqual(band.color, seen.page, 'The band is painted in a color of its own' + about);
        near(band.icon.middle, band.title.middle, 'The icon stands on the line of the heading', 2);
        assert(band.icon.right <= band.title.left && band.icon.left >= band.box.left, 'The icon stands before the heading' + about);
        assert(band.box.height < 60, 'The band is one line high' + about);
        assert(band.contrast >= 4.5, 'The band can be read' + about);
        checks += 5;
        if (band.more) {
          near(band.more.middle, band.title.middle, 'The link stands on the line of the heading', 2);
          near(band.more.right, band.box.right - band.padding, 'The link stands at the right end of the band');
          checks += 2;
        }
      }
      assert(seen.bands[1].more && !seen.bands[0].more);
      assert.equal(await clickTo(seen.bands[1].morePoint), '/more/', 'The link of the band opens its own page');
      checks += 2;

      // The cards.
      seen = await open();
      assert.deepEqual(seen.grids.map(grid => [grid.columns, grid.cards.map(item => item.name)]), [
        [3, ['long', 'short', 'bare']], [2, ['quota', 'no-icon']], [2, ['feature', 'feature-short']]
      ]);
      checks++;
      for (const grid of seen.grids) {
        const first = grid.cards[0];
        for (const item of grid.cards) {
          const about = ' ' + JSON.stringify(item);
          assert(item.action, 'A card with a button' + about);
          near(item.box.top, first.box.top, 'The cards of a row start on one line');
          near(item.box.height, first.box.height, 'The cards of a row are equally high');
          near(item.button.bottom, first.button.bottom, 'The buttons of a row are level');
          near(item.button.right, item.box.right - item.padding[0] - 1, 'The button stands at the right', 1.5);
          near(item.button.bottom, item.box.bottom - item.padding[1] - 1, 'The button stands at the bottom', 1.5);
          assert(item.button.top >= item.body.bottom, 'The button stands below the text' + about);
          assert.equal(item.buttonTag, 'A', 'The button is a link');
          assert.equal(item.buttonHref, '/target/', 'The button leads to the page' + about);
          assert(item.buttonFocusable, 'The Tab key stops at the button' + about);
          assert(!item.cover && !item.linked, 'The card is no link as a whole' + about);
          assert(item.contrast >= 4.5, 'The labels can be read' + about);
          // The button has the colors of the theme's buttons (.btn): bold words on the color of the site.
          assert(item.buttonContrast >= 4, 'The button can be read' + about);
          checks += 12;
          if (item.icon) {
            assert(item.icon.right <= item.title.left && item.icon.right <= item.body.left, 'The icon stands at the left of the title and the text' + about);
            near(item.title.left, item.body.left, 'The text starts below the title');
            assert(item.icon.height >= 26, 'The icon is large: ' + item.icon.height);
            checks += 3;
          }
        }
      }
      // The first card has more text than its neighbors: their buttons stand lower than their texts end.
      assert(seen.grids[0].cards[1].button.top - seen.grids[0].cards[1].textBottom > 40, 'A short card keeps its button at the bottom');
      checks++;

      // Clicks.
      const places = seen.grids.flatMap((grid, g) => grid.cards.map((item, c) => [g, c, item.name]));
      for (const [g, c, name] of places) {
        // Only the button opens the page: the title, the text and the edge of the card are no links.
        for (const point of ['buttonPoint', 'textPoint', 'edgePoint', 'titlePoint']) {
          seen = await open();
          if (!seen.grids[g].cards[c][point]) continue; // a card without a title
          assert.equal(await clickTo(seen.grids[g].cards[c][point]), point === 'buttonPoint' ? '/target/' : '/menu/', 'A click on the card (' + name + ', ' + point + ')');
          checks++;
        }
      }
      seen = await open();
      assert.equal(await clickTo(seen.grids[0].cards[0].innerPoint), '/inner/', 'A link in the text opens its own page');
      checks++;

      // The mouse over the card changes nothing (the card is no link); over the button, the button shows it.
      seen = await open();
      const still = seen.grids[0].cards[1];
      await page.mouse.move(...still.textPoint);
      await page.waitForTimeout(400); // the colors of the theme change over a moment
      let hovered = (await page.evaluate(read)).grids[0].cards[1];
      assert.equal(hovered.buttonColor, still.buttonColor, 'The button does not change with the mouse over the text of the card');
      assert.equal(hovered.color, still.color, 'The card does not change under the mouse');
      assert.notEqual(hovered.cursor, 'pointer', 'The card does not show the hand of a link');
      await page.mouse.move(...still.buttonPoint);
      await page.waitForTimeout(400);
      hovered = (await page.evaluate(read)).grids[0].cards[1];
      assert.notEqual(hovered.buttonColor, still.buttonColor, 'The button changes under the mouse');
      assert.equal(hovered.color, still.color, 'The card does not change with the mouse over its button');
      await page.mouse.move(0, 0);
      checks += 5;

      // Keyboard: the links and the buttons, in the order of the page. A button is named with the title of its card.
      const reached = [];
      for (let step = 0; step < 60; step++) {
        await page.keyboard.press('Tab');
        const now = await page.evaluate(() => {
          const element = document.activeElement;
          if (!element || !element.closest('.lp-content')) return null;
          return (element.getAttribute('aria-label') || element.textContent).trim();
        });
        if (now === null) { if (reached.length) break; continue; }
        reached.push(now);
      }
      // The first stop is the link that every heading of the text has (here the title, written as "# …").
      assert.deepEqual(reached, ['Link to this heading', 'Inner of long', 'Apply: New account', 'Apply: Renewal', 'Apply', 'See the limits', 'Apply: Quota', 'Apply: No icon', 'Open: Feature', 'Open: Feature short'], 'The order of the Tab key');
      checks++;

      // A narrow screen.
      await page.setViewportSize({ width: 400, height: 800 });
      seen = await open();
      assert.equal(seen.overflow, 0, 'Nothing is wider than a narrow screen');
      assert.deepEqual(seen.grids.map(grid => grid.columns), [1, 1, 1], 'The cards stand below each other');
      assert(!seen.sidebar, 'The list of the site is closed');
      for (const band of seen.bands) assert(band.box.right <= seen.width && (!band.more || band.more.right <= band.box.right), 'The band stays on the screen');
      assert(seen.crumbs && seen.crumbs.box.right <= seen.width && seen.crumbs.box.bottom <= seen.first.top, 'The breadcrumbs stay on the screen, above the text');
      near(seen.crumbs.box.left, seen.content.left, 'The breadcrumbs start where the text starts on a narrow screen');
      for (const item of seen.grids.flatMap(grid => grid.cards)) near(item.button.right, item.box.right - item.padding[0] - 1, 'The button stands at the right on a narrow screen', 1.5);
      await page.click('#menu-btn');
      await page.waitForTimeout(100);
      const drawer = await page.evaluate(() => {
        const sidebar = document.querySelector('#sidebar');
        const r = sidebar.getBoundingClientRect();
        return { open: document.body.classList.contains('nav-open'), visible: getComputedStyle(sidebar).visibility, left: r.left, links: [...sidebar.querySelectorAll('a')].map(a => a.textContent.trim()).filter(Boolean) };
      });
      assert(drawer.open && drawer.visible === 'visible' && drawer.left >= 0, 'The menu button opens the list of the site ' + JSON.stringify(drawer));
      assert(drawer.links.includes('Docs'), 'The list names the sections of the site ' + JSON.stringify(drawer.links));
      checks += 8;

      assert.deepEqual(errors, []);
      assert.deepEqual(missing, []);
      await context.close();
    }
    console.log('PASS landing: ' + checks + ' checks');
  } finally {
    if (browser) await browser.close();
    fs.rmSync(work, { recursive: true, force: true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
