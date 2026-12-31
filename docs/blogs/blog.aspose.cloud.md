# blog.aspose.cloud

Fourth blog in the fix round (order: blog.conholdate.cloud ✓ → blog.conholdate.com ✓ → blog.groupdocs.cloud →
**blog.aspose.cloud** → blog.aspose.com; blog.groupdocs.com monitor only). Log started 19 Nov 2026 with the first
scan with all checks. Update in the same session as each step.

## Facts (checked 19 Nov 2026)

| What | Value |
|---|---|
| Repo | `/Users/Apple/Work/Aspose/GitHub/blog.aspose.cloud-PROD/aspose-cloud-blog`, branch **`master`**; 1,257 English posts (`index.md`) |
| Commit identity | repo-local `Shoaib Khan <shoaib.khan@aspose.com>` set 19 Nov (it was missing); check `git config --local user.email` each session |
| Hugo | 0.101.0 (deploy workflow); binary `/Users/Apple/Downloads/Softwares/Hugo/hugo_extended_0.101.0_darwin-amd64/hugo` |
| Deploy | `.github/workflows/deploy-production-aws.yml`, cron 01:00 and 03:00 UTC Mon–Fri; Ceph production + staging workflows too; **Since 10–11 Dec 2026: served from Ceph; deploy = "Deploy Production - Ceph" (same cron; Bunny purge `/*` in the workflow); the AWS workflow is disabled and its schedule commented out.** |
| Redirects.json | 1,184 lines; live or applied at deploy: **to confirm** |
| llms.txt | none (no `static/llms.txt`, no `layouts/index.llms.txt`): fix catalogue row 7 (generate at build) |
| Languages | 21 supported: ar, da, de, el, es, fa, fr, he, hu, it, ja, ka, ko, pt, ru, th, tr, uk, vi, zh, zh-tw (config/sitemaps also publish cs, id: `language_unsupported`) |
| GA4 / GSC | 252280807 / `https://blog.aspose.cloud/` |
| Health | 67 (7 Nov), 66 (11 Nov repo check correction); **49** (19 Nov, all checks, before fixes) |

## Scan 1: full scan with all checks (19 Nov 2026, before any fix)

Runs: discovery 5, crawl audit 20, AI 21, speed 22, text 23, link check 25, repo check 26 (clone 6d325bb759). The
first attempt stopped in the link check when the session ended (run 24, no file); resumed with `--from
audit_links`; link check 30 min. Live page before it archived as 2026-11-19 (downloaded); snapshot 2026-11-19-2
"Full scan 19 Nov, all checks (before fixes)". **Health 66 → 49** (crawl 86 → 75, on-page 92 → 90, languages
83 → 78, AI 95, UX 100); issue types 22 → 44; open items 1,966 → 14,780 (almost all from checks added since 7 Nov,
not new damage; 1 item fixed: a missing-translation link); clicks 626 / impressions 59,079 (28 days to 16 Nov;
7 Nov: 659 / 58,659).

