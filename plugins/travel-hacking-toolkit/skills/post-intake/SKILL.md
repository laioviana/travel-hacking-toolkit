---
name: post-intake
description: Check a social media post, video or article about miles, points or travel deals for anything worth adding to this toolkit, and add it. Fetches Instagram posts and every carousel slide by itself (scripts/instagram_post.py), reads the slides, extracts each claim, checks it against the skills and data files, drops what does not apply to this user, and writes the rest into the right skill or data file with a dated source line and a confidence level. Use whenever the user shares an instagram.com link, a reel, a TikTok, a YouTube video, a blog or newsletter link, or screenshots of a post, or says check this post, is this useful, vale a pena, add to the knowledge base, update the skills with this, or salva isso.
category: orchestration
summary: Feed it an Instagram post or any travel tip. It fetches the slides, checks each claim against the toolkit, and adds what is new with a source and confidence.
api_key: None
---

# Post Intake

The user follows Brazilian miles creators (Instagram carousels, reels, blogs). This skill turns a shared post into dated, sourced facts in the right skill, or explains why nothing was worth keeping. The user sends a link, not screenshots.

## 1. Get the content

| Input | How |
|---|---|
| Instagram post, carousel or reel link | `python3 scripts/instagram_post.py "<url>"` |
| Blog, news or newsletter link | the `web-fetch` agent (or WebFetch). Ask for the full text of the claims, prices, dates and sources, not a summary. |
| YouTube or TikTok | fetch the page for the title and description. The spoken part is not reachable, so ask the user for the key frames as screenshots. |
| Screenshots or pasted text | use them as they are. |

**Instagram script output** (JSON): `author`, `date`, `caption`, and `slides[]`, each with a saved `file` in `.cache/instagram/<code>/` or an `error`.

**How the script gets the post.** It opens the post once in headless Chromium (`scripts/instagram_browser.js`, called automatically). That reads every carousel slide at full size and downloads them. If the post data isn't on the page, it falls back to `og:image`, which is only the first slide, cropped square; the `errors` list says so. It uses one page load per post. If that load is blocked, the script stops instead of making more requests. Without Node or Playwright it falls back to a plain fetch of the embed page, which works from home IPs but usually not from cloud IPs.

- **Read every slide file with the Read tool.** The data in a carousel is in the images, not in the caption. Do this even when the caption looks complete: the image can carry fine print, other tiers or a different date.
- Read slides in order. A slide marked `video` cannot be read: note it as skipped.
- **When the script fails:**
  - **Error names a host as blocked or unreachable** (`www.instagram.com`, or an image host such as `scontent-xxx.cdninstagram.com`): ask for that exact host with `update_environment` (cloud sessions). The user approves it on a card. Then run the script again.
  - **HTTP 401 or 429, or "login wall"** (Instagram rate-limits a cloud IP after about one page load): wait about 10 minutes with a background `sleep 600`, then run the script **once** more. Retrying sooner extends the block. Don't call Instagram's private endpoints or fake a crawler user agent: auto mode blocks both as unauthorized access.
  - **Still failing:** the `web-fetch` agent can usually read the caption from the public page. It **cannot** deliver the image, because it shortens long links and Instagram's image links only work in full. A caption from web-fetch is the caption only. Say in the report that the image was not read, and ask the user for screenshots of the slides.
  - **Permission denied** for the script: tell the user the one allow rule to add (see "Setup"). Don't try another way around it.
- Never fill in a slide from memory or from the caption. Missing slides are listed as missing.
- **The report always says what was read:** caption only, or caption plus N of M slides.

## 2. Extract claims

Write each fact down as one line: program, route or rule, number (miles or points, taxes, currency), cabin, dates seen, and the source the post itself cites (Seats.aero on a date, a program site, a blog). Keep exact numbers and currencies. Write a price seen on certain dates as an observation for those dates, never as a chart price.

## 3. Triage every claim

Load the toolkit's own view first. "Who You Serve" in CLAUDE.md, plus `my-points` for which programs the user holds. Then, for each claim:

