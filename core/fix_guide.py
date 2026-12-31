"""Fix guide: for every check, a plain-language name, what it means, its impact, how to fix it, how to verify.

Generic (no tenant names). The report shows it as one table, and every finding links to its row.
Keys are check names; `guide_key()` resolves the one name two auditors share ("redirected").
"""

from __future__ import annotations

import html
import re

# area, plain name, what it means, impact, how to fix, how to verify
_ROWS = [
    # --- robots.txt (discovery) ---
    ("robots_missing", "Robots.txt", "No robots.txt",
     "The host has no robots.txt file.",
     "Search engines crawl without guidance and have no pointer to the sitemaps.",
     "Publish /robots.txt with the crawl rules and a Sitemap: line for each sitemap index.",
     "https://<host>/robots.txt returns 200 with Sitemap: lines; next discovery run has no finding."),
    ("robots_html", "Robots.txt", "robots.txt served as HTML",
     "/robots.txt answers with a web page instead of a plain-text file.",
     "Search engines cannot read any rules or sitemap pointers from it.",
     "Route /robots.txt to a plain-text file (Content-Type text/plain).",
     "The URL shows plain text in the browser; next discovery run has no finding."),
    ("robots_no_sitemap", "Robots.txt", "robots.txt without Sitemap:",
     "robots.txt exists but has no Sitemap: line.",
     "Search engines other than Google (Bing, AI crawlers) may never find the sitemaps.",
     "Add one Sitemap: line per sitemap index (absolute URLs).",
     "robots.txt lists the sitemap; next discovery run has no finding."),
    ("robots_unreachable", "Robots.txt", "robots.txt unreachable",
     "/robots.txt times out or returns a server error.",
     "Google may stop crawling the whole host until robots.txt is reachable again.",
     "Fix the server or routing so /robots.txt returns 200 (or 404 if intentionally absent).",
     "The URL returns 200 or 404 quickly; next discovery run has no finding."),
    # --- sitemaps (discovery) ---
    ("fetch_failed", "Sitemaps", "Sitemap fetch fails",
     "A submitted or listed sitemap file returns an error.",
     "Google cannot read the URLs in it; new and changed pages are found late or not at all.",
     "Restore the file at that URL, or remove it from Search Console and robots.txt if it is retired.",
     "The sitemap URL returns 200 with XML; Search Console shows Success."),
    ("parse_error", "Sitemaps", "Sitemap is invalid XML",
     "The file loads but is not a valid sitemap.",
     "Google rejects the file and ignores all URLs in it.",
     "Generate the file with a sitemap library; validate against the sitemaps.org schema.",
     "The file validates; next discovery run has no finding."),
    ("empty", "Sitemaps", "Empty sitemap",
     "The sitemap loads but lists no URLs.",
     "The pages it should cover are not announced to search engines.",
     "Fix the generator so it lists the section's pages, or retire the file.",
     "The file lists URLs; next discovery run has no finding."),
    ("over_limit", "Sitemaps", "Sitemap over size limit",
     "More than 50,000 URLs or 50 MB in one file.",
     "Google stops reading at the limit; the rest of the URLs are ignored.",
     "Split into several files under a sitemap index.",
     "Every file is under the limits; next discovery run has no finding."),
    ("foreign_child", "Sitemaps", "Sitemap index points to another site",
     "A sitemap index lists child sitemaps on another domain or a test host.",
     "Search engines may ignore them, or index test pages.",
     "List only child sitemaps on the property's own production hosts.",
     "The index lists only own-host children; next discovery run has no finding."),
    ("malformed_child", "Sitemaps", "Sitemap index: malformed child URLs (//)",
     "The index writes its child sitemap URLs with '//', which return an error.",
     "Every URL in those child sitemaps is invisible to search engines through the sitemap.",
     "Fix how the index builds child URLs (join base URL and path without a double slash).",
     "Child URLs in the index have a single slash and return 200; next discovery run has no finding."),
    ("sitemap_redirected", "Sitemaps", "Sitemap redirects",
     "The sitemap URL redirects to another address.",
     "Some crawlers do not follow redirects for sitemaps; it also wastes a request.",
     "Submit and list the final sitemap URL.",
     "The submitted URL returns 200 directly; next discovery run has no finding."),
    ("off_host", "Sitemaps", "Sitemap: URLs of another subdomain",
     "A sitemap lists pages that live on a different host.",
     "Google ignores cross-host URLs unless the hosts are verified together.",
     "Each host's sitemap lists only its own URLs.",
     "Next discovery run has no finding."),
    ("http_urls", "Sitemaps", "Sitemap: http:// URLs",
     "URLs use http instead of https.",
     "Each one costs a redirect and signals the wrong canonical address.",
     "Generate https URLs only.",
     "Next discovery run has no finding."),
    ("excluded_host", "Sitemaps", "Sitemap: QA URLs",
     "Production sitemaps list URLs on staging or QA hosts.",
     "Test pages can get indexed and compete with real ones.",
     "Remove QA hosts from production sitemaps; block QA hosts from crawling.",
     "Next discovery run has no finding."),
    ("dup_in_file", "Sitemaps", "Sitemap: duplicate URLs",
     "The same URL appears more than once in one file.",
     "Inflates counts in Search Console and wastes crawl budget.",
     "De-duplicate URLs when generating the file.",
     "Next discovery run has no finding."),
    ("cross_sitemap_dups", "Sitemaps", "URL in several sitemaps",
     "The same URL appears in two or more sitemap files.",
     "Search Console counts double; ownership of the URL is unclear.",
     "List each URL in exactly one sitemap.",
     "Next discovery run has no finding."),
    ("lastmod_bulk", "Sitemaps", "Sitemap: identical lastmod",
     "Every URL in a file carries the same 'last modified' date.",
     "Google learns to ignore lastmod and cannot tell which pages changed.",
     "Write each page's real last change date (content or template change).",
     "Dates differ between pages; next discovery run has no finding."),
    ("lastmod_missing", "Sitemaps", "Sitemap: no lastmod",
     "No URL carries a 'last modified' date.",
     "Google re-crawls on its own schedule; updates are picked up later.",
     "Add each page's real last change date.",
     "Next discovery run has no finding."),
    ("lastmod_invalid", "Sitemaps", "Sitemap: invalid lastmod",
     "Dates are not in W3C format.",
     "Google ignores the dates.",
     "Write YYYY-MM-DD or a full ISO timestamp.",
     "Next discovery run has no finding."),
    ("host_no_sitemap", "Sitemaps", "Subdomain without working sitemap",
     "No sitemap with URLs was found for the host.",
     "Search engines find the host's pages only through links.",
     "Publish a sitemap, list it in robots.txt and submit it in Search Console.",
     "Next discovery run finds URLs for the host."),
    ("section_no_sitemap", "Sitemaps", "Family without working sitemap",
     "No working sitemap lists any URL of this family.",
     "New and changed pages are found late or not at all; Google drops pages it cannot rediscover.",
     "Restore the family sitemap (or index) and submit it in Search Console.",
     "Next discovery run finds URLs for the family; Search Console shows Success."),
    # --- hreflang in sitemaps (discovery) ---
    ("hreflang_none", "Languages", "Sitemap: no hreflang",
     "Localized URLs have no hreflang alternates in the sitemaps.",
     "Only a problem if the page HTML lacks them too; then Google may show the wrong language.",
     "Add xhtml:link alternates in sitemaps, or make sure every page's HTML has them.",
     "Crawl audit shows hreflang in page HTML; or next discovery run has no finding."),
    ("hreflang_partial", "Languages", "Sitemap: hreflang on some URLs only",
     "Some localized URLs have hreflang alternates in the sitemaps, others do not.",
     "Inconsistent signals; Google may pair languages wrongly.",
     "Generate alternates for every localized URL.",
     "Next discovery run has no finding."),
    # --- page status and redirects (crawl audit) ---
    ("fetch_error", "Errors", "Page fails to load",
     "The page times out or the connection fails.",
     "Google cannot crawl it; repeated failures drop it from search.",
     "Check the server or app for timeouts on that template.",
     "The page loads; next crawl audit has no finding."),
    ("http_error", "Errors", "Page returns 4xx/5xx",
     "A page listed in a sitemap (or a hub/homepage) returns an HTTP error.",
     "Users and Google get an error; the page drops out of search.",
     "Fix the app or route; if the page is retired, remove it from the sitemap and redirect it.",
     "The page returns 200; next crawl audit has no finding."),
    ("robots_blocked", "Errors", "Sitemap URL blocked by robots.txt",
     "robots.txt disallows a page that the sitemap asks to index.",
     "Contradictory signals; the page cannot be crawled.",
     "Either allow the path in robots.txt or remove the page from the sitemap.",
     "Next crawl audit has no finding."),
    ("soft_404", "Errors", "Soft 404",
     "A missing page shows an error message but answers HTTP 200.",
     "Google treats error pages as real content and may index them.",
     "Return HTTP 404 or 410 for missing pages.",
     "The URL returns 404; next crawl audit has no finding."),
    ("redirected", "Redirects", "Sitemap: redirecting URLs",
     "A URL in the sitemap redirects to another address.",
     "Wastes crawl budget and sends mixed signals about the real address.",
     "List the final URL in the sitemap (and fix links to it).",
     "Sampled URLs return 200 directly; next crawl audit has no finding."),
    ("redirect_chain", "Redirects", "Redirect chain",
     "The URL redirects two or more times before it lands.",
     "Each hop slows users and may be dropped by crawlers.",
     "Redirect straight to the final URL.",
     "One hop at most; next crawl audit has no finding."),
    ("redirect_temporary", "Redirects", "Temporary redirect (302/307)",
     "A moved URL uses a temporary redirect.",
     "Google may keep the old URL indexed and not pass its value on.",
     "Use 301 or 308 for permanent moves.",
     "The redirect is 301/308; next crawl audit has no finding."),
    ("meta_refresh", "Redirects", "Meta refresh redirect",
     "The page is an HTML stub that redirects via <meta http-equiv=refresh>.",
     "Slower and weaker than an HTTP redirect; the stub may get indexed.",
     "Use an HTTP 301 and list the target URL in the sitemap.",
     "Next crawl audit has no finding."),
    # --- indexability and canonical ---
    ("noindex", "Indexing", "noindex page",
     "A page in the sitemap (or a homepage) has noindex.",
     "The page is kept out of search on purpose or by mistake.",
     "Remove noindex if the page should rank; otherwise remove it from the sitemap.",
     "Next crawl audit has no finding."),
    ("canonical_missing", "Canonical", "No canonical",
     "The page does not declare its preferred address.",
     "Google guesses between URL variants (slash, parameters); signals get split.",
     "Add <link rel=canonical> with the page's own absolute URL.",
     "Page source shows a self canonical; next crawl audit has no finding."),
    ("canonical_multiple", "Canonical", "Multiple canonicals",
     "The page declares more than one canonical address.",
     "Google may ignore all of them.",
     "Emit exactly one canonical tag.",
     "Next crawl audit has no finding."),
    ("canonical_elsewhere", "Canonical", "Canonical to another URL",
     "The page tells Google its real address is a different URL.",
     "Google may drop this page from search or show the other URL; if the target returns 404 the page "
     "can disappear from search entirely.",
     "Build the canonical from the page's own URL (including its family path and language).",
     "Page source shows canonical = the page itself; Search Console URL Inspection shows Google's canonical "
     "= the page."),
    ("canonical_broken", "Canonical", "Canonical to 4xx/5xx",
     "The canonical target returns an error.",
     "Google may drop the page from search.",
     "Build the canonical from the page's own URL.",
     "Canonical target returns 200 and equals the page; next crawl audit has no finding."),
    ("head_tags_repeated", "Canonical", "Duplicate head tags",
     "The canonical and hreflang block appears twice in the page head.",
     "Usually harmless, but conflicting copies would be ignored.",
     "Render the head block once (check for a duplicated include).",
     "Next crawl audit has no finding."),
    ("head_closed_early", "Canonical", "<head> ends early",
     "A body element (usually a <div>, e.g. a language switcher) is written into <head> before the SEO tags. "
     "Browsers and search engines end <head> at that element, so the title, meta tags, canonical and hreflang "
     "after it land in <body>.",
     "Google ignores canonical and hreflang in <body>: duplicate and language versions are no longer tied "
     "together; meta robots and the title may be missed too.",
     "Move the element out of <head> (or at least after every head tag); check the template change that added "
     "it.",
     "View source: every head tag before </head> (parsed DOM, not the raw HTML); next crawl audit has no finding."),
    ("social_tags_in_body", "Canonical", "Open Graph tags in <body>",
     "A body element (usually a language-switcher <div>) sits in <head> after the search tags but before the Open "
     "Graph, Twitter card and often JSON-LD tags, so those land in <body>.",
     "Search is not affected (Google reads JSON-LD anywhere), but link previews on social and chat apps can miss "
     "the title and image; one more include above the element would push canonical and hreflang into <body> too.",
     "Render the element last in <head> (or move it into the page body).",
     "Parsed DOM: og: and twitter: meta inside <head>; next crawl audit has no finding."),
    ("social_image_broken", "Canonical", "Share image does not open",
     "og:image, twitter:image or the JSON-LD image names an address that answers an error, e.g. /images/x.jpg at the "
     "site root while the file is in the post's own folder.",
     "Links shared on LinkedIn, X, Facebook or chat apps show no picture, and Google cannot use the article image.",
     "Let the template write the cover file's real address (the page resource's permalink), not the path as typed.",
     "Open the og:image address of a live post: HTTP 200; next crawl audit has no finding."),
    # --- titles, descriptions, headings ---
    ("title_missing", "Titles & descriptions", "No <title>",
     "The page has no <title>.",
     "Google writes its own title; click rates drop.",
     "Add a unique, descriptive title.",
     "Next crawl audit has no finding."),
    ("title_multiple", "Titles & descriptions", "Multiple <title>",
     "The head contains more than one <title>.",
     "Google picks one or rewrites it.",
     "Emit one title.",
     "Next crawl audit has no finding."),
    ("title_length", "Titles & descriptions", "Title length",
     "The title is outside about 10-70 characters (CJK counts double).",
     "Long titles get cut in results; very short ones say little.",
     "Rewrite to state the task and the format, within the limit.",
     "Next crawl audit has no finding."),
    ("title_keyword_list", "Titles & descriptions", "Keyword-list title",
     "The title is a string of formats, platforms and abbreviations ('DOC PDF PPT Excel Conversion REST APIs: C# "
     ".NET Python Java') rather than a phrase; often a site title set once in the config and used on the home "
     "page of every language.",
     "Search engines treat it as keyword stuffing and often rewrite it; it does not say whose site it is, and "
     "translated home pages show it unchanged.",
     "Write a title that names the site and its topic, within 70 characters, per language (Hugo: title and "
     "languages.<lang>.title).",
     "Next crawl audit has no finding."),
    ("title_duplicate", "Titles & descriptions", "Duplicate titles",
     "Different pages of the same host and language share one title.",
     "Pages compete with each other; Google may pick the wrong one.",
     "Make each title name its page's specific task or format.",
     "Next crawl audit has no finding."),
    ("description_missing", "Titles & descriptions", "No meta description",
     "The page has no meta description.",
     "Google writes its own snippet, often less convincing.",
     "Add a description that says what the page does and why to use it.",
     "Next crawl audit has no finding."),
    ("description_length", "Titles & descriptions", "Meta description length",
     "The description is outside about 50-170 characters (CJK counts double).",
     "Long ones get cut in results; short ones are often replaced by Google.",
     "Rewrite within the limit.",
     "Next crawl audit has no finding."),
    ("description_duplicate", "Titles & descriptions", "Duplicate meta descriptions",
     "Different pages share one meta description.",
     "Snippets look alike; Google often replaces them.",
     "Write a specific description per page or template variant.",
     "Next crawl audit has no finding."),
    ("h1_missing", "Headings", "No H1",
     "The page has no non-empty <h1>.",
     "Weaker topic signal for search engines and screen readers.",
     "Add one H1 that states the page's task.",
     "Next crawl audit has no finding."),
    ("h1_multiple", "Headings", "Multiple H1",
     "The page has more than one <h1>.",
     "Dilutes the main topic signal.",
     "Keep one H1; turn the others into H2.",
     "Next crawl audit has no finding."),
    # --- spelling and wording (text check, LLM) ---
    ("text_typo", "Spelling & wording", "Typos in title, H1 or description",
     "A title, H1 or meta description has a misspelled word or a word typed twice. Found by an LLM "
     "proofreading each page in its own language; every finding quotes the page.",
     "Titles and descriptions are what searchers and AI answers show: typos look careless and cost some "
     "clicks and trust, and a misspelled key word may not match the query.",
     "Correct the text where it is written (page front matter, template or translation file). The finding "
     "lists the wrong and the corrected words per page.",
     "The page shows the corrected text; next text check has no finding."),
    ("text_leftover", "Spelling & wording", "Placeholder text in title or H1",
     "A title, H1 or meta description shows a template key ('CADWatermarkTitle2'), a test word ('test'), or "
     "an untranslated or garbled word that breaks the sentence in its language.",
     "The snippet in search and AI answers tells people nothing, or reads as broken: fewer clicks, less trust.",
     "Fill in the missing text or translation where the key is defined (resource or translation file), and "
     "remove test words.",
     "The page shows finished text; next text check has no finding."),
    ("text_topic_mismatch", "Spelling & wording", "Title or description of another product",
     "The title or meta description names another product or file type than the page itself (often copied "
     "from a sibling page), while the H1 and URL are right.",
     "Search engines and AI answers describe the page as something it is not: wrong queries, fewer clicks "
     "from the right ones.",
     "Write a title and description for the page's own product, matching its H1.",
     "The page's title and description match its H1; next text check has no finding."),
    # --- languages (page HTML) ---
    ("hreflang_missing", "Languages", "No hreflang on page",
     "A page with language versions has no hreflang tags in its HTML.",
     "Google may show the wrong language version to users.",
     "Add <link rel=alternate hreflang> for every language version, plus x-default.",
     "Page source lists all language versions; next crawl audit has no finding."),
    ("hreflang_no_self", "Languages", "hreflang without self-reference",
     "The hreflang list names the other languages but not the page's own.",
     "Google may ignore the whole hreflang set for that page.",
     "Include the page's own language (and en for English pages) in the list.",
     "Page source lists its own URL with its language; next crawl audit has no finding."),
    ("hreflang_invalid", "Languages", "Invalid hreflang codes",
     "hreflang uses codes that are not valid (e.g. en_US).",
     "Google ignores those entries.",
     "Use ISO 639-1 language codes, optional region after a hyphen (en-US), or x-default.",
     "Next crawl audit has no finding."),
    ("hreflang_conflict", "Languages", "hreflang: several URLs per language",
     "The same language code points to different URLs.",
     "Google cannot tell which one to show.",
     "One URL per language code.",
     "Next crawl audit has no finding."),
    ("hreflang_no_xdefault", "Languages", "No x-default hreflang",
     "The hreflang list has no x-default entry.",
     "Users whose language is not listed may get a random version.",
     "Add an x-default entry pointing to the English or language-picker page.",
     "Next crawl audit has no finding."),
    ("html_lang_missing", "Languages", "No <html lang>",
     "<html> has no lang attribute.",
     "Screen readers and search engines must guess the language.",
     "Set <html lang> to the page's language.",
     "Next crawl audit has no finding."),
    ("html_lang_mismatch", "Languages", "<html lang> differs from URL language",
     "The URL says one language but <html lang> says another.",
     "Mixed signals; translations may be treated as duplicates of English.",
     "Set <html lang> from the URL's language.",
     "Next crawl audit has no finding."),
    # --- mobile and accessibility ---
    ("viewport_missing", "Mobile & accessibility", "No viewport meta",
     "The page has no meta viewport.",
     "The page renders zoomed out on phones; Google's mobile checks fail.",
     "Add <meta name=viewport content='width=device-width, initial-scale=1'>.",
     "Next crawl audit has no finding."),
    ("viewport_no_zoom", "Mobile & accessibility", "Viewport blocks zoom",
     "The viewport blocks zooming (user-scalable=no or maximum-scale=1).",
     "Users with low vision cannot zoom; fails WCAG 1.4.4.",
     "Remove user-scalable=no and maximum-scale from the viewport.",
     "Next crawl audit has no finding."),
    # --- speed (perf audit: real users from Chrome, 28 days, 75th percentile, mobile) ---
    ("lcp_poor", "Speed", "LCP poor",
     "For real users, the largest image or text block takes over 4 s to show.",
     "Core Web Vitals fail: a ranking signal, and visitors leave before the tool loads.",
     "Serve the main image/text early: preload it, compress and size images, cut render-blocking CSS/JS, "
     "cache at the CDN. Start with the savings listed in the finding.",
     "PageSpeed Insights shows LCP under 2.5 s for real users (field data updates over 28 days)."),
    ("lcp_needs_work", "Speed", "LCP needs improvement",
     "For real users, the largest image or text block takes 2.5 to 4 s to show.",
     "Core Web Vitals not passed; a small ranking and conversion cost.",
     "Same as above: preload the main element, lighter images, fewer render-blocking files.",
     "PageSpeed Insights shows LCP under 2.5 s for real users."),
    ("inp_poor", "Speed", "INP poor",
     "For real users, a tap or click takes over 500 ms to show a response.",
     "Core Web Vitals fail; the tool feels broken on phones.",
     "Break up long JavaScript tasks, defer third-party scripts, avoid heavy work in click handlers.",
     "PageSpeed Insights shows INP under 200 ms for real users."),
    ("inp_needs_work", "Speed", "INP needs improvement",
     "For real users, a tap or click takes 200 to 500 ms to show a response.",
     "Core Web Vitals not passed; the page feels sluggish.",
     "Trim JavaScript run on interaction; load non-essential scripts later.",
     "PageSpeed Insights shows INP under 200 ms for real users."),
    ("cls_poor", "Speed", "CLS poor",
     "For real users, content moves around noticeably while the page loads (CLS over 0.25).",
     "Core Web Vitals fail; users tap the wrong thing.",
     "Give images, ads, banners and embeds fixed sizes; do not insert content above what is already shown.",
     "PageSpeed Insights shows CLS under 0.1 for real users."),
    ("cls_needs_work", "Speed", "CLS needs improvement",
     "For real users, content moves a little while the page loads (CLS 0.1 to 0.25).",
     "Core Web Vitals not passed.",
     "Reserve space for late-loading elements (width/height, aspect-ratio, min-height).",
     "PageSpeed Insights shows CLS under 0.1 for real users."),
    ("ttfb_poor", "Speed", "TTFB poor",
     "For real users, the first byte of the page arrives after more than 1.8 s.",
     "Every other speed metric starts late; LCP rarely passes with a slow server.",
     "Cache HTML at the CDN, speed up the backend or origin, avoid redirects before the page.",
     "PageSpeed Insights shows TTFB under 0.8 s for real users."),
    ("lab_load_failed", "Speed", "Lighthouse: page fails to load",
     "Google's page test failed twice: the server returned an error, timed out, or sent something that is "
     "not a web page.",
     "If Google's tester cannot load it, Googlebot and users often cannot either; slow or failing pages "
     "drop out of search.",
     "Check the server logs for these URLs (errors, very slow responses) and fix the backend or routing.",
     "The URL loads in a few seconds with HTTP 200; next speed audit has no finding."),
    ("lab_no_paint", "Speed", "Lighthouse: nothing painted",
     "The page loads, but in Google's mobile test nothing appears on screen (twice), usually because all "
     "content waits for JavaScript.",
     "Google renders pages like this test does; a page that paints nothing may be indexed as empty.",
     "Send real content in the HTML (server-side rendering or a static shell with text), and do not hide the "
     "page until scripts finish.",
     "PageSpeed Insights shows a screenshot with content; next speed audit has no finding."),
    ("origin_cwv_poor", "Speed", "Subdomain Core Web Vitals poor",
     "Across all pages of the host, real users see a poor LCP, INP or CLS.",
     "Google uses host-level data for pages with too few visits of their own, so every page carries it.",
     "Fix the shared parts first (layout, fonts, scripts every page loads), then the busiest templates.",
     "PageSpeed Insights origin data shows all three metrics good."),
    ("origin_cwv_needs_work", "Speed", "Subdomain Core Web Vitals need improvement",
     "Across all pages of the host, real users see LCP, INP or CLS in the 'needs improvement' range.",
     "Pages without their own data inherit this assessment.",
     "Fix the shared parts first (layout, fonts, scripts every page loads), then the busiest templates.",
     "PageSpeed Insights origin data shows all three metrics good."),
    # --- AI readiness (AI search and answer engines: ChatGPT, Perplexity, Claude, Google AI Overviews, Copilot) ---
    ("content_needs_js", "AI readiness", "Empty page without JavaScript",
     "The HTML holds almost no text: either scripts add the content in the browser, or the page itself is "
     "nearly empty (e.g. a one-line status note).",
     "AI crawlers (ChatGPT, Claude, Perplexity) do not run JavaScript, so they see an empty page and cannot "
     "quote or cite it. Google renders scripts, but later and not always.",
     "If scripts add the content, send the main text in the HTML (server-side or static rendering, or at least "
     "a shell with the heading, summary and steps). If the page is just short, add a sentence of context or "
     "keep it out of the sitemap.",
     "View the page source (not the inspector): the main text is there; next crawl audit has no finding."),
    ("no_structured_data", "AI readiness", "No structured data (JSON-LD)",
     "The page has no JSON-LD describing what it is (an app, an article, a FAQ) and who publishes it.",
     "Search and answer engines must guess the page's type and publisher; rich results and clear "
     "attribution in AI answers are less likely.",
     "Add JSON-LD in the template: WebApplication or SoftwareApplication for tools, Article for posts, "
     "FAQPage or HowTo where the page has them, plus Organization.",
     "Google's Rich Results Test shows the items; next crawl audit has no finding."),
    ("ai_bot_blocked", "AI readiness", "robots.txt blocks AI crawlers",
     "robots.txt disallows a crawler that AI search and answer engines use to fetch and cite pages "
     "(OAI-SearchBot, ChatGPT-User, PerplexityBot, Claude-SearchBot, Googlebot, Bingbot).",
     "Blocked pages cannot be shown or cited in those AI answers. Blocking training crawlers (GPTBot, "
     "ClaudeBot, CCBot, Google-Extended) is a separate business choice and is not reported here.",
     "Remove the Disallow rules for these crawlers (or add Allow rules for public pages).",
     "Test the URL for each crawler in a robots.txt tester; next AI audit has no finding."),
    ("ai_bot_firewalled", "AI readiness", "Firewall blocks AI crawlers",
     "The site answers normal visitors, but returns an error, a challenge page or much less content when "
     "the request names an AI search crawler.",
     "Same effect as a robots.txt block: the AI engine cannot read or cite the pages, whatever robots.txt says.",
     "Check the CDN/firewall bot rules (e.g. 'block AI bots' toggles) and allow verified AI search crawlers. "
     "A CDN that verifies crawler IP addresses may block only our imitation: confirm in its logs that the "
     "real crawler gets 200.",
     "CDN logs show 200 for the verified crawlers; next AI audit has no finding."),
    ("llms_txt_missing", "AI readiness", "No llms.txt",
     "The host (or product family) has no /llms.txt: a short Markdown file that tells AI assistants what "
     "the site is and links its key pages (llmstxt.org). The URL answers with an error, a redirect or a web page.",
     "A proposed convention, not a standard: some AI tools and agents read it, major engines have not "
     "confirmed using it. Cheap to add, small expected gain.",
     "Publish /llms.txt: '# Site name', a one-paragraph summary, then sections of links to the key pages. "
     "On products, link every family (or give each family its own /<family>/llms.txt).",
     "https://<host>/llms.txt returns plain text with an H1 and links; next AI audit has no finding."),
    ("llms_txt_invalid", "AI readiness", "Invalid llms.txt",
     "/llms.txt is a text file, but empty, without an H1 line or links, or its links lead to pages that fail.",
     "Tools that read llms.txt get nothing usable, or are sent to broken pages.",
     "Fix the file (H1, summary, links to live pages) or regenerate it with the site build; remove it if no "
     "one maintains it.",
     "The URL shows plain text with working links; next AI audit has no finding."),
    # --- internal links and translations (link audit: source repo + live site) ---
    ("link_missing_translation", "Links and translations", "Link to missing translation (404)",
     "A translated post links to /<lang>/<post>/, but that post was never translated into this language, so "
     "the link returns 404. Typical when a translation step adds the language prefix to every internal link.",
     "Readers of the translated post hit a dead end; search engines see broken links and pass no value on.",
     "Add the language prefix only when the target translation exists; otherwise keep the link to the "
     "default-language post. The fix list (link-audit CSV) gives the right URL for every link.",
     "Every listed link returns 200; next link audit has no finding."),
    ("link_damaged", "Links and translations", "Malformed internal link",
     "An internal link was changed on the way into the translation: a double slash, or a slug cut short. The "
     "original post links the full, working URL.",
     "Readers get a 404 and search engines a broken link.",
     "Copy each link from the original post unchanged and only then localize it; compare links before and "
     "after translation in the translation step.",
     "Every listed link returns 200; next link audit has no finding."),
    ("link_wrong_language", "Links and translations", "Link to wrong language",
     "A post links to the post in another language (usually the default language) while the post in the "
     "page's own language exists.",
     "Readers are sent out of their language; the translated posts get fewer internal links and rank lower.",
     "Point the link at the post in the page's language (the fix list gives the URL); make the translation "
     "step localize every internal link whose translation exists.",
     "Next link audit has no finding."),
    ("link_broken", "Links and translations", "Internal link to 404 page",
     "A post links to a page on the same blog that returns 404: a removed or renamed post, an old URL "
     "pattern (e.g. WordPress /category/), or a typo. 'Copied from the original post' means the default-"
     "language post has the same broken link.",
     "Readers hit a dead end; search engines waste crawl budget and pass no value through the link.",
     "Point the link at the current URL of the post (or remove it); add a redirect for old URL patterns that "
     "many posts use. Fix the original post first, then its translations.",
     "Every listed link returns 200; next link audit has no finding."),
    ("link_differs_from_original", "Links and translations", "Translation links another page than the original",
     "A reference link [n] in a translation points at a different page than [n] in the English post, although "
     "that link works (e.g. 'Extract Text from Word' pointing at the JPG-to-text post). Often a hand fix in the "
     "translations that shifted a link, or a translation made before the English post changed.",
     "Readers and crawlers land on an unrelated page; the anchor text and the target disagree.",
     "Point it at the English post's target with the language prefix (the fix list gives it); when many links "
     "differ, retranslate the post instead.",
     "Every listed reference matches the English post; next link audit has no finding."),
    ("link_redirected", "Links and translations", "Internal link to an old URL",
     "A post links to an old URL of the same blog that redirects to the current page (usually through "
     "Redirects.json), e.g. a WordPress date URL. The link works only while the redirect works.",
     "Every click and crawl takes an extra hop; when the redirect file breaks (as on 2 Nov 2026), the link "
     "becomes a 404. A link that turns from 404 into this is not fixed: the post still holds the old URL.",
     "Replace the old URL with the current one (the fix list gives it, in the page's language where that exists).",
     "Every listed link returns 200 without a redirect; next link audit has no finding."),
    ("translation_partial", "Links and translations", "Missing supported languages",
     "The post is translated, but not into every supported language.",
     "Readers in the missing languages get no page; language switchers and hreflang sets are incomplete.",
     "Translate the post into the missing languages (or remove it from the translated set on purpose).",
     "Each listed post exists in every supported language; next link audit has no finding."),
    ("language_unsupported", "Links and translations", "Unsupported language published",
     "The sitemaps list pages in a language the blog does not support, usually only an empty language "
     "homepage without translated posts.",
     "Search engines index thin pages; readers who pick the language find nothing.",
     "Remove the language from the site's language list (and so from the sitemaps), or start supporting it.",
     "The sitemap index no longer lists the language; next link audit has no finding."),
    # --- repo files (repo file check: source repo + a live sample of redirects) ---
    ("redirect_file_invalid", "Repo files", "Redirects.json invalid",
     "Redirects.json does not parse as JSON, usually a missing comma after new lines were added. The finding names "
     "the commit that broke it.",
     "Whatever reads the file cannot load the redirect rules. Old URLs may return 404 for readers and search engines.",
     "Fix or revert the commit, and add a JSON check to CI so an invalid file cannot merge.",
     "The file parses; next repo check has no finding."),
    ("redirect_not_working", "Repo files", "Redirects not working live",
     "Sampled sources from Redirects.json return 404 on the live site instead of redirecting to their target.",
     "Old URLs in backlinks, bookmarks and search results hit a dead end, and the value of those links is lost.",
     "Make the file valid first, then check how the edge function loads it (a parse failure, a failed deploy).",
     "Sampled sources answer with a redirect; next repo check has no finding."),
    ("redirect_key_malformed", "Repo files", "Junk redirect entry",
     "A source that is not a real blog URL: GitHub's {{ revealButtonHref }} gist placeholder, a host in the key, a # "
     "fragment, a query string, a double slash or a non-English slug, an upper-case copy of its own target, or any "
     "entry that sends a URL to the blog's home page (search engines treat that as a soft 404). Real post URLs are "
     "English; a translation only adds its language prefix.",
     "Junk entries do nothing useful (several can never match) and hide the real problem: a bad link somewhere "
     "keeps producing these URLs. A 404 is the right answer for a URL that never existed.",
     "Remove the entry and fix what produced the URL: for the gist placeholder remove `.gist template` from the "
     "page (footer script); for a double slash or a translated slug fix the link or the post's url.",
     "No listed entry remains; next repo check has no finding."),
    ("redirect_self_loop", "Repo files", "Self-redirect",
     "A redirect's target is its own source.",
     "Browsers and crawlers can loop until they give up, on a page that may otherwise work.",
     "Remove the entry, or point it at the right page.",
     "The URL answers without looping; next repo check has no finding."),
    ("redirect_hides_post", "Repo files", "Redirect hides a published post",
     "A Redirects.json source is the URL of a post the blog publishes, often a translation added after the redirect "
     "was written for its then missing page. The redirect is answered first, so the post cannot be opened.",
     "The page is in the sitemap but every visit and crawl is sent elsewhere: the post is lost to search and readers.",
     "Remove the entry (on Ceph the redirect servers pick up the change within minutes, no deploy needed).",
     "The post URL answers 200; next repo check has no item."),
    ("redirect_target_bad", "Repo files", "Bad redirect target",
     "A target that is empty or not a full https URL.",
     "Readers get an extra http redirect hop, or a broken one when the target is empty.",
     "Use the page's full https URL.",
     "Every target starts with https://; next repo check has no finding."),
    ("post_front_matter_broken", "Repo files", "Broken front matter",
     "A post file whose front matter is missing or does not parse, for example a translation wrapped in a code fence.",
     "The title and url are not read as metadata, so the page can publish without them or at the wrong address.",
     "Restore the block at the top of the file (three dashes, YAML, three dashes); check translation output for "
     "stray code fences.",
     "The file parses; next repo check has no finding."),
    ("post_url_relative", "Repo files", "Post url without leading slash",
     "A post's url has no leading /, so Hugo publishes it under the language again: /th/th/cad/post/ instead of "
     "/th/cad/post/.",
     "The expected URL returns 404, so links to the post break, and the page lives at a wrong address.",
     "Add the leading / to the url, and redirect the doubled path to the correct one.",
     "The post is live at the expected URL; next repo check has no finding."),
    ("url_part_unsafe", "Repo files", "Tag, category or post URL that cannot be opened",
     "Hugo keeps '.', '#' and '\\' in slugs: '.NET rewriter SDK' makes /tag/.net-rewriter-sdk/ (the deploy upload "
     "skips dot folders), 'c# ai summarization' makes /tag/c#-ai-summarization/ (the browser cuts at '#'), an escaped "
     "\\\"x\\\" makes /tag/\\x\\/ (browsers turn '\\' into '/').",
     "The tag or category page cannot be opened in any language, and every post listing it links to a 404.",
     "Fix the value in the English post and all its translations in one commit: drop the leading dot or merge into an "
     "existing tag, 'c#' -> 'csharp', remove escaped quotes (scripts/ops/taxonomy_fix.py).",
     "The tag page answers 200 live; next repo check has no finding."),
    ("translation_taxonomy_differs", "Links and translations", "Translation with other tags or category",
     "Tags and categories are never translated, but some translations have translated, partly translated or missing "
     "tags or category, or the key itself translated ('теги:'), which Hugo ignores.",
     "The translation is missing from its category and tag pages, and creates one-post tag and category pages per "
     "language with translated slugs.",
     "Give each translation the English post's tags and categories under the English keys "
     "(scripts/ops/taxonomy_fix.py --keys, --tags, --categories; queued translations are left to retranslation).",
     "Next repo check has no finding."),
    ("translated_url_mismatch", "Links and translations", "Translation under its own URL",
     "A translated post is published at a different URL than the English post plus its language prefix: a "
     "translated slug (/fr/total/créez-…/), another language's prefix (zh-tw/ on a zh-hant post, fa/ on a French "
     "post) or no prefix at all.",
     "Language versions stop matching: links built from the English URL 404, hreflang pairs drift, and a wrong "
     "prefix can put the page in another language's folder or on top of another post.",
     "Set the translation's url to /<lang>/<English url>/ and redirect the old URL to it (the one kind of new "
     "redirect that is wanted). The translation agent should copy the English url and only add the prefix.",
     "The translation is live at /<lang>/<English url>/; the old URL redirects; next repo check has no item."),
    ("title_untranslated", "Links and translations", "English title on a translated page",
     "A translated page's <title> is the English page's, word for word; often a site-wide title set once in the "
     "config instead of per language (home pages, listings).",
     "Search results in that language show an English title; Google may pick another page or rewrite the title.",
     "Set the title per language (Hugo: languages.<lang>.title, or the page's front matter).",
     "Each language page has its own title; next crawl audit has no finding."),
    ("description_untranslated", "Links and translations", "English description on a translated page",
     "A translated page's meta description is the English page's, word for word (often params.description set "
     "once for all languages).",
     "Results in that language show an English snippet or one Google writes itself.",
     "Set the description per language (Hugo: languages.<lang>.params.description, or front matter).",
     "Each language page has its own description; next crawl audit has no finding."),
    ("post_text_untranslated", "Links and translations", "Translation keeps English text (repo)",
     "A translated post file's seoTitle, title or description is the English file's value, word for word; read "
     "from every file, not a sample.",
     "That language's search result shows an English title or snippet.",
     "Translate the value (the translation agent should translate every front-matter text field).",
     "The values differ from the English ones; next repo check has no item."),
    ("post_title_length", "Titles & descriptions", "Post title out of range (repo)",
     "A post file's search title (seoTitle, else title) is under 10 or over 70 characters wide; counted on every post "
     "file, not a sample of pages.",
     "Google cuts long titles in results and may rewrite them; short ones say too little.",
     "Rewrite the value in the post's front matter (scripts/ops/front_matter_set.py lists and sets them).",
     "front_matter_set.py --scan shows 0; next repo check has no item."),
    ("post_description_length", "Titles & descriptions", "Post description out of range (repo)",
     "A post file's description (description, else summary) is under 50 or over 170 characters wide.",
     "Long descriptions are cut in results; short ones are often replaced by text Google picks itself.",
     "Rewrite the value in the post's front matter.",
     "front_matter_set.py --scan shows 0; next repo check has no item."),
    ("post_url_duplicate", "Site structure", "Two posts on one URL",
     "Post files of two different folders set the same URL (in one or more languages); Hugo writes only one of them, "
     "and which one can change between languages and builds. Counted on every post file.",
     "One article is never published, and the page under that URL can swap content between deploys, which search "
     "engines see as an unstable page; two posts on one topic also compete with each other.",
     "Keep one post: delete the other folder, or give it its own url (and a redirect if it was ever live).",
     "Each URL belongs to one post folder; next repo check has no item."),
    ("post_body_h1", "Headings", "H1 heading in the post body",
     "The post body has a '# ' heading (or an <h1> tag) outside code, so the page shows two H1s: the title the "
     "theme renders and this one. Often the title repeated, then copied into every translation.",
     "A second H1 blurs the page's main topic for search engines and screen readers.",
     "Remove the line when it repeats the title, else make it ##; fix the English file first, translations follow.",
     "The page has one H1; next repo check has no item."),
    ("post_shortcode_as_text", "Repo files", "Shortcode shown as text",
     "A post writes a shortcode as {{ gist … }} or {{&lt; figure … &gt;}} instead of {{< … >}}, so Hugo prints it as "
     "text: no cover image, no code example, no banner. Seen after an optimizer escaped < and > and a hand fix "
     "dropped them.",
     "Readers see template code instead of the image or the code sample; the post looks broken and loses its examples.",
     "Write it {{< name … >}} again (the version before the edit in git history is the safest source); fix the "
     "English file before it is translated.",
     "The live page shows the image or code; next repo check has no item."),
    ("post_shortcode_param_broken", "Repo files", "Shortcode parameter broken",
     "A shortcode's parameters cannot be read as written: a plain \" inside a quoted value (e.g. the Hebrew "
     "abbreviation for email inside alt=\"…\") ends the value early, or a parameter name was translated "
     "(caption= written in Hebrew), which the theme never reads.",
     "A quote in a value can stop the whole site build, so no deploy goes out; a translated name drops the caption "
     "or alt text.",
     "Write the quote as the language's own mark (gershayim ״, “ ”, « ») or &quot;; restore the English parameter "
     "names from the English post.",
     "Hugo builds; next repo check has no item."),
    ("translation_text_garbled", "Links and translations","Translated title or description is not a translation",
     "A translation's title, seoTitle or description is an LLM answer (\"You can follow these steps …: 1. …\", code), "
     "runs into repeated or zero-width characters, or is many times longer than the English value.",
     "That text becomes the page title and search snippet in that language: the page looks broken and ranks for "
     "nothing useful.",
     "Queue the post for retranslation in the translation sheet; a hand patch of one field leaves the rest of that "
     "output unchecked.",
     "Next repo check has no item for the file."),
    ("code_fence_misplaced", "Repo files", "Code fence that shifts the code blocks",
     "A bare ``` right after a closing fence (the post generator writes one before <!--[CODE_SNIPPET_END]-->), or text "
     "glued to a closing fence (```.NET SDK example), which Markdown does not accept as a closing fence.",
     "Every code block after it shifts: explanations show inside code blocks (with the snippet marker as visible "
     "text) and code shows as text; the translator copies the fences exactly into every language.",
     "Remove the stray fence / put the text on its own line, in the English post and all current translations in one "
     "commit; translations whose code blocks differ otherwise go to retranslation. Report the generator bug.",
     "Fences balance and the page shows text as text; next repo check has no item."),
    ("post_merge_conflict", "Repo files", "Git conflict markers in a post",
     "A commit left an unresolved merge or stash conflict (<<<<<<< Updated upstream … ======= … >>>>>>> Stashed changes).",
     "The markers show as text on the page, and one side of the conflict is usually missing (a code line, a fence).",
     "Resolve each conflict, keeping the side that matches the English post; find the tool or person that commits "
     "without resolving.",
     "Next repo check has no item."),
    ("post_seo_title_copied", "Spelling & wording", "Search title copied from another post",
     "Several posts carry the same seoTitle: the post it was written for, and copies (newsletters titled as an SDK "
     "release, a Python merge post titled 'Sign PDF with Stamp … Node.js').",
     "The search result shows another article's title: wrong clicks, and the pages compete for one query.",
     "Remove the copied seoTitle in the English post and all its current translations (one commit); the theme then "
     "uses the page's own title. Or write a seoTitle for the post.",
     "Next repo check has no item; live <title> matches the post."),
    ("post_secret_literal", "Repo files", "API key or secret in a post",
     "A real client id or secret is written out: in a cURL example, or in gist code that older translations inlined "
     "into the page (variable names vary: client_secret, ClientSecret, clientSecret1 ...).",
     "Anyone can use the account's API quota; search engines index the value.",
     "Replace with YOUR_CLIENT_ID / YOUR_CLIENT_SECRET in the English post and all current translations; have the key "
     "rotated, and the embedded gists edited by their owner (the blog repo cannot change them).",
     "Next repo check has no item; the old key no longer works."),
    ("link_split_remainder", "Links and translations", "Rest of a split URL after a link",
     "An older translation run split a URL: the link kept the start (…-using-rest) and the rest landed after the "
     "sentence as text (' -API/)', ' -python/)', sometimes translated: ' -파이썬/)').",
     "The link 404s (link_damaged) and readers see stray characters after the sentence.",
     "Complete the link's URL (link check 'fix'), then remove the remainder text; check the whole line.",
     "Next repo check has no item."),
    ("post_body_cut_off", "Repo files", "Post text cut off",
     "The English post ends mid-sentence or inside an unclosed code block: an edit (seen: the Blog Optimization "
     "Agent) cut the rest of the file, often sections, the conclusion and link definitions.",
     "Readers lose part of the article and its examples; a retranslation copies the cut text into every language.",
     "Restore the rest from the last version before the cut (git log of the file, compare line counts); keep the "
     "current text up to the cut; check that every [n] reference is defined.",
     "The post ends properly and has the sections of its healthy version; next repo check has no item."),
    ("post_raw_html_dropped", "Repo files", "HTML tag in the text not shown",
     "The text writes an HTML tag in bold, **<input>**, outside backticks. Hugo's Markdown renderer drops raw HTML, "
     "so the page shows an empty bold: 'add an element of type file'.",
     "The sentence loses the word it is about; readers cannot follow the instructions.",
     "Write the tag in backticks: **`<input>`**.",
     "The live page shows the tag; next repo check has no item."),
    ("post_cover_lost", "Repo files", "Translation without cover image",
     "The English post has a cover image, the translation has none: its front matter writes cover: with image, alt "
     "and caption not indented under it (or with a translated key such as capa:, キャプション:), so cover is empty.",
     "The translated page shows no cover image and shares without a picture; it looks unfinished next to the English "
     "page.",
     "Indent image, alt, caption (and hidden) under cover: as in the English file and rename translated keys back to "
     "English; image is the English value, alt and caption stay translated.",
     "The live translated page shows the cover image; next repo check has no item."),
    ("post_cover_file_missing", "Repo files", "Cover image file missing",
     "cover.image names a file that is not in the post's folder: never uploaded, renamed, or a wrong name in the "
     "translations.",
     "The page shows a broken image at the top, and shared links have no picture.",
     "Upload the file, or use the name of the file that exists (translations: the English post's image).",
     "The live page shows the cover; next repo check has no item."),
    ("post_faq_damaged", "Repo files", "Damaged FAQ or steps data",
     "The faqs or steps block in the front matter lost its structure: questions outside the list, a missing answer, "
     "\\\" in the values, or fewer entries than the English post.",
     "The data cannot be used for FAQ or how-to output, and the translation says less than the English post.",
     "Write the block as in the English file: one - q: / a: pair per question, one line per step, values in \"…\".",
     "The translation has as many entries as the English post; next repo check has no item."),
    ("post_tag_untidy", "Repo files", "Double, empty or unclear tag",
     "A post lists the same tag twice, has an empty tag, or a tag holds a symbol that Hugo drops or keeps in the "
     "address: C++ becomes /tag/c-/, PDF/A becomes the folder /pdf/a/, .NET stays /tag/x-.net/.",
     "Tag addresses lose their meaning (C++ and C look the same) and the post shows the same tag link twice.",
     "Write plain words: csharp, dotnet, nodejs, cpp, PDF-A (scripts/ops/tag_names.py), English post and translations "
     "in one commit.",
     "The tag links on the live post are readable and open; next repo check has no item."),
    ("post_front_matter_key_twice", "Repo files", "Front-matter key written twice",
     "The same key (description:, faqs:, categories: …) is there twice in one file. The parser keeps the last one "
     "without a warning.",
     "An edit of the first line changes nothing, so a fix seems done but the page keeps the old text.",
     "Keep the right line and delete the other.",
     "Each key once in the file; next repo check has no item."),
    ("post_link_text_replaced", "Repo files", "Link text replaced by code or an answer",
     "In a contents or Related list, a link's text runs over many lines and holds code or headings: the translation "
     "model took the title for a question and answered it, often with invented code and a fence that is never closed.",
     "The list shows unrelated code, and every code block after it renders as text and text as code.",
     "Write the link as one line: the heading's text for #id links, the linked post's title for others.",
     "The live list shows one-line links and the code blocks match the English post; next repo check has no item."),
    ("post_heading_id_broken", "Repo files", "Heading id miswritten",
     "A heading ends with {(#id)}, { #id} or similar instead of {#id}.",
     "The braces show as text in the heading, and the contents link to it jumps nowhere.",
     "Write {#id} after the heading text, the same id as in the English post.",
     "The heading shows no braces and its contents link jumps to it; next repo check has no item."),
    ("translation_mixed_script", "Links and translations", "Words of another script in a translation",
     "A translated title, search title, description or text holds a word in a script its language does not use, e.g. "
     "Chinese in a Thai title or Greek in a Georgian sentence. Latin product names and code are fine.",
     "Readers see a word they cannot read in the search result, and the page looks machine-made.",
     "Translate the word into the page's language.",
     "The value holds only the language's own script and Latin names; next repo check has no item."),
    ("post_front_matter_escaped", "Repo files", "Front-matter value wrapped in \\\"…\\\"",
     "A value is written title: \\\"…\\\" instead of title: \"…\". YAML reads it as a plain string that starts with a "
     "backslash, so the page title, description or image caption shows \\\"…\\\".",
     "Search results and social cards show the backslashes and quotes around the title.",
     "Write the value in normal double quotes; fix every key of the file in one go.",
     "The live <title> has no backslash; next repo check has no item."),
    ("post_front_matter_markup", "Repo files", "Markdown in title or description",
     "A post's title, seoTitle, description or summary carries Markdown such as **bold**, `code` or [text](url). "
     "Front matter is plain text: Hugo puts it into the meta description, Open Graph, JSON-LD and RSS as it is.",
     "Search results, social cards and AI answers can show the literal ** or brackets; the snippet looks broken.",
     "Remove the markup from the value. Fix English and its translations in one commit so no translation is "
     "queued for retranslation for a cosmetic change.",
     "The live meta description has no markup; next repo check has no item."),
    ("post_outside_main_sections", "Site structure", "Post outside the home page's sections",
     "The post folder is not under a section listed in params.mainSections, so the theme never lists it on the home "
     "page or its pagination.",
     "The post gets no internal links from the home page; crawlers and readers find it only through the sitemap or "
     "a tag.",
     "Move the post folder under a listed section (its url front matter keeps the URL), or add the section.",
     "The home page lists the post; next repo check has no item."),
    ("translation_stale", "Links and translations", "Stale translation",
     "The English title or description changed after the translation's last commit, so the translation still shows "
     "the old wording.",
     "Language versions describe different things; search results in that language show an outdated title.",
     "Re-translate the title and description (and the body if it changed) from the English file.",
     "The translation's commit is newer than the English change; next repo check has no item."),
    ("section_index_untranslated", "Links and translations", "Section page in English only",
     "A section has _index.md but not _index.<lang>.md for a language that has posts there; Hugo builds that "
     "language's section page itself, unlinked to the English one, with an auto-made title.",
     "Those section pages have no hreflang pairs and no x-default, and their titles can be wrong "
     "(\"Conholdate.Clouds\").",
     "Add _index.<lang>.md with a translated title for each language.",
     "The section page carries hreflang for every language; next repo check has no item."),
    ("language_name_wrong", "Links and translations", "Wrong language name in the menu",
     "config.yml gives a language a languageName that is not its own name (日本 \"Japan\", 한국인 \"a Korean person\", "
     "an English name).",
     "Readers looking for their language in the switcher do not find it; it looks machine-made.",
     "Set languageName to the language's own name (日本語, 한국어, 繁體中文, Bahasa Indonesia).",
     "The switcher shows the native names; next repo check has no item."),
    ("rtl_direction_missing", "Links and translations", "Right-to-left language rendered left to right",
     "Arabic, Persian, Hebrew or another RTL language has no languageDirection: rtl, so pages say dir=auto or ltr.",
     "Text, lists and code mix directions; pages are hard to read for those readers.",
     "Set languageDirection: rtl for the language in config.yml; check the theme's RTL styles on one page.",
     "<html dir=rtl> on those pages; next repo check has no item."),
    ("llms_txt_outdated", "AI readiness", "llms.txt misses the newest posts",
     "llms.txt lists N posts, but some of the newest N English posts are not in it: the file was written by hand and "
     "not updated when posts were added.",
     "AI assistants that read llms.txt do not see the newest articles.",
     "Build llms.txt from the content on every deploy (Hugo output format + layouts/index.llms.txt; pilot "
     "blog.conholdate.cloud, 12 Nov 2026) instead of a static file.",
     "The live llms.txt lists the post; next repo check has no item."),
    ("llms_txt_charset", "AI readiness", "llms.txt without charset=utf-8",
     "llms.txt holds non-ASCII text (language names, translated titles) but is served as text/plain without a "
     "charset, so browsers guess the encoding and garble it.",
     "People checking the file see broken characters; tools that do not assume UTF-8 misread it.",
     "Serve .txt files as text/plain; charset=utf-8 (Hugo deploy: deployment.matchers with contentType).",
     "curl -I shows charset=utf-8; next repo check has no item."),
    ("menu_id_invalid", "Links and translations", "Company menu bar missing in a language",
     "The language's menu id in params.dynamicmenuid has more than two parts (conholdatecloud-zh-hant); the menu "
     "script splits it on \"-\", expects venture-language and draws nothing.",
     "Pages in that language have no company bar: no links to the products, websites and about pages, and the "
     "language switcher that sits in the bar is gone.",
     "Use the two-part id the menu service has: for Traditional Chinese <venture>-zht.",
     "The bar shows on a page of that language; next repo check has no item."),
    ("menu_id_missing", "Links and translations", "English company menu on translated pages",
     "A language has no entry in params.dynamicmenuid, so the theme falls back to the English menu.",
     "The company bar is in English on that language's pages.",
     "Add <languageCode>: <venture>-<language> (check the menu service has that language).",
     "The bar is in the page's language; next repo check has no item."),
    ("menu_id_wrong_script", "Links and translations", "Simplified Chinese menu on Traditional Chinese pages",
     "zh-hant (or zh-tw) pages use the <venture>-zh menu although a Traditional Chinese one (<venture>-zht) exists.",
     "Readers of Traditional Chinese get the bar in Simplified characters.",
     "Set the id to <venture>-zht.",
     "The bar shows Traditional characters (首頁, 網站, 關於); next repo check has no item."),
    ("category_page_unused", "Site structure", "Unused category page",
     "content/categories/<name>/_index.md exists for a category no post uses.",
     "An empty listing page in the site (and often the sitemap).",
     "Delete the file, or use the category.",
     "The category URL is gone from the build; next repo check has no item."),
    ("link_date_url", "Links and translations", "Internal link to a dated URL",
     "A post links an old WordPress address such as /2021/06/09/<slug>/ instead of the post's current URL.",
     "The link works only while Redirects.json or an alias redirects it; once old redirects are removed it is a 404. "
     "Until then every click and crawl passes a redirect.",
     "Replace the link with the post's current URL (the item's fix column; same slug), in the English post and its "
     "translations (scripts/ops/link_fix.py).",
     "No dated link left in content/; next repo check has no item."),
    ("post_url_dated", "Repo files", "Post under a dated URL",
     "A post's own url is an old WordPress address (/2015/09/01/<slug>/), unlike every other post.",
     "The address carries a date instead of the section and topic; it is the old pattern Shoaib Khan wants gone.",
     "Set url: /<section>/<english-slug>/ in the post and its translations; add no redirect when the old address "
     "gets no search clicks and nothing links it.",
     "The post is live at the new URL; next repo check has no item."),
    ("link_no_trailing_slash", "Links and translations", "Internal link without trailing slash",
     "A post links /<section>/<slug> without the final /, while Hugo publishes /<section>/<slug>/.",
     "Every click and crawl of the link passes a redirect (302 on S3) before the page loads.",
     "Add the / to the link (the item's fix column).",
     "No slash-less internal link left; next repo check has no item."),
    ("post_url_no_trailing_slash", "Repo files", "Post url without trailing slash",
     "A post's url is written without the final / (url: /3d/glb-to-fbx-in-csharp). Hugo still publishes /…/.",
     "Small: the page works, but the written address is copied into links and answers a redirect.",
     "Add the / at the end of url: (English post and translations in one commit).",
     "Every url: ends with /; next repo check has no item."),
    ("post_url_not_english", "Repo files", "English post with non-English URL characters",
     "An English post's url holds characters such as –, ®, ’ or Japanese text. Posts written in Japanese or Chinese "
     "may keep a URL in their language (Shoaib Khan, 4 Dec 2026).",
     "The URL is percent-encoded in links and search results (/what%E2%80%99s-new-…), is hard to type and is easy to "
     "copy wrongly.",
     "Remove the characters (– -> -, ® and ’ dropped); give a new English slug where the URL is in another language.",
     "The url holds only a-z, 0-9, '-', '.' and '/'; next repo check has no item."),
    ("post_line_endings_cr", "Repo files", "Post shown as one paragraph (CR line endings)",
     "The post file uses bare CR characters as line breaks (old Mac style). Hugo reads the whole file as one line.",
     "Headings, tables, lists and paragraphs run together on the live page, although the text itself is complete.",
     "Convert the file's line endings to LF; the text stays the same. No retranslation needed.",
     "The page shows the English post's headings and tables; next repo check has no item."),
    ("slash_redirect_temporary", "Crawl & indexing", "No-slash URL without a 301",
     "A URL without its trailing slash does not answer a permanent redirect to the slash form: it answers a temporary "
     "one (302/307, S3 website hosting) or serves the page itself with 200 (Ceph storage).",
     "Small: the same page answers at two URLs or behind a redirect marked temporary; the canonical usually settles it "
     "for Google, but a permanent redirect states it and saves crawl visits.",
     "Answer 301 to the slash form at the server or CDN (nginx, a BunnyCDN edge rule or a CloudFront function).",
     "curl -I on a URL without the slash shows 301; next repo check has no item."),
    ("section_lists_home_posts", "Site structure", "Section page repeats the home list",
     "The blog has one main section, so its section page (e.g. /conholdate.total/) lists exactly the posts the home "
     "page lists, in every language, and both are indexable.",
     "Two indexable pages with the same list compete for the same searches, and crawlers spend visits on a copy.",
     "Hugo head.html: noindex, follow when the page is the only main section; leave it out of the sitemap template.",
     "The section page answers noindex, follow; the next structure step has no finding."),
    ("tag_pages_thin", "Site structure", "Thin tag pages",
     "Most tags hold one post, and every tag is a page in every language, so tag pages outnumber posts many times "
     "over while earning almost no search clicks.",
     "Crawlers spend their visits on near-empty listing pages instead of posts, and thin pages weigh on how the "
     "site is judged as a whole.",
     "Cut each post's tags to a short whitelist (product, platform, format); give weak tag pages noindex, follow and "
     "take them out of the sitemap; keep tag pages that earn clicks.",
     "Single-post tags at most 20%; the next structure step has no finding."),
    ("sitemap_lists_tag_pages", "Site structure", "Sitemap lists tag pages",
     "The sitemaps list tag pages next to the posts.",
     "A sitemap says 'index these': tag pages crowd out the posts in crawling, and a tag page that robots.txt blocks "
     "or marks noindex sends Google a mixed signal.",
     "Leave tag pages out of the sitemaps (Hugo: a sitemap template or a taxonomy setting that skips them).",
     "The sitemaps list no /tag/ URL; the next structure step has no finding."),
    ("taxonomy_feeds_built", "Site structure", "Tag feeds built",
     "Hugo builds an RSS feed (index.xml, with full post text) for every tag and category in every language and "
     "links it from each tag page: tens of thousands of feeds nobody subscribes to.",
     "Crawlers fetch duplicate feeds instead of posts, and old feed URLs (translated or escaped tag names) keep "
     "being requested long after the tags are gone.",
     "config.yml outputs: taxonomy: [HTML] and term: [HTML]; keep the home and section feeds. Check that the deploy "
     "deletes the old files (hugo deploy --maxDeletes -1).",
     "A tag's /index.xml answers 404; the next structure step has no finding."),
    ("url_junk_served", "Site structure", "Junk URL answers 200",
     "Search Console knows URLs that should not exist (translated or escaped tag names from old translations, "
     "template placeholders, double slashes, dropped tag feeds), and they still answer 200.",
     "Junk pages get crawled and indexed beside the real ones, split signals and show broken titles in results.",
     "Remove what builds them (the tag value, the template, the output format) so they answer 404; no redirect "
     "entries for junk URLs (rule RED-1) unless one earned real links.",
     "Each listed URL answers 404 (or 301 to the right page); the next structure step has no finding."),
]

