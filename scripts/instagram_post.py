#!/usr/bin/env python3
"""Fetch a public Instagram post: caption, author, date and every carousel slide.

Feeds the `post-intake` skill, which reads the slides and checks them against
the toolkit. Saves the slide images so the agent can read them, instead of the
user sending screenshots.

How it works:
  1. Opens the post once in headless Chromium (scripts/instagram_browser.js, Node
     Playwright), as a logged-out visitor. That reads the post data the page
     carries, so every carousel slide comes back at full size, and downloads the
     images in the same session. One page load per post, because Instagram
     rate-limits cloud IPs after about one load. If it is blocked (429 or login
     wall), the script stops there instead of spending more requests.
  2. Without Node or Playwright, or when the browser finds no post: fetches the
     public embed page (https://www.instagram.com/p/<code>/embed/captioned/),
     which works from home IPs but from cloud IPs usually returns a login shell.
  3. Falls back to the post page's og: meta tags for the caption.
  4. Downloads each remaining slide image to .cache/instagram/<code>/ (gitignored).

Hard rules:
- Fail closed. If neither caption nor slides come back, exit 1 and say what failed,
  so the agent asks for screenshots instead of guessing what the post said.
- Images stay in the gitignored cache. Never commit them: the content is the
  author's. The toolkit keeps facts with a source line, not copies.
- A blocked host is reported by name (instagram.com, or the image CDN host), so the
  agent can ask for exactly that host on the environment's allowlist.

Usage:
    python3 scripts/instagram_post.py https://www.instagram.com/p/DgaQGgaD3sG/
    python3 scripts/instagram_post.py DgaQGgaD3sG --no-images
    python3 scripts/instagram_post.py <url> --out /some/dir
    python3 scripts/instagram_post.py --parse-file saved_embed.html   # offline, for tests

Output: one JSON object on stdout:
    {shortcode, url, author, date, caption, is_carousel, slides: [{index, kind,
     url, file, error}], errors: [...]}
"""

import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(REPO, ".cache", "instagram")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
TIMEOUT = 25

CODE_RE = re.compile(r"instagram\.com/(?:[^/?#]+/)?(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)")


def shortcode(arg):
    m = CODE_RE.search(arg)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{5,}", arg):
        return arg
    raise ValueError(f"not an Instagram post URL or shortcode: {arg}")


def http_get(url, accept="text/html"):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": accept, "Accept-Language": "en-US,en;q=0.8,pt-BR;q=0.6"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read(), r.geturl()


def describe_error(url, e):
    host = urllib.parse.urlparse(url).hostname
    if isinstance(e, urllib.error.HTTPError):
        hint = ""
        if e.code in (403, 407):
            hint = f" (may be the network allowlist: allow host {host})"
        elif e.code in (401, 429):
            hint = " (Instagram rate limit or login wall; retry later or send screenshots)"
        return f"{host}: HTTP {e.code}{hint}"
    reason = getattr(e, "reason", e)
    return f"{host}: {reason} (if the host is blocked, allow {host} in the environment)"


# ---------- parsing ----------

def _unescape_json_string(s):
    """Decode a JSON string body that may be escaped once or twice."""
    for _ in range(3):
        if "\\" not in s:
            break
        try:
            s = json.loads('"' + s + '"')
        except ValueError:
            s = s.replace("\\/", "/").replace("\\u0026", "&")
            break
    return s


def _find_media_json(page):
    """Return the shortcode_media dict from the embed page's contextJSON, if any."""
    # contextJSON is a JSON string embedded in a JS object: "contextJSON":"{...}"
    m = re.search(r'"contextJSON"\s*:\s*"((?:[^"\\]|\\.)*)"', page)
    if m:
        try:
            ctx = json.loads(json.loads('"' + m.group(1) + '"'))
            media = (ctx.get("gql_data") or {}).get("shortcode_media") or ctx.get("media")
            if isinstance(media, dict):
                return media
        except (ValueError, AttributeError):
            pass
    # Older form: window.__additionalDataLoaded('extra', {...})
    m = re.search(r"__additionalDataLoaded\(\s*'[^']*'\s*,\s*(\{.*?\})\s*\);", page, re.S)
    if m:
        try:
            data = json.loads(m.group(1))
            media = data.get("shortcode_media") or (data.get("graphql") or {}).get("shortcode_media")
            if isinstance(media, dict):
                return media
        except ValueError:
            pass
    return None