1. **Relevance.** Drop US-card and US-only content (Chase, US Amex, Bilt, Capital One, Citi, US-only routes and products, unless the route touches the user's markets). Keep anything about the user's programs (Livelo, Esfera, Amex NL MR, LATAM Pass, Smiles, Azul, Flying Blue, Avios programs, TAP, Accor), departures from Brazil or the Netherlands, the priority routes in `data/home-routes.json`, and family or infant rules.
2. **Existing coverage.** Grep `skills/` and `data/` for the program and route, and read the matching section.
3. **Verdict:**
   - **NEW:** not in the toolkit.
   - **CONFIRMS:** matches what is there. Raise the confidence level if the rules below allow it.
   - **CONFLICTS:** differs from what is there. Keep both values, each with its source and date. Never overwrite silently. If a primary source (the program's site) is reachable, check it and say which one holds.
   - **STALE:** the toolkit's fact is older and the post shows a change (devaluation, new route, ended promo).
   - **SKIP:** not relevant, already covered in the same words, or not checkable.
4. **Time-limited items** (transfer bonuses, promos, sales, deadlines): don't store a promo that ends within days. Report it to the user at the top instead, with the end date. Store deadlines and devaluations with the date.

## 4. Confidence (same scale as the data files)

- A post or blog alone is one **secondary** source: **UNVERIFIED**.
- It agrees with another independent secondary source already in the toolkit: **LIKELY**.
- The program's own page confirms it: **VERIFIED**. Check the program's page when the claim would change a recommendation.
- A post that quotes Seats.aero is still secondary. Seats.aero data is cached, so record the date it cites.

## 5. Write it

Put each kept claim where that topic already lives. Never start a new file for one post.

| Topic | Skill | Data |
|---|---|---|
| Avios (Iberia, BA, Qatar, Finnair, Aer Lingus) | `avios` | `data/avios-family.json` |
| LATAM Pass own metal / partner chart | `latam-pass` / `latam-tabela-fixa` | |
| Smiles, Azul, TAP | `smiles`, `azul-fidelidade`, `tap-miles-go` | |
| Flying Blue | `flying-blue` | |
| Livelo, Esfera, buying miles, clubes | `brazil-programs` (rules), `bonificadas` (bonuses) | |
| General sweet spots | `award-sweet-spots` | `data/sweet-spots.json` |
| Transfer ratios | `transfer-partners` | `data/transfer-partners.json` |
| Holds, cancellations, stopovers | `award-holds`, `stopovers` | matching data file |
| Status match | `status-match` | `data/status-match.json` |
| Shopping, cashback | `shopping-portals`, `brazil-shopping` | `data/shopping-portals.json` |
| Search lessons, tool quirks | `lessons-learned` | |

Rules for the edit:
- Each added block carries its source: `Instagram @<author>, <post date>, <url>` (or the article URL), plus what the post itself cites.
- Mark every fact with its confidence level.
- Update `_meta.last_updated`, and add the URL to `_meta.sources` in any data file you change.
- Keep the skill's voice and structure: tables for prices, one line per rule.
- **The repo is public.** Never write the user's balances, party, costs or profile details into a tracked file.
- **Never commit the images or the post text.** Write facts in your own words. The images stay in the gitignored `.cache/`.

## 6. Check and commit

1. Validate every JSON file you touched.
2. Run `bash scripts/smoke-test.sh --quick`. A failure that also fails without your change is pre-existing. Say so and go on.
3. Commit to the working branch with a message that names the post and lists what was added.

## 7. Report

Start with the verdict in one line: worth keeping or not, and why. If a claim is actionable now (a promo with an end date, a price on the user's priority route), say so first. Then show a table:

| Claim | Verdict | Confidence | Where it went |
|---|---|---|---|

End with one line on what was skipped and why (US-only, video not readable, slide missing).

## Setup (one time)

- **Network (cloud sessions):** the environment must allow `www.instagram.com` plus the image host the script names when it fails. Ask for each with `update_environment` on the first failure. The image host differs by region, so it may take one extra approval the first time.
- **Permission:** if auto mode blocks the script as unauthorized access, the user adds this allow rule to `.claude/settings.json` (or `settings.local.json`): `"Bash(python3 scripts/instagram_post.py:*)"`.
- **Browser fallback:** needs Node with Playwright (`require('playwright')`). Cloud sessions have it pre-installed. On a local machine, run `npm i --no-save playwright && npx playwright install chromium` once from the repo root. `node_modules/` is gitignored. Without it the script skips this step and says so.
- **Local Claude Code** (on the user's own computer) has no proxy and a home IP, which Instagram blocks far less than cloud IPs. Use it if the cloud keeps getting 401 or 429.