# Severity per check, as the auditors assign it (checks only discovery's run.py names inline are listed here).
_DISCOVERY_ONLY = {
    "robots_unreachable": "broken", "robots_missing": "improvable", "robots_html": "incorrect",
    "robots_no_sitemap": "improvable", "host_no_sitemap": "not_optimized", "section_no_sitemap": "broken",
    "hreflang_none": "not_optimized", "hreflang_partial": "incorrect", "cross_sitemap_dups": "not_optimized",
    "canonical_broken": "broken",
}


def _severities() -> dict[str, str]:
    from core.audit.ai import CHECKS as AI_CHECKS
    from core.audit.crawl import CHECKS
    from core.audit.links import CHECKS as LINK_CHECKS
    from core.audit.perf import CHECKS as PERF_CHECKS
    from core.audit.repo import CHECKS as REPO_CHECKS
    from core.audit.text import CHECKS as TEXT_CHECKS
    from core.discovery.run import SITEMAP_CHECKS

    out = dict(_DISCOVERY_ONLY)
    out.update({k: v[1] for k, v in SITEMAP_CHECKS.items()})
    out["sitemap_redirected"] = out.pop("redirected")  # discovery's sitemap-file redirect
    out.update({k: v[1] for k, v in CHECKS.items()})
    out.update({k: v[1] for k, v in PERF_CHECKS.items()})
    out.update({k: v[1] for k, v in AI_CHECKS.items()})
    out.update({k: v[1] for k, v in TEXT_CHECKS.items()})
    out.update({k: v[1] for k, v in LINK_CHECKS.items()})
    out.update({k: v[1] for k, v in REPO_CHECKS.items()})
    from core.audit.structure import CHECKS as STRUCTURE_CHECKS
    out.update({k: v[1] for k, v in STRUCTURE_CHECKS.items()})
    return out


