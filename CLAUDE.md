# Site Health & Recovery Agents

Domain-agnostic agents that audit a web property, report what is broken, not optimized, incorrect or improvable, and (in a later phase) fix it. Pilot tenant: **aspose.app** and all of its subdomains.

**Goal:** grow organic traffic from classic search and AI answer engines (SEO, GEO, AEO, AIO).

**Owner:** SK. This file is the master brief. A copy lives in the claude.ai Project "aspose.app Health Recovery Agents"; Claude Code in VS Code cannot write to it, so when this file changes meaningfully, tell SK so he can refresh the Project copy.

**Impact record:** [docs/impact.md](docs/impact.md) holds the figures for announcing the agent (before → after per blog, headline figures with commits, dated search baseline); add to it in the same session as each verified fix round and each monthly search reading (Shoaib Khan, 28 Nov).

**Keep this file current:** when a decision is made, a fact is confirmed or a build step finishes, update the relevant section (Status, Seed findings, Open items) in the same session. New issues found by hand go into `tenants/<tenant>.seed-findings.yaml` (or become a check, so fixes count), never only into prose.

## Notes structure (SK, 2026-11-11: "we should keep noting things")

- **Per-blog log:** `docs/blogs/<host>.md`: facts (deploy, Hugo, Redirects.json live or at deploy), findings with decisions, fixes with commit and verification, plan state, what was learned. Updated in the same session as each step. First: [docs/blogs/blog.conholdate.com.md](docs/blogs/blog.conholdate.com.md).
- **Playbook:** [docs/playbook.md](docs/playbook.md): the scan → fix → verify order, rules for blog-repo changes and for our own audit, URL rules, traps.
- **This file:** brief, current state and decisions; dated history below moves out over time.
- **Current program (SK, 2026-11-11):** scan and fix blog.conholdate.com first (plan A1–A6 scan improvements, B1–B6 fixes, C verify; state in its log), then the other blogs the same way.

**Hosting page (11 Dec 2026, Shoaib Khan):** `/hosting/` on our site shows where each blog and its QA host is served from
(Ceph/AWS) and whether it serves correctly; Ceph/AWS labels beside the blogs on every page. Data `reports/hosting.json`,
refresh with `.venv/bin/python scripts/ops/hosting_check.py` (~10 min) after each migration step, then commit + push.
State 11 Dec: five blogs on Ceph (groupdocs.cloud repointed 10–11 Dec), blog.groupdocs.com + its QA on AWS.

## Pending and next (consolidated Tue 2026-12-22 from every session since 11 Dec; read this first)

**State 30 Dec:**
- **blog.aspose.cloud batch 9 PUSHED 31 Dec** (907bc0bad8..0671bf50c3, 5 commits: Greek words in Georgian, 7 split
  code samples, 5 link titles answered with invented code, replace-text fa contents, 58 heading ids); full build
  clean; waits for a working Ceph deploy with batch 8. Table in its log "Fix batch 9".
- **Deploys of blog.aspose.cloud still fail** (Ceph 403, every run 23–29 Dec); batch 8 pushed, not live. **While
  deploys fail, Redirects.json applies on commit (Shoaib Khan): no Redirects.json change unless every target is 200
  live now, no URL change that needs a redirect.**
- **New checks 30 Dec** (`post_link_text_replaced`, `post_heading_id_broken`, `translation_mixed_script` on the body;
  dry-run counts in the blog log): real dips at the next scans of conholdate.com (110 heading ids, 41 mixed script)
  and groupdocs.cloud (109, 38, 2 link texts). Tools: `scripts/ops/snippet_restore.py`, `heading_id_fix.py`.
- **Decided 31 Dec (Shoaib Khan): sentence fix for Georgian, later.** 165 blog.aspose.cloud translations (mostly ka,
  then th, he) hold words of another script in the text; 12 of them written after 27 Nov (all ka), so the agent
  still makes it.
- **Translation agent fixes (31 Dec; repo-local commit email set 31 Dec):**
  (1) url always ends with `/` (decided 12 Dec, `update_url_with_language`): not started; (2) headings left in
  English: still happening, 107 in 362 files 16–29 Dec (handoff 1 Dec): not started; (3) words of another script:
  **built, agent b0102e6, pushed to GitHub 31 Dec** (GitLab mirror at 73c7a6c, 24 Nov: 8 commits behind, not
  diverged; the agent runs from GitHub; push `gitlab main` from the office network when asked) (`script_check.py`; chunk retried, after 3 attempts kept in
  English; titles/descriptions/FAQs too; 453 tests; flags the same 165 blog.aspose.cloud files as our audit; live
  test 34 Georgian paragraphs clean).
  Code blocks, shortcodes, heading ids and link lists: clean in everything written since 27 Nov.

**State 22 Dec, evening:**
- **blog.aspose.cloud batch 8 PUSHED 23 Dec** (1dfdadc611..c7626131e1, 7 commits; 7th = 79 split code blocks):
  waits for Deploy Production - Ceph, then live check + agent-fixes rows. Old note:
  (worktree `/private/tmp/claude-503/s/597993181233/scratchpad/acb`, scratch: may vanish on reboot; the commits live in
  the blog clone's .git). Merge with `git -C <blog clone> merge --ff-only hr-fixes-2026-12-22` (after `git pull`), push,
  then a production deploy; table in its log "Scan 22 Dec 2026 and fix batch 8". If the worktree is gone: `git worktree prune`.
- **Full scans 22 Dec of five blogs (parallel; blog.aspose.com left out):** aspose.cloud 86 → 79, groupdocs.cloud 97 → 91,
  conholdate.com 79 → 66, conholdate.cloud 100 → 83, groupdocs.com 50 → 36. Almost all from the 16 Dec checks counting
  for the first time (biggest: broken share images, real, same theme fix as blog.aspose.cloud d5d5404ad2). Two false
  results caught and removed before publishing (groupdocs.com covers: check fixed; groupdocs.cloud speed glitch).
  Numbers per blog in their logs, "Scan 22 Dec 2026".
- Home cards: header band (subdomain + Ceph/AWS) in its own colour (2293689, live).
- New helpers: `scripts/ops/archive_live.py "<when>" <tenants…>` (download live pages into the archives, stops on a failed
  download), `scripts/ops/scan_parallel.sh <tenants…>` (full scans at once, ~30 min for five), `build_pair.sh` 6th
  argument = Hugo config (blog.aspose.cloud and blog.groupdocs.cloud: `config.yml`), `drop_false_items.py` also takes
  `post_cover_file_missing`. Trap: the report counts every repo-file run of the newest day, so after a same-day rerun
  delete the superseded run files before the snapshot.
- Local clones behind origin (pull before work): aspose-blog 72, conholdate-blog 58, groupdocs-cloud-blog 7.
- GitLab: caught up 22 Dec evening (1b07115). Its 403 "only available from internal networks" means off the office
  network, not a login problem: credentials do not help, connect and push again.
- Translation agent clone has **no repo-local commit email**: set it before committing there.

**Shoaib Khan's answers, 22 Dec:** FAQ data: yes (held: see item 4); delete the 7 hidden posts (table shown first, done
locally); fix the 17 Dec items (done locally); compress-excel: no need, Mustafa is testing; runner: later; cover image:
later; the post is live on the private blog.

**Waiting for Shoaib Khan (answers or actions):**

| # | What | Since | Where noted |
|---|---|---|---|
| 1 | ~~Push go for batch 8~~ pushed 23 Dec; deploy run 51297861438 **failed: Ceph 403 Forbidden** (also aspose.cloud QA, conholdate.com QA, aspose.com tags job since 22 Dec); still failing 29 Dec, infra fixing (30 Dec): then deploy again | 22 Dec | blog log "fix batch 8" |
| 2 | Duplicate-post alert: posted? (posts deleted locally anyway, his go 22 Dec) | 17 Dec | log "Duplicate URL pairs" |
| 3 | FAQ data: option A (theme shows an FAQ section from `faqs:` where the text has none + FAQPage data on all; recommended) or B (data only on the 745 posts that show their FAQs). Google allows FAQ markup only for visible questions | 22 Dec | blog log, batch 8 |
| 4 | th watermark post: keep the optimizer's 3 extra FAQs (translation then differs from English) or align with English | 22 Dec | blog log, scan 22 Dec |
| 5 | Deploy schedule (12 Dec proposal, explained again 22 Dec): approve? Then crons in the 5 workflow repos + point 5 of the infra message | 12 Dec | 11 Dec handoff, Sat 12 Dec addendum |
| 6 | Infra message not sent (22 Dec: "what was this about?", explained). Send it? | 11 Dec | `docs/ceph-migration/infra-message-2026-12-11.md` |
| 7 | GitLab runner for the weekly scan (later). Mac shell runner or infra Linux VM (2 CPU, 4 GB, 20 GB); never paste the `glrt-` token | 14 Dec | 14 Dec notes, `.gitlab-ci.yml` |
| 8 | Cover image for "Turn Spreadsheets into Smart Work with AI" (Roy Wang, Cells; /cells/turn-spreadsheets-into-smart-work-with-ai/) | 16 Dec | issue register |
| 9 | Older: API key in the public groupdocs-cloud gists (rotation); notes to the generator/optimizer owners; translation-agent handoffs sent (headings 1 Dec, shortcode params 5 Dec); dedicated LLM key; delete the old service account; GitLab force-push off | Nov | handoffs below |
| 10 | Announcement: live post says "Its in queue" ("It's queued"); tell me if fixed in WordPress | 21 Dec | docs/announcement/README.md |

**Next work (my side, in order; blog pushes ask):**
1. **Translation agent url slash (decided 12 Dec, not started):** `update_url_with_language`
   (`tools/translation_agent/translator.py:370`) still only prefixes `/<lang>`; make it always end with `/`, tests (slash
   missing, present, prefix already there); push asks. Then per blog: English `url:` first, then translations (check that a
   slash-only English commit does not queue a retranslation).
2. **blog.aspose.cloud:** after batch 8 is live, verify it and add agent-fixes rows; check the 42 commits since 16 Dec with
   `translation_commit_check.py --since 2026-12-16` and the English body check; then `code_fence_misplaced` 214, the 19
   replace-text descriptions, the ka Greek word.
3. **Share images (`social_image_broken`) on conholdate.com 6,460, groupdocs.cloud 2,522, conholdate.cloud 115:** port the
   blog.aspose.cloud theme fix (d5d5404ad2, `layouts/partials/cover_url.html`) in each blog's round (build diff first).
4. **Audit fix:** `url_part_unsafe` dot rule overstated on blog.groupdocs.com (`/tag/.net/` 301 → `/tag/net/` 200 there);
   test the rule live per host.
5. **Next blog round when Shoaib Khan says:** blog.conholdate.com or blog.groupdocs.cloud (new-check dips waiting, counts in
   their logs); blog.aspose.com (14 sitemap 404s, 1 hidden translation, dated links before removing redirects) later.
6. **Weekly GitLab scan step 2** (scan job) after the runner exists.

**Dates:** ~26 Dec llms.txt most-read refresh on blog.groupdocs.cloud (`scripts/ops/llms_popular.py --top 30`, approved
commit); end of Dec and end of Jan search readings in `docs/impact.md` (end of Jan = first fair after/before, Google
recrawl).

**Closed since 11 Dec (for reference):** Monday items 1–2 (pulls, blog.aspose.com Ceph runs verified 15 Dec); item 4
(Node.js line dropped 23d572a5ab; captions, ar leftover and tr `\'` gone by the 16 Dec scan); item 6 (announced 18 Dec);
26603963de live since the 17 Dec deploy; the 1.3 MB Merge JPEG image (Mustafa, acfb28c087).

## Session notes (Wed 2026-12-16; read after the 22 Dec list above)

- **blog.aspose.cloud: health 68 (14 Dec) → 86 (16 Dec)**, issue types 29 → 21, open items 14,373 → 9,749, 53 agent-fixes
  rows, snapshot 2026-12-16-2. Titles, descriptions, FAQ data, covers, captions, share images and tags fixed, deployed, verified
  live (log: "Scan 16 Dec 2026"). 26603963de (FAQ data, 6 files) went live with the 17 Dec deploy; nothing local in the blog repo.
- **Six new checks:** `social_image_broken`, `post_cover_file_missing`, `post_faq_damaged`, `post_tag_untidy`,
  `post_front_matter_key_twice`, `translation_mixed_script`. They cause a real dip on blog.conholdate.com and
  blog.groupdocs.cloud at their next scan (counts in the blog log). Tool: `scripts/ops/tag_names.py`.
- **Next on blog.aspose.cloud:** `post_url_duplicate` 308, `code_fence_misplaced` 214, 19 descriptions of
  replace-text-in-excel-csharp, the French merge-excel url under /fa/. Cells team: cover image for "Turn Spreadsheets into Smart
  Work with AI".

## Session notes (Mon 2026-12-14; read after the 16 Dec notes above)

- **Full scans of the four fixed blogs, run in parallel (~10 min in all; own data folders, no shared output):** health
  unchanged: conholdate.cloud 100, groupdocs.cloud 97, conholdate.com 79, aspose.cloud 68. Open items rose on
  conholdate.com and groupdocs.cloud only from the 4–5 Dec checks counting there for the first time. Numbers per blog:
  their logs, "Scan 14 Dec 2026". Live pages archived first; snapshots 2026-12-14 / -2.
- **Slash check extended (3834d48):** on Ceph a URL without `/` answers 200 without a redirect; the check had closed the
  issue on four blogs by mistake. Same check name, issue open again.
- **blog.aspose.cloud 23d572a5ab:** Node.js Excel-to-Word line dropped (22 files; Shoaib Khan's choice). Deployed,
  **verified live 15 Dec** (en, de, ja, ar: link gone, Related Articles intact); agent-fixes row 2ce10d3.
- **blog.aspose.com Ceph production run 48853783110 (Fri 11 Dec) failed** in job2 "Build Skeleton Site" (runner lost, no
  log; cause unconfirmed, CPU/memory possible): posts deployed, home pages, sitemaps, tags and the Bunny purge not. Failed
  jobs re-run 14 Dec 11:20 UTC (Shoaib Khan): **succeeded** (job2 2 h 25 min, job3 tags 1 h 11 min, purge OK); the
  scheduled run 49361889583 (14 Dec 18:34–21:58 UTC) succeeded too. Live check 15 Dec: home pages (en/de/ja/ar),
  sitemaps, robots.txt, newest posts (8–9 Dec, en + de), tag and category pages 200, `br`, `index, follow`.
- **Infra message not sent yet** (Shoaib Khan, 14 Dec); its main points re-tested 14 Dec, text updated. **Point 5
  added 15 Dec** (Shoaib Khan): infra's scheduler starts the 10 nightly runs by workflow_dispatch at the proposed
  times (table of repos, branches, workflow files in the message). The schedule itself is approved by asking for it.
  Open: once their job runs, the GitHub crons (fallback) would start a second run hours later; move or drop them then.
- Production home pages of all five Ceph blogs: 200, `index, follow` (QA noindex did not leak).
- **Weekly scan on GitLab (Shoaib Khan asked 14 Dec; step 1 of 2 built):** `.gitlab-ci.yml` has only `runner-check`
  (manual "Run pipeline" or a schedule, never a push): shows the runner, whether its files survive between runs (run it
  twice) and which addresses it reaches (`scripts/ops/runner_check.py`). `BLOG_REPOS_DIR` moves every `local_path` to
  `<dir>/<same folder name>` for a scan machine. The scan job comes after the result. Proposed, not confirmed: the four
  fixed blogs, Mondays 09:00 PKT, results on a `scan/<date>` branch, reviewed before publishing; `data/` moves to the
  runner, and then only GitLab scans (two places = finding histories drift apart).
- **Trap:** in a chained archive + snapshot command, stop when the download fails (use `curl -f`; Python's urllib has no
  CA certificates here). The live page must be archived before the snapshot is taken.

## Session handoff (Fri 2026-12-11, end of week; read after the 14 Dec notes above)

**Week 7–11 Dec = AWS → Ceph switch of five blogs** (blog.aspose.com, blog.aspose.cloud, blog.groupdocs.cloud,
blog.conholdate.com, blog.conholdate.cloud + their QA hosts). All served from Ceph and deploying only to Ceph,
verified live; nothing waits locally in any repo (checked 11 Dec evening, all repo-local emails set). **Full notes,
per-host status, open items: `docs/ceph-migration/README.md` section "WEEKEND HANDOFF, Fri 11 Dec"** (local only,
not committed: Shoaib Khan, 8 Dec). Live view: `/hosting/` page (`scripts/ops/hosting_check.py`, see Notes structure).

| Done 10–11 Dec | Where | State |
|---|---|---|
| Ceph workflow fixes (aws-chunked checksum env, .txt charset, Bunny purge `/*`, concurrency, checkout v4) | aspose-cloud-blog 0e9b197729..7976efde63; conholdate-blog-workflows ec9a116..6682aa7; aspose-blog-workflows dcb99ff..ba5c0c5 (also posts without `--size-only`, sitemap + .txt refresh, `full_upload` input, cron 03:00 UTC, QA tags incl. categories/search); groupdocs.cloud + conholdate.cloud done 9 Dec | pushed, run, verified live; agent-fixes rows 138864f, 3e73344 |
| AWS workflows disabled + schedule commented | aspose-blog-workflows 78c0814 (10 workflows), aspose-cloud-blog c2b67ed830, conholdate-blog-workflows 4ffc253, blog.conholdate.cloud e22d5e9, groupdocs-cloud-blog bfb02b7d (11 Dec, after SUP-14050 closed) | pushed; `gh workflow enable <id>` undoes |
| blog.aspose.com full upload (rewrites every aws-chunked object) | Ceph Production run 48720632568, 4 h 27 min (QA 48547975752: 5 h 44 min) | verified: br, charset, 60/60 pages |
| blog.aspose.cloud: Cells 4.0 link slash (66 files) | blog 335b285376 | deployed, verified 18/18 |
| blog.aspose.cloud: 8 redirects hiding translations | blog 78f1583ef9; new check `redirect_hides_post` 2a38982 | verified live (6e99aad) |
| QA noindex on blog-qa.aspose.cloud, blog-qa.groupdocs.cloud, blog-qa.conholdate.com | config-staging.yml per repo | verified 64/64 each (a5337ef) |
| Hosting page `/hosting/`, Ceph/AWS labels on home cards | 3d66373, 7109c51, 94df379, 56530b3 | live |

**blog.aspose.com deploy times:** daily ≈ 2 h 40 – 3 h 10 (posts now always uploaded in full: +5 min; home pages
and tags keep `--size-only`). `full_upload` is a manual checkbox, default off; tick it only after a theme/template
change touching every page or an upload-setting change. Scheduled runs start 9–13 h late.

**Sat 12 Dec addendum: deploy schedule, proposed, not approved (nothing changed in any repo).** Shoaib Khan asked for
QA + production Ceph deploys finishing by 07:00 PKT, counting the translation runs. Measured: GitHub cron starts 2–15 h
late (translation scan 1–9 h); translation batches take aspose.com 5–5.5 h, aspose.cloud 2–6 h, conholdate.com
3–5.5 h, the other two ~1 min. Proposal (PKT): translation scan 17:00 → done ~22:30; blog.aspose.com production 01:00
→ ~04:30; QA of the four smaller blogs 03:00–03:30; their production 05:00–05:30 → ~06:15; second translation scan
moved 05:00 → 07:00 PKT (his repo, his call). Holds only with an external trigger (infra cron calling GitHub's
workflow-dispatch API for the 10 runs; GitHub crons kept as fallback). Current crons, full table and pending steps:
`docs/ceph-migration/README.md` "SAT 12 DEC ADDENDUM" (local).

**Monday, in order:**
0. Deploy schedule: get Shoaib Khan's go on the proposal above; then cron changes in the 5 workflow repos (one commit
   each, he pushes; translation agent if agreed) and point 5 (external trigger) in the infra message, then send it.
1. `git pull --ff-only` in our repo and the blog repos; check `git config --local user.email` in each.
2. blog.aspose.com: first scheduled Ceph run after the fixes: job times (expect ≈ 3 h) and live check (br, charset,
   fresh pages; two old aws-chunked pages seen before the full upload: recheck); refresh `/hosting/`. Also: production
   home pages of aspose.cloud, groupdocs.cloud, conholdate.com still `index, follow` after their scheduled deploys
   (QA noindex must not leak). blog.aspose.com: 14 sitemap 404s (translations at the wrong address) and 1 hidden
   translation seen 11 Dec, for its own round.
3. Ask Shoaib Khan: infra message `docs/ceph-migration/infra-message-2026-12-11.md` sent? (QA X-Robots-Tag header,
   QA redirects 403, QA missing page 403 → 404, production no-slash 200 → 301); AWS buckets/CloudFront/Lambda removal
   asked? (then delete AWS secrets from the repos).
