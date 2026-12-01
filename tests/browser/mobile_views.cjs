/* Start serve_fixture.py, then run with Node and Playwright installed:
 * NODE_PATH=/path/to/node_modules node tests/browser/mobile_views.cjs
 * Uses an isolated Chrome profile. No production data or account required.
 *
 * Rewritten for the Nov 2026 redesign, which replaced the separate phone
 * templates with one responsive set: the same ids on every device, sortable
 * table headers instead of sort selects, and a globe tab that opens the
 * museum page on tap. The checks are the ones the old suite made.
 */
const assert = require('node:assert/strict');
const {chromium, devices} = require('playwright');

(async () => {
    const browser = await chromium.launch({channel: 'chrome', headless: true});
    const errors = [];
    const shots = process.env.SCREENSHOT_DIR || '/tmp';
    try {
        const context = await browser.newContext({...devices['iPhone 13'], defaultBrowserType: undefined});
        const page = await context.newPage();
        page.setDefaultTimeout(15000);
        page.on('pageerror', error => errors.push(error.message));
        const base = process.env.TEST_BASE_URL || 'http://127.0.0.1:5057';
        async function visible(selector, text) {
            await page.locator(selector).filter({hasText: text}).first().waitFor({state: 'visible'});
        }
        async function noOverflow(where) {
            assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
                   `Page overflows horizontally: ${where}`);
        }
        const firstMuseum = () => page.locator('#museum-results .museum-row').first().innerText();

        // ── Museum directory: sort, filter, search, open ──
        await page.goto(base + '/museums');
        await visible('#museum-results', 'Alpha Aviation Museum');
        // Column headers are hidden on a phone; the Sort by menu replaces them.
        assert(!(await page.locator('#museum-results thead').isVisible()), 'Table header shown on a phone');
        await page.selectOption('#museum-results-sort', 'name:desc');
        await page.waitForFunction(() =>
            document.querySelector('#museum-results .museum-row')?.innerText.includes('Zulu'));
        assert((await firstMuseum()).includes('Zulu'), 'Descending name sort');
        await page.selectOption('#region-filter', 'Europe');
        await page.waitForFunction(() => document.querySelectorAll('#museum-results .museum-row').length === 1);
        await visible('#museum-results', 'Zulu Museum');
        await page.selectOption('#region-filter', '');
        await page.fill('#museum-search', 'Alpha');
        await page.click('#museum-search-btn');
        await page.waitForFunction(() => {
            const rows = document.querySelectorAll('#museum-results .museum-row');
            return rows.length === 1 && rows[0].innerText.includes('Alpha');
        });
        await page.click('#museum-results .museum-row');
        await page.waitForURL('**/museums/1');

        // The public collection lists on-display aircraft only.
        await visible('h1.d-title', 'Alpha Aviation Museum');
        await visible('#ac-list', 'Hercules');
        await visible('#ac-list', 'Test Airframe');
        assert(!(await page.locator('.d-main').innerText()).includes('B-17'),
               'Stored aircraft leaked into the public collection');
        await page.click('#ac-list a[href="/aircraft/1"]');
        await visible('h1.d-title', 'C-130');
        await page.click('a[href="/museums/1"]');
        await visible('h1.d-title', 'Alpha Aviation Museum');
        await noOverflow('museum page');

        // ── Near me: repeat the same search; each expanded row must load ──
        await page.goto(base + '/near-me');
        await page.fill('#loc-input', 'Dayton');
        for (let i = 0; i < 2; i++) {
            await page.click('#btn-search');
            await visible('#results .museum-row', 'Alpha Aviation Museum');
            await page.click('#results .museum-row[data-museum-id="1"]');
            await visible('#results .museum-detail[data-detail-for="1"] .aircraft-panel', 'C-130');
        }
        await page.setViewportSize({width: 320, height: 700});
        await noOverflow('near me at 320px');
        await page.screenshot({path: `${shots}/airplanefinder-near-me.png`});
        await page.setViewportSize(devices['iPhone 13'].viewport);

        // ── Aircraft directory: sort and quick filter ──
        await page.goto(base + '/aircraft');
        await visible('#aircraft-results', 'C-130');
        await page.selectOption('#aircraft-results-sort', 'full_designation:desc');
        await page.waitForFunction(() =>
            document.querySelector('#aircraft-results .aircraft-row')?.innerText.includes('C-130'));
        await page.click('[data-q="B-17"]');
        await page.waitForFunction(() => {
            const rows = document.querySelectorAll('#aircraft-results .aircraft-row');
            return rows.length === 1 && rows[0].innerText.includes('B-17');
        });
        await noOverflow('aircraft directory');

        // ── Near a place: a museum with no coordinates is still listed ──
        await page.goto(base + '/museums');
        await page.click('[data-tab="tab-nearby"]');
        await page.fill('#museum-prox-location', 'Dayton');
        await page.selectOption('#museum-prox-region', 'Europe');
        await page.click('#museum-prox-search');
        await visible('#museum-prox-results', 'Zulu Museum');
        await visible('#museum-prox-results', 'Distance unknown');

        // ── Globe on a phone: controls, and gestures that must not select ──
        await page.goto(base + '/museums');
        await page.waitForFunction(() => typeof THREE !== 'undefined');
        await page.evaluate(() => {
            const Original = THREE.WebGLRenderer;
            THREE.WebGLRenderer = function(options) {
                const renderer = new Original(options), render = renderer.render.bind(renderer);
                renderer.render = function(scene, camera) { window.testGlobe = {scene, camera}; render(scene, camera); };
                return renderer;
            };
        });
        await page.click('[data-tab="tab-discovery"]');
        await page.locator('#globe-loading').waitFor({state: 'hidden'});
        await page.waitForFunction(() => window.testGlobe);
        await page.click('#globe-spin-toggle');
        await page.click('#globe-zoom-in');
        assert(await page.evaluate(() => testGlobe.camera.position.z < 3.2), 'Zoom in');
        await page.click('#globe-zoom-reset');
        assert.equal(await page.evaluate(() => testGlobe.camera.position.z), 3.2);
        const cdp = await context.newCDPSession(page);
        const rect = await page.locator('#globe-canvas').boundingBox();
        const cx = rect.x + rect.width / 2, cy = rect.y + rect.height / 2;
        const url = page.url();
        await cdp.send('Input.dispatchTouchEvent', {type: 'touchStart', touchPoints: [{x: cx - 25, y: cy, id: 0}, {x: cx + 25, y: cy, id: 1}]});
        await cdp.send('Input.dispatchTouchEvent', {type: 'touchMove', touchPoints: [{x: cx - 55, y: cy, id: 0}, {x: cx + 55, y: cy, id: 1}]});
        await cdp.send('Input.dispatchTouchEvent', {type: 'touchEnd', touchPoints: []});
        await cdp.send('Input.dispatchTouchEvent', {type: 'touchStart', touchPoints: [{x: cx, y: cy, id: 0}]});
        await cdp.send('Input.dispatchTouchEvent', {type: 'touchMove', touchPoints: [{x: cx + 60, y: cy + 20, id: 0}]});
        await cdp.send('Input.dispatchTouchEvent', {type: 'touchEnd', touchPoints: []});
        await page.waitForTimeout(300);
        assert.equal(page.url(), url, 'A pinch or drag selected a museum');
        // Tap-to-open on the marker is covered by globe_markers.cjs.
        await page.setViewportSize({width: 700, height: 320});              // landscape
        await noOverflow('globe in landscape');
        await page.screenshot({path: `${shots}/airplanefinder-globe.png`});

        // ── Management on a phone: sign in, edit, save ──
        await page.setViewportSize({width: 320, height: 700});
        await page.goto(base + '/admin/museums');
        await page.fill('[name="username"]', 'browser-admin');
        await page.fill('[name="password"]', 'browser-test-password');
        await page.click('button[type="submit"]');
        await page.waitForURL('**/admin/museums');
        await visible('#admin-museum-results', 'Alpha Aviation Museum');
        assert(await page.locator('.app-main').evaluate(el => el.clientWidth >= innerWidth - 2),
               'Management content squeezed beside the topbar');
        await noOverflow('admin museums at 320px');
        await page.locator('.edit-museum-btn[data-id="1"]').click();
        await page.locator('#edit-modal').waitFor({state: 'visible'});
        await page.waitForFunction(() => getComputedStyle(document.querySelector('#edit-modal')).opacity === '1');
        await page.fill('#edit-form [name="address"]', '2 Museum Way');
        await page.screenshot({path: `${shots}/airplanefinder-mobile-edit.png`});
        assert(await page.locator('.modal-content').evaluate(el => el.scrollWidth <= el.clientWidth),
               'Museum editor overflows horizontally');
        await page.click('#edit-form button[type="submit"]');
        await page.waitForFunction(() => document.querySelector('#edit-msg')?.textContent.includes('Saved'));
        assert.equal((await (await page.request.get(base + '/api/v1/museums/1')).json()).museum.address, '2 Museum Way');
        await page.goto(base + '/admin/museums/new');
        await visible('h2', 'Add New Museum');
        await noOverflow('new museum form');

        // ── Desktop: the same pages at full width ──
        const desktop = await browser.newPage({viewport: {width: 1280, height: 900}});
        desktop.on('pageerror', error => errors.push(error.message));
        await desktop.goto(base + '/museums/1');
        await desktop.locator('h1.d-title').filter({hasText: 'Alpha Aviation Museum'}).waitFor();
        assert((await desktop.locator('#ac-list').innerText()).includes('Hercules'));
        await desktop.goto(base + '/museums');
        await desktop.locator('#museum-results .museum-row').first().waitFor();
        assert(!(await desktop.locator('#museum-results .sort-bar').isVisible()), 'Phone sort menu shown on desktop');
        await desktop.click('#museum-results th[data-sort="name"]');
        await desktop.click('#museum-results th[data-sort="name"]');
        await desktop.waitForFunction(() =>
            document.querySelector('#museum-results .museum-row')?.innerText.includes('Zulu'));
        await desktop.goto(base + '/aircraft/1');
        await desktop.locator('h1.d-title').filter({hasText: 'C-130'}).waitFor();
        await desktop.goto(base + '/museums');
        await desktop.click('[data-tab="tab-discovery"]');
        await desktop.locator('#globe-loading').waitFor({state: 'hidden'});

        assert.deepEqual(errors, [], 'Browser JavaScript errors');
        console.log('PASS: phone sorting (Sort by menu) and desktop header sorting, filtering and search, public-only collections, museum/aircraft links, repeated Near Me searches, coordinate-free Near-a-place results, narrow and landscape layouts, globe controls and non-selecting gestures, phone management sign-in/edit/save, and desktop detail and globe views.');
    } finally {
        await browser.close();
    }
})().catch(error => {console.error(error); process.exitCode = 1;});