_SEVERITY = _severities()
GUIDE: dict[str, dict] = {
    key: {"area": area, "name": name, "means": means, "impact": impact, "fix": fix, "verify": verify,
          "severity": _SEVERITY[key]}
    for key, area, name, means, impact, fix, verify in _ROWS
}
AREAS = list(dict.fromkeys(row[1] for row in _ROWS))

# Terms in check names that not every reader knows (SK, 2026-10-27: names are short and technical, every term is
# explained in place). The reports mark them and show the definition on hover or tap; the method page lists them.
TERMS: dict[str, str] = {
    "Core Web Vitals": "Google's page experience metrics from real Chrome users: LCP, INP and CLS (75th percentile, 28 days).",
    "LCP": "Largest Contentful Paint: time until the main content is visible. Good ≤ 2.5 s, poor > 4 s.",
    "INP": "Interaction to Next Paint: delay between a click or key press and the screen updating. Good ≤ 200 ms, poor > 500 ms.",
    "CLS": "Cumulative Layout Shift: how much the layout jumps while loading. Good ≤ 0.1, poor > 0.25.",
    "TTFB": "Time to First Byte: how long the server takes to start answering. Good ≤ 0.8 s, poor > 1.8 s.",
    "Lighthouse": "Google's lab test that loads a page once in a simulated phone; its score varies between runs.",
    "hreflang": "Tags linking the language versions of a page, so search shows each user the right one.",
    "x-default": "The hreflang fallback for users whose language has no version.",
    "canonical": "The URL a page declares as its preferred address; search engines index that URL.",
    "noindex": "A meta tag or header asking search engines to keep a page out of results.",
    "H1": "The page's main heading.",
    "JSON-LD": "Structured data in a script tag: machine-readable facts for search and answer engines.",
    "lastmod": "The last-modified date of a URL in a sitemap; crawlers use it to decide what to re-fetch.",
    "Soft 404": "An error or empty page that answers HTTP 200 instead of 404.",
    "llms.txt": "A Markdown file at /llms.txt describing a site for AI assistants; a proposal (llmstxt.org), not a standard.",
    "Meta refresh": "A redirect done by a meta tag in the page instead of an HTTP 301/302.",
    "viewport": "The meta tag that makes a page fit phone screens.",
    "4xx/5xx": "HTTP error codes: 4xx = client errors such as 404 not found, 5xx = server errors.",
}
_TERM_RE = re.compile(r"(?<![\w-])(" + "|".join(re.escape(k) for k in sorted(TERMS, key=len, reverse=True)) + r")(s?)(?![\w-])",
                      re.IGNORECASE)
_TERM_KEY = {k.lower(): k for k in TERMS}


def mark_terms(escaped: str) -> str:
    """HTML-escaped text with each known term wrapped in <abbr title=definition> (static pages)."""
    return _TERM_RE.sub(lambda m: f'<abbr class="term" title="{html.escape(TERMS[_TERM_KEY[m.group(1).lower()]])}">'
                                  f"{m.group(1)}{m.group(2)}</abbr>", escaped)


def guide_key(check: str | None, source: str | None) -> str | None:
    """The guide row for a finding's check; discovery's 'redirected' is about the sitemap file itself."""
    if not check:
        return None
    if check == "redirected" and source == "discovery":
        return "sitemap_redirected"
    return check if check in GUIDE else None