4. blog.aspose.cloud small batch still open (from the 5 Dec handoff below): broken Node.js link
   `/cells/convert-excel-file-to-word-in-nodejs/` (Shoaib Khan's choice: link the Java post or drop the line), tr `\'`
   summary, ar "minimal", the 50 translated caption names; one commit per fix type, push asks.
   **Node.js link, options shown 9 Dec (no answer yet):** it sits in "Related Articles" of
   cells/2026-12-04-migrate-from-old-to-new-model-in-nodejs-sdk (English line 496, translations line 503: 22 files;
   no Node.js Excel-to-Word post exists). A = Java post `/cells/convert-excel-file-to-word-in-java/` (Dec 2025, 22
   languages; retitle the link "… in Java" in all 22), B = .NET post
   `/cells/export-excel-data-to-word-documents-using-asposecells-cloud-sdk-for-dotnet/` (Nov 2026), C = drop the line
   (**recommended**: the list's other titles say "in Node.js").
5. Then the open list of the 5 Dec handoff below (tag clean-up, duplicates, next blog when Shoaib Khan says).
6. **Announcement of the agent: ANNOUNCED Fri 18 Dec 2026** on the private team blog (members only; WordPress dates the post 19 Dec) (https://professionalizeagents.wordpress.com/2026/12/19/blog-health-recovery-agent-problems-found-fixed-and-checked-live/; draft synced with it 21 Dec). Earlier state (full list: [docs/announcement/README.md](docs/announcement/README.md)):
   gallery https://claude.ai/artifact/Y7ofrVKR5VyN69jdKKzeDe (16 cases: 12 before/after, 4 open; private) and WordPress
   draft `docs/announcement/announcement-post.html` (problem incl. the different translation methods over the years,
   how the agent works, results, 7 translation screenshots, next plan). Done to 12 Dec: all shots, draft, figures
   checked, aspose.cloud case verified live. **Pending:** Shoaib Khan's sample posts → restyle; refresh figures (as of
   5 Dec) right before posting; maybe add the Ceph week as a highlight; upload `pairs/*.png` to WordPress. Found while
   shooting, in `docs/identified-issues.md`: conholdate.com "Table of Contents" English on translated posts (new),
   conholdate.cloud "Home" label still English, `post_body_cut_off` likely false positive on blog.groupdocs.com.
7. **Investigate: why some retranslated posts have a `url:` without the trailing slash** (Shoaib Khan, 12 Dec). Example
   blog.aspose.com: `url: /uk/email/render-emails-to-html-using-python`, same for `/ar/…`
   (email/2025-04-10-render-emails-in-html-using-python, retranslated 10 Dec, a925f113c6).
   **First look, 12 Dec:** the English `index.md` has no slash either, nor do the 21 translations, so here it is
   inherited: `update_url_with_language` in the translation agent (`tools/translation_agent/translator.py:370`,
   called at 461) only puts `/<lang>` before the English `url:` and never adds a slash. To do: count the
   affected posts per blog (English vs translation only: any translation without a slash whose English post has one is
   another cause).
   **Decided (Shoaib Khan, 12 Dec), for the week of 14 Dec:** (a) fix the translation agent:
   `update_url_with_language` always ends the URL with `/`, with tests (slash missing, slash present, language prefix
   already there); push asks; (b) add the slash to the English `url:` first, then its translations, in each blog's
   round, never in translations only. Before (b): check that a slash-only English commit does not queue the post for
   retranslation (it restarts the 72 h wait), and that the built site stays identical (it did on blog.aspose.cloud,
   661 files, batch 4e).

**Later (not blockers):** blog.aspose.com llms.txt (404, port F20) and its 3-step split review (tags job could run
beside home pages: ≈ 1 h less a day; check sync/--delete overlap first); its syncs never delete removed posts.
**On hold:** blog.groupdocs.com + its QA (AWS; GroupDocs Team; only on Shoaib Khan's explicit go).

## Session handoff (Sat 2026-12-05/06, end of week; superseded by the 11 Dec handoff above)

**blog.aspose.cloud: health 8 (2 Dec) → 33 (3 Dec) → 68 (4 Dec) → 68 (5 Dec rescan, 6 new checks counted)**; open
items 36,810 → 14,784; items fixed 23,713; 35 agent-fixes rows; snapshot 2026-12-06-2 (live archived first as
2026-12-06). **All blog commits through b9ab0b50f4 are pushed, deployed and verified live.** Nothing waits locally in any
repo (our repo at the handoff commit on origin + shoaibkhan; gitlab only answers from the internal network).
Log: [docs/blogs/blog.aspose.cloud.md](docs/blogs/blog.aspose.cloud.md) ("Batch 4f", "Deploy stopped, 5 Dec", "Scan 5").

| Done 5–6 Dec | Commit | State |
|---|---|---|
| 4e `url:` trailing slash, 661 files | blog 2d268939a5, b799d68342 | pushed; built site byte-identical; row added |
| 4f 47 one-paragraph translations (bare CR → LF), 3 Cells posts of July 2025 | blog 689588f1a0 | deployed, **verified live: 47 of 47 match the English structure**; row added |
| **Deploy stopped** (Hugo: "got positional parameter 'ל'"): translation agent's Hebrew retranslation dd5ec6ab4c wrote דוא"ל with a plain `"` inside a figure `alt="…"` | blog b9ab0b50f4 (`"` → gershayim ״) | full build clean, deployed, verified live; row added |
| New check `post_shortcode_param_broken` (plain `"` in a shortcode value, or a translated parameter name such as `כיתוב=` / `キャプション=` / `keterangan=` for caption=) + fix guide + test (229 pass) | ours 9087337 | dry run: aspose.cloud 50, conholdate.com 49 (33 translated names + 16 glued), conholdate.cloud 0, groupdocs.cloud 0 |
| Rescan blog.aspose.cloud | ours 03357f1 | 35 issue types (3 resolved, 4 new), see below |
| Handoff note for the translation agent's developer | this commit | [docs/handoffs/translation-agent-shortcode-params.md](docs/handoffs/translation-agent-shortcode-params.md) |

**Rescan 5 Dec, new items (all real):**

| Finding | Items | Where | Proposed fix |
|---|---|---|---|
| `post_shortcode_param_broken` | 50 | older translations (he, ja, …): captions + alt lost, build fine | restore `alt`/`caption` from the English post (one commit); skip queued translations |
| `post_url_no_trailing_slash` | 21 | queued translations of 3d/2024-10-09-glb-to-fbx-in-java | comes with retranslation (leave) |
| `link_no_trailing_slash` | 3 | Cells team's new posts of 4 Dec: cells/2026-12-04-migrate-from-old-to-new-model-in-{java,net,nodejs}-sdk (link to the 4.0 upgrade post) | add `/` |
| `link_broken` | 1 | same nodejs post line 496: `/cells/convert-excel-file-to-word-in-nodejs/` (no Node.js Excel-to-Word post exists) | Shoaib Khan decides: link the Java post or drop the line |
| `post_front_matter_broken` | 1 | cells/2025-07-15-spreadsheet-cleaning-api-excel-spaces-line-breaks-fix/index.tr.md summary has `\'` (July 2025; visible to our parser only since 4f made the file LF). Hugo accepts it, live fine; PyYAML rejects | `\'` → `'` (built site unchanged) |
| `text_leftover` | 1 | /ar/cells/spreadsheet-text-formatting-api/excel-words-case-fix/ description: stray "minimal" | check, fix in the ar file |
| `text_typo` | 3 (was 1) | sampled pages (heroku-ruby-on-rails, jpg-to-tiff-in-java, an imaging release post) | review |

Resolved by the rescan: `llms_txt_charset`, `redirect_self_loop`, `redirect_key_malformed`.

**Next session, in order:**
1. `git pull --ff-only` in our repo and the blog repo; check `git config --local user.email` in both.
2. Small blog.aspose.cloud batch (each blog push asks Shoaib Khan; one commit per fix type): the 3 slash links, the
   broken Node.js link (his choice), the tr `\'`, the ar "minimal", the 50 captions (fix tool: take `alt`/`caption`
   values from the English file's shortcode at the same position; check the queue tab first).
3. Remind Shoaib Khan: run `docs/handoffs/blog.aspose.cloud-issue-rows.sh` after the next translation scan; send the
   translation-agent note (shortcode params) with the earlier headings note.
4. Then the rest of the open list below, or the next blog when Shoaib Khan says (blog.conholdate.com or
   blog.groupdocs.cloud have the new-check dips waiting: conholdate.com 415 links + 3,884 url: without slash + 49
   shortcode params; groupdocs.cloud 114 dated links, 19 links, 2,013 url:, 7 non-English URLs). Other fixed blogs had
   no commits since their 4 Dec scans (checked 5 Dec).

**Open on blog.aspose.cloud (unchanged):** tag clean-up; duplicate titles/descriptions (onpage-0001 1,240,
onpage-0004 2,479); held English fixes (docs/handoffs/blog.aspose.cloud-held-english-fixes.patch); post_url_duplicate
308; url_part_unsafe 1,787; url_junk_served 219; ~80 links in queued translations.
**Announcement:** see item 6 of the 11 Dec handoff above.

## Session handoff (Fri 2026-12-04/05, end of week; next session Mon 7 Dec; superseded by the handoff above)

**blog.aspose.cloud: health 8 (2 Dec) → 33 (3 Dec) → 68 (4 Dec rescan)**, open items 36,810 → 14,881, 32 agent-fixes
rows. Every batch through 4e/4f is pushed; log: [docs/blogs/blog.aspose.cloud.md](docs/blogs/blog.aspose.cloud.md).

| Batch (blog commits) | State |
|---|---|
| 4 links, 4b, 4c dated URLs (no redirects), 20 English URLs without – ® ’ | deployed, verified live, rows added |
| 4d Redirects.json 236 → 75 (51cdd63404) | deployed, verified live, row added; BunnyCDN edge rule for /fi/ /nl/ /sv/ /yi/ left (Shoaib Khan: recreated later) |
| 4e url: trailing slash (2d268939a5, b799d68342; 661 files) | pushed 5 Dec; built site byte-identical, no deploy needed for it |
| 4f 47 one-paragraph translations, CR → LF (689588f1a0) | pushed 5 Dec; **waits for Shoaib Khan's deploy after the running translation batch** |

**5 Dec, later (Shoaib Khan):** announcement material in [docs/announcement/](docs/announcement/README.md): 12 before/after
cases (before = post rebuilt at `<fix>^` with `scripts/ops/render_rev.py`, after = live; shots by `scripts/ops/shot.py`,
Playwright + installed Chrome) + 4 open ones, gallery artifact https://claude.ai/artifact/Y7ofrVKR5VyN69jdKKzeDe, WordPress
post draft `announcement-post.html` (Shoaib Khan sends sample posts to match the style). Screenshots gitignored (bylines).
To review: blog.groupdocs.com `post_body_cut_off` flags a post ending in a normal list item (likely false positive).

**Monday, first:**
1. ~~Verify 4f live~~ **done 5 Dec** (47 of 47 match English; rows for 4e, 4f added, 35 rows). Same evening the
   deploy had stopped on a Hebrew retranslation (plain `"` in a figure `alt`, dd5ec6ab4c): fixed b9ab0b50f4, deployed,
   verified; new check `post_shortcode_param_broken` (dry run: aspose.cloud 50 translated caption names,
   conholdate.com 49). Fix batch for those 50 captions next; tell the translation agent's developer.
2. **blog.aspose.cloud rescanned 5 Dec night: health 68 (unchanged; crawl 91 → 82 from the new checks), 35 issue types
   (3 resolved: llms.txt charset, self-loop and junk redirects; 4 new: 50 translated caption names, 21 queued url:
   without /, 3 slash-less links + 1 broken link `/cells/convert-excel-file-to-word-in-nodejs/` in the Cells team's 3
   new migrate-…-sdk posts of 4 Dec, 1 tr summary with `\'` that PyYAML rejects and Hugo accepts), open items 14,784,
   snapshot 2026-12-06-2 (live archived as 2026-12-06).** Other fixed blogs: no commits since 4 Dec, no rescan needed.
   Old text of this step: if Shoaib Khan rescanned over the weekend, read the results; else rescan the fixed blogs (`run_cycle.py`, archive
   live pages first, snapshot). Expect dips from the new checks on blog.conholdate.com (415 links + 3,884 url:
   without slash) and blog.groupdocs.cloud (114 dated links, 19 links, 2,013 url:, 7 non-English URLs): real, not
   regressions. Check the translation batch's new files with `scripts/ops/translation_commit_check.py`.
3. Remind Shoaib Khan: after the next translation scan run `docs/handoffs/blog.aspose.cloud-issue-rows.sh`.

**New checks this week (repo audit, exact, tested):** `link_date_url`, `link_no_trailing_slash`, `post_url_dated`,
`post_url_no_trailing_slash`, `post_url_not_english` (posts written in Japanese/Chinese keep their URL), and
`post_line_endings_cr` (bare CR line breaks → one paragraph live). Rules (Shoaib Khan, 4 Dec; memory
`old-urls-no-redirects`): old dated/junk URLs get English URLs and **no** redirects; junk Redirects.json entries go.

**Open on blog.aspose.cloud:** tag clean-up; duplicate titles/descriptions; held English fixes (patch in
docs/handoffs/); llms.txt charset (live after its next content change); 21 queued translations of
glb-to-fbx-in-java (url slash comes with retranslation); ~80 links in queued translations.
**Next blogs (their own rounds):** same URL/redirect clean-up with the samples in the blog log (blog.aspose.com: fix
its 20,898 dated links before removing redirects; check Bing backlinks first). gitlab remote up to date again (5 Dec: new login in macOS Keychain; it answers only from the internal network).

## Session handoff (Tue–Wed 2026-12-01/02): blog.aspose.cloud round started

| Done | Commit | State |
|---|---|---|
| Full scans with the improved scanner: blog.aspose.cloud **49 → 8**, blog.conholdate.com **92 → 79**, blog.conholdate.cloud 100, blog.groupdocs.cloud 97 | 639f24b, cdadfeb | published 2 Dec (Shoaib Khan: "publish"); live pages archived as 2026-12-02, snapshots 2026-12-02-2 |
| blog.aspose.cloud drop = `post_secret_literal`: 37 distinct keys in 19,747 files (−40); placeholders **later** (Shoaib Khan, 2 Dec) | — | open; details in [docs/blogs/blog.aspose.cloud.md](docs/blogs/blog.aspose.cloud.md) "Scan 2" |
| blog.conholdate.com drop = tag findings expected from the dry run (`url_part_unsafe` 2,854 = `#` tags, −11.2; tag lists 837; junk tag URLs 22; fences 23) | — | waits for the tag clean-up go |
| Translation runs 28 Nov–1 Dec checked (529 files): code-block fix holds; **51 headings left in English** (technical-only headings excluded, Shoaib Khan) | cba5a1a, 052e04d | handoff [docs/handoffs/translation-agent-untranslated-headings.md](docs/handoffs/translation-agent-untranslated-headings.md) for the agent's developer; tool `scripts/ops/translation_commit_check.py` |
| Home cards: two small trend charts per subdomain (health, issues closed %), validated colours light + dark; chart closed % = card rule | cb8acc6 | live on both Pages sites (verified) |
| Home chart: health and closed % in **one** chart (both 0–100, one axis; Shoaib Khan) | c10a3a6 | live |
| **Light/dark switch on every page, dark by default** (Shoaib Khan): `core/theme.py` applied by `build_site.py` to all built pages except frozen snapshots; dark media blocks keyed to `data-theme`; choice in localStorage `theme`; tags inside `<script>`/`<style>` (page data such as "land in `<body>`") are never taken for real tags | this commit | tests `tests/test_theme.py` |
| blog.aspose.cloud queue report + English body check | 10f4e07 | 711 queued in 35 posts, 17 fix-here posts; 29 English findings in 18 posts to review |

| blog.aspose.cloud batch 1 (English of queued posts: 14 wording fixes, 7 cut-off posts, 6 posts' `#`/dot tags) | blog 2eab17d360, 251001e6cb, 4d26031cb7; ours c7e654d | deployed, **verified live 2 Dec**, 3 agent-fixes rows |
| blog.aspose.cloud batch 2 (15 template/config commits, incl. **cs/id removed**, **home title per language**) | blog 4d26031cb7..177b3b614c; ours 591072a + this commit | deployed, **verified live 3 Dec** (33 of 33), 15 agent-fixes rows; rescan: **health 8 → 33**, findings 52 → 37, snapshot 2026-12-03-2 |
| New check `title_keyword_list` (Shoaib Khan: "flag it"); playbook rows 32 (language without posts), 33 (keyword home title) | this commit | supported languages per blog = "config" tab of the translation queue sheet (memory) |

**4 Dec, evening: batches 4 (links), 4b, 4c (dated URLs: 4 posts + 943 Redirects.json keys + 60 aliases removed, no
redirects; 20 English URLs without – ® ’) pushed, deployed, verified live; rescan: blog.aspose.cloud health 33 → 68**,
findings 37 → 33, open items 36,470 → 14,881, 31 agent-fixes rows; snapshot 2026-12-04-2. Other fixed blogs rescanned
the same day, unchanged (conholdate.cloud 100, conholdate.com 79, groupdocs.cloud 97). Rule (Shoaib Khan): posts
written in Japanese/Chinese keep their URLs; no redirects for old URLs (memory `old-urls-no-redirects`). Next: the
other 236 Redirects.json keys, samples of slash/dated links on the other blogs, new checks built 4 Dec (repo audit, exact): `link_date_url`,
`link_no_trailing_slash`, `post_url_dated`, `post_url_no_trailing_slash`, `post_url_not_english` (Japanese/Chinese
posts exempt); dry run: aspose.cloud 681 slash-less url:, conholdate.com 415 links + 3,884 url:, groupdocs.cloud
114 dated links + 19 links + 2,013 url: + 7 non-English URLs. They count from each blog's next scan (a real dip).

**blog.aspose.cloud batch 3** (177b3b614c..2637f70ed1: llms.txt charset, Home label, all API keys, one signature):
pushed 4 Dec, **verified live 4 Dec** (keys gone on 85 sampled pages, Home label; llms.txt charset waits for its next content change). After the next scan: Shoaib Khan runs `docs/handoffs/blog.aspose.cloud-issue-rows.sh`. **Batch 4 links** (109e004a20..af5d667684, 1,616 links): local, waits for push approval; 5 English posts held (see blog log), repo-wide tag clean-up, duplicate
titles/descriptions. Held English fixes (pdf-to-html ruby, combine-word
C#, crop-image description) wait for their translations; 4 edits in
docs/handoffs/blog.aspose.cloud-held-english-fixes.patch; the combine-word C# fixes are in the blog log only. gitlab remote caught up 5 Dec (new login).

## Session handoff (Sat 2026-11-28; next session Mon 30 Nov)

**blog.groupdocs.cloud: health 54 (19 Nov) → 97 (28 Nov)**, issue types 39 → 13, open items 9,950 → 7,335, items
fixed 2,932, 46 agent-fixes rows; snapshot 2026-11-28-5. Log: [docs/blogs/blog.groupdocs.cloud.md](docs/blogs/blog.groupdocs.cloud.md)
(sections "Retranslation on the fixed agent", "csv-json retranslated", "Tag feeds and junk URLs").
**Impact record for announcing the agent:** [docs/impact.md](docs/impact.md) (before → after per blog, headline
figures with commits, dated search baseline); keep it current (memory `record-impact-figures`).

| Done 28 Nov | Commit | State |
|---|---|---|
| Translation agent bugs (code blocks split, conflict markers committed) fixed by Shoaib Khan | agent a22f921, 6a9002c | verified: 72 retranslated files clean (csv-to-jpg, json-to-html, combine-pdf, csv-json, display-word) |
| csv-json retranslated → 17 broken links gone | agent 17cd3cf0 | health 88 → 93 |
| Related article in 18 translations of add-watermark-to-word-in-java | c7ed9524 | verified live, health 97 |
| Tag/category/section RSS feeds off (only the home feed per language stays) | blog.groupdocs.cloud 9ba456d8, 0f95b95d; blog.conholdate.com b4e1cf38 | verified live; −43,241 / −43,801 files, 0 pages added |
| blog.conholdate.cloud feeds | none needed | its pre-0.73 `taxonomyTerm` config already had no tag feeds (build-checked) |
| New checks `taxonomy_feeds_built`, `url_junk_served` (structure step; playbook rows 30–31) | e71cbf1, 4d6d090 | blog.groupdocs.cloud: 0 / 0 (398 junk URLs Google knows, all 404) |
| Impact record | 5fc04dd | figures as of 28 Nov |

**Left on blog.groupdocs.cloud (~3 points, low value):** title/description lengths, missing H1 on sampled pages, one
typo, 84 translations with English titles (`post_text_untranslated`), 72 stale translations, body H1 in 1,156 posts.
Decided: fix only when a post is touched. Queue tab: 7 OUTDATED Low rows (batch 1 posts, zip-to-jpg).

**Open on blog.conholdate.com (fixed blog; last full scan 19 Nov, health 92; next round when Shoaib Khan says):**
22 translated tag pages answer 200 (`url_junk_served`, dry run; ru/vi/zh, e.g. `/ru/tag/обрезка-png-онлайн/` 525
impressions) = the batch 3a tag clean-up there (also `#` tags 2,821, tag lists 837, escaped 33, code fences 23).
A rescan would show these as new findings (real dip). Translation agent commits landed since 19 Nov.

**Open, with Shoaib Khan:**
1. API key still in the public gists (`groupdocs-cloud-gists`): rotation + gist edit by the key owner.
2. Notes to the generator's and optimizer's owners (stray ``` before `<!--[CODE_SNIPPET_END]-->`; U+2011 hyphens):
   sent or not.
3. GitLab token expired: our `gitlab` remote stops at b1540f9 (GitHub remotes complete).
4. Shareable impact page (artifact with charts): when he announces the agent ("sure", 28 Nov).
5. **Translation agent: headings left in English (1 Dec)**, handoff
   [docs/handoffs/translation-agent-untranslated-headings.md](docs/handoffs/translation-agent-untranslated-headings.md):
   51 headings in 51 of 529 files translated 28 Nov–1 Dec (technical-only headings excluded); everything else in those
   runs clean (code-block fix holds). Tool: `scripts/ops/translation_commit_check.py --tenant <t> --since <date>`.

**Dates:** llms.txt most-read refresh on blog.groupdocs.cloud ~26 Dec (approved commit, `scripts/ops/llms_popular.py
--top 30`); impact record search readings end of December and end of January (first fair comparison).

**Monday 30 Nov: blog.aspose.cloud** (full steps in the 27 Nov handoff below), with playbook rows 1–31: also check
its `outputs` (feeds) and junk URLs; the new checks run in its first full scan (it is the blog in the round, so they
count). Never on blog.aspose.com / blog.groupdocs.com before their rounds.

**Operating notes learned 28 Nov:**
- `scripts/audit_structure.py` run alone needs `.env` loaded (`set -a; source .env; set +a`); `run_cycle.py` loads it.
- Build diffs of ~100k-page blogs need ~10 GB each; the disk had 4 GB free and a build was cut short silently
  (whole languages missing): check `df -h`, delete builds right after the diff (21 GB free at close).
- blog.groupdocs.cloud builds with `config.yml` only (`scripts/ops/build_pair.sh` assumes `config-production.yml`:
  build by hand there); the conholdate blogs use `config.yml,config-production.yml`.
- The translation agent can push while a scan runs: pull again before saying "not translated yet".
- `ruff check .` shows ~100 findings from older code under newer ruff rules (baseline); check only changed files.
- Before a rescan's snapshot, archive the live page if it changed since the last snapshot (agent-fixes rows do).

## Session handoff (Mon 2026-11-23, evening)

**blog.groupdocs.cloud fix round started** (log: [docs/blogs/blog.groupdocs.cloud.md](docs/blogs/blog.groupdocs.cloud.md),
"Scan 2" and "Fix batch 1"). Quick scan after SK's pull: the translation agent's retranslation batch (288 files, 17
posts) fixed 456 items and added none; snapshot 2026-11-23-2 live (health 54, open items 9,950 → 9,512). Batch 1
(**1b509e71**, 11 English fixes + 1 broken link in 8 queued posts) **pushed 23 Nov**.

**Tomorrow morning (SK):**
1. Verify batch 1 live (after the 01:00/03:00 UTC cron or SK's manual deploy): the 8 English pages show the fixes
   (e.g. "Cloud REST API" on /conversion/convert-excel-spreadsheets-to-pdf-using-ruby/); add the
   `reports/groupdocs.cloud/agent-fixes.json` row.
2. **Batch 2, template fixes** (playbook Fix catalogue): head order (OG/Twitter in `<body>` on 56,079 pages), x-default
   (missing on all 100,364), page 2+ `noindex, follow` + self canonical (row 25), llms.txt at build, zh-hant menu id,
   5 language names, RTL ar/fa, 18 section `_index` pages, translated home description. Build-diff with Hugo 0.101
   (`scripts/ops/build_pair.sh`; ~100k pages per build, the file diff takes minutes).
3. Open for SK: duplicate URLs (asked the blog developer; builds flip compare-excel translations at random); literal
   client_id/secret in 2 English posts + 36 translations (rotate, then replace: batch 3 or sooner); message to the
   optimizer's owner (U+2011 hyphens; the seoTitle point was my misreading, dropped) drafted in chat 23 Nov.

## Session handoff (Thu 2026-11-27, end of week; next session Mon 30 Nov)

**blog.groupdocs.cloud round done for now: health 54 (19 Nov) → 87 (27 Nov), issue types 39 → 16, open items 9,950 →
7,550.** Every batch pushed, deployed by Shoaib Khan and verified live; 43 agent-fixes rows. Full detail per batch in
[docs/blogs/blog.groupdocs.cloud.md](docs/blogs/blog.groupdocs.cloud.md) (batches 1, 2, 3a, 3, 3b, 4, 5, llms.txt most read).

| Batch | What (one commit per fix type, Shoaib Khan 26 Nov) |
|---|---|
| 1 | 11 English fixes in queued posts (TR-10) |
| 2 | 12 template/config commits: head order, x-default, noindex tags/search/archives/section/page 2+, llms.txt at build, language names, RTL, zh-hant menu, home descriptions, section `_index` |
| 3a | dot tags merged, `c#` → csharp, escaped/translated tags and categories, translated keys, llms.txt charset, Home label |
| llms | llms.txt 30 most read (Search Console, 3 months, `data/llms_popular.json`, `scripts/ops/llms_popular.py --top 30`) + 70 newest; "Last updated" uses `_updated`; **monthly refresh as an approved commit, next ~26 Dec** |
| 3 | `\"` 488 files, covers 220, 494 category links, dated/damaged/wrong-language links, split-URL remainders, code fences (generator stray, glued, empty, 2018 post) |
| 3b | API key → placeholders (1,766 files), French slug + redirect, Redirects.json 507 → 447 (60 junk removed, feeds → /index.xml, 12 newsletter keys kept), tr caption, ko home link |
| 4 | 49 copied seoTitles removed; 6 tutorials got written seoTitles in 19 languages |
| 5 | git conflict markers (committed by the translation agent) removed; last 36 key copies replaced |

**New checks this week (all tested, dry-run on fixed blogs only):** `url_part_unsafe`, `translation_taxonomy_differs`,
`code_fence_misplaced`, `link_split_remainder`, `post_secret_literal`, `post_seo_title_copied`, `post_merge_conflict`;
`post_body_cut_off` accepts sign-offs; structure step skips tag pages that 404/redirect; `llms_txt_outdated` reads only
"## Newest". Tools: `scripts/ops/taxonomy_fix.py`, `link_fix.py`, `fm_cover_repair.py --only`, `llms_popular.py`.
Dry-run counts on blog.conholdate.com (not fixed, register): `#` tags 2,821, tag lists 837, escaped 33, code fences 23.

**Open, with Shoaib Khan:**
1. ~~Translation agent: two bugs~~ **fixed and verified 28 Nov** (handoff
   [docs/handoffs/translation-agent-code-blocks.md](docs/handoffs/translation-agent-code-blocks.md)).
   Home-link bug already fixed (4886783, verified).
2. API key still in the public gists (`groupdocs-cloud-gists`): rotation + gist edit by the key owner; history rewrite
   not recommended (private repo, key public in gists anyway).
3. ~~2 ISSUE rows (display-word-document-in-php, combine-pdf)~~ done: both retranslated 27–28 Nov, checked clean.
4. Notes sent? Generator: stray ``` before `<!--[CODE_SNIPPET_END]-->` (fix commit dee72c63); optimizer + generator:
   U+2011 hyphens (URLs in the blog log, batch 3b).
5. GitLab token expired: health-and-recovery `gitlab` remote is several commits behind (GitHub remotes complete).

**Left on blog.groupdocs.cloud:** superseded by the 28 Nov handoff above (health 97).

**Monday 30 Nov: blog.aspose.cloud** (Shoaib Khan: start Monday, not before). Steps: `git pull --ff-only`, check
`git config --local user.email`, full scan (`caffeinate -i .venv/bin/python scripts/run_cycle.py aspose.cloud`, ~21 min),
archive the live report first, queue report + English body check, then batches in the groupdocs.cloud order (playbook rows
1–31). Before editing translations, check the queue tab for posts being translated (playbook trap, 27 Nov).

## Session handoff (Fri 2026-11-20, end of week)

**State at close:** everything committed and pushed (our repo on origin, shoaibkhan, gitlab); no local commits in
any blog repo or the translation agent. Local clones of blog.conholdate.com (3), blog.aspose.cloud (6) and
blog.groupdocs.cloud (5) are behind origin (`run_cycle.py` pulls before the link check; `git pull --ff-only` before
any fix). Check `git config --local user.email` in each repo first (it vanished once, 14 Nov).

**Next session (superseded by the 27 Nov handoff above):**
1. Fix rounds on the scanned blogs, one at a time (rule: one blog at a time): **blog.groupdocs.cloud** (Scan 1 done
   19 Nov, health 54) and **blog.aspose.cloud** (Scan 1 done 19 Nov, health 49): English body check on queued
   posts, findings with samples to SK, fixes per batch (playbook Fix catalogue rows 1–25). Logs:
   [docs/blogs/blog.groupdocs.cloud.md](docs/blogs/blog.groupdocs.cloud.md),
   [docs/blogs/blog.aspose.cloud.md](docs/blogs/blog.aspose.cloud.md). Then blog.aspose.com.
2. Remember the translation agent's 72 h wait (fc15060): English fixes restart it (playbook trap).
3. Visibility open items: Bing Webmaster Tools step 2. **Key in `.env` as `BING_WEBMASTER_API_KEY` (20 Nov),
   tested:** `GetUserSites` lists all six blogs verified (+ www.groupdocs.cloud); `GetLinkCounts` (inbound links
   per page) returns data for blog.aspose.com (175 pages with links, home 9) but 0 for blog.conholdate.cloud and
   blog.conholdate.com (small blogs, or data still building): Bing's link data is thin, a floor, not Ahrefs-like.
   Note: old dated URLs (`/2019/01/13/...`) on blog.aspose.com still have backlinks: check them before removing its
   dated Redirects.json entries (blog.aspose.cloud: all removed 4 Dec, 0 clicks; Shoaib Khan: remove such
   redirections; fix post links first). Build step 2
   (referring domains via `GetUrlLinks`, Bing clicks via `GetQueryStats`/`GetRankAndTrafficStats`),
   `AHREFS_API_KEY` for the script, keywords on the Blogs page rows.
4. Parked until the domains are fixed: commit watch + site map plan
   ([docs/plans/commit-watch-and-site-map.md](docs/plans/commit-watch-and-site-map.md)); aspose.app clean-up
   (Open items).

## Start here (2026-11-20: commit watch and site map, parked)

**SK, 20 Nov: two ideas documented, to plan after the other domains are fixed:** (1) **commit watch**: check new
articles, translations and optimizer commits as they land, flag posts with issues (`hold` in the translation sheet);
(2) **full site map** per blog (every URL from Hugo build, sitemaps, Redirects.json, Search Console; URL Inspection;
internal link graph; new checks such as orphans and Google canonical differs), pilot blog.conholdate.cloud. Plan,
measurements and 5 open decisions: [docs/plans/commit-watch-and-site-map.md](docs/plans/commit-watch-and-site-map.md).
**Already live:** translation agent fc15060 (SK): posts are translated only 72 h after the last English commit
(Ready After column; Urgent and ISSUE rows don't wait); reviewed, 22 tests pass. Consequence for our fixes:
an English fix restarts the wait (playbook trap). Measured: blog.conholdate.com 14 of 40 new posts since May were
edited again within 7 days (`scripts/ops/early_edits.py`).

## Start here (2026-11-20: visibility card and monthly charts)

**SK, 20 Nov:** Visibility card in his order (DR first, then keywords, top 3, top 10, AI visits) on subdomain pages
(tile beside Health, click opens the monthly charts) and in every subdomain row (domain and Blogs pages); charts = one
dot per complete calendar month, 6 / 12 months, keep collecting (older months kept); 12 months filled in from Search
Console + GA4 (`reports/<tenant>/visibility-monthly.json`); DR chart starts 19 Nov 2026 (no paid history).
Later the same day (SK): two rows of four charts with the table's numbers under each chart (table removed), new
charts keywords with a click, search clicks, hidden searches; 16 months requested (15 kept: Aug 2025 – Oct 2026). **SK will
not buy an Ahrefs plan until necessary.** Details: [docs/site-pages.md](docs/site-pages.md) item 6.

## Start here (2026-11-19, night: visibility numbers)

**Visibility per blog (SK: "values like Ahrefs", then "organic keywords"; step 1 of 3 built):** `scripts/visibility.py`
(+ `core/visibility.py`, tests) records per host: organic keywords from Search Console (queries with impressions, top
10, top 3, with a click, hidden-search share; floor, not Ahrefs' estimate), AI-assistant visits from GA4 (sessionSource
ChatGPT, Perplexity, Gemini, Copilot, Claude, …), Domain Rating (Ahrefs, per registered domain); now and six months
ago, in `reports/<tenant>/visibility.json`; last step of `run_cycle.py`. Shown on subdomain pages only (tile, panel at
the end of the Overview, History columns); domain pages unchanged, so no snapshot. First values 19 Nov (keywords /
top 10 / AI visits / DR): blog.aspose.com 35,859 / 17,554 / 58 / 72; blog.groupdocs.com 18,272 / 8,020 / 9 / 54;
blog.conholdate.com 12,699 / 2,943 / 4 / 28; blog.groupdocs.cloud 6,542 / 1,250 / 2 / 30; blog.aspose.cloud 4,069 /
933 / 4 / 57; blog.conholdate.cloud 7 / 3 / 0 / 21. Ahrefs account is Free: only the free DR call works (in the
Claude connector; the REST endpoint needs `AHREFS_API_KEY`, not in .env, so DR was recorded with `--dr`); AI
citations, referring domains, AI Overview/Mode, prompts need a paid API plan + Brand Radar. **Open:** step 2 =
referring domains via Bing Webmaster Tools (SK verifies the six blogs and creates an API key); step 3 = paid Ahrefs
(SK's budget call); AHREFS_API_KEY for the script; keywords on the Blogs page rows (not done).

## Start here (2026-11-19, evening: blog.groupdocs.com scanned)

**blog.groupdocs.com (monitor only) full scan:** health 69 → 50, issue types 15 → 39 (all new from the new checks),
snapshot 2026-11-19-2; log [docs/blogs/blog.groupdocs.com.md](docs/blogs/blog.groupdocs.com.md). Audit bug found:
`/page/N/` classified as `post`, inflating `canonical_elsewhere`; all six tenants now have a `paginated` template
(blog.aspose.com `/p/N/`), counts correct from each blog's next crawl. Blog fix for page 2+ (`noindex, follow`, self
canonical) = playbook row 25, open on blog.aspose.cloud, blog.groupdocs.cloud, blog.aspose.com; **SK: we won't fix
blog.groupdocs.com** (tracked only).

## Start here (2026-11-19, evening: blog.aspose.cloud scanned)

**blog.aspose.cloud full scan done, no fix yet (SK: "scan blog.aspose.cloud"):** health 66 → 49, 44 issue types,
14,780 open items (almost all from checks added since 7 Nov), snapshot 2026-11-19-2 (live page archived first as
2026-11-19); numbers, samples and the queue report (1,509 queued translations in 74 posts) in
[docs/blogs/blog.aspose.cloud.md](docs/blogs/blog.aspose.cloud.md) "Scan 1". Its repo-local commit email was
missing, now set. **Pruned 20 Nov (SK):** 177 superseded run files, 238 MB (ec7a351); `reports/` 520 → 282 MB; built
site byte-identical before and after; crawl runs are never pruned (the crawl cards merge every crawl run).
`preflight.py` no longer flags `rescore.py` as missing (rescore = `prioritize --offline`).

## Start here (2026-11-19, later: blog.groupdocs.cloud scanned)

**blog.groupdocs.cloud full scan done, no fix yet (SK: scan first):** health 75 → 54, 39 issue types (24 new from
the new checks), snapshot 2026-11-19-2; all numbers and the queue report in
[docs/blogs/blog.groupdocs.cloud.md](docs/blogs/blog.groupdocs.cloud.md) "Scan 1". Next: English body check, show
SK findings with samples, fixes per batch.

## Start here (session handoff, 2026-11-19, end of day)

**Next: blog.groupdocs.cloud** (SK continues in a new tab). Start with
[docs/blogs/blog.groupdocs.cloud.md](docs/blogs/blog.groupdocs.cloud.md) "Plan": full scan with all checks, English
body check on queued posts, findings with samples to SK, fixes per batch. Repo branch is `master`; repo-local commit
email was missing and is now set (check it each session). Tools and rules: playbook (Fix catalogue rows 1–25,
traps), [docs/check-sheet.md](docs/check-sheet.md) (also `/check-sheet/` on the site), `docs/rules.yaml` (TR-7…TR-10,
TD-4, TD-5 new this week), `scripts/ops/fm_cover_repair.py`, `fm_markup_fix.py`, `english_body_check.py`.

**blog.conholdate.com, done for now (final scan 19 Nov: health 92, no broken item; blog.conholdate.cloud 100):**
everything pushed by SK, deployed and verified live; every agent-fix row verified; snapshot 2026-11-19-6. New tool
`scripts/ops/translation_queue_report.py` (fix-here candidates, English issues of queued posts, optimizer cuts,
check-sheet by-hand items) runs in the blog.groupdocs.cloud plan. Open, recorded in
[docs/identified-issues.md](docs/identified-issues.md): items in queued translations (wrong-language links 119,
`\"` 187, lost covers 186, English titles 71, garbled 4, 2 outdated posts) go with retranslation or fixes here after
SK's queue reset; 78 English `**` descriptions wait until the translation agent ignores our English-only fixes;
half-translated titles (candidate check); 26 posts behind small English changes; translation tag lists differ
(low); 40 English-body-check findings left (uncertain/minor). Items left for retranslation: `reports/conholdate.com/after-retranslation.csv` (122 posts, 982 items), re-checked
by `translation_queue_report.py` after each translation run (TR-11). Done by SK 19 Nov: queue priority of the 3 restored posts raised, view-stl ISSUE row added, optimizer's owner told
(5 cut posts, TD-5; escaped shortcodes, TD-3).

## Start here (session handoff, 2026-11-19, day)

**Update 19 Nov, evening:** SK's TR-10 (English of queued posts perfect first) + check sheet [docs/check-sheet.md](docs/check-sheet.md); English body check `scripts/ops/english_body_check.py`; conholdate-blog **9ee68667, adc1337b (3 optimizer-cut posts restored), 752c021d** local, wait for SK's push + deploy; new checks `post_body_cut_off`, `post_raw_html_dropped`; 78 English `**` posts wait for SK (326 translations with `**`, 1,000 without). **Update 19 Nov, later:** 3832d94d, 638cf070 and blog.conholdate.cloud 69e4ab9 pushed, deployed, **verified live**; rescan: blog.conholdate.com **health 92, no broken item** (rest in queued translations), blog.conholdate.cloud 100. ISSUE row for view-stl: SK. **State before:** blog.conholdate.com **health 87** (scan 19 Nov after SK's deploy of 82e16439, 777e7263, 1f806a91, c49b7358,
all verified live, 4 agent-fix rows). **Local, waiting for SK's push + deploy:** conholdate-blog **3832d94d** (cover
image restored in 238 translations, `\"` removed in 306 files) and **638cf070** (last broken item: 17 view-stl links;
then SK adds the ISSUE row, command in the blog log); blog.conholdate.cloud **69e4ab9** (F23: cover image in 62
translations). After the deploy: live check (`entry-cover` on /fr/… pages, no `\"` in ko/ja html-to-bmp `<title>`),
agent-fix rows, rescan (expected ~97). **SK's rule TR-9 (19 Nov): fix here, retranslate only what surely needs it**
(playbook "Fix here or retranslate", catalogue rows 18–22). New checks `post_cover_lost`, `post_front_matter_escaped`
(TR-8); tools `scripts/ops/fm_cover_repair.py`, `fm_markup_fix.py`. **Next:** after the queue reset: 26 posts with
small English changes (fix here), the 2 posts with outdated references, 78 English `**` posts (SK's choice),
half-translated titles (new check). Register: [docs/identified-issues.md](docs/identified-issues.md).

## Start here (session handoff, 2026-11-18)

**Translation queue model (SK, 18 Nov; SK changes the translation agent himself):** the sheet holds only missing
translations, optimizer-changed posts, our `AUDIT` records (candidates in `reports/<tenant>/retranslate-candidates.csv`,
SK adds them) and the quality agent's; the scanner updates rows instead of rewriting. Everything else is fixed in
place (playbook). New repo checks `post_front_matter_markup` (TD-4) and `translation_text_garbled` (TR-7).
blog.conholdate.com: batch 3 live and verified; 3f942379, d7387d38 pushed; **82e16439 (`**` in 77 translated
descriptions), **777e7263 (batch 4, 493 links), 1f806a91 (7 garbled titles), c49b7358 (151 English titles/descriptions) local, wait for SK's push + deploy**; 78 English posts with `**` in the description wait for SK's
choice (OUTDATED still counts every English commit). `post_front_matter_markup` counts summary only without a
description (theme falls back to it). 7 `ISSUE` rows for SK to add with `queue_add.py` (candidates CSV). **Next:** batch 4 (493
English links in translations, queued posts excluded), rescan, B10, B6. Details in the blog log.

## Start here (session handoff, 2026-11-16)

**State:** blog.conholdate.com **health 85**, 14 open issue types (snapshot 2026-11-16). Small fixes S1–S3 (one H1
per page, tag typo, translated "Home" label and menu names; conholdate-blog 002a0dcd, 15837896, f34e3da0) pushed,
deployed by SK, **verified live**, 3 agent-fix rows. New repo checks `post_url_duplicate` (rule URL-3; open here:
2 URLs claimed by 2 posts each, **the blog developer checks which stays**, SK 16 Nov) and `post_body_h1` (TD-2).
Audit fixes: crawl rechecks pages the last text check flagged; a rechecked page gone from the sitemaps that 404s is
no http_error. Home cards: two lines (issues open of all · % closed, items open of all · % fixed); shares never
read 0% while something is fixed ("<1%"). **SK's rule (16 Nov): work on the blog being fixed only; new checks are
dry-run there and on already-fixed blogs, never on waiting blogs.** **Next:** B5 internal link fixes on
blog.conholdate.com (show patterns, approve per batch, English original named first, fix the translation agent
where it caused them), then B10, B6. Details: [docs/blogs/blog.conholdate.com.md](docs/blogs/blog.conholdate.com.md).

## Start here (session handoff, 2026-11-13, evening)

**State:** blog.conholdate.com **health 58 → 85** in one day (B1–B4, B7–B9, CB3 all live and verified, 15 agent-fix
rows); blog.conholdate.cloud **100** (carry-back CB1, CB3, CB5 live; CB2/CB4 were false premises, dropped). All
pushed; SK lets me push this repo when needed (memory), blog repos still ask (SK often pushes them himself).
**Planned (SK, 13 Nov): replace all old date-based URLs** (links in posts and date `url:`s; keep the Redirects.json keys) on every blog, plan in [docs/identified-issues.md](docs/identified-issues.md). SK continues **Monday 16 Nov**; nothing new started before. **Next on blog.conholdate.com:** B5 links (show patterns, approve in batches, English original named first, fix
the translation agent where it caused them), B10 lengths/stale/untranslated text, h1_multiple (2 posts), tag typo,
theme "Home" label. Then the same fixes on the next blog (playbook rows 1–17; the Issues across blogs page
`/blogs/issues/` shows where each fix is still open). New today: home cards, issue matrix, issues chart on the Issue
log, side-by-side graphs, checks `section_lists_home_posts`, widened junk-redirect rule + keep-list, page 2 sampled,
noindex pages skipped by duplicate/hreflang/noindex checks, RFC date fix. Details in the blog logs.

## Start here (session handoff, 2026-11-13, midday)

**Next: verify blog.conholdate.com B1 + B2 live** (SK started Deploy Production - AWS ~13 Nov midday, ~20 min):
15 French posts 200 at `/fr/<English url>/`; 17 old French URLs (tenant `audit.repo.redirect_keep`) 301 to them;
64 removed keys 404; `/feed/` → `/index.xml`. Then an `agent-fixes.json` row, rescan, snapshot. Then B3 + B4 (head order,
x-default, tags + `/search/`/`/archives/` noindex and out of sitemaps, as blog.conholdate.cloud), B7–B9, B5 (with
attribution: English original first), B10. Details: [docs/blogs/blog.conholdate.com.md](docs/blogs/blog.conholdate.com.md).

**Done 13 Nov (all pushed):** full scan (health 65 → 58, new checks; snapshot 2026-11-13-2); conholdate-blog
2993d49c, 940695cf, 24babc50, e0e0fe53 pushed to `main` (Redirects.json 1459 → 1412, `Redirects.md` notes, 15 French
`url:` fixed); junk rule RED-1 widened (query string, upper-case copy, redirect to own home page) + reviewed keep-list;
date-bound test fixed. SK's standing rules (memory): target 100 as Google/SEO/AEO/AIO/GEO see it, flag conflicts,
sites light; bad link inherited from the English post → name the English article first. Open: blog.conholdate.cloud
`/feed/` → home (retarget to `/index.xml`); dry run found more junk keys on the other blogs (aspose.com 103 etc.).

## Start here (session handoff, 2026-11-12, end of day)

**Next session (13 Nov): blog.conholdate.com.** Start with [docs/blogs/blog.conholdate.com.md](docs/blogs/blog.conholdate.com.md)
"Next session": full scan with the new checks, ask SK the B2 and B5 decisions, then B1–B10 in the proposed order.
blog.conholdate.cloud is done (health 100, F1–F22, only F16 open: waits for the Ceph move). Everything is pushed.

**State at end of 12 Nov:** blog.conholdate.cloud **health 100**; F20 llms.txt generated at build, F21 README, F22 llms.txt as UTF-8 (all verified live, 20 agent-fix rows); F17 (company menu on /zh-hant/, found by Shoaib
Khan), F18 (Java translation lengths), F19 (llms.txt) pushed, deployed by SK and verified live; 17 agent-fix rows, all
verified; snapshot 2026-11-12-3. Translation agent now keeps titles/descriptions in range (423a608, GitHub only; its
GitLab main is on another commit). Issues found by hand and fixed are logged with `found_by` (rule PROC-3).

**Open / waiting:**

| What | State |
|---|---|
| F20 llms.txt generated at build (output format `llms` + `layouts/index.llms.txt`, `static/llms.txt` removed) | blog commit **7bf0f7b deployed and verified live** (23 files, all links answer); guard `llms_txt_outdated` (6f910c0); rule AI-1; then the other blogs |
| F16 no-slash 302 | Amazon S3 answers it; **wait for the Ceph move** (soon; nginx-redirector normalizes the slash) — SK, 12 Nov |
| Company menu on the other blogs (aspose.cloud zh-tw and groupdocs.cloud zh-hant: no bar; conholdate.com vi/th/tr English bar; aspose.com zh-hant Simplified) | in [docs/identified-issues.md](docs/identified-issues.md); counted in their reports at their next scan |
| blog.conholdate.com part B | waiting (its log) |

**Done 12 Nov (all pushed; our repo at the commit after 1a4a35e plus today's docs commits):**
- **Audit of the auditors** (SK): 11 + 3 new checks; every hand-found issue became a check (rule AUD-3):
  repo checks `post_title_length`, `post_description_length`, `post_outside_main_sections`, `translation_stale`
  (English rewritten, similarity < 0.75), `post_text_untranslated` (keep-in-English terms in
  `core/audit/keep_terms.py`, from the translation agent), `section_index_untranslated`, `language_name_wrong`,
  `rtl_direction_missing`, `category_page_unused`, `slash_redirect_temporary` (live), `menu_id_invalid`,
  `menu_id_missing`, `menu_id_wrong_script`; crawl checks `title_untranslated`, `description_untranslated`.
- **Crawl sample:** full crawl for hosts ≤ 1,000 sitemap URLs (SK); bigger hosts: half fixed, half rotating
  (unchecked and newest posts first, dates from the repo), recheck of last run's failing pages; coverage line.
- **blog.conholdate.cloud:** F13 (home title/description per language + `params.siteName` + opengraph override),
  F14 (4 untranslated values, 2 H1 typos), F15 (RTL ar/fa/he) pushed by SK, deployed, verified; health 100, 14
  agent-fix rows; snapshot 2026-11-12-2.
- **Site:** Issue log per subdomain, Rules page (22 rules), subdomain page rework (one issue/item vocabulary,
  area cards with their data, graph with health panel and total line, red open rows, Section switch = Blogs only
  on every page incl. the Issue log), Pages workflow retry for stuck deployments. All documented in
  [docs/site-pages.md](docs/site-pages.md).
- **Later plans:** indexed % via URL Inspection (SK: not now).

**Where to look:** [docs/check-sheet.md](docs/check-sheet.md) (what we check on English and translated post pages), [docs/identified-issues.md](docs/identified-issues.md) (register of every issue found and not yet fixed, per blog), [docs/site-pages.md](docs/site-pages.md) (site pages, data files, how to add a fix, note or
rule), [docs/playbook.md](docs/playbook.md) (fix catalogue rows 1–15, traps, rules for our audit),
[docs/blogs/blog.conholdate.cloud.md](docs/blogs/blog.conholdate.cloud.md) (F1–F19),
[docs/blogs/blog.conholdate.com.md](docs/blogs/blog.conholdate.com.md) (next blog, carry-over table),
`docs/rules.yaml`, `reports/<tenant>/agent-fixes.json`, `reports/<tenant>/issue-notes.json`.

**Next (SK's order):** approve F17–F19; then blog.conholdate.com part B (its log: B1–B6 waiting), first scan with
the new checks and the rotating sample.

### Detail of 12 Nov (kept for reference)


**Later on 12 Nov:** F13–F15 pushed and deployed by SK, verified live, blog.conholdate.cloud **health 100** (open: no-slash
302, F16, CDN). New site pages: **Issue log** `/<subdomain>/issues/` (findings + `agent-fixes.json` + new
`reports/<tenant>/issue-notes.json` for notes/decisions; columns ID·Area, Found, Issue, Severity, Scope, Status,
Fixed·by·commit, Verified live, Notes) and **Rules** `/rules/` from `docs/rules.yaml` (21 rules; Fix guide rows link
their rules); builder `scripts/site_pages.py`. Crawl sample: full crawl ≤ 1,000 URLs; else fixed half + rotating half
(unseen, newest posts first by repo date) + recheck of last run's failing pages; coverage on the "Checked" line.
Untranslated checks follow the translation agent's keep-in-English rules (`core/audit/keep_terms.py`); TR-2 (short
English titles count) confirmed by SK. LLM: internal OpenAI-compatible endpoint, model `gpt-oss` (borrowed
translation-agent key). Every site page stays `noindex, nofollow` (checked: 136 of 136).
**Subdomain page reworked (12 Nov, SK):** one vocabulary (issue = Issue log row, item = page/link/file; tiles "Issues"
and "Items", History columns "Open issues"/"Open items"); Fix progress = agent line, worm graph (open/fixed issues
per run day + a separate health-score panel on the same dates, never two y-scales; colours validated with the dataviz
validator: light #b42318/#17b26a, dark #c01e1e/#17a865), per-check item table (open rows red), History; five area
cards replace "Health by area" and open their data tables (formerly Reference: Crawl = robots/sitemaps, submitted
sitemaps, site structure; On-page = crawl audit; Languages = sections; AI = AI access; Speed = speed); all area
cards start closed (16 Nov; before: lowest area <100 opened by default), each says "checked <dates>" of the scans
behind it (17 Nov); Reference headers in words, run ids on hover only (17 Nov); filters hidden under 6 issues; header run line hidden; crawl text says full crawl or fixed +
rotating sample; a sitemap count gap vs Search Console is information. Host pages are not snapshotted (by design).
**Later plans:** indexed % per blog via URL Inspection (all URLs on small blogs, rotating sample on big ones; 2,000
checks per property per day) as a finding source and a number on the Crawl card (SK, 12 Nov: later, not now).
**Autonomy decision (SK, 12 Nov):** fix at least 3–4 blog repos by hand first (scan → fix → verify, as on
blog.conholdate.cloud) to build a large set of resolved issues and proven fixes; only then try autonomous runs.
Planned shape for later, not built: weekly scheduled scan + Issue log, a fixer that opens PRs (not direct pushes)
for proven catalogue fixes with a Hugo build diff, human merge (no auto-merge), rescan marks them verified;
Redirects/robots/URL changes stay human-only, translation fixes go to the translation agent. Needs Phase 2 + a
write token per repo. Today: scan and logging run on demand (`run_cycle.py`), no schedule, every fix manual.
Agreed with SK the same day: (1) write every hand fix down so a script can repeat it (check → script/template
change → test → live check) in the playbook Fix catalogue, so the hand fixes become the fixer; (2) weekly read-only
scan on the fixed blogs now (launchd; catches regressions); (3) deploy the commit check (drafts in
`docs/commit-check/`, needs SK's review + approved pushes); optional: make hand fixes as PRs too (needs `gh`/token).
Hand-fix order: blog.conholdate.com (waits for SK's 3 decisions in its log) → blog.groupdocs.cloud →
blog.aspose.cloud → blog.aspose.com (last: live Redirects.json, 9 h scans); blog.groupdocs.com monitor only.
**Next session (13 Nov, SK):** continue blog.conholdate.com part B; first get SK's 3 decisions (recommended: B2 no
redirects; B1 + B2 push and deploy after the build diff; B5 link fixes by the agent as scripted fixes).
**Switch rule:** a fix is automated only after it was applied by hand on ≥ 2 blogs, broke nothing after deploy,
and has a pre-push test and a live check.

**Audit of the auditors (SK: "audit our auditors and improve them"), then rescan of blog.conholdate.cloud:**
11 new checks + full crawl for hosts with ≤ 500 sitemap URLs (commits 073d772 … this one; details in
[docs/playbook.md](docs/playbook.md) "Rules for our own audit" and the blog log). blog.conholdate.cloud **100 → 94,
all real**: 22 translated home pages keep the English `<title>`/description, 4 English front-matter values in
translations, RTL off for ar/fa/he, 2 H1 typos, no-slash 302. Fixes F13–F16 proposed in
[docs/blogs/blog.conholdate.cloud.md](docs/blogs/blog.conholdate.cloud.md), **waiting for SK's approval**. Dry run
on blog.conholdate.com: 3,638 stale translations, 239 untranslated, 5 wrong language names (in its log).
`scripts/ops/prune_runs.py` now deletes untracked runs too. Our repo: committed, **not pushed** (asks).

## Start here (session handoff, 2026-11-11, evening)

**blog.conholdate.cloud: scanned and fixed (11 Nov), health 84 → 94 → 100** (0 open findings; later fixes: titles/descriptions in range, `/search/` + `/archives/` noindex and out of sitemaps, `llms.txt`; 10 agent-fixes rows). Details in
[docs/blogs/blog.conholdate.cloud.md](docs/blogs/blog.conholdate.cloud.md). 10 blog commits pushed with SK's
approval and deployed (d194619 … d0a4811): head order (OG/Twitter/JSON-LD back in `<head>`), x-default, tag pages
`noindex, follow` + robots.txt unblocked, Redirects.json (SK's 3 entries; **applies live on this blog**), one category,
4 Arabic links, all posts in `content/Conholdate.Cloud` (one post was never on the home page), section `_index` per
language, home H1 + one-line "Articles on …" intro in 23 languages (compact; "Conholdate Cloud", SK). 7 rows in
`reports/conholdate.cloud/agent-fixes.json`. Our audit gained `social_tags_in_body` (not optimized; group "head order"),
thin tags skipped when tag pages are noindex, and commit_check reports only shortcode damage a range adds.
**Carry over to blog.conholdate.com (B3):** same head bug (OG/Twitter/JSON-LD in `<body>`), same template fixes.
Open for SK: retag posts (later); home H1 pilot on other blogs; Arabic pages render left-to-right (theme).
**For every other blog: [docs/playbook.md](docs/playbook.md) "Fix catalogue"** (11 proven fixes with problem, fix,
test, gotcha) and the helpers `scripts/ops/live_head.py` (where SEO tags land live), `scripts/ops/build_diff.py`
(before/after Hugo builds), `scripts/ops/front_matter_set.py` (`--scan` titles/descriptions repo-wide; JSON spec to
set values). blog.conholdate.com's log has a carry-over table (6,872 titles/descriptions out of range there).
All blog.conholdate.cloud fixes are deployed and verified live (last: llms.txt languages, language menu names; 11 agent-fixes rows).

**Paused: blog.conholdate.com, part B.** SK continues later; three decisions wait in
[docs/blogs/blog.conholdate.com.md](docs/blogs/blog.conholdate.com.md) ("Waiting for SK"): B2 redirects or not
(recommended: not), make B1 + B2 and push + deploy, who does B5 link fixes.

**Everything is pushed** (our repo on origin, shoaibkhan, gitlab; conholdate-blog `065759ab`, `9cc26f48` live).
Nothing waits locally. SK should refresh the claude.ai Project copy of this file.

**Status of the 7 Nov "Tuesday" plan:** (1) head fix verified live 10 Nov; (2) tag findings built (A4); (3) tag +
pagination pilot is now step B4 of blog.conholdate.com; (4) commit checks designed and built, drafts not deployed
(see item 4 below and `docs/commit-check/README.md`; first rollout on blog.conholdate.com = B6); fixed-issues page,
pages page, commits page still to plan; (5) architecture diagram updated 14 Nov (version 13).

**Report pages changed 11 Nov (all pushed, small layout, no snapshot):** History Note = snapshot label + short
note ("full scan", "re-run: links"), run numbers on hover; two-line History headers, table headers wrap, History
fits 1280 px, newest 5 rows + Show all; one-subdomain pages no longer repeat the subdomain (top actions, finding
details, area label, coverage, one-row Reference tables) and say "needs attention" / "fine" instead of "1 of 1";
red: Open on broken Fix progress rows, points lost under Health by area, History increases of issue types / open
issues (fewer = green); Fixed % as a green bar.

**Open beyond the two blogs:** junk redirect clean-ups and `translated_url_mismatch` on the other blogs (blog.aspose.com
602 translations, blog.aspose.cloud 22 incl. a French file at `fa/`); non-ASCII redirect keys that do not work on
blog.aspose.cloud (64) and blog.aspose.com (74); gist footer port to aspose-blog (proven on blog.conholdate.com);
commit check rollout on aspose-blog; earlier open items (a), (b), (e) below.

## Start here (session handoff, 2026-11-07; history)

### Next session: Tuesday 10 Nov 2026 (Monday 9 Nov is a holiday), in this order

1. ~~Verify the head fix live~~ **Done 10 Nov:** live (translated post: title, description, robots, viewport, canonical, 22 hreflang, 5 og, 2 JSON-LD in `<head>`, none in `<body>`); `agent-fixes.json` verified 2026-11-10; crawl run 18 resolved crawl-0013; health 50 → 69 (crawl area 68 → 88); snapshot 2026-11-10 "Head fix verified live (agent fix)"; crawl run 17 file deleted. Original note: **Verify the head fix live on blog.aspose.com** (aspose-blog `b76c2369eb`, pushed 7 Nov). The production deploy is a cron in `Aspose/aspose-blog-workflows`: AWS Mon–Fri 08:00 PKT (`aws-production-pipeline.yml`, cron `0 3 * * 1-5`), Ceph 11:00 PKT (`ceph-production-pipeline.yml`); it runs on holidays too, so it should be live by Tuesday. Check a translated post in the parsed DOM, e.g. `https://blog.aspose.com/de/cells/protect-or-unprotect-excel-files-using-csharp/`: title, canonical, 22 hreflang, robots, JSON-LD in `<head>`, `#locale` in `<body>` (quick way: parse with `selectolax` LexborHTMLParser, `head <sel>` vs `body <sel>`). Then: set `"verified": "<date>"` and a result line in `reports/aspose.com/agent-fixes.json`; re-run `audit_crawl.py --tenant aspose.com` (~1 min) so `head_closed_early` (crawl-0013) resolves; `prioritize.py --tenant aspose.com --offline`; snapshot; push (asks). If it is not live: tell SK (manual run of the pipeline in GitHub Actions; `gh` is not installed here).
2. **Two scored tag findings** (SK chose Monday/Tuesday, before the pilot): "Thin tag pages" (improvable; each 1-post tag an item later) and "Sitemap lists tag pages" (blog.conholdate.com), with fix-guide entries; data from `structure-*.json`.
3. **Tag + pagination pilot on blog.conholdate.cloud, then blog.conholdate.com, then the other four** (SK, 2026-11-07). Each push on a blog repo needs SK's approval at that time (Phase 1). Planned changes (verdicts given to SK): tag pages out of the sitemap; `noindex, follow` on weak tag pages; remove `Disallow: /tag/` from conholdate.com's robots.txt (a blocked page's noindex is never seen); keep tag pages that earn clicks; page 2+ of listings self-canonical + `noindex, follow` (today they point their canonical at the home page); cap pagination at 50 pages (Hugo has no setting: paginate `first 500` of the pages in the list template; check orphans). Test each template change with `scripts/ops/hugo_check.py` before pushing. Later (Phase 2, translation agent): cut each post's tags to a whitelist (product, platform, format).
4. **Plan with SK** (he asked to discuss, not build yet):
   - **Fixed-issues page** per subdomain (proposed `/blog.x/fixed/`): table of every fixed item and finding (found, fixed, issue, page/file/link, fixed by agent/team/unknown, commit, verified). Fix progress on the subdomain page stays as it is. **Ask SK:** does the "Fixed by Health & Recovery Agent" table move there, or stay on the subdomain page too? Bring a mock-up.
   - **Pages page**: all URLs with language, tags, categories, state. Too big as one HTML page (blog.aspose.com 57,872 URLs, blog.conholdate.com 53,700). Step 1: summary tables (post × language matrix from the repos, tags, categories) + CSV download; step 2 per-URL state only with a full crawl (open decision).
   - **Commit checks + commits page**: validate every new commit on the six blog repos (malformed files, head closed early, …) the day it lands, and a page per blog listing recent commits, the issues they introduced and the agent's fixes. Both 3 Nov bad commits (c099f6e Redirects.json, 241f3d2239 head.html) cost visibility.
     - **Design agreed with SK 10 Nov (not built):** three layers, one standalone check script: (1) push check in aspose-blog on every push to master (team pushes straight to master, no PRs), alert in ~1 min; (2) deploy gate before the build in the AWS and Ceph production pipelines (aspose-blog-workflows), saves the deployed commit id; (3) daily monitor in this repo for all six blogs → commits page. blog.aspose.com first, then the other four fixed blogs; blog.groupdocs.com layer 3 only.
     - Checks: Redirects.json (valid JSON, `/` keys, no raw `{{ }}`, https, no self-redirect), config YAML, front matter + leading-slash `url`, Hugo 0.120 sample build with title/description/robots/canonical/hreflang/JSON-LD in `<head>`, internal links of changed posts.
     - Sample build: posts added/changed since the last deploy (cap ~10, English + one translation each), else the newest 3, **plus a fixed control set** (translated post with all languages, English-only post, post with gist/code, home, category, tag, page 2), because the head bug showed only on translated pages and touched no post.
     - Block vs warn: block from day 1 on Hugo build failure, SEO tag in `<body>`, config YAML parse; warn 2 weeks then block on front matter / `url`; warn only on links; manual "skip checks" input on the pipeline, logged. Redirects.json is read live by Lambda@Edge, never deployed: it cannot be blocked with direct pushes, only alerted; lasting fix = the Lambda keeps the last valid file (raise with its owner).
     - **Alerts (SK, 10 Nov: email or daily report):** GitHub emails a scheduled workflow's failure to the user who last edited it; SK made the last edits to both production pipelines (eac3953, 6 Nov), which is why build failures reach him. So: layer 1 = a **scheduled** workflow in aspose-blog-workflows every 15 min checking new aspose-blog master commits (not a push workflow in aspose-blog, whose mail would go to the pusher); layer 2 = a step in the existing pipelines, beside SK's "change check" and "failure report" steps (4–6 Nov; read them first, don't duplicate); layer 3 = daily report on the site, no mail. No SMTP or webhook needed. Caveat: mail follows whoever last edits the cron line.
     - **Built 10 Nov (not deployed):** `scripts/commit_check.py <repo> [--rev] [--base|--since] [--hugo] [--json] [--no-build]` (standalone: PyYAML + selectolax, reads via git archive, never the working tree; tests `tests/test_commit_check.py`). Tested on aspose-blog with local Hugo 0.120: c099f6e FAIL (invalid JSON + 25 new bad keys), 241f3d2239 FAIL (617 of 641 pages with SEO tags in `<body>`, + invalid JSON), b76c2369eb PASS, master PASS (7 s, ~600 pages), range since 4 Nov PASS (23 changed post folders, newest 10 built, 2,057 pages). Deleted files are ignored (first run warned on 10 deleted 2018 files). Workflow drafts for aspose-blog-workflows in `docs/commit-check/`: `commit-check.yml` (reusable; script copied to `tools/commit_check.py` there), `commit-watch.yml` (every 15 min, runs only after a new push), `aws-production-pipeline.yml` (new `commit-check` job before job1, `since` passed on, manual input `skip_checks`); Ceph pipeline gets the same change. Known limits: a manual pipeline run checks only the newest commit; `--since` uses committer dates (a commit pushed late with an old date is missed, as in check-changes); the failure-report job also runs when the check fails.
     - **Redesign 10 Nov (SK: "some checks are to be applied on aspose-blog too to check every commit"):** layer 1 = push check **in aspose-blog** (`docs/commit-check/aspose-blog/commit-check.yml` + `tools/commit_check.py` there; exact before..after range, ✗ on the commit, mail to the pusher; full clone, the repo's .git is 1.7 GB, as each deploy job already does); layer 2 = `commit-watch.yml` in aspose-blog-workflows **reads** aspose-blog's check results every 15 min (no second build) and fails on a failed check or a push without a check (mail to SK); layer 3 = deploy gate `commit-check.yml` (reusable) run from aspose-blog's own `tools/commit_check.py`, base = the aspose-blog commit the last COMPLETE deploy shipped (push events from the repo activity API, so late-pushed old-dated commits count), check-changes now also runs on manual runs, manual input `skip_checks`, failure-report skipped when the check is what failed. Same change on AWS and Ceph (verified). One script copy only (aspose-blog). Needs REPO_TOKEN with Actions read on aspose-blog (watch) and activity read. Push order: aspose-blog first (script + workflow), then aspose-blog-workflows.
     - **From blog-translation-agent (SK, 10 Nov):** its guards run inside the translator before commit (shortcode damage `translator._shortcode_syntax_corrupted`, c261e54 after a stray `}` broke the build; code-fence count). Taken over into the script on every changed post, no cap: `shortcode_damaged` (fail), `code_fence_mismatch` (warn). Real test: e1e04d8582 (3 Nov, index.fa.md stray `}`) fails with Hugo's own error; 877 blog.aspose.com files since 1 Oct pass; blog.aspose.cloud since Sep warns on 19 translations of `cells/2025-07-01-sign-excel-using-nodejs` (an extra empty code block, real). Not taken: copy-of-English and LLM quality (quality agent's job); `alert-on-failure.yml` (workflow_run only watches the same repo).
     - Next: SK reviews the drafts; push aspose-blog (approval), test with a harmless commit, push aspose-blog-workflows (approval), manual pipeline run. Original plan: build the script in this repo and test it on c099f6e and 241f3d2239 (must fail) and current master (must pass); show workflow files; each site-repo push needs SK's approval.
5. **Architecture diagram** (`docs/architecture/site-health-architecture.html`, PNG, artifact): add `audit_structure` (last cycle step), the `head_closed_early` check and agent fixes; keep its current shape (rule).
6. Nothing unpushed at session end (7 Nov): everything is on origin, shoaibkhan and gitlab, including the CLAUDE.md handoff and `scripts/ops/`.

### Done 10–11 Nov 2026

| What | Details | Commit |
|---|---|---|
| Head fix verified live (blog.aspose.com) | crawl run 18 resolved crawl-0013; health 50 → 69 | e8b67b8 |
| Commit check built, not deployed | `scripts/commit_check.py`, drafts + README in `docs/commit-check/` (see Tuesday item 4) | 5bd5ce7 … 3fdc30e |
| **blog.conholdate.com: gist placeholder fix + Redirects.json cleanup** (SK: pilot on the smaller blog first; remove ALL revealButtonHref entries) | conholdate-blog `065759ab` (`extend_footer.html` strips `.gist template`, as blog.groupdocs.com) and `9cc26f48` (6 entries removed, 1465 → 1459), pushed to `main` 11 Nov. Tested before push with **Hugo 0.101.0** (this blog's deploy version, downloaded to the session scratchpad; local Hugo is 0.120) + headless Chrome: placeholders 4 → 0. **On this blog Redirects.json changes apply only after a deploy** (not live like blog.aspose.com: still 301 after 10 min; 404 right after SK ran Deploy Production - AWS by hand). Verified live 11 Nov; `reports/conholdate.com/agent-fixes.json` created (2 rows). Deploy cron 03:00 UTC = 08:00 PKT (the workflow comment says 10–11 AM, wrong) | 065759ab, 9cc26f48 (conholdate-blog) |
| **Our audit corrected: a double slash in a redirect key is fine** | Live test: such keys answer 301 on all four blogs that have them. 46 false items (aspose.com 28, aspose.cloud 9, groupdocs.cloud 6, conholdate.com 3) **deleted** from the ledgers (`scripts/ops/drop_false_items.py`), aspose.cloud's finding crawl-0006 (all false) **deleted** from the store (backup in the session scratchpad); repo check re-run (conholdate.com 15, aspose.cloud 19, groupdocs.cloud 18, aspose.com 19); snapshots 2026-11-11 | f860aad + this commit |
| New dead-key rule: `#` fragment in a key | e.g. a copied `#:~:text=` link (1, blog.conholdate.com); was counted as "redirect not working" | this commit |
| Commit check finds the `{{< gist >}}` shortcode | blog.conholdate.com embeds gists that way (2,963 embeds in 1,314 files) | f860aad |
| `.claude/settings.json` gitignored; two standing aspose-blog write rules removed from it | Phase 1: site-repo commits must ask | 2812733 |
| **A1** New finding ids carry the date | `<dimension>-<yymmdd>-<n>` (e.g. crawl-261111-1); old ids unchanged (SK) | 8ed6a9f |
| **A2** One "junk redirect entry" warning | `redirect_key_malformed` (name kept) now improvable, covers placeholder (raw/encoded), host, `#` fragment, double slash, non-English slug; junk left out of the live sample | 5edf934 |
| **A3** `translated_url_mismatch` | Repo check, one item per translation not at `/<lang>/<English url>/` (effective paths; relative urls stay `post_url_relative`) | 63fa79a |
| **A4** Tag findings | Structure step emits `tag_pages_thin`, `sitemap_lists_tag_pages` (source `structure-audit`, scored on tag-page clicks via `evidence.traffic`); `run_cycle` gained a `rescore` step | 62ee1fb, bcedc3f |
| **A5** Hugo version per blog | `hugo_version` in tenant YAMLs (0.101.0; blog.aspose.com 0.120.4); binary kept at `/Users/Apple/Downloads/Softwares/Hugo/hugo_extended_0.101.0_darwin-amd64/hugo` | 0895fc7 |
| **A6** blog.conholdate.com full scan | Health 70 → 65 from the new checks; snapshot 2026-11-11-2; details in its log | d335906 |
| Notes structure | `docs/blogs/<host>.md` per blog, `docs/playbook.md` | 3674603 |
| Report layout (SK) | History notes, headers, 5 rows; no repeated subdomain; red figures; Fixed % bar | 39dc3fe, 9cbbb08, a0dfa5c, 9863d52 |

**Open, found 11 Nov:** keys with non-ASCII characters (unencoded) do not redirect on blog.aspose.cloud (64 keys) and blog.aspose.com (74) but do on blog.groupdocs.cloud; blog.conholdate.com mixed (5). Old 2010–2017 URLs, mostly Japanese and Chinese newsletters. They are counted correctly in `redirect_not_working` (the live sample); the random sample shifted when the 9 double-slash keys joined it, so blog.aspose.cloud went 67 → 66 (2 of 40 failing, was 1). Options to discuss: percent-encode the keys, or a dedicated check. **SK's rule (11 Nov):** no redirect entries for junk URLs (double slash, non-ASCII slugs, fragments, placeholders); every post URL is English, and each translation shares it with only a language prefix (a translated slug is an error). Search Console: old dated URLs on blog.aspose.cloud 0 clicks / 191 impressions in 16 months, non-ASCII ones on blog.aspose.com 0 / 20. **Translated posts whose `url` breaks that rule (repo scan 11 Nov):** blog.aspose.com 602 (375 own slug, 168 `zh-tw/` on zh-hant files, 29 `zh-cn/` on zh, 10 `zh-TW/`, 7 `zh/` on zh-hant, 5 no prefix, 4 `ua/` on uk, 3 other), blog.aspose.cloud 22 (21 own slug, 1 French file with url `fa/…`, colliding with the Persian page), blog.conholdate.com 15 (5 non-ASCII), blog.groupdocs.cloud 1, blog.groupdocs.com 1. Proposed: a repo check `translated_url_mismatch` (exact, items), junk redirect entries reclassified as one "junk entry" warning; not built. History table score changes now green/red (0f9e091). Also left on blog.conholdate.com: the fragment key (remove it, approval needed); hreflang x-default (next small template change).

### Done 6–7 Nov 2026 (all pushed to origin, shoaibkhan, gitlab unless noted; live checked)

| What | Details | Commit |
|---|---|---|
| Host names wrap only at dots | `<wbr>` after each dot: `build_site.host_html`, template `hostH`; `overflow-wrap: break-word` | 79f4fea |
| **Score method 3** | Repo file checks (`EXACT_SHARE_SOURCES = {"repo-audit"}`) use their exact share, floor `MIN_SHARE_EXACT` 1% (was `MIN_SHARE` 25%); `redirect_file_invalid` = 100%; `redirect_not_working` = failing share of the live sample (`evidence.live_sample`, fallback: parse "N of M sampled") | 79f4fea |
| **Broken redirects rank by rule** (SK's (c)) | `prioritize.fixed_score`: 100 for an outage (invalid file, or ≥ half the sample failing = the alert rule), 60 when fewer fail; impact keeps `traffic_score`, `scored_on: "rule"`, `rule`; Impact panel says so; method page explains | 79f4fea |
| **Old URLs counted apart from fixes** (step 3) | New link check `link_redirected` (improvable, group "internal links", fix guide "Internal link to an old URL"): link outside the sitemaps whose live fetch redirects to another path on the same host (`LinkAudit.moved`); fix = redirect target, localized when listed. Ledger: a gone link item whose host+file+link is in the run under another check gets `changed` + `became`, neither fixed nor open; `counts()` adds `changed`, `redirects`; Fix progress "Now redirects" column + note only when something changed | 3a47b83 |
| **Full scans of all six blogs** | 6 Nov 20:32 → 7 Nov 09:25, in SK's order; all steps OK. blog.aspose.com link check 544 min (of which `git blame` ~2 h). Results committed per blog (01777a1, 539ab7e, c7c6e98, 1aa5bc0, aspose.com, groupdocs.com) | per blog |
| **19,404 outage-era "broken" links now redirect** (blog.aspose.com) | Counted as changed → `link_redirected` (old URL still in the post), not fixed: Fix progress "Now redirects" 19,404; old-URL links: aspose.com 20,078, groupdocs.com 326, aspose.cloud 270, groupdocs.cloud 54, conholdate.com 0. Really fixed on aspose.com: 1 link, 11 missing translations | — |
| **blog.aspose.com `<head>` ends early: found and fixed by the agent** | Cause: aspose-blog 241f3d2239 (3 Nov 18:54, "Update head.html") moved `extend_head.html` (renders `langswitcher.html`, a `<div>`, only `if .Page.IsTranslated`) to the top of `<head>`; parsers end `<head>` at a div, so title, description, robots, viewport, canonical, all hreflang, Open Graph, JSON-LD landed in `<body>` (Google ignores canonical/hreflang there). **SK approved; fix aspose-blog `b76c2369eb` pushed to master 7 Nov**: `extend_head.html` is now the **last** include of `layouts/partials/head.html` (so Open Graph and JSON-LD stay in `<head>` too, unlike before 3 Nov). Verified with a Hugo 0.120 build of a translated post (`scripts/ops/hugo_check.py`): all tags in `<head>`. Commit message carries "Fixed by Health and Recovery Agent". **Waiting for deploy** (see Tuesday item 1) | b76c2369eb (aspose-blog) |
| **New crawl check `head_closed_early`** | `PageFacts.body_head_tags` (title outside SVG, meta description/robots/viewport, canonical, hreflang found in `<body>`); broken, own group; on such a page the head checks are skipped, body checks (H1, text, JSON-LD) still run. blog.aspose.com crawl run 17: crawl-0013, est. 28,803 pages, 8,743 clicks, score 83 (top) | 18c0e60 |
| Five artefact findings deleted | crawl-0011 canonical_missing, intl-0007 hreflang_missing, onpage-0007 description_missing, onpage-0008 title_missing, ux-0001 viewport_missing on blog.aspose.com: caused by the broken head, first seen 6 Nov, never published → deleted from the store (not "resolved"), backup in the session scratchpad. onpage-0002 (no H1, published 2 Nov) correctly reopened | 18c0e60 |
| **"Fixed by Health & Recovery Agent" table** (SK: show the agent found and fixed it) | `reports/<tenant>/agent-fixes.json` (host, found, issue, check, repo, commits[], fixed, verified, result) → `build_report` `_agent_fixes` → first table in Fix progress (Found, Issue + fix-guide link, Fix commit links, Status: "✓ verified live" or "pushed, waiting for deploy"). blog.aspose.com: Redirects.json fix (3 Nov, a0f21c6 + 11ea88f, verified) and head fix (7 Nov, b76c2369eb, waiting) | 18c0e60 |
| Superseded run files deleted | 84 files, 48.7 MB, six blogs (newest run per type kept; repo-audit: newest day); git keeps them. Tool: `scripts/ops/prune_runs.py` | 18c0e60 |
| Snapshots | 2026-11-07 "Full scan 7 Nov, old URLs counted apart, score method 3" (aspose.com: "…, head ends early found and fixed by the agent, …"); 2026-11-07-2 "Site structure panel (tags, listing pages)" on all six. Live pages before them = the 6 Nov snapshots (only the shared method page had changed), so no download was needed | 18c0e60, a03e1c8 |
| Fix guide headers stay in view | `/fix-guide/`: sticky `thead` on ≥ 900 px (the scroll box is `overflow: visible` there), header row repeated under each area on phones (`tr.colhead`); `build_site.GUIDE_COLUMNS` | 2815509 |
| **Site structure stats** (SK: "such stats are important") | `core/audit/structure.py` (`scan`: posts per language, tags/categories from front matter, listing pages Hugo builds = home + each category + each tag per language, `paginate` from config.yml, pages beyond page 50; `search_numbers`: clicks on tag and `/page/N/`·`/p/N/` pages); `scripts/audit_structure.py` → `reports/<tenant>/structure-<date>.json` (newest only); last step of `run_cycle.py` (full and quick, blogs only, after prioritize so it uses the fresh traffic cache). Report: "Site structure" panel in Reference (subdomain page, vertical, + most-used tags); six-blog table under the subdomain rows on `/blogs/` (moved out of the hidden Reference) | ca650ce |
| Site structure colours | Red = alert, green = good, black = in between / counts. Rules (in the panel note): 1-post tags red ≥ 50%, green ≤ 20%; ≤ 2-post tags red ≥ 70%, green ≤ 35%; tags per post red > 5, green ≤ 3; tag share of listing pages red ≥ 80%, green ≤ 50%; pages beyond 50 red ≥ 1,000, green 0; tag URLs in sitemaps red > 0, green 0 | 535cda5 |
| Ops helpers in the repo | `scripts/ops/preflight.py` (`--live` adds one LLM + one PageSpeed call), `hugo_check.py`, `prune_runs.py`, `snapshot_all.py` | bbcf04f |

### State on 7 Nov 2026 (after the scans)

| Blog | Health (live 6 Nov → now) | Open findings | Items: issues / fixed / open (since) | Latest runs (discovery, crawl, AI, speed, text, links, repo) |
|---|---|---|---|---|
| blog.conholdate.cloud | 86 → 86 | 7 | 4 / 0 / 4 (26 Oct) | 4, 10, 11, 12, 13, 14, 15 |
| blog.conholdate.com | 65 → 70 | 16 | 928 / 0 / 928 (2 Nov) | 2, 8, 9, 10, 11, 12, 13 |
| blog.aspose.cloud | 48 → 67 | 23 | 1,975 / 0 / 1,975 (22 Oct) | 4, 13, 14, 15, 16, 17, 18 |
| blog.groupdocs.cloud | 70 → 75 | 15 | 923 / 0 / 923 (22 Oct) | 4, 12, 13, 14, 15, 16, 17 |
| blog.aspose.com | 55 → 50 (head ends early) | 24 | 25,698 / 47 / 25,651, 20,645 changed (3 Nov) | 3, 17, 11, 12, 13, 14, 15 |
| blog.groupdocs.com (monitor only) | 69 → 69 | 15 | 5,615 / 36 / 5,579 (3 Nov) | 2, 8, 9, 10, 11, 12, 13 |

Site structure (7 Nov): listing pages Hugo builds (tag share, 1-post tags): aspose.com 311,738 (96%, 84% of 17,043 tags), aspose.cloud 68,595 (96%, 77%), conholdate.com 45,708 (96%, 93% of 2,526), groupdocs.cloud 44,972 (95%, 87%), groupdocs.com 41,755 (93%, 67%), conholdate.cloud 602 (92%, 100% of 27). Tag URLs in sitemaps: only conholdate.com, 43,584 of 53,700 (81%) for 45 of 2,906 clicks. Search clicks on paginated pages: 0 on every blog (28 days). Pagination path: `/p/N/` only on blog.aspose.com (`paginatePath: p`, because `page` is the Aspose.Page product section `/page/<slug>/`, SK confirmed), `/page/N/` elsewhere; none listed in sitemaps; page 2+ answers `index, follow` with canonical to the home page (mixed signal; fix in the pilot).

### Decisions and verdicts this session (SK)

- (c) Broken redirects get a fixed high priority: yes (100 outage / 60 partial). (d) GitLab Pages: dropped (site has its own GitHub repo). Old run files: delete, git keeps them (over a `runs/` archive folder).
- Fix the head on aspose-blog: yes, agent fix with credit line; show "found and fixed by the agent" on the report.
- Monitor-only blog: blog.groupdocs.com (`fix_channel: none`); the other five are fixed by SK's team.
- Tags: too many, refine (most have 1–2 posts); tags should not be in sitemaps; fix blog.conholdate.com's sitemap; pilot order conholdate.cloud → conholdate.com → rest; cap pagination at 50 (side fix).
- Site structure stats: build now (done), scored findings Tuesday.

### Open for SK (not decided)

(a) CI JSON check and gist footer fix on aspose-blog; (b) blog.aspose.com in weekly runs (cache or monthly); (e) production workflow per blog + read token (build alerts); the agent table placement (Tuesday item 4); full crawl for blogs; reminders: dedicated LLM key, delete the old service account, GitLab force-push off. Open questions: .com clicks down 48–56% in six months (earlier invalid Redirects.json spans 20 Jul, 7–18 Sep not checked against traffic); crawl sample's English bias.

### Operating notes learned this session

- **Long scans:** run as `caffeinate -i .venv/bin/python scripts/run_cycle.py <tenant>` in the background; the Mac sleeps after **1 minute** idle (`pmset sleep 1`), so keep it on power with the lid open; for a night add `caffeinate -i -s -t 50400`. Check first with `scripts/ops/preflight.py --live`. Scan times (7 Nov): conholdate.cloud 2 min, conholdate.com 6, aspose.cloud 21, groupdocs.cloud 8, aspose.com 9 h 13 min, groupdocs.com 12. Disk had 10 GB free (98% full); `data/` is 1.3 GB.
- **Allowlist:** `.claude/settings.json` in the project (untracked) allows `caffeinate -i .venv/bin/python scripts/run_cycle.py *`, `git add reports/*`, `git commit -q -m *` and a few read-only commands; per-command approvals match the exact text, so a wildcard rule is needed for unattended runs. `.claude/settings.local.json` is the older allowlist.
- **Status updates while SK is away:** one line per update at exact quarter hours (one-shot CronCreate jobs chained, because recurring jobs drift up to half their period): "h:mm AM - <blog> (scan N of 6): <step> running for Xh Ym, ~P% done. / Estimated time to finish (PKT): …". For blog.aspose.com's `git blame` stage, real progress = position of the file being blamed (`pgrep -fl "blame --line-porcelain"`) among the sorted `content/**/index*.md` files.
- **GA4** call in prioritize once failed with an IPv6 "No route to host" (transient); the step carries on; blogs score from Search Console.
- **Pages deploys** after a push were live in 20–40 s; check by fetching the live page (curl + grep), not the Actions API.
- A `cd` in a Bash call persists: use absolute paths (one call landed in aspose-blog-workflows on 7 Nov).
- **Testing blog template changes:** `scripts/ops/hugo_check.py <repo> <post folder> [--rev HEAD]` builds a tiny copy with Hugo 0.120 (local) and prints where each SEO tag lands; a full build of blog.aspose.com would take long and GBs of disk. Small blogs (11 Nov): full build before/after with the deploy's Hugo + production config, `scripts/ops/build_diff.py`; after the deploy `scripts/ops/live_head.py`.

**Current state in one glance (read this first; the dated sections below are history):**
- **New home (SK, 2026-11-06):** this repo, `/Users/Apple/Work/Aspose/GitHub/conholdate-blogs/health-and-recovery`, remote `origin` = GitHub `conholdate-blogs/health-and-recovery`; still pushed to `shoaibkhan` (shoaibkhan-aspose GitHub) and `gitlab`. Site: https://conholdate-blogs.github.io/health-and-recovery/ (same pages also at shoaibkhan-aspose.github.io). `data/`, `.env`, `.venv` copied from the old working copy, which is retired (do not commit there). The Claude Code allowlist is in `.claude/settings.local.json` (not committed). **New 2026-11-06:** History table on every subdomain page (Reference). **SK's reply style:** tables, bullets, numbered steps, no paragraphs.
- **Where things stand:** see the handoff above (Tuesday plan, done 6–7 Nov, state, decisions, open items, operating notes). Earlier history: the site publishes SK's six blog domains only (aspose.app hidden); blog.aspose.com's 2 Nov redirect outage was fixed 3 Nov (Next, item 1).
- All domains use the **Overview layout** (`report: {area_scores, manager_view}` in every tenant YAML). **No A–F letters, no overall domain number.** Cross-domain **/blogs/** page. Shared **/method/** and **/fix-guide/** pages.
  - **Domain page** (and Blogs): one row per subdomain + Top actions required (top 5, linking to the subdomain pages). Its findings are not listed (they live on the subdomain pages; snapshots keep them).
  - **Subdomain page, in this order (SK, 2026-10-31):** (1) **Overview**: tiles Health, Search clicks, Impressions, Issue types (resolved/new since last run), and for blogs with a repo Open issues ("open of issues · fixed · %"), then Health by area. (2) **Fix progress**: the items-per-check table (Check, Severity, Issues, Fixed, Open, Fixed %; severity from the fix guide, which matched the findings on every check of the six blogs on 2026-11-05; rows sorted by severity, then most open; snapshots of all seven domains 2026-11-05, aspose.app also got its live page archived, which had missed the 3 Nov snapshots), "Resolved since the last run: …" (page-check findings are not items, so a resolved one only shows here), family health moves (products.aspose.app); hidden when empty. (3) **Issues and fixes**: severity chips that filter the list, a "Checked" coverage line, then one row per finding ranked by priority score (score, issue, severity, pages, clicks, effort, How to fix →, ▸ opens the evidence); first 10, then "Show all". No subdomain in row titles on a one-subdomain page. (4) **Reference**: every panel open, long tables keep "Show all". First panel **History** (SK, 2026-11-06, live since 8921e65; snapshots 2026-11-06-2 "History table added", live pages before it downloaded as 2026-11-06; the first Pages deploy timed out on GitHub's side, SK re-ran it): one row per recorded run, newest first: date, score, clicks and impressions (28 days to a date), issue types, open issues, the area scores, and a Note of what ran since the row before ("Repo file check added", "new link check (run 12)", "first run", "score method N"), so a score jump from a new check reads as that. Stats live in `health-history.json` (`hosts.<host>.stats`, written by `record_health` with every snapshot; `build_report.host_stats`, `host_history`). SK chose no backfill: the newest entry of each blog (3 Nov runs) got the stats on 2026-11-06, older entries have none and do not show. "Fixed" left out (Fix progress has it). No part heading. products.aspose.app also has its 29 family rows and Shared problems before Fix progress.
  - **Notes:** one line, the rest behind "more" (SK: no paragraphs; the speed lab-score and AI training-crawler caveats are the visible lines).
  - **Contents bar:** the page's sections in page order, then the shared Fix guide → and Method → pages on the right.
  - **Link check evidence** is grouped by page: link (red), replace with (green), source file and line, last commit (`git blame`). Locations carry `page`, `file`, `line`, `fix`, `commit` fields (since link runs 11/10/8); at most 40 per finding, the run's CSV has every one.
- **Score method 3** (`core/scorecard.SCORE_METHOD`, 2026-11-06; method 2 from 27 Oct): a sampled finding's share = its estimated pages ÷ the family's or subdomain's URLs, minimum 25%; repo file checks use their exact share, minimum 1%; scores round halves up; trends compare only entries of the same method (restart at the next snapshot, which rescores the newest entry and keeps the old scores under `rescored`).
- **Latest data (7 Nov 2026):** full scans of all six blogs 6–7 Nov (run ids per blog in the handoff's State table; blog.aspose.com crawl re-run as run 17 with `head_closed_early`); aspose.app last full cycle 27 Oct (discovery 9, crawl 24 + 28, AI 25, speed 26, text 27), hidden from the site. Fixed since each blog's baseline: blog.aspose.com 47 items (1 link, 11 missing translations, …), blog.groupdocs.com 36 (missing translations), the .cloud blogs and blog.conholdate.com 0. Live snapshots of the six blogs: 2026-11-07-2 "Site structure panel (tags, listing pages)", before it 2026-11-07 "Full scan 7 Nov, …", 2026-11-06-2 "History table added"; older ones listed in each `reports/<tenant>/archive/index.json`.
- **aspose.app hidden from the site (SK, 2026-11-06: "my focus is my six domains, you may hide other pages"):** `published: false` in `tenants/aspose.app.yaml`; `build_site.site_tenants` leaves it out, so its domain page, 11 subdomain pages, archive and blog.aspose.app on /blogs/ are not published. Its data, reports and archive stay in the repo (last version archived 2026-11-05-2); remove the line to bring it back. Old root links (`/#…`, `/archive/<date>/`) and the redirect repo's links into `/aspose.app/` now end at the landing page or a 404.
- **Home page (SK, 2026-11-06):** a Subdomains | Domains switch, never both (the domain cards and the Blogs card listed the same six blogs). Subdomains (default): one Blogs section, each blog with its health score, one row per brand (aspose, groupdocs, conholdate; .com left, .cloud right); "Blogs" opens /blogs/. Domains: each domain a heading (opens the domain page; no counts and no "previous versions" link, SK: the report pages' footer has it) with its subdomains and their scores underneath, same brand order and pairs (SK: domain as heading, subdomain with score under it; no domain number). Choice kept in `?view=domains` and the browser. `build_site.collection_block`, scores from the Blogs page's own data.
- **Report hierarchy (agreed with SK, 2026-11-06; home changed 13 Nov):** Home = a squarish card per subdomain (score, share of issues closed as a bar, open issues of all, items still affected; .com row then .cloud row; Domains view = each domain with its cards) + alerts; Domain = its subdomains + domain-wide alerts; Subdomain = score, traffic, Fix progress, ranked issues; Issue = evidence. An **alert** means broken now (site down, build failed, redirects dead), not an SEO issue; shown only when present, on the subdomain row in both home views, with "since" and "last checked" dates. Built: `build_site.ALERT_CHECKS` (Redirects.json invalid, redirects not working when at least half the live sample fails, sitemap fetch fails, subdomain without working sitemap, robots.txt unreachable) plus home page 4xx/5xx; none open on 2026-11-06 (blog.aspose.cloud's 1 of 40 is an issue, not an alert).
- **Focus (SK, 2026-10-30): blogs only**, SK's six: first the three .cloud blogs, then blog.aspose.com, blog.conholdate.com and blog.groupdocs.com. **blog.groupdocs.com is monitor-only** (SK, 2026-10-30): identify and track its issues like the others, but SK's team does not fix them (as it does not translate its posts). No blog.aspose.app repo exists locally (dropped for now).
- **Next (SK's queue):**
  1. **.com blogs as tenants (live since 2026-11-03, pushed at SK's request; SK 2026-10-31 "go for all 6 blogs"):** tenants `aspose.com`, `conholdate.com`, `groupdocs.com` added (`tenants/*.yaml`; blog.groupdocs.com has `fix_channel: none`, monitor-only, a new allowed value). First full cycle done 2–3 Nov. Re-runs after the audit fixes of 3 Nov (776b8c3) finished and are committed: conholdate.com crawl run 6 (robots_blocked exact 2,523), groupdocs.com link run 6 (4,468 issues), aspose.com link run 6 (24,814 issues: 21,038 link_broken, 2,614 link_missing_translation, 1,110 link_wrong_language, 52 link_damaged; 10,790 checked live, 0 unchecked; 496 min, of which about 6 h live checks and 2 h `git blame`). Ledgers restarted from these complete runs (older link runs are in git at fb18fe8 / d3b7715). SK has not gone through these results line by line yet.
     - **Outage found 2026-11-03, fixed the same day (see FIXED below; this is the record of what was seen before the fix).** Random sample of `Redirects.json` entries: 39 of 40 return 404, in every type (dated English, dated translated, old `.html` archive, other); the targets sampled return 200. Same test on blog.conholdate.com, blog.groupdocs.com, blog.aspose.cloud: 301 (4 of the newest 8 on blog.aspose.cloud return 404). `Redirects.json` of aspose-blog is invalid JSON since c099f6e (2026-11-02, missing commas from line 16771, 30 keys with `{{ revealButtonHref }}`); it was also invalid 2026-07-20 and 2026-09-07..09-18. The file is read by Lambda@Edge on AWS (playbook `Blog & Downloads Team/Change Requests/2026-07-Ceph-Redirection/lambda-edge-to-ceph-playbook.md`; the function's code is not in the repos). Mapping for the 20,554 dated link rows (link_broken + link_missing_translation): 19,726 are exact `Redirects.json` sources, 19,794 match with the language removed, 743 match post aliases, 17 have no match (garbled slugs); 811 distinct targets; 212 rows on English pages; 19,330 rows from 2022 commits. Phase 1 is audit only: fixes on the blog need SK.
     - **History of `Redirects.json` in aspose-blog, the first bug SK and this agent fixed together.** Invalid spans on blog.aspose.com: 209004b (2026-07-20, fixed same day), 65d83bc (2026-09-07, fixed 09-18 by Repo Doctor), c099f6e (2026-11-02, fixed 11-03; 25 lines without a comma, 16771–16795). Across the six blogs 16 commits left the file invalid (blog.groupdocs.cloud 6, including a "Quick Fix - Blog Down" on 2024-02-14 and 2025-10-31..2026-01-06). SK wants anything malformed and committed highlighted: built as the repo file check (not covered: Hugo config YAML, which was fine when scanned once on 2026-11-03).
     - **What c099f6e added (investigated 2026-11-03):** 25 lines, 0 removed, all with the host in the key instead of a `/` path and no comma; 24 are `<page>/{{ revealButtonHref }}` redirecting to that page (9 with an http:// target), 1 is a real old URL (`/fr/cells/aspose.cells-for-go-via-c++`, target 200). The token is GitHub's unfilled placeholder inside gist embeds (blog.aspose.com's gist JS contains it); headless crawlers harvest it from the serialized DOM. Diagnosed and fixed at source on blog.groupdocs.com on 2026-10-19 (`layouts/partials/extend_footer.html` strips `.gist template`; `skills/blog-broken-links/mechanics.md`); blog.aspose.com has no such fix. GSC: 0 clicks, 0 impressions for these URLs, 2025-07-09..2026-10-31. Live test on working blogs: percent-encoded `/path/%7B%7B…` keys return 301, raw `/path/{{ … }}` keys return 404. The footer strip is not ported yet. SK decided not to rewrite a0f21c6 and 11ea88f to add the credit line (2026-11-03): leave them, use it from now on.
     - **FIXED 2026-11-03 (SK: "you will do this"; this fix only, Phase 1 stays for everything else):** a0f21c6 (revert of c099f6e) and 11ea88f (adds `/fr/cells/aspose.cells-for-go-via-c++/`) fast-forwarded to aspose-blog `master` at about 22:20 local (`gh` is not installed, so no PR). No deploy needed: no workflow reads the file. The same 40 sampled sources went from 40 of 40 failing to 40 of 40 returning 301 to the file's target within minutes. So the invalid file was the cause of the outage, which began with c099f6e on 2 Nov. **Consequences:** the GSC window ended 31 Oct, so this outage cannot explain the traffic drop. The link checks of 2–3 Nov ran during the outage, so most of blog.aspose.com's 21,038 link_broken are links to URLs that redirect again: the next link check will drop them and the ledger will count them "fixed" although the posts still hold the old URLs (SK still wants them replaced). The earlier invalid spans (7–18 Sep, 20 Jul) may have caused earlier outages: not checked. Footer gist fix and CI JSON check come later. **Repo file check built 2026-11-03** (`core/audit/repo.py`, step `audit_repo` in `run_cycle.py`; source `repo-audit`, items in the ledger). Published 2026-11-03 on all six blogs with snapshots "Repo file check added" (blog.aspose.com: "Repo file check; redirects restored"); the .com domains' earlier live pages were downloaded into their archives first. The report treats every repo-audit run of the newest day as current (`build_report.repo_summary`), so resolved ones show in Fix progress. Known limit: these findings score by Search Console clicks, so `redirect_not_working` shows 0 clicks and ranks low although it is the most urgent.
     - Traffic (GSC, 28 days to about 31 Oct, vs six months ago): blog.aspose.com 17,866 clicks (40,789), blog.groupdocs.com 8,333 (17,216), blog.conholdate.com 2,747 (5,253).
     - First-run findings to review: blog.aspose.com link_broken mostly old WordPress date URLs (`/2021/12/16/slug/`; 2,741 distinct paths, no `fix` value yet: could be repaired by slug). Translated `/tag/` pages on blog.conholdate.com are not blocked by `Disallow: /tag/` (robots rules match from the path start), 41,025 URLs, while its 2,523 English tag URLs are blocked but still in the sitemap. Posts whose `url` has no leading slash publish under a doubled language (`/th/th/cad/...` 200, `/th/cad/...` 404). blog.aspose.com category oddities in sitemaps (`/ua/`, `/cz/`, `/jp/`, `/taiwan/`, `%20barcode`), about 160 URLs directly under the root.
     - Open audit gaps: **the crawl sample favours the default language** (20 of 22 sampled tag pages were English, about 6% of the URLs), so `affected_pages` scaled from it can be off for language-dependent checks on every tenant; only robots_blocked is exact so far. 657 blog.aspose.com link rows had no commit (blame finds no line; suspected CR-only line endings, not confirmed). Weekly quick runs on aspose.com will be slow: about 10k live checks plus `git blame`; the first capped run took 473 min.
  2. Weekly quick run schedule on the Mac (launchd, one script for all blogs, runs and commits locally, push asks; day and time not given, proposed Monday 09:00).
  3. Full crawl for blogs so every issue type can count fixes one by one (discussed, not decided; offered: exact cheap checks on every page, text and speed stay sampled).
  4. Findings MCP server, then crawl MCP server.
  5. **3-month traffic view (SK, 2026-11-05: possible, note for later, not built).** Reports today show 28 days vs previous 28 days vs six months ago; there is no 3-month figure. Search Console keeps about 16 months, so the data is there. Recommended: clicks and impressions over the last 3 months vs the 3 months before, as an extra line on the Search clicks and Impressions tiles and domain rows, using a GSC query without the page dimension for host totals (`scripts/prioritize.py`: `history_windows`, `traffic_summary`). Longer windows are less noisy than 28 days but still seasonal. Display only: priority scores and "clicks at stake" stay on 28 days. Alternative: the same 28 days shifted back about 91 days (one more entry in `history_windows`), simpler but less useful. GA4-only hosts need their own query.
  6. **Hourly status check (alerts step 2, SK agreed 2026-11-06):** a scheduled job pinging each blog's home page and a few `Redirects.json` sources, feeding "site down" and "redirects dead" alerts; audit data is days old, so these need their own fresh check.
  7. **Production build status (alerts step 3):** read each blog repo's deploy workflow result; needs SK to name the production workflow per blog and a read token for those repos.
  8. Offered, not built: Speed table in Reference cuts its Findings column at 1400 px (sideways scroll).
  - Done: ~~full sitemap issue lists~~ (2026-10-30); report layout rework (2026-10-31, see below).
  - Reminders for SK: dedicated LLM key, delete the old service account, GitLab force-push off.
- **Sitemap items (2026-10-30):** discovery lists every sitemap issue of the blog subdomains (tenant `collections.blogs`) one by one in the run JSON (`items`: one per URL for duplicates, URLs in two sitemaps, http/off-host URLs, URLs without hreflang; one per sitemap file for lastmod, fetch, parse problems; one per finding for robots.txt). `track_items.py` feeds them into the same ledger as the link check (`source: discovery`; a run closes only items of its own source); a gone URL item is fixed if the URL is still in the run's sitemaps (inventory.sqlite), else removed. The Open issues tile and table now include them. Older discovery runs have no `items` and are skipped, so sitemap counting starts with the first run after this change.
- **How SK works:** results reviewed before publishing; archive the live report before any push that changes it, snapshot after; push always asks; simple single commands (no `cd … &&`, no loops: put multi-step work in a Python helper) so the allowlist matches; give a verdict with trade-offs on every suggestion.

**State:** Phase 1 (audit only; two fixes on a site repo so far, both on aspose-blog and each approved by SK: Redirects.json 3 Nov, `<head>` 7 Nov). Seven tenants: **aspose.app** (11 hosts, 29 product families; hidden from the site), **conholdate.cloud**, **aspose.cloud**, **groupdocs.cloud**, **aspose.com**, **conholdate.com** and **groupdocs.com** (the six others have only their blog for now; more hosts later). Built and live: discovery, crawl auditor (34 checks; `head_closed_early` new 2026-11-07), speed auditor (PageSpeed Insights), AI-readiness auditor, text check (LLM), **link check** (repo-based, 7 checks; `link_redirected` new 2026-11-06), **repo file check** (repo-based, 7 checks, 2026-11-03), **site structure step** (repo-based stats, 2026-11-07), findings store, item ledger (with `changed`/`became`), Prioritizer (fixed scores for broken redirects), family and host scorecards (health 0–100, score method 3), the reports with archives, host pages, agent-fixes table, a shared fix guide page and a home page with alerts. Published: the six blog domains. Pushed to all three remotes (`origin` = conholdate-blogs GitHub, `shoaibkhan`, `gitlab`), everything (see the handoff).

**Commit identity:** always `Shoaib Khan <shoaib.khan@aspose.com>`, set in this repo's `.git/config` (something on the Mac switches the global `~/.gitconfig` to SK's personal gmail). Check `git log -1 --format='%ae %ce'` after every commit, and push only as a separate step after that check. **14 Nov 2026:** the repo-local setting had vanished overnight here and in both conholdate blog repos (one commit went out on gmail, rewritten as 4f4888c on all three remotes); so at the start of every session check `git config --local user.email` in each repo you will commit to. History was rewritten on 2026-10-22 so all commits carry this address (see Working rules); every commit id from before that day changed.

**Site layout (Pages, https://conholdate-blogs.github.io/health-and-recovery/; identical copy at https://shoaibkhan-aspose.github.io/health-and-recovery/):**
- `/` home page (2026-11-06): Subdomains | Domains switch; Subdomains = the Blogs section with each blog and its health score (and alerts); Domains = each domain as a heading with its subdomains and scores. Only published tenants (`published: false` hides one; aspose.app is hidden). No counts, no archive links (see "Home page" in Start here).
- `/<tenant>/` property report, `/<tenant>/archive/` its frozen snapshots (snapshots stay per property). With the Overview layout (`report.manager_view`; all four tenants since 2026-10-27) the property page shows one **subdomain row** per host (see "Domain page" below; host cards were the first version) and **Top actions required** (top 5 across hosts, linking to `/<host>/#f-<id>`); its Details are hidden on the live page (they live on the host pages) but kept in snapshots. SK first chose a redirect for single-host properties, then (2026-10-27) the same property page for every property, as aspose.app will use it.
- `/<host>/` one page per host (flat URLs, SK's choice): the property report filtered to that host, scores identical (`build_report --host`, `focus_host`). `build_site.site_hosts` stops the build if a host name equals a tenant or a site folder (`fix-guide`, `method`, `archive`). Apex domains redirect to www (aspose.app, aspose.com), so no clash today.
- `/fix-guide/` one shared fix guide (all checks, anchors `#g-<check>`, open findings per report). Published reports have no Fix guide section; every "How to fix" link goes there. Local builds keep the full table.
- `/method/` one shared "How this audit works" page (SK, 2026-10-26; anchors `#method-health`, `#method-score`). Source `scripts/templates/method.html`, used by `build_site.method_page` and inlined by `build_report` for local builds; published reports and new snapshots (`--method-url`, `SNAPSHOT_METHOD_URL`) have no method section and link there. Older snapshots keep their own section.
- Header: Property and Host dropdowns (switching keeps the #section), "All reports" link. Local pages and snapshots have no switches.
- Old links (`/aspose-app-health-and-recovery/...`, before the repo rename) work through the redirect repo `shoaibkhan-aspose/aspose-app-health-and-recovery` (local clone `/Users/Apple/Work/Aspose/GitHub/aspose-app-health-and-recovery-redirect`, `index.html` = `404.html`, JS keeps path, query and #anchor; old root and `/archive/` go to `/aspose.app/`, which is a 404 while aspose.app is hidden; Pages: Deploy from a branch, main).
- All reports move to a private domain soon (SK, 2026-10-20); until then they are public (noindex).

**What changed on 2026-10-31 (subdomain page rework, SK; four pushes, snapshots 2026-10-31-2 to -5):**
- **One ranked list.** SK: Top actions (top 10) and All findings showed the same findings with nearly the same columns. Merged into "Issues and fixes": one row per finding by priority score (severity order when no Search Console score), How to fix on the row, ▸ marks a row that opens. Top actions stays on domain and Blogs pages, which do not list findings.
- **Readable link evidence.** The link check stored each link as one sentence ("on … (file:line); use …; sha date: message"); `core/audit/links.py` now stores `page`, `file`, `line`, `fix`, `commit` per location, and the report groups links by page. Link checks re-run for the three .cloud blogs to get the fields (runs 11/10/8).
- **Section order and content** (see Start here): Overview, Fix progress, Issues and fixes, Reference. "Changes since the last run" was dropped as a section: new findings carry a NEW tag in the list, resolved ones and family moves go to Fix progress, and the Issue types tile links there only when something was resolved. The "Open findings and coverage" card became the severity chips and the "Checked" line. The "Details" / "History and reference" part heading is gone.
- **Discussed and decided against:** adding page-check findings as rows of the Fix progress table (it counts items one by one; "1 issue · 100%" beside "1,389 links" would mix units).
- **Bug fixed:** the crawl audit scope note printed "plus ." when no sections were sampled.
- **Checking pages:** headless Chrome renders at least ~500 px wide, so a 390 px screenshot crops instead of reflowing; load the page in a 390 px iframe for phone checks. A `#anchor` in the screenshot URL can produce a blank image (scroll quirk); check script errors with `--enable-logging=stderr --dump-dom` instead.
- **Archive shortcut:** when the latest snapshot was built from exactly what is live (same commit), it already archives the live version; no download needed before the next push.

**What changed on 2026-10-27 (report redesign, SK: "numbers speak more than text"; pilot on aspose.cloud):**
- **Overview layout** (tenant YAML `report: manager_view: true`; first aspose.cloud, now all four; the tiles changed later the same day, see "Tiles renamed"): one page, two parts without audience labels (SK): **Overview** (age line "audit data from <date> · N days old", amber after 14; 5 number tiles: Health with trend, Search clicks and impressions with % vs previous 28 days and six months ago, Open issues by severity, Since last run; Health by area; **Top actions required** as a table: score, issue, severity, pages, clicks, effort) then **Details** (findings, changes, coverage numbers, reference). A single-host page hides the Host health table (it repeats the Health tile).
- Area tiles: issue counts with broken in red, then the biggest loss. **SK chose the badge over a cap** (a broken issue does not cap its area at 59: a 0-click problem would sink the score like a sitewide one).
- **Health history** now records host health and area scores per set of runs (`record_health`; older entries have families only); `host_trend` feeds the Health tile (trend from the second run; aspose.cloud's first point 2026-10-27, dated at recording, not at the audit date).
- **Method page redesigned:** pipeline diagram (7 steps with key numbers), one audits table, health and priority-score formulas with weight tables, grade bar, worked example, limits as bullets, glossary table (`scripts/templates/method.html`, own scoped CSS `.mth`).
- **For aspose.app (built later the same day, see "aspose.app on the Overview layout"):** a property number weighted by Search Console clicks was discussed and **dropped** (products.aspose.app has ~1.5M of ~1.5M clicks, so it would only repeat products' score). Property page = one card per host (health, clicks, impressions, issues, area scores), host page = Overview + Details; Top actions required (top 5 across hosts) on the property page. **Search Console for www, forum, dashboard, purchase, metrics, status:** SK will try to get access (ideal: `sc-domain:aspose.app` Restricted for the service account); until then those hosts show GA4 sessions. SK prefers GSC (it measures Google search clicks, the same source as findings' clicks at stake).
- Live/archive: aspose.cloud snapshot 2026-10-27 ("Overview and details…"); the live version before it was 2026-10-26-3.
- Property page with host cards replaces the brief single-host redirect (snapshot 2026-10-27-2).
- **Wording (SK, 2026-10-27): property = domain, host = subdomain** on everything people read (dropdowns, headings, table columns, method page, fix guide, landing page); URLs and code names unchanged. **No A–F letters on the new layout** (numbers only, colours keep the 90/75/60/40 cut-offs; the method page shows ranges and explains the letters older reports still show). aspose.app's family cards dropped their letters when aspose.app moved to the new layout (SK agreed). **Breadcrumb** `All domains › <domain> › <subdomain>` on published report pages (replaces the "one host of" line and "All reports"), also on the method and fix guide pages.
- **aspose.app on the Overview layout (SK, 2026-10-27, snapshot "New look"):** all four tenants now use it. No overall aspose.app number (SK agreed: a click-weighted average would just repeat products). products.aspose.app's page shows the 29 families as **family rows** (same style as subdomain rows: score with bar and ⓘ, URLs and languages, clicks with changes, impressions, issue types, Sitemap files button, area bars from `area_scores` per family in `add_families`, "See its N findings"); no letters anywhere in this layout (verdict starts with the biggest risk). The Families section is not on the domain page. The domain rows leave out the link-check column when no subdomain has one. Risk places say "subdomain", not "host".
- **Domain page: full-width subdomain rows** (replace the host cards): score with ⓘ, clicks and impressions with % vs previous and six months ago, issue types (with resolved/new; was "open issues" and a separate "since last run" cell), open issues where a link check exists, the five area scores with broken badges, link to the subdomain page; may take two lines (SK: keep all this information). Sort A to Z by default; a sort menu (A to Z, lowest score, most clicks) when there is more than one subdomain. Hover (title) explains a score's calculation with exact points (one decimal, so items add up); ⓘ also opens it on tap (no hover on phones). SK: hover only for calculation info, never for the numbers themselves. Phones: rows stack into blocks, every cell carries its own label.
- **Phone overflow fixed on every page** (header switches wrap; open Reference panels and the method diagram scroll inside their boxes); all report pages and the method page fit 390px. Host pages open a finding from `#f-<id>` (also behind "Show more"). `host_trends` gives every host its trend.
- GSC access checked 2026-10-27: aspose.app still products, about, blog, releases, websites only; www, forum, dashboard, purchase, metrics, status have none (they stay on GA4 sessions). Newly readable: blog.aspose.com, blog.groupdocs.com, blog.conholdate.com (for the .com tenants later).

**What changed on 2026-10-26:**
- Architecture diagram version 10 (blog source repos, link check as step 6); link check on conholdate.cloud (run 5).
- "How this audit works" moved to its own page `/method/` (see Site layout). All four tenants archived before (live pages downloaded where not yet archived) and snapshotted after ("How this audit works on its own page").
- **Health by area (SK, 2026-10-26; trial on aspose.cloud only, tenant YAML `report: area_scores: true`):** a row at the top of the Summary: Overall plus one score per area = finding `dimension` (`core/scorecard.AREAS`: crawl "Crawl & indexing", onpage "On-page content", intl "Languages", ai "AI readiness", perf "Speed"; other dimensions follow when present). Each area is the scorecard formula on its own findings only, so the overall is never above an area (note under the row). Tiles name their two biggest losses by fix-guide plain name and open that dimension's findings. Speed with no real-user data and no findings shows "–" ("no real-user data · N pages, lab median M"), not 100 (aspose.cloud: 0 of 12 pages have field data, lab median 74). An area whose audit did not run shows "not checked". Shown only when the page covers one host (overall = its Host health row). SK chose numbers over status pills after hearing the caveats (weights are unvalidated; points ignore traffic; target gaming). **Family cards unchanged (SK: may decide later).** aspose.cloud today: Overall 66 C, Crawl 88, On-page 90, Languages 83, AI 95, Speed –.
- **Submitted sitemaps table** was empty on the three .cloud reports (no `gsc_sitemaps_snapshot`). Snapshots added from the GSC API (gsc MCP `list_sitemaps`, 2026-10-26: one root index each, Success, 13,525 / 11,070 / 172 discovered). `build_report.gsc_comparison` builds the table from the run's sitemap list when the discovery run predates the snapshot (no rerun needed). prioritize.py also reads the snapshot (discovered counts size sitemap findings) at its next run.
- ~~Phone overflow~~ fixed 2026-10-27.
- **Short technical check names (SK: "we are techs and all managers are techs too"):** all 82 fix-guide names rewritten (`core/fix_guide.py`), e.g. "Internal link to 404 page", "Empty page without JavaScript", "Missing supported languages", "LCP poor", "No x-default hreflang". **Every term is explained in place (SK):** `core/fix_guide.TERMS` (18 terms: LCP, INP, CLS, TTFB with our exact thresholds from `core/audit/perf.THRESHOLDS`, Core Web Vitals, hreflang, x-default, canonical, noindex, H1, JSON-LD, lastmod, Soft 404, llms.txt, Lighthouse, Meta refresh, viewport, 4xx/5xx); reports mark them (dotted underline + small "?", definition on hover, focus or tap; a term inside a link explains itself instead of following it); the method glossary is generated from TERMS (`build_report.method_html`, `__TERMS__`); the fix guide page marks them with title tooltips (`mark_terms`).
- **Score explanation panel** (one page-wide popover for score calculations `data-x` and terms `data-t`): list of points lost with numbers aligned, total, arithmetic, rule; replaces the unreadable one-line tooltip (SK).
- **Scores round halves up (SK: 65.5 → 66, 65.4 → 65)**: `core/scorecard.half_up` in the scorecard and the family rollup (Python `round()` rounded halves to even). Changed live scores by +1: blog.aspose.cloud 66 → 67, its Crawl & indexing 88 → 89, about.aspose.app 90 → 91, forum.aspose.app 92 → 93, /page/ 72 → 73. Recorded health history keeps the old values for the current runs (one-time +1 in the next trend).
- Archive: aspose.app 2026-10-27 (downloaded, before) and -2 (after); aspose.cloud 2026-10-27-4.
- **Score bars (SK, 2026-10-27; Overview layout only):** `sbar()` in the template: always 0 to 100, filled in the band colour, 4px rounded ends, 2px surface gaps at 40/60/75/90, hatched empty bar for "no data"; aria-hidden (the number stays primary). Subdomain page: Health by area is a list (score, name, bar, issues and biggest loss) with a 0-40-60-75-90-100 scale under it; rows open the area's findings, the number opens its calculation panel. Bars also under the Health score tile and on the domain page rows (score and each area). Rejected on purpose: a stacked bar of area losses (area losses do not add up to the overall: one root cause counts once, minor issues capped) and bars for clicks or counts (no fixed scale; a trend line fits once there are runs). Snapshot aspose.cloud 2026-10-27-5.
- **groupdocs.cloud and conholdate.cloud on the Overview layout** (SK, 2026-10-27; tenant YAML `report: area_scores, manager_view`): archived before (2026-10-27, downloaded) and snapshotted after (2026-10-27-2). Today: blog.groupdocs.cloud 73 (Crawl 89, On-page 92, Languages 88, AI 95), blog.conholdate.cloud 81 (100, 96, 93, 93). All three .cloud domains now share the layout (aspose.app followed the same day).
- **Changes on tiny numbers:** below 20 the tiles and rows show the previous value ("previous: 2") instead of a percentage (1 click vs 2 was "−50%").
- **Fix tracking for blogs (SK, 2026-10-27): "fixed / new / still open" per blog subdomain.** Unit = one item of an exact check (link check: each link, each missing language of a post, each unsupported language); sampled checks (crawl, text, speed) stay at finding level. Fixed % = fixed ÷ (fixed + still open) (SK's example: 200 of 1,000 = 20%; 1,000 new → 200 of 2,000 = 10%), always shown with fixed, new and still open next to it. A gone item is "fixed" when its post file still exists in the clone, "removed" when the post was deleted; a returning item reopens. Ledger `reports/<tenant>/items.json` (`core/items.py`, `scripts/track_items.py`), incremental per link-check run. Baseline = each blog's first link check (SK agreed: earliest complete data): blog.aspose.cloud 1,556 items (22 Oct), blog.groupdocs.cloud 779 (22 Oct), blog.conholdate.cloud 4 (26 Oct). **First quick run 27 Oct: item sets identical** (0 fixed, 0 new; 88 new aspose.cloud posts added no issues). **Display simplified (SK, 2026-10-27): "Link-check issues · scanned <date>" with issues (= fixed + open), fixed, open and a small fixed %; no "new", no baseline on the pages** (new issues show as a growing issue count; the first-scan date appears only in the Details table caption, so "fixed" has a period). Tile on subdomain pages, per-check table in Details, column on domain and Blogs rows. **Tiles renamed (SK, 2026-10-27):** these items are **"Open issues"** ("1,556 of 1,556", "0 fixed · 0%", no date: the age line has it; a "?" says what is counted); findings are **"Issue types"** (was "Open issues 18") with "N resolved · N new since <date>" folded in; the "Since last run" tile and row cell are gone (score change sits under the score on rows). All findings hides the Subdomain filter when it would offer one subdomain. aspose.cloud's first health-history entry was rescored with half-up rounding (66 → 67, crawl 88 → 89, noted in the entry) because the old value showed a false "+1" trend. Discovery keeps only 10 example URLs per finding, so sitemap issues cannot count fixes yet (follow-up: record full lists). blog.aspose.app has no blog repo configured, so no link check and no fix counts.
- **`scripts/run_cycle.py <tenant> [--quick] [--from STEP]`** runs the audit steps in order (loads .env itself, logs to `data/<tenant>/cycle-<date>.log`, stops at the first failure). `--quick` = discover, audit_links, track_items, prioritize (exact checks only, no LLM, ~25 min for the three .cloud blogs): weekly and after a translation batch. Before the link check it fast-forwards each blog clone (`git pull --ff-only`, SK agreed) and stops untouched if the clone has local changes or diverged. Schedule (planned, on the Mac; GitHub Actions later if needed): quick weekly, full monthly; push always asks SK.
- **Blogs page `/blogs/` (SK, 2026-10-27):** one page across domains with a row per blog subdomain (blog.aspose.app, blog.aspose.cloud, blog.conholdate.cloud, blog.groupdocs.cloud), Top actions required across all blogs, **no overall score** (SK agreed: an average hides the weak blog), no archive of its own (built from the archived domain reports). Membership: tenant YAML `collections: {blogs: [<host>]}`; `build_site.COLLECTIONS` names the pages (`/blogs/` reserved). Each member is prepared exactly as its own subdomain page (`build_report.prepare`, `--areas` forces area scores, so blog.aspose.app gets areas although aspose.app is still on the old layout); finding ids are prefixed `<host>/<id>` there (`_orig_id` for links to `/<host>/#f-<id>`). The Domain dropdown lists it under "Across domains"; the landing page lists it. Area names for manual-only dimensions: `core/scorecard.OTHER_AREAS` (ux → User experience). The page's data age shows the oldest member data (aspose.app's discovery from 9 Oct today, so amber).

**What changed on 2026-10-22 (details under Open discussions, "Tenants 3 and 4"):**
- Tenants 3 and 4: `aspose.cloud` (blog.aspose.cloud, GA4 252280807) and `groupdocs.cloud` (blog.groupdocs.cloud, GA4 252358764); GSC blog properties readable; sample option A (20 pages per template); `tag` URL template in all three .cloud tenants; `translation_languages` (SK's supported list) in each .cloud tenant.
- **Link check** (`core/audit/links.py`, `scripts/audit_links.py`): every internal link of every post read from the blog's local repo, checked on the live site. Found SK's known bug (English link although the translation exists: 64 / 72 links) and a bigger one: the translation agent prefixes every internal link with the language, also when the target was never translated (old posts deliberately stay English), so 1,389 links on aspose.cloud return 404 (798 written by the current agent in 2026, still ongoing). Root cause: link localization is an LLM prompt rule in `conholdate/blog-translation-agent` (`translator.py` rule 5) with no existence check. Fix lists for SK's agent: `reports/<tenant>/link-audit-<date>-run<id>-issues.csv`.
- **SK is the translation team** (owns the translation agent for blog.aspose.cloud, blog.groupdocs.cloud, blog.conholdate.cloud, blog.aspose.com, blog.conholdate.com; no longer blog.groupdocs.com, whose issues still go in reports). Phase 1 only identifies; his agent fixes.
- First full cycle for both new tenants; reports and "First run" snapshots live.
- Text check found `seoTitle` copied from other posts (632 of 1,240 aspose.cloud English posts share their search title; one title 81 times).
- Bug fixed (SK spotted): the Sections table showed the homepages row as `//`; now `/ (homepages)`.
- No person names in anything committed or published (the link check records commit id, date and message, never the author).
- Commit email history rewrite (see Commit identity).

**What changed on 2026-10-20 (details in the bullets below and in Status):**
- Text check built and run (first LLM use); typo severity agreed; a soft-404 gap fixed in code.
- Tenant 2 `conholdate.cloud`; per-tenant folders `data/<tenant>/`, `reports/<tenant>/` (`core/paths.py`); every script takes `--tenant` / `TENANT`.
- New service account `sk-serv-acc@health-and-recovery.iam.gserviceaccount.com` (project `health-and-recovery`) for every tenant; tenant YAML `google_credentials_env` picks the `.env` key variable, no fallback between keys. The old account (`sk-service-acc@aspose-app-health-and-recovery`) can be deleted once Claude Code was restarted (the running `gsc` MCP server held the old key).
- Repo renamed to `health-and-recovery` by SK; `github` remote and links updated; redirect repo for old links.
- Host health table (one row per host; products.aspose.app rolled up from its families), host pages, property/host switches, shared fix guide page.
- api.products.aspose.app dropped from the aspose.app tenant (API/backend host, not a website).
- Bug fixed: the Host health section reused `id="hosts"` and emptied three Reference tables; a test now rejects duplicate ids.

**Scores today:** blogs (7 Nov 2026, score method 3): conholdate.cloud 86, conholdate.com 70, aspose.cloud 67, groupdocs.cloud 75, aspose.com 50, groupdocs.com 69. aspose.app hosts (27 Oct, method 2, hidden): about 91, forum 93, blog 86, metrics 85, www 75, status 67, dashboard 62, releases 60, products 56 (families 72 by clicks − 16 host-wide; lowest /drawing/ 19), websites 48, purchase 46.

**Next session, start with:**
1. ~~Architecture diagram~~ Done 2026-10-26 (version 10: blog source repos, step 6 audit_links.py, prioritize is step 7).
2. ~~Link check on conholdate.cloud~~ Done 2026-10-26 (run 5: 141 links in 93 posts, 4 wrong-language links in 3 Arabic posts, all from one 2025-08-12 commit "configured and published translations", not the agent's; no 404s; health B 86 → B 81).
3. **Priority 4** (`findings`, then `crawl` MCP servers). The functional auditor is **postponed** (SK, 2026-10-20).
4. **Soft 404 fix (code only, 2026-10-20):** takes effect at the next aspose.app crawl run; then count how many psd (and other) sitemap URLs end at `page404` (see Status, "Text check").
5. **Remind SK** to get a dedicated LLM key (the text check still borrows the translation agent's), to delete the old service account after a restart, and to turn GitLab's "Allowed to force push" on `master` off again if not done.
6. Watch: **ocr is intermittently failing** (crawl audit run 15: 1 of 18 sampled pages HTTP 502). Re-check in the next aspose.app run.
7. Later (SK): the .com blogs (blog.aspose.com, blog.groupdocs.com, blog.conholdate.com; language lists and GA4 ids noted under Open discussions); per-product or per-platform grouping of blog posts (decide after looking at the first run).
8. Offered, not decided: read submitted sitemaps live from the GSC API instead of the pasted `gsc_sitemaps_snapshot`; a per-host share fix in the scorecard; per-family pages `/products.aspose.app/<family>/` (SK: later); Total's format pages share one generic description. Open questions for SK are under "Open discussions" (shared problems severity, Aspose.ai comparison, sample transparency, a "Speed" pill on family cards), plus whether short status incident pages should count in "almost no text without JavaScript".

**Live:**
- Home page https://conholdate-blogs.github.io/health-and-recovery/ (Domains view: `?view=domains`); Blogs https://conholdate-blogs.github.io/health-and-recovery/blogs/; aspose.com, conholdate.com, groupdocs.com and their blog pages follow the same pattern; aspose.app and its hosts are not published since 2026-11-06 (404); conholdate.cloud https://conholdate-blogs.github.io/health-and-recovery/conholdate.cloud/ (archive https://conholdate-blogs.github.io/health-and-recovery/conholdate.cloud/archive/); aspose.cloud https://conholdate-blogs.github.io/health-and-recovery/aspose.cloud/ (archive https://conholdate-blogs.github.io/health-and-recovery/aspose.cloud/archive/); groupdocs.cloud https://conholdate-blogs.github.io/health-and-recovery/groupdocs.cloud/ (archive https://conholdate-blogs.github.io/health-and-recovery/groupdocs.cloud/archive/); fix guide https://conholdate-blogs.github.io/health-and-recovery/fix-guide/; host pages https://conholdate-blogs.github.io/health-and-recovery/<host>/. Rebuilt by GitHub Actions (`scripts/build_site.py`) on every push to `master`. The same pages are served at https://shoaibkhan-aspose.github.io/health-and-recovery/ (second copy, SK 2026-11-06: keep both).
- Architecture page (private, updated 2026-11-14, version 14: eight steps incl. audit_structure + rescore, item ledger, agent fixes, Issue log / matrix / Rules pages, crawl sampling, planned commit check and weekly scans; PNG 1280x1200, headless Chrome `--window-size=1280,1200`): https://claude.ai/artifact/3zrEcbrV1WxN9nfjvS7Kxm, source `docs/architecture/site-health-architecture.html`.
- Archive aspose.app (`reports/aspose.app/archive/`): 2026-10-12 (before the restructure), 2026-10-15 (before the speed audit), 2026-10-15-2 (after the speed audit), 2026-10-16 (before the AI audit), 2026-10-16-2 (after the AI audit and crawl audit run 15), 2026-10-20 (after the text check), -2 (text check run 23, before the per-tenant layout), -3 (host cards and shared fix guide), -4 (host table), -5 (products row), -6 (without api.products, before fixing the empty Reference tables).
- Archive conholdate.cloud (`reports/conholdate.cloud/archive/`): 2026-10-20 (first run), -2 (after the text check, host health), -3 (host table; rebuilt from commit c63dbbf), -4 (before fixing the empty Reference tables); 2026-10-26 (with the logo, before the link check; downloaded), -2 (after the link check).
- Archive aspose.cloud and groupdocs.cloud: 2026-10-22 (first run). aspose.cloud also: 2026-10-26 (with the logo, before health by area; downloaded), -2 (health by area, submitted sitemaps).
- Older shared discovery report (private, not updated since run 7): https://claude.ai/artifact/MUUTzbXEymKq4tw5mmmPA5

**Latest data:** (the per-blog lines below are the first runs of October; current run ids are in the handoff's State table)
- aspose.app: full cycle 2026-10-27 (`scripts/run_cycle.py`): discovery run 9, full crawl audit run 24 + status.aspose.app re-crawl run 28 (run 24 caught a transient HTTP 500 on /dashboard → /auth/login that would have dropped status 67 → 30), AI audit run 25, speed audit run 26, text check run 27 (no new LLM findings); superseded run JSONs (crawl 15, AI 16, speed 12, text 23) deleted. 400 findings in the store. Snapshot "Full run 27 Oct" (archive 2026-10-27-4; live version before it downloaded as 2026-10-27-3). **Score method 2 (SK, 2026-10-27, published separately as snapshot "Score counts affected pages" on all four tenants):** a sampled finding's share = its estimated pages (`affected_pages`) ÷ the family's or subdomain's URLs (sample share only when counts are missing; minimum 25% unchanged). Before, the share was counted within the failing template only, so a one-page template cost −40 for a whole subdomain (status.aspose.app). 56 of 109 scores rose (products 55→63, websites 48→67, ocr 43→66); history entries carry `"method"`, the latest entry per tenant was rescored (old scores kept under `"rescored"`), and trends compare only entries of the current `SCORE_METHOD` (core/scorecard.py), so trends restart from this entry. Raise SCORE_METHOD whenever the formula changes.
- conholdate.cloud: discovery run 1, crawl audit run 1 (15 pages), AI audit run 2, speed audit run 3 (8 pages), text check run 4 (no findings), all 2026-10-20; link check run 5 (2026-10-26); traffic window 2026-09-26..10-23; GSC `https://blog.conholdate.cloud/` and GA4 253119926 (one property for all conholdate.cloud hosts). 7 open findings. Local repo `/Users/Apple/Work/Aspose/GitHub/blog.conholdate.cloud-PROD/blog.conholdate.cloud`.
- aspose.cloud: discovery run 1, crawl audit run 3 (40 pages), AI audit run 4, speed audit run 6 (12 pages), text check run 7, link check run 8, all 2026-10-22; traffic window 2026-09-22..10-19 (710 clicks; 961 six months ago; 89% on translated pages). Local repo `/Users/Apple/Work/Aspose/GitHub/blog.aspose.cloud-PROD/aspose-cloud-blog`.
- groupdocs.cloud: discovery run 1, crawl audit run 2 (32 pages), AI audit run 3, speed audit run 5 (8 pages), text check run 6, link check run 7, all 2026-10-22; traffic window 2026-09-22..10-19 (577 clicks; 1,483 six months ago; 85% on translated pages). Local repo `/Users/Apple/Work/Aspose/GitHub/blog.groupdocs.cloud-PROD/groupdocs-cloud-blog`.

**Full cycle** (on the Mac, from the repo, `.venv` active; per tenant: `export TENANT=aspose.app`, `conholdate.cloud`, `aspose.cloud` or `groupdocs.cloud`, files go to `data/$TENANT/` and `reports/$TENANT/`):
```bash
set -a; source .env; set +a
export TENANT=aspose.app
python scripts/discover.py --quiet           # 15 min; inventory + sitemap findings
python scripts/audit_crawl.py --quiet        # 25 min; all hosts + families (or --sections a,b); incl. AI page checks
python scripts/audit_ai.py --quiet           # 5 min; AI crawler access (robots.txt, firewall), llms.txt per host + family
python scripts/audit_perf.py --quiet         # new tenant: run prioritize.py once first (picks top-traffic pages); ~40 min; speed (PageSpeed Insights), 2 top-traffic pages per template
python scripts/audit_text.py --quiet         # ~5 min (seconds when cached); LLM text check of the crawl audit's pages
python scripts/audit_links.py --quiet        # blogs with a local_path repo only; 10 min to 8 h (blog.aspose.com); pull the clone first
python scripts/audit_repo.py --quiet         # blogs with a local_path repo only; <= 5 min; malformed files, live redirect sample
python scripts/audit_structure.py --quiet    # blogs only; seconds; tags, listing pages, tag pages in sitemaps (run after prioritize: it reads the traffic cache)
python scripts/track_items.py                # fix counts (reports/$TENANT/items.json)
python scripts/prioritize.py                 # traffic, scores, reports/$TENANT/findings.json, traffic-summary.json
python scripts/build_report.py --out reports/$TENANT/discovery-latest.html --snapshot "After <what changed>"
#   --snapshot freezes this report into reports/$TENANT/archive/ (served at /$TENANT/archive/<date>/) and records
#   family health in reports/$TENANT/health-history.json (trend in "Changes since the last run"); after every full run
python scripts/build_site.py --out /tmp/site   # optional local preview of the whole Pages site
# delete superseded run JSONs; then
git add -A && git commit -m "..."; then git push origin master, git push shoaibkhan master, git push gitlab master   # Actions rebuilds Pages in both GitHub repos
```

**Working rules from SK (keep):**
- **Commit email: always `shoaib.khan@aspose.com`** (SK, 2026-10-22). Set in this repo's `.git/config`, because something on the Mac switches the global `~/.gitconfig` to SK's personal address; check `git log -1 --format=%ae` after every commit. History rewritten 2026-10-22 (`git filter-repo --mailmap`, 80 of 96 commits moved from the personal address; dates, messages and files unchanged; all commit ids changed; backup bundle kept outside the repo; old → new id map: Claude doc https://claude.ai/artifact/LyhQxpxJhcb3L9twbCJ41k).
- Commits: SK is the only author and committer. Credit Claude with a plain last line `Assisted by Claude Code` (SK, 2026-10-12; exactly this wording, no model name); **never a `Co-Authored-By: Claude` trailer** (GitHub would show Claude as co-author). Leave old commits as they are.
- **Fixes in other repos (SK, 2026-11-03; widened 2026-11-12):** every fix or improvement the agent commits to a repo other than this one (blog site repos and SK's tools such as `conholdate/blog-translation-agent`) carries the line `Fixed by Health and Recovery Agent`, before `Assisted by Claude Code`.
- Commit at each logical step; push to all three remotes, one command each: `origin`, `shoaibkhan`, `gitlab` (see Repo below).
- Report changes apply to the **latest report only**; never regenerate older report pages or run JSONs.
- **Archive before anything replaces the live report (SK, 2026-10-15: "store in archive whatever is necessary and don't forget it"):** before pushing a report whose structure or data changed, check `reports/<tenant>/archive/index.json`. If the version live on Pages is not archived yet, download it (`curl` the tenant's Pages URL `/<tenant>/` into `reports/<tenant>/archive/<date>.html`, add an index entry "…, before <change>"; it equals a build of the last commit), then build the new report with `--snapshot "After <change>"`. Every version that was ever live must end up in the archive.
- **No person names in anything committed or published** (follows from the rule below, 2026-10-22): the link audit records the commit id, date and message of each issue, never the git author. Exception (SK, 2026-11-12): the Issue log and Rules pages name who fixed or set something: "Shoaib Khan" (Rules: "Blogs Team" with "- Shoaib Khan" under it), "Health and Recovery Agent", "Translation Agent", "Blog Team Platform"; never "SK" or "Agent" (`scripts/site_pages.py` `WHO`; `fixed_by` in agent-fixes rows, default Health and Recovery Agent).
- **Report wording names issues, never blames teams** (SK, 2026-10-13): no "worst", "failing", "weak"; the verdict names no family and shows totals ("2 families graded F and 6 graded D. Biggest risk: <issue> in 3 families and 1 host (13k clicks at stake)"); top risks list affected places alphabetically (or count them when more than 4). Priorities and findings stay per family (working lists for teams).
- Discuss before building when SK asks a question ("discuss first", "do not implement").
- **Honest verdicts (SK, 2026-10-20):** comment honestly on every suggestion SK makes, up front: is it a good idea, what it costs, where he is wrong (e.g. a wrong domain name). No yes-man answers.
- **Archive every tenant** before a push that changes its live report (not only aspose.app). Small layout changes (a dropdown, a link) need no snapshot.
- **LLM use (SK, 2026-10-20):** the internal endpoint is shared by the team. Run at normal speed (4 parallel calls) and back off only on trouble (all calls pause 30 s after a failure); not one-at-a-time. Sending public aspose.app page text is fine. LLM findings are reviewed by hand after each run that sends new text; false positives go to `audit.text.ignore` in the tenant YAML with a reason, and a false positive that was already published is deleted from the findings store (not "resolved"), so the report never claims a fix that did not happen.
- **Domain facts:** Aspose.Total (`/total/`) is the bundle of all Aspose products (Words, PDF, Cells, ...): broad format lists on its pages are correct.
- Keep the architecture diagram in its current shape; update it when the architecture changes (see "Architecture diagram" below).
- The Pages report stays `noindex, nofollow`; traffic numbers are published as is for now (moves to a private domain later).

**Report restructure (built 2026-10-12, SK said go for A+B+C):**
- Order: header verdict -> sticky contents bar -> Summary ((c) grade distribution + (b) click share per grade and D/F families with >= 5% of clicks; key numbers; 5 top risks, one per kind of problem) -> Product families -> Priorities (top 10, plain names, how-to-fix links) -> Shared problems (same check in 3+ families) -> All findings -> Changes since the last run (new / resolved / family health trend) -> Fix guide (one row per check, area filter) -> Reference (collapsed: crawl audit per host, hosts, sections, submitted sitemaps) -> How this audit works (method, health, score, samples, glossary).
- Data: `core/fix_guide.py` (55 checks: plain name, means, impact, fix, verify; test keeps it in step with the auditors), `core/report_view.py` (confidence: complete / strong / partial / to confirm; merge of findings with one sitemap root cause into the worst; shared problems; top risks; grade summary; run changes; health trend), wired in `build_report.add_views`.
- Traffic lost (built): prioritizer measures each finding's share six months earlier; score = traffic factor of max(at stake, 0.5 x lost). drawing blockers 29 -> 56. Impact table shows "Six months ago" with the loss.
- Archive (built): `reports/archive/` + `index.json`, `scripts/build_archive.py` (Pages /archive/), `build_report.py --snapshot LABEL`; first snapshot 2026-10-12 = the report before the restructure (byte-identical to what was live). SK: snapshot before structure changes AND after every full run.
- Fix guide shows area headings and a severity column (severity per check comes from the auditors via `core/fix_guide._severities`). Report links (how this audit works, previous versions) live in the footer, not the header. Family sort storage key is `fam-sort-v2` (reset everyone to A-Z once).
- Reference tables are semi-collapsed (SK, N=5): open by default, each row marked ✗ broken / ⚠ warning / ✓ fine, sorted by status then size; the top 5 show (all broken rows if more), the rest behind "Show all"; a table with nothing to fix stays closed and says "all N fine".
- Hand-written takeaways (`reports/*-notes.txt`) are no longer shown (SK: too much text); the files remain but are unused.
- Later polish (2026-10-13): dates read "6 Oct 2026" everywhere except inside URLs (`day()`, `readable()` in the template; archive list too); Search Console windows show their length ("9 Sep 2026 to 6 Oct 2026 (28 days)", `span()`); fix guide area headings are distinct bands (accent rule, tint, check counts); the grade summary is spaced plain text "9 B   12 C   6 D   2 F" (SK tried coloured grade chips and rejected them: keep it plain). Family cards default A to Z, extremes strip removed, health sorts named lowest/highest. Card status (Sitemap, Pages, Canonical, hreflang) is a row of pills (SK, 2026-10-15): green ✓ / amber ⚠ / red ✗ with soft tints, fine ones green too (SK: green motivates teams, red catches management); symbols stay for colour-blind readers; small layout changes like this are not archived.

**Small facts worth knowing:**
- Logo (2026-10-22): source files in `docs/brand/` (mark, horizontal lockup, favicon, 512px PNG); `core/brand.py` inlines the favicon (data URI) and the mark (inline SVG) into every built page: report header, landing page, fix guide, archive list. Frozen snapshots keep what they had. A small layout change, no snapshot.
- Google data caches (gitignored, in `data/`): `traffic-<tenant>-<start>_<end>.json` (current window: GSC pages + GA4) and `history-<tenant>-<start>_<end>.json` (previous 28 days, six months ago). `prioritize.py` reuses a cache when the window matches and fetches when the window moves (a new day); `--offline` uses the newest cache without Google calls. The committed result is `reports/traffic-summary.json`.
- Known gap: the fix guide and scorecard know `canonical_broken` (canonical pointing at a 4xx/5xx page), but the crawl auditor does not emit it as its own check yet; it still reports `canonical_elsewhere`, and the scorecard and confidence treat it as broken from the canonical-target status in the evidence. Emitting it is a small auditor change for the next audit work.
- Report browser storage (per viewer): `fam-sort-v2` (family sort, default A to Z), `fam-view` (rows/grid), `disc-filters` (findings filters). Renaming a key resets everyone once.
- GitHub Pages: Settings → Pages → Source is "GitHub Actions"; the workflow builds the report from committed files only (no Google calls, no `data/`).

**Open discussions (not decided or not built):**
- Shared problems severity (SK asked 2026-10-13 which row is most severe): each row's label is the worst case in the group (canonical: really broken only on /cells/, incorrect in 8; sitemaps: broken on omr and drawing, gis is a leftover; page errors: broken in all 3). Offered: show the mix ("Broken in 1 · Incorrect in 8") and sort by families really broken, then clicks. Not answered.
- Compare this report with the Aspose.ai Website Health page (https://aspose.github.io/aspose-ai-website-health/): SK asked 2026-10-13, then interrupted before an answer. Earlier notes on that page are under "Ideas from the Aspose.ai Website Health monitor".
- Sample transparency (cells question, 2026-10-12): still open: (1) "Sample: N pages · L languages" on each card, clickable like Sitemap; (3) sample per tool, not only per template, for big families; (4) bigger samples for high-traffic families. (Confidence labels, idea 2, are built.)
- Tenant 2 **`conholdate.cloud`** (config added 2026-10-20, SK: tenant `conholdate.cloud` with only `blog.conholdate.cloud` for now, other hosts later): `tenants/conholdate.cloud.yaml` (Hugo/PaperMod, repo `conholdate-cloud/blog.conholdate.cloud`, 23 languages incl. zh-hant, templates home/listing/post/category; all live sitemap URLs classify). **New service account (SK, 2026-10-20): `sk-serv-acc@health-and-recovery.iam.gserviceaccount.com`** (project `health-and-recovery`, key in `/Users/Apple/Work/Aspose/keys/service accounts/`), **now used for every tenant** (replaces `sk-service-acc@aspose-app-health-and-recovery`, which SK may delete): `.env` `GOOGLE_APPLICATION_CREDENTIALS` (default: aspose.app, `gsc` MCP server, PageSpeed) and `GOOGLE_CREDENTIALS_HEALTH_AND_RECOVERY` (named by conholdate.cloud's `google_credentials_env`) both point at its key. Tenant YAML `google_credentials_env` picks a tenant's key variable, no fallback between keys; `check_access.py` and `prioritize.py` use it. Access check 2026-10-20 with the new account, all pass: aspose.app 5 GSC properties + GA4 253117495; conholdate.cloud GSC `https://blog.conholdate.cloud/` (Restricted; 28 days: 1 click, 80 impressions, 1 sitemap, no errors) + GA4 **253119926** (one property for all conholdate.cloud hosts: aspose, www, websites, blog, reference, forum, metrics, products, about, releases; blog 52 sessions / 1 organic); PageSpeed works (one test call). The GA4 Admin API is off in the new project (not needed). **First run 2026-10-20** after the per-tenant layout was built: discovery run 1 (24 sitemaps, 163 URLs, 23 languages, no findings), crawl audit run 1 (15 pages), AI audit run 2 (no llms.txt), speed audit run 3 (8 pages, median lab score 96, no real-user data), prioritized; 6 open findings; text check not run. Earlier notes (2026-10-14): core is ready; gaps are no GSC/GA4 access for the service account, report outputs are single-tenant (`reports/findings.json`, `traffic-summary.json`, aspose.app wording), blog needs `url_templates`/sample config, and the "standalone, not blog-team-tools" scope note. Plan offered: per-tenant subfolders on the same Pages site (one deploy builds all tenants). Open: separate vs combined report, other Conholdate blogs, Conholdate data public.
- "Speed" pill on family cards (offered 2026-10-15; SK: keep undecided, revisit later): a fifth status from the `speed` scorecard group. Speed findings are only not_optimized/improvable, so it would be amber (10 families today) or green, never red. Needs a 4th, grey "no data" state: only 78 of 310 measured products pages have real-user data, so green without data would claim "fast" without evidence. Recommended: add it with the grey state.
- ~~Pages URL rename~~ Done 2026-10-20: repo renamed to `health-and-recovery` by SK (see Start here). Redirect repo with the old name built and live (2026-10-20).
- **Tenants 3 and 4, `aspose.cloud` and `groupdocs.cloud` (SK, 2026-10-22; only their blogs, config added, not run yet):** same stack as blog.conholdate.cloud (Hugo/PaperMod, S3 + CloudFront; repos also have Ceph deploy workflows). GA4 252280807 / 252358764; GSC blog properties readable; access check passes. Sample option A (`per_template_by_host` 20; 13.5k / 11k sitemap URLs). `tag` URL template (`/tag/<name>/`) added to all three .cloud tenants. Old posts are **deliberately not translated** (SK): English-only posts are not a finding. `translation_languages` in each tenant YAML = SK's supported list (matches the repos; aspose.cloud's config/sitemap also advertise `cs`, `id`, which are not supported). Per-product vs per-platform grouping: decide after the first run.
  - **SK is the translation team** (owns `conholdate/blog-translation-agent`); findings on translated content go to his agent for fixing (Phase 2).
  - **Internal link bug (repo scan 2026-10-22, read-only):** translated posts link to `/<lang>/<post>/` although that post has no translation → 404. aspose.cloud 1,200 links (798 written by the current agent in 2026, still ongoing; 402 by older commits incl. "localized internal link FIX", 2025-06), groupdocs.cloud 1 (plus 129 damaged/copied-broken links from 2023 translations), conholdate.cloud none. SK's known bug (English link although the translation exists): aspose.cloud 2 posts, groupdocs.cloud 1, conholdate.cloud 4 links in 3 files. Damaged URLs (`/pt//total/...`, cut slugs): 45 / 56. ~490 groupdocs links to old WordPress `/category/<x>/` (404; `/categories/<x>/` also 404). Cause: link localization is an LLM prompt rule (`translator.py` rule 5) with no existence check. 2 aspose.cloud posts (2016) miss th and vi.
  - **Link auditor built (SK chose option 2, 2026-10-22):** `core/audit/links.py`, `scripts/audit_links.py`, source `link-audit`, 6 checks (`link_missing_translation`, `link_damaged`, `link_wrong_language`, `link_broken`, `translation_partial`, `language_unsupported`; fix guide area "Links and translations"; scorecard groups "internal links" and "translations"). Links come from every post in the host's `local_path` repo (inline, reference and HTML links, outside code; CR-only line endings normalized; downloadable files skipped); a target exists if the latest discovery inventory lists it, else it is fetched once (200 = exists, 404/410 = missing, anything else unchecked and never reported). Translation existence (for wrong-language links) comes from the sitemaps only. `git blame` names the commit per issue; tenant `audit.links.translation_commits` marks SK's agent. Findings: one per check and host, exact affected pages (Prioritizer `EXACT_PAGE_SOURCES`); full fix list in `reports/<tenant>/link-audit-<date>-run<id>-issues.csv`. The clone is never pulled by the script (SK's working copy); a last commit older than 7 days is warned about. Run 1 aspose.cloud found a false positive (`.csv`/`.tsv` downloads fetched with a trailing slash); fixed and rerun as run 2. Live spot check of run 1: 22 of 24 as expected (the 2 were that bug).
  - **First full cycle 2026-10-22** (both tenants): discovery run 1 (13.5k / 11k URLs; findings: duplicate sitemap URLs, cs/id sitemaps without lastmod), crawl audit (40 / 32 pages), AI audit (no llms.txt), speed audit rerun after prioritize (a new tenant has no traffic cache, so the first speed run picks pages blind: run prioritize.py once before audit_perf.py; lab median 74 / 93, no findings), text check (11 / 3 pages "about a different product": all real, `seoTitle` front matter copied from another post; repo count: 632 of 1,240 aspose.cloud English posts share their seoTitle with another post, one title 81 times; groupdocs.cloud 76), link audit. Traffic (GSC 2026-09-22..10-19): aspose.cloud 710 clicks (six months ago 961), groupdocs.cloud 577 (six months ago 1,483); 89% / 85% of clicks land on translated pages. Health: aspose.cloud C 66, groupdocs.cloud C 73. Top scores: link findings on both. The first link-audit runs and first-run snapshots carried git author names; deleted unpublished and rerun (link check aspose.cloud run 8, groupdocs.cloud run 7: link_missing_translation 1,389 / 187, link_broken 71 / 511, link_wrong_language 64 / 72, link_damaged 26 / 9). Snapshots "First run" taken from these. Committed and pushed 2026-10-22 (100804d..722b326); live at /aspose.cloud/, /groupdocs.cloud/, /blog.aspose.cloud/, /blog.groupdocs.cloud/. Next: architecture diagram (new input: blog source repos, link audit).
  - **Supported translations of the .com blogs (SK, 2026-10-22; noted only, no .com work until the .cloud tenants are done):** blog.aspose.com: ar, cs, de, es, fa, fr, he, id, it, ja, ko, pl, pt, ru, sv, th, tr, uk, vi, zh, zh-hant. blog.groupdocs.com: ar, cs, de, es, fa, fr, he, id, it, ja, ko, nl, pl, pt, ru, th, tr, uk, vi, zh, zh-hant. blog.conholdate.com: ar, de, es, fa, fr, id, it, ja, ko, nl, pl, pt, ru, th, tr, vi, zh. GA4: aspose.com 252213002, groupdocs.com 252384535, conholdate.com 252867297. Small checks on .com are fine (SK). Checked 2026-10-22: all three live sitemap indexes list exactly these languages; repo completeness (local clones; groupdocs.com and conholdate.com last pulled 2026-10-09): aspose.com 6,432 posts (2,420 complete, 3,977 English only, **35 partial**, old 2013-2019 posts with 6-10 languages), groupdocs.com 1,174 (477 / 696 / **1 partial**: `signature/2026-09-10-signing-documents-linux-container-fonts-nodejs` misses fr; SK no longer translates blog.groupdocs.com, he did earlier, so this is not his agent's current work), conholdate.com 548 (547 complete, 1 English only).
- Queue after priority 4: re-check remaining seed findings (typo/spelling check on titles and H1s), LangGraph run, scheduled runs in GitHub Actions with a new/resolved digest, report to a private domain.

## Current phase: 1, AUDIT ONLY

Hard rules until SK explicitly opens Phase 2:

- Do NOT fix, change or write anything on a target site unless SK approves that specific fix (approved so far: 2026-11-03 `Redirects.json` of aspose-blog; 2026-11-07 `layouts/partials/head.html` of aspose-blog, b76c2369eb; approval does not carry over to the next fix; the tag/pagination pilot next week needs approval per push). No PRs or pushes to site repos without it, no WordPress or Discourse writes, no robots, sitemap or redirect edits.
- Use read-only credentials only: GSC Restricted, GA4 Viewer, read-only repo tokens.
- Do not build or mount write-capable tools yet. Fixer MCP servers belong to Phase 2.
- In this repo: commit finished work locally at each logical step (SK, 2026-11-02: "keep committing the necessary things"); push only when SK agrees, it always asks.
- Crawl politely: respect robots.txt, rate-limit, send an identifiable user agent. Functional checks use small synthetic test files at low frequency.
- Out of scope: QA and staging hosts (`*-qa.*`). Do not crawl or check them.

The only output of Phase 1 is a health report made of findings (schema below).

## Operating loop

Discover → Audit → Diagnose → Prioritize → Fix → Verify → Monitor

Phase 1 covers Discover, Audit, Diagnose and Prioritize. Fix and Verify are Phase 2.

## Architecture (confirmed by SK, 2026-10-08)

```
core/         deterministic logic: crawl, parse, validate, score, findings store
mcp_servers/  MCP servers, thin wrappers over core (agent-facing). Not `mcp/`: that name would shadow the `mcp` SDK package
api/          REST, thin wrapper over core (dashboard, CI), later
agents/       LLM agents; they call MCP tools only
tenants/      one YAML per property (aspose.app, conholdate.cloud, aspose.cloud, groupdocs.cloud); `property` must equal the file name
scripts/      one-off CLIs (e.g. check_access.py)
reports/      reports/<tenant>/: generated reports, committed (run JSON, report HTML, notes, findings.json, archive/)
data/         data/<tenant>/: SQLite stores and caches, gitignored
```

- **Deterministic checks are code, not LLM calls.** Status codes, redirects, canonicals, hreflang, schema validation and Core Web Vitals must be reproducible and cheap.
- **LLM agents only where judgment is needed:** content correctness, root-cause diagnosis, prioritization, and later writing fixes.
- **Read and write live in separate MCP servers,** so Phase 1 cannot write even by accident.

| MCP server | Phase | Access |
|---|---|---|
| `gsc`, `ga4`, `crawl`, `pagespeed`, `findings` | 1 | read-only (`findings` writes only to our own store) |
| `fix-git`, `fix-wordpress`, `fix-discourse` | 2 | write, not built yet |

Stack (confirmed):

| Piece | Role |
|---|---|
| Python | One language for crawlers, Google APIs, MCP servers and agents |
| MCP Python SDK (`mcp` 2.x, `MCPServer`; FastMCP was renamed in 2.x) | Our MCP servers; stdio transport locally, streamable HTTP later |
| `googleanalytics/google-analytics-mcp` | Google's GA4 server (experimental, read-only); reuse it or wrap the same API ourselves |
| Own `gsc` server | Thin wrapper over the Search Console API, `webmasters.readonly` scope |
| LangGraph | Orchestrates the audit run as a graph: fan out auditors, retry, checkpoint, resume, human pause |
| `langchain-mcp-adapters` | Lets LangGraph agents call our MCP servers; Claude Code calls the same servers directly |
| SQLite → PostgreSQL | Findings store: SQLite file for the pilot, PostgreSQL when multi-tenant, scheduled or shared |

**Architecture diagram (2026-10-11):** source of truth is `docs/architecture/site-health-architecture.html` (hand-drawn inline SVG data-flow diagram + run table, design rules, code layout), snapshot `docs/architecture/site-health-architecture.png` (shown in README). Published privately at https://claude.ai/artifact/3zrEcbrV1WxN9nfjvS7Kxm. SK: keep the diagram in its current shape; when the architecture changes, edit that file (dashed = planned, solid = built), re-render the PNG, and republish to the same artifact URL.

## Where things run

Everything runs on SK's Mac (macOS) from VS Code / Claude Code, which has normal network access to aspose.app and Google APIs. (The earlier claude.ai cloud session could not reach aspose.app; that is why development moved here.)

- Repo (new home since 2026-11-06, SK): `/Users/Apple/Work/Aspose/GitHub/conholdate-blogs/health-and-recovery`. Remotes: `origin` = GitHub `conholdate-blogs/health-and-recovery` (main, upstream of `master`); `shoaibkhan` = GitHub `shoaibkhan-aspose/health-and-recovery` (kept up to date, **public**, Pages via GitHub Actions); `gitlab` = GitLab `gitlab.recruitize.ai/.../site-health-and-recovery`. Push to each explicitly: `git push origin master`, `git push shoaibkhan master`, `git push gitlab master`. Both GitHub repos publish Pages from the same workflow (SK: keep both); conholdate-blogs needs Settings → Pages → Source: GitHub Actions turned on by an org admin. `data/`, `.env` and `.venv` (same package versions) were copied from the old working copy on 2026-11-06. The old working copy `/Users/Apple/Work/Aspose/GitHub/aspose.app-health-and-recovery/site-health-and-recovery` (remotes `github` = shoaibkhan, `origin` = GitLab) is retired: do not commit there.
- Parent folder `/Users/Apple/Work/Aspose/GitHub/aspose.app-health-and-recovery` also has empty `docs/` and `ClaudeChat/`.
- products.aspose.app source (read-only): `/Users/Apple/Work/Aspose/GitHub/aspose-app/products.aspose.app`.
- **Standalone project (SK, 2026-10-08):** do not integrate with `conholdate/blog-team-tools` or its dashboard for now. Everything, including reports and any UI, is built here.
- **Sharing reports:** two outlets: a private claude.ai Artifact (link shared at SK's discretion), and **GitHub Pages**: `.github/workflows/pages.yml` runs `scripts/build_site.py` on every push to `master` (installs PyYAML; reads only committed files: `reports/<tenant>/findings.json`, run JSONs, traffic summaries and archives, since `data/` is not in git) and deploys the landing page, one report per tenant, one page per host, the archives and the fix guide to https://conholdate-blogs.github.io/health-and-recovery/ (and, from the same workflow in the second repo, https://shoaibkhan-aspose.github.io/health-and-recovery/). A deploy can time out on GitHub's side ("Timeout reached, aborting!", 2026-11-06): re-run the failed job in Actions. Check a deploy by fetching the live page, not by polling the Actions API (unauthenticated limit 60 requests an hour). Audits run on the Mac and must commit their run JSON, `reports/<tenant>/findings.json` and the traffic summary. The repo is **public**; never commit key material, tokens or anything SK marks confidential. Pages stay `noindex, nofollow`; traffic numbers are published as is until the move to a private domain (SK, 2026-10-20: soon).
- **Claude Code MCP approval:** `gsc` is pre-approved in the workspace folder's `.claude/settings.local.json` (`enabledMcpjsonServers`), personal and outside git.

## Status (2026-10-08..20)

Done:
- Brief, stack and layout confirmed by SK.
- Scaffold: `pyproject.toml`, `.gitignore` (keys, `.env`, `reports/`), `.env.example`, `README.md`.
- `core/tenant.py` (load + validate tenant YAML, `is_excluded()` for QA hosts), `core/google_auth.py` (ADC from `GOOGLE_APPLICATION_CREDENTIALS`, refuses non-`.readonly` scopes), `core/gsc.py` (sites, searchanalytics, sitemaps; 3-day lag window), `core/ga4.py` (runReport).
- `scripts/check_access.py`: read-only check of GSC properties (permission, 28-day clicks/impressions, top pages, sitemap errors) and GA4 (sessions + organic sessions per hostName). Writes `reports/access-check-<date>.json`; exit 1 if any check fails.
- `tenants/aspose.app.yaml`: hosts, GSC properties, GA4 ID, 29 product families, GSC sitemaps snapshot (38 entries).
- `tests/test_foundation.py`: 8 offline tests with fake clients. Pass; `ruff check .` clean.

- `.venv` set up with `pip install -e ".[dev]"`; `.env` holds the key path (quoted: the path contains a space). Load it with `set -a; source .env; set +a` (scripts do not read `.env` themselves).
- **`check_access.py` run 2026-10-08** (report `reports/access-check-2026-10-08.json`, exit 1 because of GSC gaps). Identity: `sk-service-acc@aspose-app-health-and-recovery.iam.gserviceaccount.com`.
  - GSC (window 2026-09-08..2026-10-05): **only `https://products.aspose.app/` is readable** (`siteRestrictedUser`): 1,629,131 clicks, 23,994,949 impressions; 38 sitemaps, 6 with errors (`/gis/sitemaps/sitemap.xml`, `/omr/sitemap-percentage.xml`, `/omr/sitemap.xml`, `/video-app/sitemap.xml`, `/drawing/sitemap.xml`, root `/sitemap.xml`), matching the GSC UI snapshot. Top pages are barcode locale pages (`/barcode/fa/recognize/qr` 49k clicks, `/barcode/ar/recognize` 49k, `/barcode/ru/recognize/qr` 36k, `/barcode/fa/scan` 33k) and `/pdf/merger/jpg-to-jpg` (31k clicks, 692k impr).
  - about, blog, releases, websites: not visible on the first run; SK added the service account, and the **re-run (2026-10-08) passes, exit 0**. 28-day clicks / impressions / submitted sitemaps: about 15 / 2,306 / 0; blog 154 / 57,088 / 1; releases 6 / 570 / 0; websites 2 / 729 / 1. No sitemap errors. about and releases have **no sitemap submitted** (candidate finding).
  - GSC clicks are far below GA4 organic sessions on small hosts (about 15 vs 2,263; websites 2 vs 594; blog 154 vs 443). GA4 "Organic Search" includes Bing and other engines, but gaps this size suggest misattribution. Investigate before using GA4 organic for prioritization.
  - GA4 `253117495` readable. One property covers all subdomains. Sessions / organic over 28 days: products 2,712,015 / 1,769,580; (empty hostName) 241,398 / 204,923; purchase 9,447 / 7,616; www 8,707 / 4,366; forum 7,545 / 387; dashboard 5,152 / 3,670; about 3,917 / 2,263; blog 2,061 / 443; websites 1,286 / 594; metrics 407 / 51; releases 279 / 12; status 95 / 36; api.products 14,998 / 80.
  - GA4 also shows noise hosts: `politesardine.info` (19,893), `sparklingcattle.com`, `aspose.test`, `about.aspose.org`, `products-aspose-app.translate.goog`, and QA hosts (`products-qa`, `slides-qa-ui-app...k8s.dynabic.com`). Likely ghost/spam or a misplaced tag; a candidate finding (data hygiene, no hostname filter).
  - Hosts not in the tenant YAML: purchase, dashboard, metrics, status, api.products. Discovery should confirm them.

- **Discovery built (2026-10-08):** `core/discovery/` (`fetch` polite GET-only fetcher with robots.txt per RFC 9309, per-host rate limit, retries; `sitemap` parser for XML/gz/BOM/plain-text; `classify` host/section/lang/template; `store` SQLite inventory; `run` orchestration + findings), `core/findings.py` (`make_finding`, schema only; store is step 3), CLI `scripts/discover.py`. Tenant YAML gained `fix_channel` per host, 5 GA4-seen hosts, `discovery.section_sitemaps` and `url_templates`. 20 offline tests pass, ruff clean. Install with `pip install -e ".[dev,crawl]"`.
  - Findings are grouped per host, or per section folder on hosts with configured sections (products), so one template fix = one finding.
  - Sample run (www + products pdf/words/omr, 80 sitemaps, ~80 s) confirmed: products robots.txt 404; root `/sitemap.xml` and both omr sitemaps 404 live (GSC: Couldn't fetch); www robots.txt has no `Sitemap:` line, www sitemaps have no lastmod; pdf language sitemaps have no hreflang; words sitemaps have full hreflang (40 langs, 19,320 URLs = GSC count) but **33 of 36 words sitemaps (14,880 URLs) carry the same lastmod 2024-02-13** (new).

- **Seed findings documented (2026-10-08):** `tenants/aspose.app.seed-findings.yaml` (29 manual findings, 11 verified, 1 note) + `tests/test_seed_findings.py`. See section Seed findings. Reviewed by Claude Code the same day: crawl-02 and intl-04 verified from discovery data; crawl-03 and content-03 half-confirmed (sitemap side); intl-05 rewritten (websites sitemaps have 38 uneven languages, not 6); fix channels aligned to `FIX_CHANNELS`; seed-crawl-01 turned into a note on the discovery robots finding.
- **Findings store built (2026-10-08):** `FindingsStore` in `core/findings.py` (`data/findings.sqlite`, gitignored). Stable key per finding (`<dimension>/<check>/<subdomain>/<template>` for code findings, `seed/<id>` for seeds) → one permanent id (`crawl-0001`, seeds keep `seed-…`). Tracks first/last seen run, resolves findings a later run no longer reports (only within that run's hosts/sections; a run stopped by `--max-sitemaps` resolves nothing), reopens them if they return, keeps an event log (new/resolved/reopened per run), attaches seed `notes` to findings by key. `discover.py` imports the seed file and its run automatically; `scripts/findings.py` (`import-seed`, `import-discovery`, `list`, `summary`, `export` → `reports/findings.json`, also written by every `discover.py` run); `build_report.py` reads findings from the store (source filter, unverified and new tags, notes, resolved list). Discovery findings now carry a `check` name. 27 offline tests pass.

- **Crawl auditor built (2026-10-08, step 5):** `core/audit/` (`sample` stable hash-ranked sample per (host, section, template) from the inventory: 2 default-language pages + 1 page in each of 2 other languages; `page` lexbor parser for title, meta description, H1, canonical (head + `Link` header), robots meta + `X-Robots-Tag`, hreflang, html lang, viewport, meta refresh; `crawl` per-page checks + duplicate title/description per host and language → findings grouped per host or products section, template `page` / `page:<section>`, `affected_pages` extrapolated from the sampled share; `store` `data/audit.sqlite`). CLI `scripts/audit_crawl.py`; source `crawl-audit` in the findings store (`scripts/findings.py import-audit`). Fetcher now keeps response headers and redirect hop statuses. 31 checks in `CHECKS` (crawl, onpage, intl, ux); 33 since 2026-10-16 (2 `ai` page checks). Tenant YAML gained `audit:` (`per_template_by_host` forum 20, `section_urls` for the products hubs, `extra_urls` pdf split/splitter). `--sections` narrows only products: other hosts and every homepage are always audited, and their findings can resolve (`import_run(resolve_unsectioned=True)`). Hosts are fetched round-robin, so per-host rate limits overlap. 46 offline tests pass.
  - **Run 4** (2026-10-08, SK chose products **barcode + html only** plus all other hosts; 118 pages, 75 s): 58 findings. Report `reports/crawl-audit-2026-10-08-run4.json` (runs 1-3 were tuning runs, deleted). Headlines:
    - **forum: 20 of 20 sampled topic URLs from the sitemap return 403** ("private") for every user agent incl. Googlebot's; the sitemap lists 41,894 topics.
    - **html** app pages: hreflang lists every language **except the page itself** (English pages have only `x-default` pointing to them, no `en`); conversion templates emit canonical + hreflang **twice**.
    - **barcode** app pages: hreflang without `x-default`. barcode and html **hubs have no hreflang** (seed-intl-02 reproduced).
    - pdf/barcode/html app pages **do** have hreflang in raw HTML: **seed-intl-01 not reproduced** for these families.
    - releases: sampled release-notes pages are `noindex, nofollow` yet listed in the sitemap; no canonical, no html lang, no meta description. websites: 3 of 12 sampled sitemap URLs are meta-refresh stubs (`/en/`, `/fileformat/`), `<html lang=en>` on `/ko/`, `/nl/`, ... pages. metrics, www, websites: localized pages with no hreflang in HTML. status: duplicate titles/descriptions, `/dashboard` in sitemap 302-chains to an SSO login. user-scalable=no on blog, releases, status, websites. api.products homepage 404.
  - Not yet covered: products families other than barcode/html (SK to decide when); canonical-target and hreflang return-link fetches; spelling/typo checks on titles (seed-onpage-01..04 need a dictionary or LLM check).

- **Prioritizer built (2026-10-09, priority 1):** `core/prioritize.py` + `scripts/prioritize.py`. Fetches GSC page rows per property (28 days, paged 25k, max 200k/property; products 19,114 pages) and GA4 organic sessions per host, cached in `data/traffic-<tenant>-<window>.json` (`--offline` reuses it). Classifies GSC pages into the findings' (host, section, template) buckets. Share at stake: crawl audit = template traffic x failing share of the sample (`evidence.sample`, new); discovery = section/host traffic x affected_pages / section URLs (inventory), whole scope for robots/no-sitemap checks, and a failed sitemap file only the URLs GSC discovered from it (tenant snapshot), else 0; seeds = their exact URLs. Hosts without a GSC property use GA4 organic sessions. `score = min(100, 20*log10(1 + clicks + 0.01*impressions)) x severity (broken 1, incorrect .7, not_optimized .4, improvable .2) / effort (S 1, M 1.5, L 2.5)`. Writes `impact` (clicks_28d, impressions_28d, score, source, share, window) into the store (`set_impacts`; re-imports keep it) and re-exports findings.json. Run it after every discovery/audit import. Report: "Top priorities" (top 10) and score + traffic on every finding. 50 offline tests.
  - First run (GSC 2026-09-09..10-06): top = omr no working sitemap (89; 13k clicks, 1.6M impressions), slides double-slash sitemap (83), html hreflang without self (63), purchase robots.txt is HTML (54), forum private topics (52).

- **Priority 2, crawl audit of all products families (2026-10-09):** batches by GSC traffic: run 6 = words, cells, pdf, imaging, omr; run 7 = 3d, zip, audio, email, gis, video, total, slides; run 8 = the 14 smallest. New: sections with no sitemap URLs (omr, drawing) are sampled from their top GSC pages (`search_pages` from the traffic cache, source `search`). Tenant `audit.ignore_pages` skips pages (no findings, not in the sample); forum private topics (403 under `/t/`) are ignored per SK, which resolved the forum HTTP-error finding.
  - **cells canonical bug (verified with URL Inspection):** 22 of 26 sampled cells pages declare a canonical without `/cells` (`/cells/conversion/xls` → `https://products.aspose.app/conversion`, also `/form`, `/merger`, `/clear`, ...). Google overrides it on strong pages (xls indexed under its own URL) but drops others as "Alternate page with proper canonical tag" (`/cells/form/to-do-list/xlsx`, `/cells/remove-watermark` folded into `/cells/clear/csv-to-ots`). At the May crawl `/cells/conversion/xltm-to-zip` still had a self canonical, so the bug is recent (May..Oct 2026). Fix: the cells app must build canonicals with its base path.
  - Run 8 (14 smallest families): **cad and psd translated pages canonicalize to the English page** (`/cad/tr/conversion/fbx-to-3ds` → `/cad/conversion/fbx-to-3ds`), cancelling their hreflang; ocr conversion pages canonicalize to `/ocr/conversion`. "hreflang omits the page itself" appears in 14 families (one shared component likely). One-off 500/502/503 on some cad hubs, ocr and drawing pages: re-check next run.
  - **Evidence locations (2026-10-09):** findings carry `evidence.locations` [{role, url, note}]: page, listed in (sitemap from the inventory), sitemap index, canonical target (fetched once, status shown; max 50/run); discovery double-slash findings lead with the sitemap index. All cells canonical targets return 404. Discovery run 8 + full crawl audit run 9 (652 pages, 198 findings, all reproduced; batch files runs 5-8 deleted). cad 500, ocr 502, drawing 503 repeated in run 9.
  - Totals after runs 5-8: 652 pages audited, 312 open findings, all scored. The report merges every crawl-audit run (newest result wins per page; `build_report.py --audit` takes a comma list); `summarize_pages` in `core/audit/crawl.py`.
  - words hubs (`/words/`, `/words/family/` and locales) have hreflang but no canonical; the sitemap lists them without the trailing slash (301). `/pdf/splitter` → `/pdf/split` via two 301s (seed-crawl-03). omr app pages: two H1s, hreflang without self. imaging: meta descriptions too long on most templates.

- **Family scorecards (2026-10-09, SK):** families have (almost) separate teams, so a traffic-only score makes small families' issues look unimportant. Two separate measures now: **health** (A-F, traffic-free) for the team and **traffic** for the business. `core/scorecard.py`: each open finding costs broken 40 / incorrect 20 / not_optimized 6 / improvable 2 x share of the family (crawl sample share, discovery impact share, else pages/URLs; min 0.25); root-cause groups count once (sitemap, page errors, canonical, hreflang, redirects, titles, ...; http_error on `//` URLs joins the sitemap group); cosmetic total capped at 20; a canonical whose target is 4xx/5xx counts as broken. Grades A>=90 B>=75 C>=60 D>=40 F. Top 3 per family, blockers (broken) first. Cards for **products families only, no owner** (SK). `prioritize.py` also fetches the previous 28 days and the same window six months earlier and writes the committed `reports/traffic-summary.json`; the report shows clicks now vs previous vs six months ago. First grades: drawing F 20 (569 → 10 clicks vs six months ago), omr F 38 (28k → 13k), cells D 47, slides D 48; 13 families at C (hreflang without self); words, pdf, imaging, audio, video, diagram, barcode, ebook, email at B. Report: "Product families" section after Summary (default A to Z per SK 2026-10-12; 12 shown; sorts: lowest/highest health, most/least traffic, drop/gain vs six months and vs previous 28 days; the extremes strip was removed per SK) and a Family filter on findings.

- **Sitemaps per family in the report (2026-10-12):** discovery reports now carry `sitemaps` ({host: {section: [url, parent, depth, status, kind, urls (recursive), children, ok, error, corrected]}}): sitemaps that work or were published (robots, GSC, listed by an index); failed guesses are left out; `corrected` = a double-slash child we fetched with one slash, not listed by the index. Run 8 was backfilled from the inventory. Card status "Sitemap" opens the family's files (index first, then children; 8 shown, then "Show all"); the Submitted sitemaps table links each path. Grade bands: the letter is the health number in bands (A 90+, B 75-89, C 60-74, D 40-59, F <40); SK asked about it, explained, no change yet.

- **Family cards layout (2026-10-12):** Rows (default: one family per row, three zones identity / traffic / work, grade-colour left stripe; zones stack at <960px and <600px) or Grid (compact cards), switch remembered per viewer. Global `[hidden]{display:none!important}` in the template fixed closed sitemap panels showing as empty bars.

- **Readable finding details (2026-10-12):** Observed shows the sample as a Template / Failed / Sampled table (worst first, `generic:` buckets as `/fam/…/…`) plus the estimate explained; findings without a sample list observations as bullets (split before each URL); Evidence shows short paths and "canonical →"; Impact is a labelled table (priority score, traffic at stake with the GSC window, severity, fix effort S/M/L spelled out). Effort meaning: S = one template or config change, M = several templates or translations, L = rebuild or migration.

- **Speed auditor (2026-10-15, priority 3):** `core/pagespeed.py` (PSI v5 client: retries on 429/5xx; a Lighthouse "cannot load" answer raises `PageLoadError` (a result about the page), other failures `PageSpeedError` (not measured); `extract()` keeps URL field data (None when PSI falls back to origin), origin field data, lab score/metrics, top 3 Lighthouse savings), `core/audit/perf.py` (`select_pages`: per crawl-audit group the 2 pages with most GSC clicks from clean HTML 200 crawl pages + GSC pages of the same group; 353 pages / 206 groups / 11 hosts, `--plan` lists them), CLI `scripts/audit_perf.py` (mobile, 4 parallel, ~40 min with retries, report `reports/perf-audit-<date>-run<id>.json`, source `perf-audit`). Pages that fail are retried once at the end; only a second failure counts.
  - Checks (dimension `perf`): `lcp/inp/cls_poor` (not_optimized), `lcp/inp/cls_needs_work` (improvable), `ttfb_poor` (not_optimized), `lab_load_failed` (broken: server error, timeout, not HTML, twice; scorecard group "page errors"), `lab_no_paint` (incorrect: page loads but paints nothing in Google's mobile test, twice; e.g. JS-only shells), host-level `origin_cwv_poor` / `origin_cwv_needs_work` (template `origin`, whole-scope in the prioritizer). Real-user checks use CrUX p75 over 28 days and Google's thresholds; pages without URL-level data count neither way. A run with >10% API errors (after retry) is `incomplete` and resolves nothing.
  - **Lab score is information only (SK, 2026-10-15):** it moved by a median 4 and p90 19 points between two runs of the same pages, so "score below 50" findings flipped every run. It stays in finding notes ("lab 6.1 s, lab score 42; biggest savings: ...") and in the report's Reference table "Speed per host" (whole-host LCP/INP/CLS, pages, real-user coverage, not loaded, median lab score).
  - Wiring: fix guide area "Speed", scorecard group `speed` (counts once per family, cosmetic cap applies), report label "Speed audit", method text, footer, run changes and health-history label. Tests in `tests/test_perf_audit.py`.
  - **Auth:** PSI works with the service account (identity-only `openid` scope, allowed by `assert_readonly`); SK enabled the API in project `629629479690` on 2026-10-15 (old account); since 2026-10-20 the new account in project `health-and-recovery` (385867072171) is used and PSI works there too. `PAGESPEED_API_KEY` in `.env` also works. The keyless quota is shared and exhausted. The CrUX API itself rejects service-account tokens (needs an API key); only needed later for CrUX history (trends).
  - First findings (tuning runs 10-11, 2026-10-15): **ocr app pages fail** (8 of 8 sampled: HTTP 500 or ~22 s to first byte, confirmed with curl); websites `/fr/groupdocs/`-type pages paint nothing (JS shell); cells CLS 0.12-0.13 on 8 of 9 pages with data; barcode CLS > 0.25 and INP > 500 ms; gis LCP > 4 s; INP 200-500 ms on pdf, video, font, omr; dashboard host LCP 3.3 s. Whole-host data passes on products, www, about, purchase, websites, forum. Tuning runs were removed from the findings store (backup in the session scratchpad) before the first real run.
  - **First real run: speed audit run 12 (2026-10-15):** 353 pages, 15 findings, scored with the cached traffic window (`prioritize.py --offline`). Top: barcode CLS > 0.25 (#35, score 40, 81k clicks) and INP > 500 ms; cells CLS 0.1-0.25 (202k clicks); gis LCP > 4 s (gis health 64 -> 58, C -> D). ocr loaded for Google in this run, but curl still got HTTP 500 on 2 of 3 ocr pages afterwards: **ocr is intermittently failing**; the next crawl audit (http_error) should confirm it. Report rebuilt with the Reference table "Speed per host"; archive now holds 2026-10-12, 2026-10-15 (restructured report, before the speed audit; downloaded from Pages, byte-identical to a build of the last commit) and 2026-10-15-2 (after the speed audit). Architecture diagram updated (step 3 audit_perf, PageSpeed source, steps renumbered 1-6 in the run table), PNG re-rendered, artifact republished (version 3).
  - Still to do: consider a "Speed" status on family cards (discuss with SK).

- **AI-readiness auditor (2026-10-16, priority 3; scope agreed with SK 2026-10-15):** deterministic v1, dimension `ai`, scorecard group `ai` (counts once per family, cosmetic cap), fix-guide area "AI readiness", report Reference table "AI access per host", source label "AI audit".
  - Host checks: `core/audit/ai.py` + `scripts/audit_ai.py` (source `ai-audit`, report `reports/ai-audit-<date>-run<id>.json`, ~5 min, ~190 requests). robots.txt evaluated per RFC 9309 (own parser: most specific group, longest match, allow wins ties; `urllib.robotparser` gets both wrong) for AI *answer* bots (OAI-SearchBot, ChatGPT-User, PerplexityBot, Perplexity-User, Claude-SearchBot, Claude-User, Googlebot, Bingbot) on `/` and every section root: `ai_bot_blocked` (broken). *Training* bots (GPTBot, ClaudeBot, CCBot, Google-Extended, Applebot-Extended, meta-externalagent, Bytespider) are information only (SK). Firewall probe: homepage once per bot user agent (audit name appended), 403/challenge/<50% size = `ai_bot_firewalled` (broken; answer bots only); a CDN verifying bot IPs may block only our imitation, the fix guide says to confirm in CDN logs. llms.txt: `/llms.txt` per host (tenant `audit.ai.llms_txt_skip_hosts`: dashboard, api.products) and `/<section>/llms.txt` per family; only a real text file can be `llms_txt_invalid` (incorrect: empty, no H1, no links, or up to 10 checked links fail); an error status, redirect or HTML page is `llms_txt_missing` (improvable), because family apps redirect unknown URLs to app/error pages (16 families did; the first tuning run wrongly called those "invalid" and was removed from the store, backup in that session's scratchpad). While a host has no usable llms.txt there is one host finding listing the families without their own file; family findings (`llms.txt:<family>`) appear only once a host file exists and does not link the family.
  - Page checks in the crawl auditor (no extra requests): `PageFacts.text_chars` (visible body text without script/style/nav/header/footer, no spaces) and `jsonld_types`/`jsonld_invalid`. `content_needs_js` (incorrect) below 250 characters; `no_structured_data` (improvable) when no JSON-LD parses. Both skip noindex pages. Fetcher `get()` now takes per-request headers.
  - Prioritizer: the four host checks are whole-scope. `seed-ai-01` superseded by ai-0004.
  - **Results (AI audit run 16 + crawl audit run 15, 2026-10-16):** no host blocks AI crawlers (robots.txt names none; BunnyCDN answers all bot user agents normally). No llms.txt on 9 hosts (only about has one; products has only `/pdf/llms.txt`). Almost no text without JavaScript: websites JS shells (`/fr/groupdocs/` 34 characters), purchase and dashboard homepages, and short status pages (incident pages are server-rendered but one line long: the fix guide names both causes). No JSON-LD: about, www, releases, status, websites, purchase, dashboard and products diagram (11.6k pages est.), words, psd, finance, ebook. Family health moved 1-2 points in 5 families (words, diagram, finance, psd, ebook).
  - Report built from findings store vs CI export differs only in `notes: []` vs `null` on one resolved finding in "Changes" (invisible; pre-existing).

- **Text check (2026-10-20, SK chose it before priority 4):** first LLM use. `core/llm.py` (OpenAI-compatible client from `PROFESSIONALIZE_API_KEY` / `_BASE_URL` / `_LLM_MODEL`, model `gpt-oss`; up to 4 calls at once, all calls pause 30 s after a failure: SK wants normal speed, polite only on trouble), `core/audit/text.py` + `scripts/audit_text.py` (source `text-audit`, report `reports/text-audit-<date>-run<id>.json`, ~5 min uncached, 31 calls of 20 pages). Reads the crawl-audit pages (newest per URL; no requests to the site), sends path, language, title, H1, description; checks `text_typo` (misspelling, repeated word, leftover/placeholder or garbled word) `text_leftover` (template keys such as CADWatermarkTitle2, test words, garbled/untranslated words) and `text_topic_mismatch` (title/description names a different specific product than path + H1); dimension `onpage`; typo `improvable`, leftover and topic `incorrect` (SK, 2026-10-20); scorecard group `wording`, fix-guide area "Spelling & wording". Guards: an answer is kept only if its wrong text occurs in that field; digits-only and H1-shared topics dropped; answers cached per page text in `data/text-check-cache.json` keyed by prompt version + model (rerun on unchanged text = same result, no calls); runs with >10% unchecked pages resolve nothing; reviewed false positives in tenant `audit.text.ignore` (url, optional wrong). Prioritizer scores these on the exact pages (like seeds, `EXACT_PAGE_SOURCES`).
  - Tuning: prompt v1 gave ~81 issues, ~30 false positives (generic titles called "different product", units, years, grammar). Prompt v2 + filters: 59 issues, 14 false positives, now in `audit.text.ignore`. Tuning runs 18 and 19 were removed from the findings store (backup in that session's scratchpad); **run 21 is the first real run**: 25 findings (onpage-0099..0123), 605 pages checked (runs 18-20 were tuning and severity changes; removed from the store, JSONs deleted). Run 23 (same day, from cache) dropped onpage-0110: the /total/compress/tga description lists PDF/Excel/PowerPoint/Word, which is right for Aspose.Total (the bundle of all Aspose products, SK) and is now a reviewed exception; the finding was deleted from the store, not resolved. Tried first: a per-section note for the LLM ('Total = all products'); it made the model flag 3 generic Total titles instead of 1, so it was dropped (run 22 removed).
  - Real finds: template keys live on CAD watermark pages (`CADWatermarkTitle2`, `CADWatermarkMetaDescription2` as title/H1/description); audio converters described as "Visio" files (de, ja); tasks merger descriptions say MPP->PDF on XML/MPX/PDF pages; TGA compressor described as PDF/Word/Excel; typos iamges, simular, onlien, Onete, Image image, MergeEPS/MergePS, OTFfile, KonverterWAV; a Cyrillic "С" in "Сonvert" (/pub/applications); garbled translations (hu "nak nek", cs "Flouze", fa "To", zh-cn "compress"); /email/conversion/eml title is just "apps"; a soft 404 (see Next session). Seeds onpage-01, 02, 04 superseded by onpage-0103, 0108, 0116; seed-onpage-03 narrowed to the /finance/family/ "APIs" title (the typos are onpage-0113).
  - Architecture diagram: Internal LLM source and step 5 audit_text.py added (prioritize is 6), PNG re-rendered with headless Chrome (1280x1130), artifact version 5.
  - Health: a family with a leftover or wrong-product finding loses 5 (incorrect x min share 0.25); a plain typo costs 0.5 (cosmetic, capped with the others).

- **Multi-tenant, host health, host pages, rename (2026-10-20, second half of the day):**
  - **Multi-tenant layout (SK: one subfolder per tenant):** tenant 2 `conholdate.cloud` (only blog.conholdate.cloud) added and run once; every tenant's files live in `data/<tenant>/` (gitignored) and `reports/<tenant>/` (committed; `core/paths.py`); all scripts take `--tenant` / `TENANT` (default aspose.app); `scripts/build_site.py` builds the Pages site (landing page at `/`, report at `/<tenant>/`, archive at `/<tenant>/archive/`, redirects from the old `/#…` and `/archive/<date>/` links to `/aspose.app/`); the workflow runs it (installs PyYAML). New service account `sk-serv-acc@health-and-recovery` used for every tenant (see "Open discussions", tenant 2). The aspose.app report built at `/aspose.app/` was byte-identical to the live page before the move.
  - **Host health and shared fix guide (2026-10-20, SK):** every host without product families gets a health card (same score as families: `core/scorecard.scorecard`, scope = whole host; `build_report.add_hosts`; section "Host health"); `prioritize.py` writes `host_totals` (GSC clicks per host, or GA4 organic sessions) into the traffic summary. blog.conholdate.cloud scores **B 86** (ai -7.5 for no text without JavaScript on listing/category pages, hreflang -2, headings -2, descriptions -1.2, titles -1.2). aspose.app hosts: about A 90, forum A 92, blog B 86, metrics B 85, www B 75, dashboard C 62, releases C 60, status C 67, api.products D 52, purchase D 46, websites D 48. The fix guide is one shared page at `/fix-guide/` (`build_site.guide_page`, anchors `#g-<check>`, "Open findings" per report); published reports pass `--guide-url ../fix-guide/` and show only a list of their checks with links; snapshots link `../../../fix-guide/`; local builds keep the full table. Text check run 4 for conholdate.cloud (SK allowed the borrowed LLM key for blog text): 15 pages, no findings. Known nuance: a crawl finding's share is failed/sampled over the templates where it failed, so a homepage-only problem counts as the whole host (e.g. blog h1 -2 instead of ~-0.5).
  - **Pages URL rename done (SK renamed the repo, 2026-10-20):** GitHub repo `shoaibkhan-aspose/health-and-recovery`, Pages https://shoaibkhan-aspose.github.io/health-and-recovery/<tenant>/; `github` remote and links updated. Old `/aspose-app-health-and-recovery/...` Pages links now 404 (GitHub forwards git and repo URLs, not Pages). Old links keep working through the redirect repo `aspose-app-health-and-recovery` (see Report layout changes below).
  - **Report layout changes (SK, 2026-10-20, later):** published reports no longer show a Fix guide section at all (every finding already links "How to fix →" to the shared page; the menu and the All findings intro link there too); host health is a table, one host per row (health with points lost on hover, open findings + "See N →", search traffic, URLs, biggest issue), not cards. Family cards unchanged. **products.aspose.app has a row too** (SK noticed it was missing): `build_report.family_rollup` = families' health weighted by search clicks (72) minus host-wide findings that belong to no family (-16: root /sitemap.xml unreachable, empty video-app sitemap, no robots.txt, no llms.txt, ...) = **D 56**; the row names the lowest family (/drawing/ F 19) because an average hides it. Before this, those 7 host-wide products findings counted in no grade at all.
  - **Host pages (SK, 2026-10-20; SK chose flat URLs over nested):** every host has a page at the site root, `/<host>/` (e.g. `/blog.conholdate.cloud/`, `/forum.aspose.app/`): the tenant report filtered to that host (`build_report --host`, `focus_host`): its findings, changes, reference rows, pages audited, and family cards for products.aspose.app; scores identical to the tenant page. Header: Property + Host dropdowns ("All hosts" = tenant page); the tenant's host table links to the host pages; landing lists hosts; "Previous versions" on a host page = the tenant archive (no per-host snapshots; `--host` with `--snapshot` is refused). `build_site.site_hosts` stops the build if a host name equals a tenant or a site folder (`fix-guide`, `archive`): the reason nesting was recommended. Apex domains are not separate sites (checked 2026-10-20: aspose.app and aspose.com 301 to their www host; SK: www counts as the homepage), so the tenant/host clash does not occur today; the check stays as a guard. Per-family pages (e.g. `/products.aspose.app/pdf/`): SK, 2026-10-20: later.
  - **Property switch (SK, 2026-10-20):** published reports have a "Property" dropdown and an "All reports" link at the top; switching keeps the #section (`build_report --site-tenants`, passed by build_site.py). Local pages and snapshots have no switch. A small layout change, so no snapshot was taken for it.
  - **Bug fixed (SK spotted, 2026-10-20):** the Host health section had `id="hosts"`, the same id as the Reference table "Hosts: robots.txt and sitemaps", so the Hosts, Sections and Submitted sitemaps tables rendered empty from snapshot 2026-10-20-3 until the fix (section is now `id="host-health"`; a test rejects duplicate ids in the template). conholdate.cloud has no `gsc_sitemaps_snapshot`, so its Submitted sitemaps table now says so instead of staying empty. Idea for later: read submitted sitemaps live from the GSC API (`core/gsc.py` already lists sitemaps) instead of a hand-pasted snapshot. Archive gap closed: conholdate.cloud versions 2026-10-20-3 (rebuilt from commit c63dbbf) and -4 (downloaded) added; keep archiving every tenant's live page before each push, not only aspose.app.
  - **api.products.aspose.app (SK, 2026-10-20: "cannot find this domain"):** it resolves (CNAME aspose-app.lb.k8s.dynabic.com) and GA4 counts ~11.6k sessions/28 days, but `/` answers 404 S3 NoSuchBucket: an API/backend host, not a website. It is in the tenant YAML only because GA4 showed it (2026-10-08, "not yet confirmed by SK"). **Dropped (SK agreed, 2026-10-20):** removed from the tenant hosts and `llms_txt_skip_hosts`; its 3 findings (crawl-0010, crawl-0057, crawl-0071) and their observations/events deleted from the store (backup in that session's scratchpad), 367 findings left. Run files still list it; `build_report.drop_hosts` leaves out hosts no longer in the tenant YAML (host table, crawl/AI/speed/text summaries). aspose.app now has 11 hosts.
  - **Redirect repo (2026-10-20):** SK created the public repo `shoaibkhan-aspose/aspose-app-health-and-recovery`; local clone `/Users/Apple/Work/Aspose/GitHub/aspose-app-health-and-recovery-redirect` holds `index.html` = `404.html` (JS keeps path, query, #anchor; old root and /archive/ go to /aspose.app/), `.nojekyll`, README. Pushed; SK enabled Pages (Deploy from a branch, main, / (root)) the same day. Verified in headless Chrome: old root and `/#findings` -> aspose.app report, `/archive/2026-10-12/` and `/archive/` -> aspose.app archive, `/conholdate.cloud/` and `/fix-guide/` -> same pages on the new site.

Not done yet:
- GSC properties for www and forum (none exist or none shared; the service account sees only the 5 URL-prefix properties).
- `agents/` is an empty package. MCP servers still to build: `findings`, `ga4`, `crawl`, `pagespeed`.

## Working in this repo

```bash
python3 --version                      # needs 3.11+
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,crawl,llm]"      # extras: mcp, agents, crawl, llm (openai client for the text check)
pytest                                 # offline, no network or keys needed
ruff check .
set -a; source .env; set +a            # loads GOOGLE_APPLICATION_CREDENTIALS (key outside the repo)
python scripts/check_access.py --tenant aspose.app
python scripts/discover.py             # all hosts; --hosts/--sections/--max-sitemaps for samples
python scripts/audit_crawl.py --sections barcode,html   # crawl audit; --sections narrows products only
python scripts/audit_ai.py             # AI readiness: AI crawler access, llms.txt per host + family
python scripts/audit_text.py --plan   # text check: pages, cached answers, LLM calls it would make (needs PROFESSIONALIZE_* in .env)
python scripts/audit_perf.py --plan    # speed audit: pages it would measure (run without --plan to measure)
python scripts/prioritize.py           # traffic + score per finding (needs .env; --offline reuses cache)
python scripts/findings.py summary     # findings store: summary | list | import-seed | import-discovery|import-audit <json>
python scripts/build_report.py <run json> --notes reports/discovery-notes.txt --audit-notes reports/crawl-audit-notes.txt --out reports/discovery-latest.html
```

Conventions:
- **Report changes apply to the latest report only (SK, 2026-10-12):** rebuild only `reports/discovery-latest.html` and the Pages report. Never regenerate or edit older report pages (`reports/discovery-*-runN.html`) or older run JSONs; a backfill may touch only the latest run file.
- Tests are offline: inject fake clients (see `FakeGSC`, `FakeGA4`); never hit the network or Google in `pytest`.
- Google and HTTP libraries are imported lazily inside functions so offline tests do not need them.
- Errors in reports are short and secret-free (`_err()` pattern). Never print or store key material or tokens.
- `core/` must not contain the string "aspose" (a test enforces this).
- New dependencies go in `pyproject.toml` under the right extra.
- **Per tenant (2026-10-20):** every path below is inside `reports/<tenant>/` or `data/<tenant>/` (`core/paths.py`); older entries in this file name the pre-2026-10-20 paths (`reports/x` is now `reports/aspose.app/x`).
- Generated files go to `reports/` (**committed**: the repo is private and internal, SK 2026-10-08) or `data/` (gitignored: `inventory.sqlite` is ~750 MB and rebuilt by `discover.py`; `findings.sqlite` is exported to `reports/findings.json`). Never put key material in reports. Discovery runs kept in `reports/`: full runs 3 (before the double-slash/guessed-URL fixes), 6 (first clean run) and 7 (first run in the findings store). Sample runs 1, 2, 4 were deleted; run 5 was stopped early and has no file. Commit only full runs; delete sample-run JSON before committing. Audits share `data/audit.sqlite` (gitignored; run ids count across auditors). Run JSONs kept in `reports/`: crawl audit run 15, speed audit run 12, AI audit run 16, text check run 23 (earlier crawl runs 5-9 and AI run 14 deleted as superseded).

## Multi-tenant rule

Nothing in `core/`, `mcp_servers/` or `agents/` may name aspose.app. Everything domain-specific goes in `tenants/<property>.yaml` (`property` must equal the file name): `tenants/aspose.app.yaml`, `tenants/aspose.cloud.yaml`, `tenants/groupdocs.cloud.yaml` and `tenants/conholdate.cloud.yaml` (blog.conholdate.cloud, GSC `https://blog.conholdate.cloud/`, GA4 `253119926`, 23 languages, URL templates home/listing/post/category). Keys, with aspose.app's values:

| Key | Meaning |
|---|---|
| `property` | Tenant name |
| `excluded_host_patterns` | Never crawl or check (`*-qa.*`) |
| `google_credentials_env` | `.env` variable with the tenant's service-account key path (default `GOOGLE_APPLICATION_CREDENTIALS`; conholdate.cloud: `GOOGLE_CREDENTIALS_HEALTH_AND_RECOVERY`) |
| `languages` | Optional language codes for URL classification (conholdate.cloud sets its 23) |
| `gsc_properties` | URL-prefix GSC properties: products, about, blog, releases, websites |
| `ga4_property_id` | `253117495` (confirmed) |
| `hosts` | 11: www, products, about, blog, forum, websites, releases, purchase, dashboard, metrics, status (api.products dropped 2026-10-20), with platform and known sitemap/robots/repo |
| `product_families` | The 29 `/<family>/` sections of products.aspose.app |
| `gsc_sitemaps_snapshot` | GSC → Sitemaps for products, as of 2026-10-08 (path, type, status, discovered) |

Hierarchy: **property → subdomain → template → page.** Group findings by template: one template fix corrects thousands of pages.

## Tenant 1: aspose.app

| Subdomain | Platform | Role | Fix channel (Phase 2) |
|---|---|---|---|
| www | Unknown | Main entry; 36 language homepages (`/fr/`, `/de/`, …) | Unknown |
| products | Hugo 0.110 | Core landing pages, 29 product families, hundreds of apps | Git PR (hubs only, see below) |
| blog | WordPress 5.7.2 multisite | Top of funnel | WP REST API / WP-CLI |
| forum | Discourse 3.1.1 | Long-tail questions; signal source for broken apps | Admin API, theme |
| about | Hugo 0.135 | Trust and legal; has `llms.txt`, `llms-full.txt`, `.md` endpoints | Git PR |
| websites | Hugo 0.110 | Links across the Aspose network | Git PR |
| releases | Static, platform unconfirmed | Micro-app downloads | Git PR, repo unconfirmed |

SK's list ended with "etc", so the Discovery agent must find every host from DNS, sitemaps and internal links. Do not rely on this table.

### products.aspose.app source repo

- Local: `/Users/Apple/Work/Aspose/GitHub/aspose-app/products.aspose.app` (GitHub `Aspose/products.aspose.app`, branch `main`). Read-only in Phase 1.
- Covers only the homepage and the 29 family hubs: 59 `_index.md` files (`/<family>/` and `/<family>/family/`). The individual app pages (`/pdf/conversion`, `/words/merger`, …) are not in this repo; their source is unknown.
- Theme: `themes/lutsk-aspose-theme` (layouts, shortcodes, `structured-data.html`, `robots.txt` template).
- Deploy: `hugo deploy` to Ceph S3 (staging `products-qa`, production); workflows run manually from `Aspose/products.aspose.app-workflows`.

## Audit dimensions

Each finding answers one of: broken, not optimized, incorrect, improvable.

1. `crawl` – status codes, redirect chains, robots.txt, sitemaps, canonicals, noindex, orphans
2. `perf` – Core Web Vitals (LCP, INP, CLS), rendering, mobile, HTTPS
3. `onpage` – titles, metas, headings, duplicate or thin pages, internal links, alt text
4. `schema` – structured data validity and coverage
5. `intl` – hreflang, translation parity, language and URL consistency
6. `content` – factual accuracy, stale info, intent match, cannibalization
7. `ai` – AI crawler access, answer-ready structure, entity clarity, llms.txt, citations in AI answers
8. `functional` – apps work end to end (upload, convert, download), broken links, JS errors, uptime
9. `ux` – engagement signals, accessibility (WCAG), layout
10. `authority` – backlinks gained and lost, toxic links, brand mentions
11. `competitive` – keywords and SERP or AI features competitors win
12. `cross` – issues between subdomains: stale cross-links, blog vs product cannibalization, mismatched language sets
13. `platform` – outdated CMS or generator versions (security and performance risk)

## Agents

- **Discovery/Inventory** – hosts, URLs, template map
- **Auditors** – one per dimension above
- **Diagnosis/Recovery** – correlates traffic drops with deploys, algorithm updates, index changes
- **Prioritizer** – scores findings by impact × effort, using GSC and GA4 data
- **Reporter** – scorecards per subdomain and for the whole property
- **Fixer, Verifier** – Phase 2 only

## Finding schema (confirmed)

```json
{
  "id": "crawl-0001",
  "tenant": "aspose.app",
  "subdomain": "forum.aspose.app",
  "template": "footer",
  "dimension": "cross",
  "type": "broken | not_optimized | incorrect | improvable",
  "title": "Footer legal links point to a retired host",
  "evidence": {"urls": [], "observed": "", "expected": ""},
  "affected_pages": 0,
  "impact": {"clicks_28d": 0, "impressions_28d": 0, "score": 0},
  "effort": "S | M | L",
  "fix_tier": 1,
  "fix_channel": "discourse-admin",
  "status": "open",
  "detected_at": "2026-10-07"
}
```

Every finding needs evidence a human can re-check. No finding without a URL and an observed value.

## Autonomy tiers (Phase 2, inactive)

1. **Auto-fix and merge:** broken links, missing alt text and meta descriptions, schema errors, typos.
2. **Auto-fix with canary:** titles, canonicals, internal linking, template changes. Small page set first, Verifier checks, then roll out or roll back.
3. **Human approval:** robots.txt, noindex, bulk redirects, URL changes, content removal, platform upgrades.

## Data sources and secrets

- Google Search Console and GA4 through a read-only service account: since 2026-10-20 `sk-serv-acc@health-and-recovery.iam.gserviceaccount.com` (project `health-and-recovery`, number 385867072171) for every tenant; SK added it to all aspose.app GSC properties and GA4 253117495, and to blog.conholdate.cloud GSC and GA4 253119926. Enabled in that project: Search Console API, Analytics Data API, PageSpeed Insights API (the Analytics Admin API is off, so GA4 properties cannot be listed).
- GSC: URL-prefix properties exist for products, about, blog, releases and websites (`https://<host>.aspose.app/`). www and forum are not listed yet. Query each property separately and merge per host.
- GA4 property ID: GA4 → Admin → Property details (a number, not the `G-` measurement ID). Subdomains may share one property or use several.
- Key paths come from `.env`: `GOOGLE_APPLICATION_CREDENTIALS` (default, also used by the `gsc` MCP server and PageSpeed) and `GOOGLE_CREDENTIALS_HEALTH_AND_RECOVERY` (named by conholdate.cloud's `google_credentials_env`); both point at the new key in `/Users/Apple/Work/Aspose/keys/service accounts/`. Key files stay outside this repo. Never commit, print or paste keys or tokens.
- Also planned: Bing Webmaster Tools, CrUX/PageSpeed, server logs, own crawl, optional rank and backlink API.
- Blog and forum are not Git-driven; they will need API credentials (read-only in Phase 1).

## Discovery results (full run 3, 2026-10-08; verified live)

534 sitemaps, 584 requests, ~15 min at 1 req/s/host. **769,659 unique URLs** in sitemaps: products 722,942, forum 41,891, metrics 3,780, releases 308, about 234, websites 215 (incl. cross-folder), status 150, blog 153, www 36. purchase, dashboard, api.products: no sitemap. No unknown aspose.app hosts referenced in sitemaps.

- **robots.txt:** missing (404) on products, about, websites, dashboard, api.products. purchase returns an HTML page for robots.txt. Present but no `Sitemap:` line on www, blog, metrics, status. Only forum and releases list their sitemap.
- **products sitemaps vs GSC:** most families match GSC exactly. Differences explained:
  - **slides:** `/slides/sitemaps/slides.xml` lists its 16 children as `https://products.aspose.app//slides/...` (double slash) → HTTP 503; the single-slash URLs work (24,752 URLs). GSC still says Success/24,804, likely from an older read. Verified with curl.
  - **imaging:** 229,372 in GSC vs 149,240 unique live; the imaging sitemaps list **80,132 duplicate entries** inside files (GSC counts duplicates).
  - Broken live: root `/sitemap.xml` 404, `/omr/sitemap.xml` and `/omr/sitemap-percentage.xml` 404 (omr: no working sitemap at all), `/drawing/sitemap.xml` 503 (drawing: none), `/gis/sitemaps/sitemap.xml` 404 (gis still covered by `/gis/static/sitemap/*`), `/video-app/sitemap.xml` 200 but empty.
  - Small gaps: 3d 44,590 → 43,680 live, psd 13,300 → 12,768, gis 18,178 → 17,739 (sitemaps shrank since GSC read).
- **hreflang in sitemaps:** full on words, cad, ebook (products), about, metrics, www. Partial: email 22%, finance 2%, websites ~50%. **None on the other 21 products families**, incl. cells (228k), imaging (149k), audio, diagram, video, 3d, pdf. Page HTML still to check in the intl audit.
- **lastmod:** every URL in a file shares one date (bulk-stamped) in 22 products families; none at all on about, metrics, releases, status, websites, www, total, slides.
- **Duplicates across sitemaps:** small (diagram 267 via `sitemap_update.xml`, websites folders, www 35, forum 22).
- metrics.aspose.app exposes 3,780 usage/subscription pages in 36 languages via sitemap; status.aspose.app lists 150 incident/date-query URLs (`?start_date=`). SK (2026-10-09): both are meant to be indexed, like blog.
- **Soft 404 (products):** `/email/sitemap.xml` redirects to `/email/error?code=404`, which returns HTTP 200. Check app error pages for soft 404s in the crawl audit.
- **Run 6 (after fixes):** slides child sitemaps fetched via corrected URLs (24,752 URLs); products 747,694 URLs, total ~794k; 89 findings. **Correction (crawl audit, 2026-10-09):** every one of those 24,752 slides page URLs is itself listed as `https://products.aspose.app//slides/...` and returns 503, so slides has no usable sitemap at all; GSC only knows the single-slash URLs (567 pages, 12k clicks), found via links. Report page built by `scripts/build_report.py` (template `scripts/templates/discovery_report.html`), takeaways in `reports/discovery-notes.txt`.
- Discovery fixes after run 3: double-slash child check (fetches the corrected URL too); parse/redirect/empty checks only on real sitemaps (robots, GSC, child), not on guessed URLs; duplicate findings grouped per host unless the host has sections.

## Seed findings (manual review, 2026-10-07..08)

Issues found by hand in the claude.ai session (live pages, sitemaps, products repo) that discovery code does not produce. **Source of truth: `tenants/aspose.app.seed-findings.yaml`** (confirmed finding schema + a `verification` block). `tests/test_seed_findings.py` validates it. 29 findings, 14 verified (4 superseded by crawl-audit findings, 2026-10-08), plus `notes` (cause/context attached to a discovery finding by its key).

Rules:
- `status: open` = verified in repo and/or live; `status: unverified` = seen once by a web fetcher. Re-check before any report.
- Each entry's `verification.recheck` names the auditor check that must detect it automatically. Build those checks; when an auditor reproduces a seed finding, keep the auditor's finding and mark the seed `superseded_by: <id>`.
- The findings store imports this file on every `discover.py` run (or `scripts/findings.py import-seed`). The file stays the source of truth for seed status; a seed removed from the file is marked resolved.
- A cause or context for a discovery finding goes under `notes:` with `applies_to: <dimension>/<check>/<subdomain>/<template>`, not as a new finding.
- Not repeated here (already found by discovery): robots.txt 404s, broken family sitemaps, sitemap hreflang/lastmod, slides double slash, imaging duplicate entries, email soft 404.

Highlights:
- **Verified copy errors on products hubs:** `/pdf/` title+H1 "edit **test** PDF"; `/svg/` and `/svg/family/` titles and descriptions describe **Photoshop PSD** (copied from psd); finance title "Free App **for for** finance - **Hanlde**"; omr "**Recoginze**".
- Hub titles sell "Solutions"/"On Premise APIs" on a free-apps site; each family has two near-duplicate hubs (`/<family>/` and `/<family>/family/`).
- App pages: locale versions without hreflang (sample `/pdf/conversion`).
- Other hosts: forum Diagram category says "Microsoft Project"; forum legal links go to `company.aspose.app`; websites alt text "aspose.org" for aspose.net; `user-scalable=no` on websites/releases/blog; about cites "1.17M visits in January 2021"; outdated WordPress 5.7.2 and Discourse 3.1.1.

| ID | Host | Finding | Verified |
|---|---|---|---|
| `seed-onpage-01` | products | PDF hub title and H1 contain the stray word 'test' | yes |
| `seed-onpage-02` | products | SVG hub pages carry Photoshop (PSD) titles and meta descriptions copied from the psd hub | yes |
| `seed-onpage-03` | products | Finance hub title has typos; family page title describes APIs, not free apps | yes |
| `seed-onpage-04` | products | OMR family page title misspells 'Recognize' | yes |
| `seed-content-01` | products | Hub titles and H2s talk about 'Solutions' and 'On Premise APIs' on a free-apps site | yes |
| `seed-content-02` | products | Each family has two near-duplicate hub pages: /<family>/ and /<family>/family/ | no |
| `seed-intl-01` | products | App pages have locale versions but no hreflang tags (not reproduced for pdf/barcode/html) | no |
| `seed-intl-02` | products | Hub pages emit no hreflang; theme logic exists but is limited to /svg/, /html/, /total/ (→ intl-0034) | yes |
| `seed-intl-03` | products | Language coverage differs widely between families | yes |
| `seed-crawl-02` | products | PDF sitemap index lists llms.xml, a sitemap whose only URL is /pdf/llms.txt | yes |
| `seed-crawl-03` | products | PDF splitter URL differs between sitemap and hub links | no |
| `seed-content-03` | products | Near-duplicate imaging conversion pages for the same JPEG 2000 target | no |
| `seed-intl-04` | www | www English sitemap is built differently from the other 35 language sitemaps | yes |
| `seed-platform-01` | products | products config still carries a retired Universal Analytics ID | yes |
| `seed-platform-02` | products | Hugo versions differ across hosts (products/websites 0.110, about 0.135) | no |
| `seed-platform-03` | blog | Blog runs WordPress 5.7.2 (2021), long out of support | no |
| `seed-platform-04` | forum | Forum runs Discourse 3.1.1 | no |
| `seed-content-04` | blog | Blog is barely updated and shows empty categories | no |
| `seed-cross-01` | forum | Forum footer legal links point to company.aspose.app | no |
| `seed-content-05` | forum | Forum Diagram category description says Microsoft Project instead of Visio | no |
| `seed-onpage-05` | websites | aspose.net entry uses 'aspose.org' as image alt text | no |
| `seed-intl-05` | websites | websites sitemaps cover 38 languages very unevenly; about covers 13 evenly | yes |
| `seed-cross-02` | websites | Home links for aspose.com and aspose.ai point to metrics.* hosts | no |
| `seed-ux-01` | websites | Viewport disables zoom (user-scalable=no) on websites, releases and blog (→ ux-0005) | yes |
| `seed-onpage-06` | releases | Releases homepage has no canonical and no meta description (→ crawl-0068) | yes |
| `seed-onpage-07` | about | about and websites homepages show no meta description (→ onpage-0012) | yes |
| `seed-content-06` | about | About page cites a 2021 traffic figure and a one-entry timeline | no |
| `seed-cross-03` | about | About links to websites.aspose.com instead of websites.aspose.app | no |
| `seed-ai-01` | products | Only about (and /pdf/) offer llms.txt; other hosts have none | no |

## Background notes (earlier claude.ai session)

Context gathered before discovery existed. The issues in it are tracked in `tenants/aspose.app.seed-findings.yaml` or in discovery findings; keep this section for background only.

- products, **verified live and in repo:** `/pdf/` title and H1 read "Free Online Apps to view, convert, edit **test** PDF" (`content/pdf/_index.md`).
- products: `/robots.txt` and `/sitemap.xml` returned 404 to a web fetcher; confirm with curl from the Mac. robots.txt and sitemaps are per host, so www's files do not cover products.
- products repo: the Hugo build does generate both files (`enableRobotsTXT = true`, Hugo's default sitemap is not disabled), and live canonicals are absolute, so CI overrides `baseURL = "/"`. Likely cause of the 404: products.aspose.app is path-routed (Hugo hubs in S3 + a separate app platform), and `/robots.txt` and `/sitemap.xml` are not routed to the Hugo bucket. Confirm with whoever owns the routing / CDN.
- products repo: robots template emits only `User-agent: *` (no `Sitemap:` line); unchanged since first commit (2024-02-26).
- products app pages (e.g. `/pdf/conversion`): separate platform (`/pdf/apps-ui/` assets), absolute canonical, locale variants at `/<family>/<lang>/<app>`, but **no hreflang tags seen** in page HTML. Verify on raw HTML.
- products app sitemaps exist **per family** at `/<family>/sitemap.xml` (sitemap indexes), each in a different format, which suggests a separate codebase per family:

  | Family | Child sitemaps | Languages | lastmod | hreflang |
  |---|---|---|---|---|
  | imaging | `/imaging/sitemap.<lang>.xml` | 52 | none on index; every URL in `en` = 2026-04-17 (bulk-stamped) | none |
  | cells | `/cells/sitemap-<lang>.xml` | 37 | all 2026-09-21 | none |
  | pdf | `/pdf/sitemaps/pdf.<lang>.xml` + `llms.xml` | 29 | per URL, 2026-08-26..09-30 | none |
  | words | `/words/common/<tool>.xml.gz` (split by tool, not language; gzipped, download + decompress) | 40 (per SK) | present | none |

  `imaging/sitemap.en.xml` has 500+ URLs, `pdf/sitemaps/pdf.en.xml` ~573 (fetcher truncated both; counts are minimums). Patterns: `/<family>/<tool>`, `/<family>/conversion/<fmt>`, `/<family>/conversion/<src>-to-<dst>`.
  Discovery must probe `/<family>/sitemap.xml` for all 29 families. With no root `/sitemap.xml` and no robots.txt, search engines find these only if submitted in GSC.
- products, **from GSC → Sitemaps (SK, 2026-10-08):** 38 sitemaps submitted, all 29 families covered, ~880k discovered URLs in total. Full list in `tenants/aspose.app.yaml`.
  - imaging (229k) and cells (228k) are 52% of all discovered URLs. Compare with indexed counts: likely index bloat or thin programmatic pages.
  - **No working sitemap:** omr (both sitemaps "Couldn't fetch" since mid-2025, 50k URLs previously discovered) and drawing ("Couldn't fetch").
  - Also failing: `/gis/sitemaps/sitemap.xml` (since Apr 2025; the `/gis/static/sitemap/*` ones work), root `/sitemap.xml` (matches the 404), `/video-app/sitemap.xml` (1 error, 0 URLs).
  - Legacy or overlapping entries: diagram `sitemap_update.xml`, psd `sitemap.en.xml` beside its index, finance `sitemap_all.xml`, three gis sitemaps.
  - At least 6 path conventions (`/sitemap.xml`, `/sitemaps/<x>.xml`, `/sitemap/sitemap.xml`, `/static/sitemap/…`, `/sitemap` without extension), more evidence of one codebase per family.
  - GSC API can list sitemaps but not the Page indexing report; indexed-vs-discovered per family needs the UI export or URL Inspection sampling (2,000/day per property).
- products: language sets differ per family (imaging 52, words 40, cells 37, pdf 29), so translation parity is uneven.
- products/pdf: `pdf/sitemaps/llms.xml` is a sitemap whose only URL is `/pdf/llms.txt`. Sitemap lists `/pdf/split` while the homepage links `/pdf/splitter`; check for redirects or duplicates.
- products/imaging: near-duplicate conversion targets (`jpg-to-jp2`, `jpg-to-j2k`, `jpg-to-jpeg2000`); check for cannibalization / thin pages. The theme's `alt-links.html` already has hreflang logic for exactly this URL pattern (`langdirlevel`, `locales` params), but only `/svg/`, `/html/`, `/total/` pages use it; hub pages have no hreflang.
- www: `sitemap.xml` is an index of 36 language sitemaps, no `lastmod` anywhere. `/fr/sitemap.xml` (and presumably the others) holds 1 URL with 36 hreflang alternates; `/en/sitemap.xml` is inconsistent: it lists all 36 homepages, with alternates only on the root. Whole index covers only the 36 www homepages.
- www: `robots.txt` has only `Allow: /$` and `Allow: /sitemap.xml` (allows everything) and no `Sitemap:` line.
- products repo: `config.toml` still carries a Universal Analytics ID (`UA-…`, retired 2023); GA tracking itself comes via GTM.

- blog: WordPress 5.7.2; few recent posts; categories with 0 articles.
- forum: footer ToS and Privacy links point to `company.aspose.app`; Diagram category description says "Microsoft Project".
- websites: aspose.net logo alt text says "aspose.org"; 6 languages vs 13 on about.
- releases: no canonical or meta description seen on the homepage.
- about: already AI-readable (`llms.txt`); check whether other subdomains match.

## Next steps (in order)

1. ~~Run `check_access.py`~~ Done 2026-10-08 (see Status). All 5 URL-prefix properties are readable. Remaining gap: www and forum (and any other hosts Discovery finds) have no GSC property; a Domain property would cover them all. Not blocking step 2.
2. **Discovery (inventory)**: done. Latest run: **run 8** (2026-10-09; run 7 was the first in the findings store). Shared report: https://claude.ai/artifact/MUUTzbXEymKq4tw5mmmPA5 (private; SK shares via its Share menu). To refresh: `discover.py` / `audit_crawl.py` → `build_report.py <discovery run json> --notes reports/discovery-notes.txt --audit-notes reports/crawl-audit-notes.txt --out reports/discovery-latest.html` (picks the newest crawl-audit JSON; page now titled "aspose.app site health" with a Crawl audit section) → republish that file. For Pages: commit the new run files and `git push github master`; the workflow rebuilds and publishes. Original spec:
   - Fetch robots.txt and root sitemap per host; probe `/<family>/sitemap.xml` for all 29 families plus every path in `gsc_sitemaps_snapshot`.
   - Recurse sitemap indexes; handle `.xml.gz` (words) and BOMs; record per sitemap: URL, status, type, child count, URL count, lastmod spread, hreflang presence.
   - Normalise URLs to an inventory: host, family, language (from path), tool/template pattern (`/<family>/<tool>`, `/<family>/conversion/<fmt>`, `/<family>/conversion/<src>-to-<dst>`, `/<family>/<lang>/<tool>`).
   - Store in SQLite (`data/inventory.sqlite`, gitignored). Polite: identifiable user agent, rate limit, retries, respect robots.txt, skip excluded hosts.
   - Output: per-family / per-language URL counts vs the GSC snapshot; sitemap problems as findings.
3. ~~Findings store~~ Done 2026-10-08 (see Status). Report rebuilt locally from the store after run 7 (`reports/discovery-latest.html`); **republish to the shared link only when SK says so**.
4. ~~`mcp_servers/gsc`~~ Done 2026-10-08. `python -m mcp_servers.gsc` (MCPServer, stdio). Tools, all annotated read-only: `list_properties`, `search_performance` (dimensions page/query/country/device/date/searchAppearance, ANDed filters, totals, max 1,000 rows per call), `page_performance` (picks the property from the URL), `compare_periods` (last N days vs the N before: totals, top drops/gains), `list_sitemaps`, `inspect_url` (2,000/day/property, sampling only). Logic lives in `core/gsc.py`; the server only validates input and turns errors into short `ToolError`s. Loads the key path from `.env` if `GOOGLE_APPLICATION_CREDENTIALS` is unset. Registered in `.mcp.json` in the workspace folder (absolute paths, outside git) and in the repo (relative paths); **SK must approve it once** when Claude Code next starts (`claude mcp list` shows "Pending approval"). 9 offline tests (36 total). Verified end to end over stdio with the real key.
   - First answers (window 2026-09-08..10-05 vs the 28 days before): **slides** pages 12,044 clicks vs 10,125 (+19%), impressions 176k vs 189k (-7%): the broken slides sitemap has not hurt traffic yet (pages already indexed). **`/pdf/split`** 17 clicks / 635 impressions, **`/pdf/splitter`** 0 impressions. **`/imaging/conversion/jpg-to-jp2`** is indexed with its own canonical (URL Inspection).
5. ~~**Crawl auditor**~~ Built 2026-10-08; all 29 families audited 2026-10-09 (latest full run 9). `crawl` MCP server over `core/audit` is in priority 4.
6. **LangGraph** run graph once 2+ auditors exist; Reporter after that.

**Priority order agreed with SK (2026-10-09):**
1. ~~**Prioritizer**~~ Done 2026-10-09 (see Status).
2. ~~**Crawl audit of the other 27 products families**~~ Done 2026-10-09 (runs 6-8, see Status).
3. **New auditors**: perf (PageSpeed/CrUX; built and run 2026-10-15), ai (llms.txt, AI bot access; built and run 2026-10-16), text check (LLM, built and run 2026-10-20). Functional (apps upload/convert/download) **postponed** (SK, 2026-10-20: furthest from the traffic goal, most expensive; the Aspose.ai monitor already does browser smoke tests).
4. **MCP servers**: `findings`, `crawl` (then `ga4`, `pagespeed`). Next after the text check.

**Ideas from the Aspose.ai Website Health monitor** (https://aspose.github.io/aspose-ai-website-health/, reviewed 2026-10-09). It is an ops/uptime monitor (7 hosts, availability, priority links, Playwright smoke + screenshots, daily/weekly digests, static `dashboard.json` + `app.js` on Pages), complementary to this SEO/GEO audit. Worth adopting:
- Overall score + per-dimension bars, and scorecards per subdomain (the Reporter). Keep them evidence-backed: theirs shows 100/healthy from shallow checks.
- A short "needs review" list at the top, ranked by the Prioritizer.
- Priority pages checked every run: top GSC pages and the purchase/conversion paths.
- An `owner` per host/section in the tenant YAML, shown on each finding.
- Browser checks with screenshots as evidence, for the functional and ux auditors.
- Scheduled discovery + crawl audit in GitHub Actions (no Google key needed), with a new/resolved digest per run from the findings store.
- Data in a separate JSON beside the page, for run history and trends.
- aspose.ai could be tenant 2 later (core/ is tenant-agnostic).

## Open items

- **aspose.app clean-up, planned, not done (SK, 2026-11-20: "we will delete it later when needed"):** hidden since
  6 Nov, feeds no page. Sizes on 20 Nov: `data/aspose.app/inventory.sqlite` 1.1 GB (not in git; rebuildable by
  `discover.py` in ~15 min), `findings.sqlite` + `audit.sqlite` ~10 MB (not in git; finding history, not restorable),
  caches ~12 MB, `reports/aspose.app/` 36 MB (29 MB archive; in git). Plan when SK asks: (1) delete
  `inventory.sqlite`; (2) zip the rest of `data/aspose.app/` outside the repo (proposed
  `/Users/Apple/Work/Aspose/backups/aspose.app-data-<date>.zip`), then delete the folder; (3) `git rm`
  `reports/aspose.app/`, rebuild the site and check it is byte-identical; (4) keep `tenants/aspose.app.yaml` and
  the seed file (six test files use them as fixtures); (5) optional: scripts require `--tenant` instead of defaulting
  to aspose.app (15 scripts; `run_cycle.py` always passes it).

- **Old service account (2026-10-20):** `sk-service-acc@aspose-app-health-and-recovery` and its key file (`aspose-app-health-and-recovery.json` in `keys/service accounts/`) are no longer used anywhere. SK may delete both after restarting Claude Code (the `gsc` MCP server running then still held the old key). Remind SK until done.
- **Private domain (SK, 2026-10-20: soon):** both reports move off public GitHub Pages; until then they are public (noindex).
- **LLM key (2026-10-20):** `.env` has `PROFESSIONALIZE_API_KEY` / `_BASE_URL` / `_LLM_MODEL` (internal OpenAI-compatible LLM, same `openai` client pattern as `conholdate/blog-translation-agent`). For now it is the **translation agent's key**; SK is requesting a dedicated one, and production will use a different key. Remind SK until the new key is in place. Sending public aspose.app page text to it is fine (SK).

- Source of the individual app pages on products, and repos for about, websites, releases, not shared yet. This repo holds the agents, not the sites.
- GA4 property `253117495` is readable and covers all subdomains (verified 2026-10-08). GSC: service account reads all 5 URL-prefix properties (products, about, blog, releases, websites). GSC properties for www and forum still missing. SK (2026-10-08): **all subdomains are in scope**, so GSC must cover every host. Recommended: a Domain property `sc-domain:aspose.app` (DNS-verified, covers all subdomains) with the service account added as Restricted user. Auth stays service account, not SK's personal OAuth (see conversation 2026-10-08).
- GA4: 241k sessions with an empty hostName (205k organic) and spam/foreign hosts. Ask who owns the GA4 setup whether a hostname filter exists.
- Page indexing (indexed vs discovered) per family: needs SK's export from GSC → Indexing → Pages, or URL Inspection sampling.
- SK checking: who owns routing/CDN for products.aspose.app, and where the app pages are built. Not blocking Phase 1: audit runs on the live site; repos are needed for root cause and Phase 2, requested only for the highest-impact families.
- Host list: Discovery covers 11 hosts (7 from SK + 4 seen in GA4; api.products dropped 2026-10-20); sitemaps reference no other aspose.app hosts. Not yet done: DNS / certificate-transparency enumeration to find hosts nothing links to.
- forum.aspose.app sitemap lists private topics (403 for everyone, 20/20 sampled). Ask the forum owner whether private categories should be excluded from the Discourse sitemap.
- ~~metrics/status indexing~~ SK (2026-10-09): metrics.aspose.app and status.aspose.app are normal indexable hosts like blog; count their findings in full.