def _slides_from_media(media):
    edges = ((media.get("edge_sidecar_to_children") or {}).get("edges")) or []
    nodes = [e.get("node", {}) for e in edges] or [media]
    slides = []
    for n in nodes:
        url = n.get("display_url")
        res = n.get("display_resources") or []
        if res:
            url = max(res, key=lambda r: r.get("config_width", 0)).get("src") or url
        if url:
            slides.append({"kind": "video" if n.get("is_video") else "image", "url": url})
    return slides


def parse_embed(page):
    out = {"author": None, "date": None, "caption": None, "slides": [], "is_carousel": False}
    media = _find_media_json(page)
    if media:
        out["author"] = (media.get("owner") or {}).get("username")
        ts = media.get("taken_at_timestamp")
        if ts:
            out["date"] = dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).date().isoformat()
        cap = ((media.get("edge_media_to_caption") or {}).get("edges")) or []
        if cap:
            out["caption"] = cap[0].get("node", {}).get("text")
        out["slides"] = _slides_from_media(media)
        out["is_carousel"] = bool((media.get("edge_sidecar_to_children") or {}).get("edges"))

    if not out["slides"]:
        # Escaped display_url fields anywhere in the page, in document order.
        seen = []
        for raw in re.findall(r'\\*"display_url\\*"\s*:\s*\\*"((?:[^"\\]|\\.)*?)\\*"', page):
            u = _unescape_json_string(raw)
            if u.startswith("http") and u not in seen:
                seen.append(u)
        if not seen:
            m = re.search(r'<img[^>]+class="[^"]*EmbeddedMediaImage[^"]*"[^>]+src="([^"]+)"', page)
            if m:
                seen.append(html.unescape(m.group(1)))
        # The first display_url is often the sidecar parent (same as slide 1).
        if len(seen) > 1 and seen[0] == seen[1]:
            seen = seen[1:]
        out["slides"] = [{"kind": "image", "url": u} for u in seen]
        out["is_carousel"] = out["is_carousel"] or len(seen) > 1

    if not out["caption"]:
        m = re.search(r'<div class="Caption">(.*?)<div class="CaptionComments">', page, re.S)
        if m:
            body = re.sub(r'<a[^>]*class="CaptionUsername"[^>]*>.*?</a>', "", m.group(1), count=1, flags=re.S)
            body = re.sub(r"<br\s*/?>", "\n", body)
            out["caption"] = html.unescape(re.sub(r"<[^>]+>", "", body)).strip() or None
    if not out["author"]:
        m = re.search(r'class="(?:UsernameText|CaptionUsername)"[^>]*>([^<]+)<', page)
        if m:
            out["author"] = html.unescape(m.group(1)).strip()
    return out


def parse_og(page):
    def meta(prop):
        m = re.search(r'<meta[^>]+property="%s"[^>]+content="([^"]*)"' % re.escape(prop), page)
        return html.unescape(m.group(1)) if m else None
    desc = meta("og:description")
    caption = None
    if desc:
        # "123 likes, 22 comments - user on December 1, 2026: "caption...""
        m = re.search(r':\s*"(.*)"\s*\.?\s*$', desc, re.S)
        caption = m.group(1) if m else desc
    return {"caption": caption, "title": meta("og:title"), "image": meta("og:image")}


# ---------- browser fallback ----------

BROWSER_JS = os.path.join(REPO, "scripts", "instagram_browser.js")


