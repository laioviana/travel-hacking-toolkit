#!/usr/bin/env node
/*
 * Browser fallback for scripts/instagram_post.py.
 *
 * Opens a public Instagram post once in headless Chromium (Playwright), as any
 * logged-out visitor would, and returns its caption, author, date and every
 * slide image, downloaded into the given folder. instagram_post.py calls it when
 * the plain HTTP fetch gets Instagram's login shell instead of the post.
 *
 * One page load per post: Instagram rate-limits cloud IPs after about one load,
 * so everything (post data, og: tags, image downloads) comes from that load and
 * the same browser context. No login, no private endpoints.
 *
 * Slides come from the post data the page itself carries or loads (full size,
 * every carousel slide). If that is missing, it falls back to og:image, which
 * is only the first slide, cropped square.
 *
 * Usage: node scripts/instagram_browser.js <shortcode> <out_dir>
 * Output: one JSON object on stdout, same shape as instagram_post.py.
 */

const fs = require('fs');
const path = require('path');

const [code, outDir] = process.argv.slice(2);
const result = { author: null, date: null, caption: null, is_carousel: false, slides: [], errors: [] };

function done(exitCode) {
  process.stdout.write(JSON.stringify(result) + '\n');
  process.exit(exitCode);
}

if (!code || !outDir) {
  result.errors.push('usage: instagram_browser.js <shortcode> <out_dir>');
  done(2);
}

let chromium;
try {
  ({ chromium } = require('playwright'));
} catch (e) {
  result.errors.push('browser: Playwright for Node is not installed');
  done(3);
}

function best(candidates) {
  const c = (candidates || []).filter(x => x && x.url);
  if (!c.length) return null;
  return c.reduce((a, b) => ((b.width || 0) > (a.width || 0) ? b : a)).url;
}

// v1 API shape (items[].carousel_media[].image_versions2) and GraphQL shape
// (shortcode_media.edge_sidecar_to_children), whichever the page carries.
function fromMedia(m) {
  const out = { author: null, date: null, caption: null, slides: [], is_carousel: false };
  out.author = (m.user && m.user.username) || (m.owner && m.owner.username) || null;
  const ts = m.taken_at || m.taken_at_timestamp;
  if (ts) out.date = new Date(ts * 1000).toISOString().slice(0, 10);
  if (m.caption && typeof m.caption === 'object') out.caption = m.caption.text || null;
  const capEdges = m.edge_media_to_caption && m.edge_media_to_caption.edges;
  if (!out.caption && capEdges && capEdges.length) out.caption = capEdges[0].node.text;

  if (Array.isArray(m.carousel_media) && m.carousel_media.length) {
    out.is_carousel = true;
    for (const c of m.carousel_media) {
      const url = best(c.image_versions2 && c.image_versions2.candidates);
      if (url) out.slides.push({ kind: c.media_type === 2 ? 'video' : 'image', url });
    }
  } else if (m.edge_sidecar_to_children && m.edge_sidecar_to_children.edges) {
    out.is_carousel = true;
    for (const { node } of m.edge_sidecar_to_children.edges) {
      const url = best((node.display_resources || []).map(r => ({ url: r.src, width: r.config_width })))
        || node.display_url;
      if (url) out.slides.push({ kind: node.is_video ? 'video' : 'image', url });
    }
  } else {
    const url = best(m.image_versions2 && m.image_versions2.candidates) || m.display_url;
    if (url) out.slides.push({ kind: (m.media_type === 2 || m.is_video) ? 'video' : 'image', url });
  }
  return out;
}

// Walk any JSON value for the media object of this post.
function findMedia(v, depth = 0) {
  if (!v || typeof v !== 'object' || depth > 40) return null;
  if (!Array.isArray(v) && (v.code === code || v.shortcode === code)
      && (v.image_versions2 || v.carousel_media || v.display_url || v.edge_sidecar_to_children)) {
    return v;
  }
  for (const k of Object.keys(v)) {
    const hit = findMedia(v[k], depth + 1);
    if (hit) return hit;
  }
  return null;
}