| Severity | Check | Items / pages | Note |
|---|---|---|---|
| broken | `link_missing_translation` | 1,220 links, 863 pages | translation agent prefixes links to untranslated posts (known since 22 Oct; was 1,389) |
| broken | `post_url_duplicate` **new** | 264 files | 6 URL pairs × 22 / 44 files: `cells/convert-excel-to-csv-in-csharp` (2023-02-10 / 2024-01-25), `convert-excel-to-html-in-csharp` (2023-02-09 / 2024-01-18), `convert-excel-to-html-in-java` (2022-09-08 / 2024-01-19), `html/complete-html-to-jpg-conversion-tutorial-in-python` (same post in `barcode/` and `html/`), `docx-to-html-conversion-in-php-high-fidelity-tutorial` (2026-07-24, also copied) |
| broken | `link_broken` | 71 links | |
| broken | `link_damaged` | 26 links, 16 pages | |
| broken | `post_body_cut_off` **new** | 7 posts | 5 unclosed code blocks (2024-10-09 glb-to-fbx java, 2026-06-05 barcode healthcare .NET, 2026-08-12 csv-to-xlsx nodejs, 2026-09-09 pdf header C#, 2015 imaging SDK release), 2 cut mid-sentence (2020-08-04 wordpress exporter, 2014-05-16 mail merge ruby) |
| broken | `post_front_matter_broken` | 1 file | `cells/2025-07-15-spreadsheet-cleaning-api-…/index.tr.md` (quoted scalar) |
| incorrect | `canonical_elsewhere` **new** | sample, est. 1,125 | `/page/2/` canonical → home (as blog.conholdate.com before B4); estimate inflated as on groupdocs |
| incorrect | `post_front_matter_escaped` **new** | 747 files | `\"…\"` in front matter |
| incorrect | `post_cover_lost` **new** | 669 translations | English post has a cover |
| incorrect | `description_untranslated` **new** | sample, est. 578 | translated home pages keep the English description |
| incorrect | `post_text_untranslated` | 304 | |
| incorrect | `link_wrong_language` | 64 links, 32 pages | |
| incorrect | `translated_url_mismatch` 22, `section_index_untranslated` 21, `text_topic_mismatch` (sample 17), `content_needs_js` (/search/ etc.), `language_name_wrong` 7 (ja 日本, ko 한국인, zh-tw 中國傳統的, vi/id English, tr Türk, he vowelled), `redirect_self_loop` 4, `translation_partial` 4, `translation_text_garbled` 1 (th dwg-to-png seoTitle has the English title + Thai), `menu_id_invalid` 1 (`asposecloud-zh-tw`) | | |
| not optimized | `social_tags_in_body` **new** | est. 9,126 | head order bug (fix catalogue row 1) |
| not optimized | `description_duplicate`, `title_duplicate` (crawl samples), `dup_in_file` 132, `section_lists_home_posts` **new** 22, `cross_sitemap_dups` 1 | | |
| improvable | `post_description_length` 5,993, `post_title_length` 2,923, `post_body_h1` 1,059, `translation_stale` 651, `link_redirected` 438, `redirect_key_malformed` 136, `tag_pages_thin`, `hreflang_no_xdefault`, `h1_missing` / `title_length` / `description_length` (samples), `post_front_matter_markup` 5, `rtl_direction_missing` 3, `slash_redirect_temporary` 2, `language_unsupported` 2, `lastmod_missing` 2, `llms_txt_missing` | | |

**Queue report** (`reports/aspose.cloud/queue-report-2026-11-19.md`): 1,509 queued translations in 74 posts (front
matter only 561, body 1–5 lines 360, 6–20 210, >20 357, no base 21; changed by others 879, optimizer 546, both 84);
46 posts are fix-here candidates (TR-9); English issues of fully queued posts 5; optimizer cuts 3 (2 still short);
by-hand items: half-translated titles 38, extra keys 566, missing cover files 185, tag lists differ 834. English
body check not run yet.

## Scan 2: full scan with the improved scanner (1 Dec 2026, published 2 Dec)

- Clone pulled to 74ccda9154 (29 commits, translation agent). Scan 36 min, all steps OK; live page archived as
  2026-12-02, snapshot 2026-12-02-2 (cdadfeb), pushed.
- **Health 49 → 8**, 52 open findings, 38,276 items (36,810 open). One finding costs 40 points:
  **`post_secret_literal`** (onpage-261201-2): 37 distinct real-looking client_id/secret values (UUID or 32 hex) in
  291 English posts + translations = 19,747 files, public. Without it health ≈ 48. **Shoaib Khan, 2 Dec: publish as
  is; replace with placeholders later** (as blog.groupdocs.cloud batch 3b). Keys not tested by us (not ours to use);
  owners should rotate.
- Other new findings: `code_fence_misplaced` 414, `post_seo_title_copied` 573, `url_part_unsafe` 1,794 (`#` and
  leading-dot tags), `translation_taxonomy_differs` 722, `url_junk_served` 225, `taxonomy_feeds_built` 66,344 files,
  `text_typo` 1. Still open from scan 1: `link_missing_translation` 800, OG/Twitter in `<body>` 6,942 pages, duplicate
  titles 4,341 / descriptions 4,340, no x-default 13,768, `link_broken` 71, `post_body_cut_off` 7, sitemap duplicates
  154, no llms.txt.
- **Queue report** `reports/aspose.cloud/queue-report-2026-12-02.md`: 711 queued translations in 35 posts (front
  matter only 333, body 6–20 63, body >20 315; optimizer 441); 17 fix-here posts; 33 English issues in fully queued
  posts (mostly keys and `#`/dot tags); 3 optimizer cuts (2 still short); F11 35, F8 457, F7 125, F15 716.
- **English body check** `reports/aspose.cloud/english-body-check-2026-12-02.csv`: 35 queued posts, 29 findings in
  18 posts (broken_sentence 20, misspelling 4, repeated_word 2, stray_word 2, copied anchor 1); review by hand
  before fixing (several broken_sentence rows are list labels such as "When using **.NET CLI**:", not errors).

## Fix batch 1: English of queued posts (2 Dec 2026, pushed 0c7501143d..4d26031cb7; deployed and verified live 2 Dec)

English body check reviewed in context: 20 real, 9 false (list labels before code, one sentence the model
invented, "bottom, or foot,", MailMerge = API name); verdicts in the CSV `review` column (f4b23b4). Three commits
on top of 0c7501143d, rebased after the translation agent pushed 3 retranslations at 12:24 UTC:

| Commit | What | Files |
|---|---|---|
| 2eab17d360 | 14 typo / broken-sentence fixes in 11 English posts, all 21/21 queued | 11 |
| 251001e6cb | 7 `post_body_cut_off` posts: glb-to-fbx java + mail-merge ruby 2014 restored from before the optimizer cut (186f97ee23, 0ff00c0e05; current text up to the cut kept); generator stray fence removed in barcode healthcare .NET, csv-to-xlsx nodejs, pdf header C# (English + 32 translations that had it; the other translations of these posts, 4 + 3 + 11 with a code block left open, get queued by the English change); 2015 imaging SDK glued fence; wordpress exporter `[7]` without colon | 39 |
| 4d26031cb7 | `url_part_unsafe` in 6 queued posts: `C#` → `CSharp` (3, `taxonomy_fix.py --hash`, other 29 posts reverted for the tag batch), `#Free Java SDK…`, `.NET API for ODG conversion` → `ODG conversion API for .NET`, `.GLB to .FBX conversion` → `GLB to FBX conversion`; English only (translations all queued) | 6 |

Checks: `body_cut_off` and fence parity clean on all 7; front matter parses in all 52 files; queue state per
touched post as intended (retranslation expected for glb-to-fbx java 21, barcode 17, csv-to-xlsx 3, pdf header 11).

**Verified live 2 Dec** (after Shoaib Khan's deploy; curl of every touched page): all 14 wording fixes on the
English pages, old text gone; all 39 pages of commit 2 render every `##` heading as `<h2>` and the expected number
of code blocks (glb-to-fbx java 7/7 sections, mail-merge ruby 85 blocks, the 32 translations no longer swallowed
into a code block); the 6 tag-fixed posts link clean `/tag/…/` pages that answer 200. 3 rows in
`reports/aspose.cloud/agent-fixes.json` (new file). Check trap: Hugo renders `'` as `&rsquo;`, so a plain text
match of a heading with an apostrophe fails; compare the heading count instead.

**Held (would make current translations OUTDATED):** pdf-to-html ruby (#25 "we are will", #26 "After sign into",
#27 copied anchor; 18/21 current), combine-word C# (#28, #29; retranslated 1 Dec), crop-image java description
"or circles" (#11; retranslated 2 Dec 12:24). Fix together with their translations in one commit, or when they
are next queued.

## Fix batch 2: template and config fixes, one commit per fix (2–3 Dec 2026, pushed 4d26031cb7..177b3b614c 3 Dec; deployed and verified live 3 Dec)

Shoaib Khan: "yes, start batch 2". Ported from blog.groupdocs.cloud batch 2 (its theme copy is newer, so by hand;
`head.html` has CRLF line endings, kept). Base 4d26031cb7. Before the work the clone held the 3 held English
fixes uncommitted (crop-image, pdf-to-html ruby): saved as a patch in the session scratchpad and reverted.

| # | Fix (catalogue row) |
|---|---|
| 1 | head order: language switcher last, OG/Twitter/JSON-LD in `<head>` (1) |
| 2 | x-default in head and sitemaps (2) |
| 3 | tag pages `noindex, follow` (3) |
| 4 | /search/, /archives/ `noindex, follow`, out of sitemaps (4) |
| 5 | /aspose.cloud/ section page `noindex, follow`, out of sitemaps (16) |
| 6 | 21 section `_index.<lang>.md` (were titled "Aspose.Clouds"); none for cs/id (no posts: a file would add a new empty section page, seen in the first build diff) |
| 7 | listing pages 2+ `noindex, follow` + self canonical (25); also category and tag lists (`term` kind, same `.Paginate` input) |
| 8 | llms.txt at build, 30 most read + newest (7); `data/llms_popular.json` written 2 Dec; heading = the section title ("Aspose Cloud Blog", not the keyword site title), language count/list only languages with posts |
| 9 | language names ja, ko, zh-tw, vi, tr, he, id (11); two dead duplicate `zh-tw:` blocks removed (YAML keeps the last; one was a copy of the Ukrainian block) |
| 10 | RTL ar, fa, he (14) |
| 11 | zh-tw menu id `asposecloud-zht` (15) |
| 12 | home description per language (24), English 238 → 142 characters (12) |
| 13 | no RSS for tag/category pages: 66,334 feed files (30); deploy has `--maxDeletes -1` |
| 14 | only the 21 supported languages: cs and id removed from config.yml (blocks + menu ids) and Redirects.json (4 keys to the home/tag list removed, 1 retargeted from /id/cells/… to English); Shoaib Khan, 3 Dec: config and folders hold only supported languages (list = the "config" tab of the translation queue sheet, which matches) |
| 15 | home title per language, "Aspose Cloud Blog: REST APIs and SDKs for Document Processing" (49–68 wide) instead of the keyword string (Shoaib Khan, 3 Dec: "write a proper title") |

Build diff (Hugo 0.101, `config.yml` only as the AWS deploy; base 260,695 files, new 194,391): robots changes are
all `index, follow → noindex, follow` on tags (/tags/, tag pages and their page 2+), page 2+ of home, section and
categories, /search/, /archives/, the section page (23,815 rows); no post or home page changed. **SEO tags in
`<body>`: none** (was OG ×5 in body on translated pages; the language switcher that caused it shows only there). x-default on 82,562 of 150,689 pages (the rest have no
hreflang: English-only posts, tag pages). Sitemaps: per language only `/archives/`, `/search/`, `/aspose.cloud/`
removed, ~600 x-default lines added. Spot checks: page 2 self canonical, ar `dir="rtl"`, zh-tw `'asposecloud-zht'`,
native language names in the switcher, fr section title "Blog Aspose Cloud", de home description German, tag pages
without the RSS link.

Each of the 15 commits builds alone with Hugo 0.101 (no errors; 260,695 files through commit 12, 194,385 after
13, 194,367 after 14). Commits 14–15 vs 13: only /cs/ and /id/ gone (9 files each), home hreflang without cs/id,
sitemap index 22 entries, home `<title>`/JSON-LD name per language, llms.txt "# Aspose Cloud Blog … 22 languages".

**Verified live 3 Dec** after Shoaib Khan's deploy (scratch `live_b2.py`): **33 of 33 pass** (head order,
x-default in pages and sitemaps, robots of tags/search/archives/section/page 2+ incl. categories, self canonicals,
home and posts still `index, follow`, fr section title, llms.txt en/de text/plain, native language names, `dir=rtl`
ar/he, zh-tw `-zht`, home titles and descriptions, tag feed 404 / home feed 200, /cs/ and /id/ 404, sitemap index
22, retargeted /id/ key 301 → English). Screenshots: /zh-tw/ company bar in Traditional Chinese, /ar/ right to
left. 15 agent-fixes rows (18 in all). Seen: the theme's "Home" label stays English on translated pages
(blog.groupdocs.cloud fixed it in batch 3a): next batch.

**New check from this batch (Shoaib Khan, 3 Dec: "flag it"):** `title_keyword_list` (crawl, not optimized,
group titles; home pages `/` and `/<lang>/` only since 3 Dec, because post titles may list formats): a title of ≥ 6 formats/platforms/abbreviations and ≥ 3 of them per other word. The old home title
passed `title_untranslated` because every word is a keep-in-English term, so nothing flagged it.

## Scan 3: rescan after batches 1–2 (3 Dec 2026)

- **Health 8 → 33**, open findings 52 → 37, open items 36,810 → 36,470; areas: crawl 70 → 82, on-page 51 → 52,
  languages 78 → 85, AI 95 → 100. Snapshot 2026-12-03-2; runs: discovery 7, crawl 33, AI 34, speed 35, text 36,
  links 37, repo 38. Still the biggest loss: `post_secret_literal` (19,577 files, 40 points).
- **New finding:** `llms_txt_charset`: llms.txt served without `charset=utf-8`. Missed in batch 2 although the fix
  was known (blog.groupdocs.cloud bef704c7); the batch 2 live check accepted a bare `text/plain`. Next batch.
- **False positive, deleted before publishing:** `title_keyword_list` on a Chinese post (only Latin words were
  counted). Fixed: non-Latin words count, and the check covers home pages only. 24 home pages on the four blogs
  checked, 0 flagged; the old home title is still caught. Tests added.
- **Went up, explained:** `translation_taxonomy_differs` 722 → 831: +126 items are the 6 posts × 21 languages of
  4d26031cb7 (English tags changed; translations queued). `title_length` 1,327 → 1,903: sample changed (posts 2 of 22
  → 3 of 22). `text_topic_mismatch` 23 → 28: sample changed; the 28 pages reviewed by hand, copied seoTitle or
  description; borderline: object-detection ("Image OCR Online" added) and tasks extended-attribute (MPP to HTML).

## Fix batch 3 (4 Dec 2026; 5 commits pushed, 177b3b614c..2637f70ed1; deployed and verified live 4 Dec)

| Commit | What |
|---|---|
| cb47f7cfcd | llms.txt / robots.txt `charset=utf-8` (`deployment.matchers`; AWS deploy only) |
| 8aafa1aa01 | "Home" label in each of the 21 languages |
| ae3588e4ed | 39 API keys → placeholders: 24,946 places, 291 English posts + 6,019 translations (`scripts/ops/key_placeholders.py`; Shoaib Khan, 3 Dec: keys take preference) |
| 7689378fce | request signature beside the app id in one CAD post (22 files; found by Shoaib Khan) |
| 2637f70ed1 | keys in the 510 queued translations of 25 posts (Shoaib Khan, 4 Dec: clean now) |

Built with Hugo 0.101 (all three together): no errors, 194,367 files, as after batch 2. Keys left in
`content/`: 0. The 25 posts drop off the queue at the next scan (00:00 / 12:00 UTC): after it, run
`docs/handoffs/blog.aspose.cloud-issue-rows.sh` from the translation agent repo (before it, queue_add skips the
languages as already queued). **Verified live 4 Dec:** Home label on /de/, /ja/, /zh-tw/, /he/, /ar/; 85 sampled pages (10 English, 15 queued
translations) with placeholders and none of the 40 removed values; the CAD signature gone. **llms.txt still `text/plain`
without charset:** its content is unchanged since 2 Dec, so hugo deploy did not re-upload it; the header comes with the
next new post (recheck then). Python's urllib fails TLS on this Mac (self-signed certificate in the chain): use curl
for live checks. 4 agent-fixes rows (22). csv-to-excel-using-python (vi) becomes outdated:
its file is 117 lines against 153 in German and holds no key, so it needs the retranslation. The keys stay in git
history: owners must rotate them. `post_secret_literal` now also finds unnamed pairs (`PdfApi("…", "…")`). Key dry run on
the three fixed blogs: 0. Languages checked 4 Dec: config tab = config.yml = translation files on all six blogs.

## Fix batch 4: links (4 Dec 2026; 109e004a20..af5d667684 pushed 4 Dec, waits for deploy)

| Commit | What | Links |
|---|---|---|
| 109e004a20 | double slash (`blog.aspose.cloud//…`, `/pt//…`) in 2 English posts + translations of 2 email posts | 78 (incl. 62 missing-translation links of the same posts) |
| e24f8da6c8 | links to translations that don't exist now point to the English article | 1,019 |
| 5cfdf90058 | old addresses that only redirect → current address (110 targets, all 200) | 417 |
| b6c2f9ceea | English post linked although the translation exists → translated post | 32 |
| af5d667684 | truly broken: JSON to XML address (2 English posts + 42 translations), WordPress editor links (21), 2015 email slugs (3), 2 typos | 70 |

Built with Hugo 0.101: no errors, 194,367 files. **Held:** 5 English posts whose links are broken but whose
translations are already right (fbx-to-obj C#, create-edit-excel, xlsx-to-pdf Java, word-to-tiff Python: double slash;
manipulate-charts 2020: `//categories/`): an English-only change would queue all their translations (~105 files).
**Left:** 80 links in translations waiting for retranslation (mostly barcode-for-healthcare, Heroku Java app).

**Batch 4f, one-paragraph translations (5 Dec, pushed 689588f1a0, **deployed and verified live 5 Dec: 47 of 47 match the English structure**; found by Shoaib Khan: "format is totally changed"):** 47 translations of the 3 July 2025 Cells posts had bare CR line endings, so live pages showed no headings, tables or lists (ja: 0 H2/H3/tables vs English 5/7/1). Converted to LF, text unchanged; build shows the English structure in every language. No retranslation. Only case on the fixed blogs. New check `post_line_endings_cr`.

**Deploy stopped, 5 Dec (b9ab0b50f4, pushed, deployed, verified):** the translation agent's retranslation dd5ec6ab4c of email-sending-using-aspose.email-cloud-in-heroku-java-app wrote the Hebrew abbreviation for email דוא"ל with a plain `"` inside `alt="…"` of a figure shortcode; Hugo 0.101 stopped ("got positional parameter 'ל'. Cannot mix named and positional parameters"). Quote replaced with gershayim ״; full build clean (194,618 files); live /he/ page shows it. New check `post_shortcode_param_broken` (plain `"` in a value, or a translated parameter name such as Hebrew `כיתוב=` / Japanese `キャプション=` for caption=). Dry run: blog.aspose.cloud 50 translated caption names (captions and alt texts lost, build fine), blog.conholdate.com 33 + 16 glued (`alt=""keterangan=`), conholdate.cloud and groupdocs.cloud 0. Fix (restore `alt`/`caption` from the English post) in a later batch. Translation agent: should never write a plain `"` or translate parameter names inside `{{< >}}` (note for its handoff).

**Batch 4e, url: trailing slash (5 Dec, pushed):** 2d268939a5 (611 files: 28 English posts + current translations) and b799d68342 (3 July 2025 Cells posts + 47 translations with bare CR line endings, missed by the first pass). English and translations in the same commit, nothing queued; 21 queued translations of glb-to-fbx-in-java left (retranslation brings the slash). Built site byte-identical before and after (194,338 files): a source-only fix. New check `post_url_no_trailing_slash` then counts only those 21.

**Batch 4d, junk redirects (4 Dec, 51cdd63404, deployed and verified live; agent-fixes row):** Left as is (Shoaib Khan, 4 Dec): /fi/, /nl/, /sv/, /yi/ answer 301 to home from a BunnyCDN edge rule, to be recreated later. Redirects.json 236 → 75. Removed
161: glued URLs, self-redirects, unsupported languages (79), tag/archive/search keys, non-English keys, typos and
scanner probes, image-file keys, /video/… → home. Kept: real post moves, old category/section addresses,
/zh-hant/ and one /zh-cn/; /feed → /index.xml; one chain collapsed. All 75 targets 200 live. The 943 dated keys
removed earlier pointed at 894 pages: 866 answer 200 directly, 22 are posts renamed today (200 at their new URL),
5 moved again (a kept entry sends them on), 1 no longer exists.

**Batch 4c pushed 4 Dec (04607af839..b91844e452), waits for Deploy Production - AWS.** Also b91844e452: 20 English
posts lose `– ® ’` in their `url:` (3 clicks in 16 months, no redirects; Chinese April 2017 newsletter →
`/total/aspose-newsletter-april-2017-chinese-version/`, its URL would have matched the English one). **Rule (Shoaib
Khan, 4 Dec):** a post written in Japanese or Chinese keeps its Japanese or Chinese URL (41 posts checked: all written
in that language); only English posts must have English URLs.

**Batch 4c, dated addresses removed (4 Dec; Shoaib Khan: "no need for such non
sense redirections, we should actually remove those all"):** Search Console Aug 2025 – Nov 2026: 0 clicks to any
dated address (220 impressions); no post links one.
- 04607af839: the 4 posts whose own `url:` was dated (2014–2017 newsletters, two Japanese/Chinese) get English
  `/imaging/…`, `/total/…` URLs; **no** redirect added, 2 aliases removed.
- c9e30128ec: Redirects.json 1,179 → 236 (943 dated keys removed; the rest byte-identical).
- faab418d0a: dated `aliases:` removed from 60 English-only posts (no translation queued).
- Build 194,304 files (−61 alias pages), no `/20xx/` folder left. Old addresses answer 404 after the deploy.
- Left: the other 236 keys (e.g. `/bg/archives/`, 3 junk keys with a URL glued on), to review with Shoaib Khan.

**Batch 4b (pushed 4 Dec):** dda65f4d4f the 5 held English posts (Shoaib Khan, 4 Dec: fix even if
their translations get retranslated); a2fd61457a trailing slash (epub-to-pdf, 22 files); 295feed83a links the scan
missed (9 email links with spaces in the URL, 1 cut-off French link); 95bdc07f23 last dated links (66, 2 posts). Build
194,367 files, no errors. After it: 0 dated links and 0 slash-less links in content/.
**Scan gaps found:** links with spaces in the URL or cut off before `)` are not parsed; dated links whose live fetch
did not redirect were not counted. New checks needed: `link_date_url`, `link_no_trailing_slash` (both exact, from
the repo).

## Scan 5: rescan after batches 4d–4f and the build fix (5 Dec 2026, 23:20–23:42 PKT; snapshot 2026-12-06-2)

Health **68 → 68** (crawl 91 → 82 from the 6 new checks, on-page 90 → 91, languages 85, AI 100); issue types 33 → 35;
open items 14,881 → 14,784; items fixed 23,713. Runs: discovery 9, crawl 45, AI 46, speed 47, text 48, links 49, repo
50. Live page archived first (2026-12-06).

| Change | Items |
|---|---|
| Resolved: `llms_txt_charset`, `redirect_self_loop` (4), `redirect_key_malformed` (70) | — |
| New `post_shortcode_param_broken` | 50 translated caption names (older translations) |
| New `post_url_no_trailing_slash` | 21 (queued glb-to-fbx-in-java translations) |
| New `link_no_trailing_slash` | 3, Cells team's migrate-…-sdk posts of 4 Dec (java, net, nodejs) → the 4.0 upgrade post |
| `link_broken` | 1: nodejs post line 496 `/cells/convert-excel-file-to-word-in-nodejs/` (no such post; Java/C# versions exist) |
| `post_front_matter_broken` | 1: index.tr.md of excel-spaces-line-breaks-fix, `\'` in a double-quoted summary (Hugo accepts, PyYAML not); was hidden while the file had bare CR endings |
| `text_leftover` (new) / `text_typo` 1 → 3 | ar excel-words-case-fix description "minimal"; 3 sampled typos |
| Fewer | link_missing_translation 59 → 39, translation_stale 84 → 64, link_redirected 21 → 1, title/description duplicates 3,718/1,859 → 2,479/1,240 (sample) |

Proposed next batch: CLAUDE.md handoff "Session handoff (Sat 2026-12-05/06)".

## Plan (same order as blog.conholdate.com; SK's rules apply)

1. ~~Full scan with all checks~~ done (Scan 1). ~~Queue report~~ done.
2. ~~**English body check**~~ done 2 Dec (Scan 2); next: review its 29 rows in context. English body check on posts with queued translations (`scripts/ops/english_body_check.py --tenant
   aspose.cloud`), review every finding in context (CSV `review` column).
3. Show SK the findings by type with samples; propose fixes per batch, **English first** for queued posts (TR-10),
   current translations only otherwise (TR-9), ISSUE rows where a fix drops a needed retranslation; items left to
   retranslation go to `reports/aspose.cloud/after-retranslation.csv` (TR-11). The 6 duplicate URLs need the blog
   developer's call (which post stays), as on blog.conholdate.com.
4. Carry over the proven fixes: playbook "Fix catalogue" rows 1–24 (head order, x-default, tag/search/archives
   noindex, section page noindex, llms.txt at build, menu ids, language names, RTL; links, front matter, titles,
   covers, cut posts). Check sheet: `docs/check-sheet.md`.
5. Each blog push needs SK's approval; build-diff template changes with Hugo 0.101; verify live after SK's deploy;
   agent-fixes rows; rescan and snapshot.

## Batch 5: links of the Cells migrate posts (9 Dec 2026)

- **Slash fix:** the Cells 4.0 upgrade link without its trailing `/` in the 3 migrate-…-sdk posts of 4 Dec. By 9 Dec
  the translation agent had copied it into all 63 translations, so 66 files (one line each; target exists in all 22
  languages). Blog commit 335b285376 (local 110ae0794e, rebased on push), deployed, **verified live 18 of 18 pages**
  (10 Dec; rechecked 12 Dec en/de/ja); agent-fixes row 138864f.
- **Broken link, open:** "Convert Excel to Word in Node.js" → `/cells/convert-excel-file-to-word-in-nodejs/` in the
  nodejs post's Related Articles (22 files); no such post. Options and recommendation (drop the line) in the CLAUDE.md
  handoff, Monday item 4; waits for Shoaib Khan.

## Redirects hiding translations (11 Dec 2026)

Found by the Hosting check (2 of 3,000 sitemap pages answered 301): 8 Redirects.json keys sent a translated URL to the
English post although the translation exists and is in the sitemap (6 languages of words/convert-odt-to-word-using-python,
es of words/html-to-docx-conversion-using-csharp and slides/add-animation-to-powerpoint-using-dotnet-rest-api; keys
added Dec 2024 and Jan 2026). Shoaib Khan: remove. Blog commit 78f1583ef9 (Redirects.json 75 → 67 keys), pushed by Shoaib
Khan 11 Dec; **verified live 10:05 UTC: 48 of 48 requests answer 200, no deploy needed.** For ~3 minutes after the push
the answers were mixed (200/301 per request, past the CDN, all from x-cluster prod-02): Ceph's redirect servers pick up
a Redirects.json change live, but not all at once. Agent-fixes row added.
New repo check `redirect_hides_post` (broken; a Redirects.json source that is a published post URL in any language):
finds these 8 on the file before 78f1583ef9; dry run 11 Dec on the fixed blogs: aspose.cloud 0, conholdate.cloud 0,
conholdate.com 0, groupdocs.cloud 0. blog.aspose.com and blog.groupdocs.com not run (waiting blogs); the hosting check
saw 1 sampled blog.aspose.com sitemap page answer 301, so expect it there at its round.

## QA host noindex (11 Dec 2026)

blog-qa.aspose.cloud answered `index, follow` (found by the Hosting check; Shoaib Khan: fix urgently). Fixed in the blog repo
(QA build reads params `env: staging`, `noIndex: true` from config-staging.yml; head.html writes `noindex, nofollow`
for them), pushed by Shoaib Khan, QA workflow run by the agent; **verified 11 Dec: 64 of 64 sampled QA pages noindex,
nofollow**, production unchanged. Infra asked for an `X-Robots-Tag: noindex, nofollow` header on every QA host as well.

## Scan 14 Dec 2026 (first after the Ceph move)

- Health 68 → **68**; issue types 35 → 29; open items 14,784 → 14,373; 459 items fixed. Snapshot 2026-12-14-2.
- Closed: `link_missing_translation` 39, `translation_stale` 64, `post_url_no_trailing_slash` 21, `link_no_trailing_slash` 3,
  `link_redirected` 1, `post_front_matter_broken` 1.
- `link_broken` 1 → 22: the Node.js Excel-to-Word link copied into 21 translations (8bc3044f, f447d213). Shoaib Khan,
  14 Dec: drop the line; **23d572a5ab pushed** (22 files, English and translations together). Waits for the next Ceph
  production deploy; then live check + agent-fixes row.
- Sampled title/description duplicates moved only with the sample (title 4 → 5 of 22 sampled posts), not new damage.
- **No-slash URLs** (`slash_redirect_temporary`): since the Ceph move they answer 200 without a redirect (AWS: 302).
  The check first closed the issue by mistake; it now counts a plain 200 too (3834d48) and the issue is open again.
  Canonical checked on one page: correct. Fix = server 301 (infra message, point 4).
- 23d572a5ab deployed (Ceph production 14 Dec 18:39 UTC), **verified live 15 Dec** (en, de, ja, ar, zh, fr: link gone);
  agent-fixes row 2ce10d3.

## Batch 6: captions and Arabic leftover (15 Dec 2026; deployed, verified live 16 Dec)

None of the posts is queued (queue report 15 Dec) or touched by the agent since November.

| Commit | Fix | Check |
|---|---|---|
| 9bf9f2dfe5 | 50 figure shortcodes in 21 translations of 5 old posts (2020–2021): translated parameter name (`título`, `キャプション`, `คำบรรยายภาพ`, `başlık`, `כיתוב`, `캡션`, `заголовок`) → `caption=`; 3 Hebrew lines also glued to `alt=""` (space added). Values unchanged | `post_shortcode_param_broken` 50 → 0 (grep); Hugo 0.101 build of html-to-xps: 5 figcaptions in every language (live: en 5, he/ja/es 3) |
| af3ad913ec | ar text-case API post: "مع جهد minimal" → "بأقل جهد" in description and intro | `text_leftover` 1 |

After the deploy: live figcaption count on html-to-xps (he, ja, es → 5) and the ar description; agent-fixes rows.
Tool: `scripts/ops/hugo_check.py --keep DIR` keeps the built pages for inspection.

## Copied seoTitles: cause (15 Dec 2026)

Not the post authors: the WordPress to Hugo import of 1 Sep 2022. 545 of the 547 wrong seoTitles came in with it (543
lines untouched since, 2 reworded in a Dec 2024 commit); the other 2 (Cells "Find It, Fix It, Validate Every Link", 8 Oct and 24 Nov 2026) have a fitting seoTitle: their problem is
two posts on one URL.

- **Old site was right:** 16 of 16 wrong-titled posts found in the Internet Archive (WordPress 5.x, 2019 to Aug 2022)
  showed their own title; 34 more sampled posts had no copy. The 8 without a description there carry another post's now;
  the 8 (2019 to 2021) with one kept it. So the import filled empty fields.
- **Carried forward by date:** all 891 imported posts have a seoTitle and a description, none empty. Sorted by date, the
  shared titles form 164 runs (755 in random order); where a title fits a post of its group (31 groups of 3+), that post
  is first or in the first quarter in 29. The import script itself was not found, so the reused-variable bug is inferred.
- **For the fix:** write a fitting seoTitle and description per post (7c below).
- Review page: `scripts/ops/seo_title_copied.py --proposals reports/aspose.cloud/seo-title-proposals.json` (local only,
  names authors). Run it before a fix is applied: it reads the current files.

| Step | Posts | State 15 Dec |
|---|---|---|
| 7a translated, wrong seoTitle | 27 | blog commit 5f6d1668b2, pushed 15 Dec: 594 seoTitles (English + 21 languages), 88 descriptions (4 email posts); 594 of 594 pages right in a Hugo 0.101 build. 29 translations in 9 of these posts still had the English description: translated, blog commit 76d66931a4, pushed 15 Dec |
| 7b English only, with impressions | 59 | blog commit bef1d3d77c, pushed 15 Dec: 59 seoTitles, 57 descriptions (2 fitted) |
| 7c English only, no impressions | 459 | blog commit 9313b8d677, pushed 15 Dec: 459 seoTitles written, 429 copied descriptions replaced, 30 kept |
| 7d unclear, read one by one | 45 | 13 already fit; Zapier done in e8eb502fcb; 31 were wrong: blog commit 4a630a0fd8, pushed 15 Dec (26 English-only with description, 5 translated posts in 22 languages; 136 of 136 pages right in a Hugo build) |

**English text left in translations (15 Dec, found by Shoaib Khan on a Georgian page):** scan of all 12,701 translations
with `scripts/ops/english_left_in_translations.py <blog repo>`: 44 page titles, 105 seoTitles, 87 descriptions. Titles:
translated, blog commit 9bdeb26d95, pushed 15 Dec (44 of 44 H1s right in a Hugo build). seoTitles and
descriptions: 4 posts had a wrong English seoTitle (FBX to PDF, PDF to MobiXML, PDF to Word, Aspose.PDF instead of
Aspose.Words), corrected in all 22 languages, the Zapier post also got a real description (blog commit e8eb502fcb); the other
90 seoTitles and 70 descriptions translated (blog commit 75645ac522); both pushed 15 Dec. Rescan: 0 left.
Trap: a description can span several lines in the front matter; a one-line replace leaves the rest behind and breaks
the file. Parse every changed file before committing. Half-translated titles: next section.

**Half-translated and mistranslated titles, typos (15 Dec; 7 commits, deployed, verified live 16 Dec).** The queue report's 35
candidates (item F11) were far too few. 1,245 files; front matter only, except "DPF" in the text of 2 posts (44 files).

| Blog commit | What | Values, files |
|---|---|---|
| 34aa876ba2 | English pieces in titles and seoTitles translated ("HTML to PDF in .NET \| Convertire pagine web"); literal `\"` around titles of 4 to 6 posts removed (74 values); Arabic PDF no longer "People's Defence Forces" | 942 in 806 |
| 83960486a0 | "Word" had been translated as an ordinary word ("Da parola a JPG"; Word to MD as "to the doctor of medicine"), Markdown as a price reduction, TIFF as an Arabic brawl; jğeg is JPEG (0 clicks in 16 months; the tag stays) | 362 in 268 |
| e16f1bd79f | Typos DPF, JPT, JGP, PDT, JSOn, HTMl, PageNumbder, Viso, "eplace text", "to to"; "CSV to JSON Tutorial in Node.JS: a Quick" completed in 22 languages (title, seoTitle, caption) | 301 lines in 219 |
| a17b8ea65d | PDF bookmarks post: seoTitle was about splitting Word files | 22 |
| bfa816c9b8 | English pieces in descriptions translated ("HTML to XPS Converter"); the same sentences in 49 summaries | 254 files |
| 0681af1d4e | PDF to JPG Node.js post: stray first line `description: "de.js"` removed (the page used the second) | 22 files |
| 090d1bb6ab | Titles, seoTitles and descriptions with words of another script (Chinese, Arabic, Russian, Korean) in ka, th, fa | 15 in 11 |

Checks: every changed front matter parses; Hugo 0.101 build: title, H1 and description right on all 1,222 published files
but 2 Georgian ones, which share their URL with another post (`post_url_duplicate`, known); 23 files are drafts.
The translations were not read by a native speaker.
`english_left_in_translations.py` now also finds half-translated and mistranslated texts; on 15 Dec it finds none in
12,701 translations ("Mail Merge" and product names are allowed).
**FAQ data and summaries (15 Dec; 2 commits, deployed, verified live 16 Dec):**

| Blog commit | What | Files |
|---|---|---|
| 17464ea171 | `faqs:` and `steps:` repaired: literal `\"`, translated key names, lines outside the list; 2 English posts (pdf/2025-10-14, pdf/2025-10-16) kept 1 of 3 questions; 2 lost questions restored in 13 translations of the second; 29 English or mixed texts translated | 252 |
| 46bc8b4ab3 | 11 summaries with words of another script, 1 Hebrew one with English words | 12 |

Checks: no FAQ text lost against the old files, post texts untouched, Hugo 0.101 build right for all 260 files.
**The theme does not read `faqs:` or `steps:`** and pages carry no FAQPage data, so 17464ea171 changes nothing live.
129 English posts have `faqs:`; 122 show an FAQ in the text.

**Covers, categories, authors, captions (15 Dec; 4 commits, pushed 16 Dec):**

| Blog commit | What | Files |
|---|---|---|
| 501aac0e35 | Cover block rebuilt with the English post's image (block flattened, key translated, `\"`); 21 translations of the JSON to XML post pointed to images/jsontoxml.jpeg, a file that does not exist (404 live) | 596 |
| 72a68fbcf8 | Categories as in the English post (translated, `\"` or lost) | 165 |
| 3bb6b0d296 | Author without `\"` | 22 |
| b80f947cbe | Captions and alt texts: 3 posts had another subject's caption in all 22 languages, English included (cells/2025-10-11-encrypt-excel: watermark; pdf/2025-07-23-convert-pdf-to-html: HTML to PDF; cells/2025-11-05-convert-json-to-xml: CSV to JSON); English or garbled ones translated, "Word" as an ordinary word | 200 |

Checks: rescan finds no lost or damaged cover, category or author; post texts untouched; Hugo 0.101 build with images: 599 of
599 covers shown and their file exists (the other 39 files are category fixes in 3 posts without a cover in English).
**Found:** (a, fixed below) `og:image` and `twitter:image` point to /images/<file> at the site root, not to the post's
folder: 404 on every page tried, English too (theme opengraph.html, twitter_cards.html, schema_json.html use absURL unless
`cover.relative: true`); (b, fixed below) tags with `\"` 118, tags lost 45; not fixed: (c) harmless doubled keys: `faqs:` in
cells/2026-10-04-turn-spreadsheet-conversion-into-a-one-liner, `categories:` in words/2025-05-14-convert-word-to-jpg-in-nodejs;
(d) the encrypt-excel post's `faqs:` data speaks of watermarks. No check yet for damaged FAQ data, doubled keys or og:image 404.
The English fixes make 22 posts outdated for the translation queue and restart its 72 h wait.

**Share images and tags (16 Dec; 2 commits, pushed):**

| Blog commit | What | Files |
|---|---|---|
| d5d5404ad2 | `og:image`, `twitter:image` and the JSON-LD image use the cover file's real address: new layouts/partials/cover_url.html; opengraph, twitter_cards and schema_json copied from the theme to layouts/partials/templates with only the image lines changed | 4 |
| d9fa296998 | Tags as in the English post (`\"` 118, lost 45, translated or different 637), `scripts/ops/taxonomy_fix.py --keys`, then `--tags`; two leftover translated keys removed | 800 |

Checks: 12,701 of 12,701 translations have the English tags; only tags changed. Hugo 0.101 build of 210 posts: image file
exists for og, twitter and JSON-LD on 3,564 of 3,564 pages with a cover file; no tag URL with `\` or a quote.
**Trap:** `.gitignore` lists opengraph.html, twitter_cards.html and extend_footer.html (2024 leftovers): `git add -f`.
**Found, not fixed:** (a) cells/2026-10-25-turn-spreadsheets-into-smart-work-with-ai: cover file never uploaded, the folder holds
another post's image (advanced-workbook-management-patterns.jpg); broken cover in 22 languages, image needed from the Cells
team; (b, fixed below) `#` tags in 29 English posts; (c) posts
without a cover have no share image (10,380 files); (d) the same og:image fault is not checked on the other blogs.

**Tag names (16 Dec; 4 commits, deployed, verified live 16 Dec):**

| Blog commit | What | Files |
|---|---|---|
| d981243e7e | C# → csharp (`taxonomy_fix.py --hash`) | 638 |
| 54cc464de1 | .NET → dotnet, Node.js → nodejs, C++ → cpp, PDF/A → PDF-A, `.glb` → glb, brackets, `?`, `&amp;` (`scripts/ops/tag_names.py --symbols`) | 913 |
| 2b7c162836 | Typos corrected (15 tags); removed: a drug name on an HTML to Markdown post, a car brand's catalog searches, another site's name, two person names, empty tags (`--fixes`) | 275 |
| 357c8a57cb | Same tag twice in a post, once kept (`--duplicates`) | 446 |

Live test of the old tag links: 14 C# tags 404 (`#` inside the tag); a `#` at the end is dropped by Hugo (`/tag/epub-to-pdf-c/`, 200);
`.NET` and `node.js` tags answer 200 on this blog (unlike blog.groupdocs.cloud, 26 Nov), so those were tidied, not repaired.
Kept on purpose: product names (`aspose.words-cloud`) and version numbers, all 200.
Checks: 1,897 files, only tags changed; Hugo 0.101 build of 108 posts: 13,344 tag links, none cut, every one has its page.
15 translations queued for retranslation were left alone (tasks/2016-02-16-new-node.js-sdk…: 13, pdf/2021-08-26-convert-jpg-to-pdf-in-csharp: es, ja).
**New checks (16 Dec, before the rescan):** `social_image_broken` (crawl), `post_cover_file_missing`, `post_faq_damaged`,
`post_tag_untidy`, `post_front_matter_key_twice`, `translation_mixed_script` (repo). Proof on the state of 13 Dec: tags 1,162, FAQ
244, double keys 55, script 12. Now: cover file 22 (one post), tags 13 (queued), double keys 2 (English, harmless), FAQ 6 (TXT to
CSV barcode post, missed earlier; fixed in 26603963de, pushed 16 Dec, goes live with the next deploy). Dry run on the fixed blogs (a real dip at their next scan):
conholdate.com tags 791, FAQ 87, double keys 8, script 4; groupdocs.cloud tags 1,197, FAQ 256, double keys 38, script 1;
conholdate.cloud none. Not a check: captions about another subject and half-translated titles (need judgement).
Not done: one post uses the category `Aspose.Pdf Cloud Product Family` (others `Aspose.PDF`; same URL, harmless).

7c (Shoaib Khan, 15 Dec: write a fitting title, do not just remove the wrong one; proper SEO in mind): titles and
descriptions written from each post's title, headings and feature list. Rules: search phrase first (task, format, language), product and
version last; title 40 to 65 wide, description 110 to 160; none repeated; every number, month and product name must occur in
the post. An internal-LLM draft of 15 posts was dropped (it changed meanings). Build check, Hugo 0.101: 458 of 459 pages
right, no duplicate descriptions; 1 is a draft.
Expect impressions to fall on some posts after the fix: the copied titles also drew unrelated searches (the GIF to DICOM
post: 1,762 impressions for "c# pdf to png", Sep 2025 to Dec 2026). Judge by clicks and fitting queries.

## Scan 16 Dec 2026 (after batches 6 and 7, share images, tags; snapshot 2026-12-16-2)

Deploy run 49750088102 (357c8a57cb) finished 08:33 UTC. Live check: 157 of 158 sampled changed pages right (4,880 files
changed); the exception is the post whose cover file was never uploaded. Scan 13:38 to 13:46 PKT, 90 pages crawled, no errors.

| | 14 Dec | 16 Dec |
|---|---|---|
| Health | 68 | **86** |
| Crawl & indexing / On-page / Languages / AI | 82 / 91 / 95 / 100 | 98 / 93 / 95 / 100 |
| Issue types | 29 | 21 (6 new checks counted) |
| Open items | 14,373 | 9,749 |

- Closed: duplicate titles and descriptions (both sampled estimates), damaged tag URLs, escaped front matter 591, lost covers 401,
  untranslated text 238, junk tag URLs 220, caption names 50, broken links 22, typos, garbled and leftover words.
- Down: `translation_taxonomy_differs` 804 → 15, `post_seo_title_copied` 573 → 10, `text_topic_mismatch` 38 → 5,
  `title_length` 1,278 → 656, `post_title_length` 2,681 → 2,476.
- The 10 `post_seo_title_copied` left are pairs of posts on the same subject (e.g. two "Convert JSON to XLSX in Node.js" posts,
  21 Sep and 23 Oct): merge or tell apart, a content decision.
- `translation_stale` 19, real: cells/2024-09-27-replace-text-in-excel-csharp. The English description was corrected 15 Dec;
  most translations still end with "data conversion approach", the Arabic one is about TSV to CSV. Fix here, 19 descriptions.
- Broken, next: `post_url_duplicate` 308, `code_fence_misplaced` 214, `post_cover_file_missing` 22 (one post; the Cells team
  has to supply the image), `translated_url_mismatch` 1 (cells/2024-05-29-merge-excel-in-csharp/index.fr.md, url under /fa/).
- Largest count left: `post_description_length` 5,430 and `post_title_length` 2,476, low value.

## Duplicate URL pairs (16–17 Dec; nothing deleted yet)

`post_url_duplicate` 308 = **7 pairs** × 22 languages × 2 posts. Hugo builds only one post of each pair; the other is hidden.
Recommended (not approved yet): keep the post live now, delete the hidden one in all languages (154 files), no redirects
(same address). In every pair the same author wrote both posts.

| # | Address | Keep (live) | Delete (hidden) | Author | Text match |
|---|---|---|---|---|---|
| 1 | `/html/docx-to-html-conversion-in-php-high-fidelity-tutorial/` | html/2026-07-24-… (d1eaee44d4) | barcode/2026-07-24-… (862dc64e6a, auto-merge) | Muhammad Mustafa | 100% |
| 2 | `/html/complete-html-to-jpg-conversion-tutorial-in-python/` | html/2026-07-31-… (044bfda986) | barcode/2026-07-31-… (ea04b4d4c4, auto-merge) | Muhammad Mustafa | 100% |
| 3 | `/cells/find-it-fix-it-validate-every-link/` | cells/2026-11-24-… (c468092f6c) | cells/2026-10-08-… (60d7de8d0a) | Roy Wang (Cells) | 97% |
| 4 | `/cells/convert-excel-to-html-in-java/` | 2024-01-19 | 2022-09-08 | Nayyer Shahbaz (left) | different text; 1 click / 23 impr. |
| 5 | `/cells/convert-excel-to-html-in-csharp/` | 2024-01-18 | 2023-02-09 | Nayyer Shahbaz | 1 / 106 |
| 6 | `/cells/convert-excel-to-csv-in-csharp/` | 2024-01-25 | 2023-02-10 | Nayyer Shahbaz | 1 / 109 |
| 7 | `/pdf/convert-epub-to-pdf-in-csharp/` | 2026-01-01 | 2021-09-08 | Nayyer Shahbaz | 0 / 3 |

- **Two more clashes, harmless while drafts:** `/imaging/convert-png-to-jpg-in-java/` (draft imaging/2024-10-29-…, its
  title says JPG to PNG) and `/pdf/annotate-pdf-documents-in-csharp/` (draft pdf/2023-05-08-…, same title). Left alone.
- **Alert to the authors (17 Dec):** WordPress post draft (HTML, internal blog, Big Brother theme) mentioning Muhammad
  Mustafa (pairs 1–2, and 4–7 as Nayyer Shahbaz's replacement) and Roy Wang (pair 3), Shoaib Khan in cc; reply asked by
  **Thu 24 Dec**. The draft and the author list are private, outside the repo (memory `private-author-list`). Posted or not:
  ask Shoaib Khan. Delete nothing before the replies.
- **French merge-excel url under `/fa/`** (`translated_url_mismatch` 1): independent of the replies, one line
  (`/fr/cells/merge-excel-files-in-csharp/`); offered 17 Dec, not done.

## Content commits checked, 17 Dec (optimizer, Muhammad Mustafa)

Read-only check (Shoaib Khan asked). Six commits on four posts, all live since the 17 Dec production deploy:

| Commit | What |
|---|---|
| d0f4ba1676 (16 Dec) | Excel watermark post, th: new title/description, no-code steps, 3 FAQs |
| 0b129e7bf9, 7baf7712bd (16 Dec) | Merge JPEG post **moved /imaging/ → /pdf/** in 22 languages, redirects added (old 301, new 200 in 5 sampled languages); fa code rewritten |
| 6edd331f96 (17 Dec) | Compress Excel post, tr only: new C# code, v4.0 cURL, steps, image |
| 75cab69267, 71561e5a2a (17 Dec) | Excel watermark post ru/fr: new code and images; cURL corrected (it uploaded a file instead of setting the watermark) |

Found (re-checked 22 Dec; items 3–6 are seed findings in `tenants/aspose.cloud.seed-findings.yaml`, item 1 is counted by
`link_redirected` at the next scan):

| # | Issue | State 22 Dec |
|---|---|---|
| 1 | 88 links to the old `/imaging/` address of the Merge JPEG post (4 posts × 22: extract TIFF frame, JPG to PNG, PNG to PDF, Word to PDF in Dart) | open |
| 2 | Image `jpg-merge.png` 1.3 MB | **fixed by Mustafa** (acfb28c087, 17 Dec) |
| 3 | 9 old addresses in the blog's `data/llms_popular.json` | open (seed-ai-01) |
| 4 | ru code comments "каждой листа" → "каждого листа" (lines 59, 108) | open (seed-onpage-01) |
| 5 | Compress Excel: new code only in tr; English + 20 languages keep the old code. Ask Mustafa: English first | open (seed-content-02) |
| 6 | fa PDF annotation post (retranslated 15 Dec): English model line "Here are the steps in Persian, to match the code comments:" (line 120) | open (seed-content-01) |

Offered: fix 1, 3, 4, 6 (one commit per fix type, push asks). Not done.

## Since the 16 Dec scan (state 22 Dec; check before the next scan)

- **Commits** (no merges, 16 Dec 14:00 PKT → 22 Dec): optimizer `mustafabutt-dev` 17 ("replicate … optimization" #112–#115,
  English title/meta optimizations, image size), translation agent 23 retranslation commits, Farhan Raza 2 ("Enhance blog posts
  (manual instructions)", 17 and 19 Dec). 215 content files changed since 5f99277716. Run
  `scripts/ops/translation_commit_check.py --tenant aspose.cloud --since 2026-12-16` and the English body check on them.
- **Deploys** (Ceph): production 17, 18, 21 and 22 Dec (latest 732316d976, 22 Dec 09:53 UTC, success). 26603963de (FAQ data,
  6 files) is live since 17 Dec. Not live yet: 9cde714d35, 5cde77d0b1 (22 Dec, optimizer).
- **Decision open (Shoaib Khan, not urgent):** the theme ignores `faqs:` and `steps:` (no FAQPage data; 129 English posts
  have FAQs). A small template change; expected gain modest (Google shows FAQ results for few sites). Recommended after the
  broken items.
- **Next here, in order:** the 7 pairs (after the replies), French url, `code_fence_misplaced` 214, the 19 replace-text
  descriptions, the 17 Dec items above, 10 `post_seo_title_copied` pairs (content decision), cover image from the Cells team.

## Scan 22 Dec 2026 and fix batch 8 (local, waits for push)

Five blogs scanned in parallel (`scripts/ops/scan_parallel.sh`), live page archived first; snapshot "Full scan 22 Dec
(five blogs in parallel)". The scan read the repo **before** batch 8 (made in a separate worktree meanwhile).

- Health 86 → **79**; issue types 21 → 28; open items 9,749 → 9,823. Causes: the four seed findings of 17 Dec now count
  (new area "content" 95), and two new findings from the 42 commits since 16 Dec:
  - `translation_mixed_script` 1: ka description of pdf/2021-12-03-convert-image-pdf-to-text-pdf-using-python has the Greek
    word "ώστε" (translation agent's retranslation).
  - `post_faq_damaged` 1: th Excel watermark post has 7 FAQs, the English post 4. The optimizer added 3 FAQs on 16 Dec
    (d0f4ba1676) on purpose; the translation now differs from English (a retranslation would drop them). Shoaib Khan's call.
- Shoaib Khan, 22 Dec: seed-content-02 (compress-excel code only in tr): no need to ask, Mustafa is testing something.

**Batch 8 (branch `hr-fixes-2026-12-22`, worktree; one commit per fix type; Hugo 0.101 build before/after compared):**

| Commit | What | Files |
|---|---|---|
| 24d4a31b14 | Merge JPEG links → its /pdf/ address (all 22 targets 200) | 88 |
| 34702416eb | llms_popular.json: 9 entries → /pdf/ (the old ones matched no page: the post had dropped out of the most-read list) | 1 |
| 61a427fc2e | ru watermark post: "каждого листа" in two code comments | 1 |
| 6605b402f0 | fa PDF annotation post: model's English line removed | 1 |
| f12b2e33f9 | fr merge Excel post: url /fr/… (was /fa/…; the French page was 404) | 1 |
| 1b2dda2f35 | 7 hidden duplicate posts removed (pairs table above; Shoaib Khan, 22 Dec: delete as planned, table shown first) | 166 |

Build check: 149,594 pages; the French page appears; 721 HTML files go (the removed pages, plus listing pages and tag
pages emptied by them); sitemaps lose only those entries; no SEO tag in `<body>`; 154 pages of the 7 kept posts: 0
missing images before and after. Translation queue: the 4 English posts with relinked Merge JPEG links show as
outdated (72 h wait restarts).

**FAQ data for search engines (Shoaib Khan, 22 Dec: yes), held:** of 2,772 posts with `faqs:`, only 745 show the
questions in the text; 2,027 keep them in front matter only. Google allows FAQPage markup only for questions readers
can see (else a manual action is possible). Options given to Shoaib Khan: (A) the theme shows an FAQ section from
`faqs:` at the end of posts whose text has none, plus FAQPage data on all (recommended); (B) data only on the 745.
- **Cover image asked from Roy Wang (Cells), 22 Dec:** Shoaib Khan commented on the alerts blog
  (https://conholdatealerts.wordpress.com/2026/12/21/blog-aspose-cloud-broken-links-2026-12-21/comment-page-1/#comment-13456):
  `images/turn-spreadsheets-into-smart-work-with-ai.jpg` missing (cover 404 in 22 languages; the folder holds
  advanced-workbook-management-patterns.jpg instead).

### Batch 8, 23 Dec: rebased and one more commit (still local, waits for the push go)

- Branch `hr-fixes-2026-12-22` rebased onto master 1dfdadc611 (clean). New ids: 4a0e5604c0 (88 links), 7dc09f97c9
  (llms most read), c26e5d885a (ru), b5b2146ecb (fa line), 0b637a7248 (fr url), d1a5b350e7 (7 hidden duplicates).
- **c7626131e1 `code_fence_misplaced`:** 79 translations of 5 Barcode Cloud posts (May–June 2026) had extra bare ```
  lines inside code samples (translation agent, before its 28 Nov fix): the rest of the code showed as text, `# ----`
  comments as headings. Tool `scripts/ops/fence_fix.py` (drops extra bare fences so the fences equal the English post's;
  never the fence next to a snippet marker; checks: fences pair up, code-fence check clean, markers have fences, same
  headings outside code as English, no code lines outside a block). First try picked the wrong fence in some files
  (`main()` left outside the block) and was thrown away before committing; the marker rule and the outside-code check
  came from that. None of the posts queued (queue report 23 Dec). 147 lines removed.
- **Left:** 10 translations (modify-pptx it/ru, csv-to-html Java ar/fa/ka/pt/vi, pptx-to-odp he/hu/ko: blocks differ
  from English otherwise) and 37 English posts of 2014–2016 (by hand). After the fix: 214 → about 47 items expected.
- **Pushed 23 Dec (Shoaib Khan's go):** master 1dfdadc611..c7626131e1 (7 commits). Full Hugo 0.101 build of the branch
  clean before the push (4 min 54 s); de speaker-notes page: one H1 (title), 8 code blocks as in English. **Waits for
  Deploy Production - Ceph**, then live check + agent-fixes rows.
- **Deploy 23 Dec failed, site unchanged:** Deploy Production - Ceph run 51297861438 (started 09:27 UTC by the agent
  on Shoaib Khan's go) built fine, then Ceph answered `403 Forbidden` on ListObjectsV2 (s3.dynabic.com,
  bucket blog-aspose-cloud) before any upload; live checked: home 200, the French page still 404. Same 403 on: this
  blog's staging (23 Dec 06:51), blog.conholdate.com staging (22 and 23 Dec), blog.aspose.com production job3 tags
  (22 Dec 12:51; its jobs 1–2 had uploaded). Working: blog.groupdocs.cloud and blog.conholdate.cloud (23 Dec). Last
  good blog.aspose.cloud production: 22 Dec 09:53 UTC. Cause on the Ceph side (keys or bucket permissions); infra to
  check. Batch 8 stays pushed; deploy again once Ceph accepts the keys.


## Fix batch 9, 30 Dec 2026 (local, branch hr-fixes-2026-12-30, waits for push)

**Deploys still failing:** every Deploy Production/Staging - Ceph since 23 Dec (last 29 Dec 10:30 UTC, run
52501442332) stops on the same Ceph `403 Forbidden` (ListObjectsV2); infra is on it (Shoaib Khan, 30 Dec). Batch 8 is
pushed, not live. **Rule while deploys fail (Shoaib Khan, 30 Dec):** Redirects.json applies on commit, before any
deploy, so no Redirects.json change unless every target answers 200 live now; no URL changes that need a redirect.
Checked: Redirects.json unchanged since the last good deploy (732316d976, 22 Dec).

**Checked first:** translation commits since 16 Dec (`translation_commit_check.py --since 2026-12-16`): 362 files, 107
headings kept in English in 107 files (the translation agent's open bug of 1 Dec; some are product names) and 4
"Related" lines in English: left to the translation agent. English body check on queued posts: 1 finding, false
(`''` is the API's real value). The 19 replace-text descriptions: already right since the 18 Dec retranslation.

| Commit | Fix | Files |
|---|---|---|
| a6a6f68224 | Greek words in Georgian (ώστε, μπορείτε, πρόγραμμα, πλήρης, είτε, μπορούთ) → Georgian; ka csv-to-txt conclusion (English + Greek) fully Georgian | 16 |
| f865e9b8e6 | Code samples split by the model in csv-to-html Java (ar, fa, ka, pt, vi) and modify-pptx (it, ru): English sample back with the translated comments (`scripts/ops/snippet_restore.py`) | 7 |
| bebb5b5c5e | Link titles answered by the model with invented code (unoconv, python-pptx, OpenXml): pptx-to-odp he/hu/ko, ppt-to-html ko, mpp-to-pdf tr; 147 lines removed | 5 |
| 2d4b40a77b | replace-text fa: English contents list written `[x] (#id)` (plain text) and heading translated; `{(#id)}` heading id (fa, th) | 2 |
| 0671bf50c3 | 58 heading ids written `{# id}`, `{##id}`, `{(#id)}` or translated → English id (`scripts/ops/heading_id_fix.py`); pdf-to-jpg-nodejs and xls-to-sql English + 21 each | 58 |

- Full Hugo 0.101 build clean (twice); rebuilt pages: code blocks as in English (csv-to-html 12, modify-pptx 12),
  no Greek, no invented code, one id per heading. None of the posts queued (queue report 30 Dec: 55 queued in 3 posts).
- `code_fence_misplaced`: the 10 translations left on 23 Dec are fixed (7 restored, 3 were the link damage); 37 English
  posts of 2014–2016 remain (by hand).
- **Gists in translations (Shoaib Khan asked 30 Dec):** older translations show gist code inline with translated
  comments (an earlier translation method); the agent since a22f921 (27 Nov) keeps code and gist shortcodes as in
  English. The 3 pptx-to-odp translations keep their inline code.

**New checks (repo audit, tested, dry run 30 Dec):**

| Check | blog.aspose.cloud master / after batch 9 | conholdate.com | groupdocs.cloud | conholdate.cloud |
|---|---|---|---|---|
| `post_link_text_replaced` (broken) | 5 / 0 | 0 | 2 (ko, ja parser posts) | 0 |
| `post_heading_id_broken` | 60 / 1→0 | 110 in 73 files | 109 in 106 files | 0 |
| `translation_mixed_script`, now also the body | 173 / 165 | 41 | 38 | 0 |

- **Pushed 31 Dec (Shoaib Khan's go):** master 907bc0bad8..0671bf50c3 (5 commits). Waits for a working Deploy
  Production - Ceph (still 403 on 30 Dec), then live check + agent-fixes rows, together with batch 8.
- **Decided 31 Dec (Shoaib Khan): Georgian gets the sentence fix, later** (option B below), not ISSUE rows. Of the 165,
  153 were written before the agent's 27 Nov fix and 12 after it (all ka, 29 Nov to 25 Dec): the current agent still
  makes it, so it also needs a guard (see "Translation agent" in CLAUDE.md).

**Was open, decided above:** 165 translations here with words of another script in the text, mostly
Georgian (Chinese inside words, Russian sentences, Arabic, Devanagari), then Thai and Hebrew: real, too many to patch
word by word. Options: ISSUE rows to retranslate them (ka first), or a scripted fix that retranslates only the damaged
sentences.