def run_browser(code, out_dir, images=True):
    """Open the post once in headless Chromium (scripts/instagram_browser.js).

    Used when the plain fetch gets Instagram's login shell. Returns the helper's
    JSON, or a dict with only an error if Node or Playwright is missing.
    """
    if not shutil.which("node"):
        return {"errors": ["browser fallback skipped: node is not installed"]}
    try:
        p = subprocess.run(["node", BROWSER_JS, code, out_dir],
                           capture_output=True, text=True, timeout=120)
        return json.loads(p.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired:
        return {"errors": ["browser fallback: timed out after 120 s"]}
    except (ValueError, IndexError):
        return {"errors": ["browser fallback: no output (" + (p.stderr.strip()[-200:] or "unknown error") + ")"]}


def merge_browser(result, b):
    for k in ("author", "date", "caption"):
        result[k] = result[k] or b.get(k)
    if b.get("slides"):
        result["slides"] = b["slides"]
        result["is_carousel"] = b.get("is_carousel", False)
        result["source"] = "browser"
    result["errors"].extend(b.get("errors", []))


# ---------- main ----------

def run(code, out_dir, images=True, browser=True):
    url = f"https://www.instagram.com/p/{code}/"
    result = {"shortcode": code, "url": url, "author": None, "date": None, "caption": None,
              "is_carousel": False, "slides": [], "errors": []}
    # Browser first: from cloud IPs the plain embed fetch returns the login shell
    # and only spends Instagram's rate limit. One page load gets everything.
    blocked = False
    if browser:
        merge_browser(result, run_browser(code, out_dir, images))
        blocked = any("429" in e or "login wall" in e for e in result["errors"])
    if any(s.get("file") for s in result["slides"]) and result["caption"]:
        return finish(result, out_dir, images)
    if blocked:
        # More requests now only extend the block.
        result["errors"].append("stopped after the browser was blocked; wait ~10 min and run once more, "
                                "or send screenshots")
        return finish(result, out_dir, images)

    try:
        raw, _ = http_get(url + "embed/captioned/")
        emb = parse_embed(raw.decode("utf-8", "replace"))
        for k in ("author", "date", "caption"):
            result[k] = result[k] or emb[k]
        if not result["slides"]:
            result["slides"], result["is_carousel"] = emb["slides"], emb["is_carousel"]
        if not emb["caption"] and not emb["slides"]:
            result["errors"].append("embed page: HTTP 200 but no post data (Instagram served its "
                                    "login/app shell; retry later or send screenshots)")
    except Exception as e:  # noqa: BLE001 - report every failure by host
        result["errors"].append("embed page: " + describe_error(url, e))

    if not result["caption"]:
        try:
            raw, final = http_get(url)
            if "/accounts/login" in final:
                result["errors"].append("post page: redirected to the login wall "
                                        "(retry later or send screenshots)")
            og = parse_og(raw.decode("utf-8", "replace"))
            result["caption"] = og["caption"]
            if not result["slides"] and og["image"]:
                result["slides"] = [{"kind": "image", "url": og["image"]}]
                result["errors"].append("only the cover image was found; the other slides need screenshots")
        except Exception as e:  # noqa: BLE001
            result["errors"].append("post page: " + describe_error(url, e))

    return finish(result, out_dir, images)


def finish(result, out_dir, images):
    for i, s in enumerate(result["slides"], 1):
        s["index"] = i
        if s.get("file"):  # already downloaded by the browser fallback
            continue
        s["file"] = None
        if not images or s["kind"] == "video":
            continue
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, f"slide-{i:02d}.jpg")
        try:
            data, _ = http_get(s["url"], accept="image/*")
            with open(path, "wb") as f:
                f.write(data)
            s["file"] = path
        except Exception as e:  # noqa: BLE001
            s["error"] = describe_error(s["url"], e)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("post", nargs="?", help="post URL or shortcode")
    ap.add_argument("--out", help="directory for slide images (default .cache/instagram/<code>)")
    ap.add_argument("--no-images", action="store_true", help="caption and slide URLs only")
    ap.add_argument("--no-browser", action="store_true", help="skip the headless Chromium fallback")
    ap.add_argument("--parse-file", help="parse a saved embed HTML file offline (tests)")
    a = ap.parse_args()

    if a.parse_file:
        with open(a.parse_file, encoding="utf-8") as f:
            print(json.dumps(parse_embed(f.read()), ensure_ascii=False, indent=2))
        return 0
    if not a.post:
        ap.error("give a post URL or shortcode")
    try:
        code = shortcode(a.post)
    except ValueError as e:
        print(json.dumps({"errors": [str(e)]}), file=sys.stdout)
        return 2
    res = run(code, a.out or os.path.join(CACHE, code), images=not a.no_images, browser=not a.no_browser)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    got_slides = any(s.get("file") for s in res["slides"]) or (a.no_images and res["slides"])
    if not res["caption"] and not got_slides:
        print("FAILED: no caption and no slides. Ask the user for screenshots or the caption text.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