(async () => {
  let browser;
  try {
    browser = await chromium.launch();
  } catch (e) {
    try {
      browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
    } catch (e2) {
      result.errors.push('browser: could not start Chromium: ' + String(e.message).split('\n')[0]);
      done(3);
    }
  }
  const ctx = await browser.newContext({ locale: 'pt-BR' });
  const page = await ctx.newPage();
  const jsonBodies = [];
  page.on('response', async r => {
    const ct = r.headers()['content-type'] || '';
    if (!/json|javascript|text\/plain/.test(ct) || r.request().resourceType() === 'script') return;
    try {
      const t = await r.text();
      if (t.includes(code)) jsonBodies.push(t);
    } catch (_) { /* body gone */ }
  });

  let status = null;
  try {
    const resp = await page.goto(`https://www.instagram.com/p/${code}/`, { waitUntil: 'domcontentloaded', timeout: 45000 });
    status = resp ? resp.status() : null;
    await page.waitForTimeout(4000);
  } catch (e) {
    result.errors.push('browser: page load failed: ' + String(e.message).split('\n')[0]);
  }

  let meta = {};
  try {
    meta = await page.evaluate(() => {
      const m = p => (document.querySelector(`meta[property="${p}"]`) || {}).content || null;
      return {
        url: location.href,
        ogImage: m('og:image'),
        ogDesc: m('og:description'),
        ogTitle: m('og:title'),
        scripts: [...document.querySelectorAll('script[type="application/json"]')].map(s => s.textContent),
      };
    });
  } catch (e) {
    result.errors.push('browser: could not read the page: ' + String(e.message).split('\n')[0]);
  }

  if (meta.url && meta.url.includes('/accounts/login')) {
    result.errors.push('browser: redirected to the login wall (retry later or send screenshots)');
  }
  if (status === 429) result.errors.push('browser: HTTP 429 (Instagram rate limit; retry later)');

  // 1. Full post data, from the page's own JSON or the responses it loaded.
  let media = null;
  for (const t of [...(meta.scripts || []).filter(s => s && s.includes(code)), ...jsonBodies]) {
    try {
      media = findMedia(JSON.parse(t));
    } catch (_) { /* not JSON */ }
    if (media) break;
  }
  if (media) Object.assign(result, fromMedia(media));

  // 2. og: tags for whatever is still missing.
  if (!result.caption && meta.ogDesc) {
    const m = meta.ogDesc.match(/:\s*"([\s\S]*)"\s*\.?\s*$/);
    result.caption = m ? m[1] : meta.ogDesc;
  }
  if (!result.author && meta.ogDesc) {
    const m = meta.ogDesc.match(/ - ([A-Za-z0-9._]+) (?:on|no|em) /);
    if (m) result.author = m[1];
  }
  if (!result.date && meta.ogDesc) {
    const m = meta.ogDesc.match(/(?:on|no|em) ([A-Z][a-z]+ \d{1,2}, \d{4})/);
    if (m) {
      const d = new Date(m[1] + ' UTC');
      if (!isNaN(d)) result.date = d.toISOString().slice(0, 10);
    }
  }
  if (!result.slides.length && meta.ogImage) {
    result.slides = [{ kind: 'image', url: meta.ogImage }];
    result.errors.push('browser: only og:image was found (first slide, cropped square); '
      + 'if the post is a carousel, the other slides need screenshots');
  }

  // 3. Download in the same browser context.
  if (result.slides.length) fs.mkdirSync(outDir, { recursive: true });
  for (let i = 0; i < result.slides.length; i++) {
    const s = result.slides[i];
    s.index = i + 1;
    s.file = null;
    if (s.kind === 'video') continue;
    try {
      const r = await ctx.request.get(s.url);
      if (!r.ok()) throw new Error(`HTTP ${r.status()} from ${new URL(s.url).hostname}`);
      const file = path.join(outDir, `slide-${String(i + 1).padStart(2, '0')}.jpg`);
      fs.writeFileSync(file, await r.body());
      s.file = file;
    } catch (e) {
      s.error = 'browser download: ' + String(e.message).split('\n')[0];
    }
  }

  await browser.close();
  done(result.caption || result.slides.some(s => s.file) ? 0 : 1);
})();
