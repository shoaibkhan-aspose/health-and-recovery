"""Repo file check: what is malformed and committed in a blog's source repo (SK, 2026-11-03, after a blog's
Redirects.json was found invalid), and whether its redirects work on the live site.

- Exact, every one is an item in the ledger (core/items.py), so fixes count one by one: an invalid Redirects.json
  (with the commit that broke it), redirect keys that cannot match a request, self-redirects, bad targets, post
  files whose front matter does not parse, post urls without a leading slash (Hugo publishes them under a doubled
  language).
- Exact, added 2026-11-12 from what the blog.conholdate.cloud session found by hand (the crawl only samples pages):
  search title and description length on every post file, posts outside `params.mainSections` (never on the home
  page), translations older than the English title or description (stale), sections whose `_index.md` exists in
  English only (Hugo builds unlinked stand-ins for the other languages), wrong `languageName` values, right-to-left
  languages without `languageDirection: rtl`, category pages no post uses, and URLs without the trailing slash
  that forward with a temporary (302/307) redirect.
- Sampled, finding level only: redirect_not_working, a live test of well-formed redirect sources. One 404 without a
  redirect is a failure; anything else (a working redirect, a real page at that URL, an error) is not.

Only commit id, date and message are recorded, never the author. Read-only.
"""

from __future__ import annotations

import json
import random
import re
import subprocess
import time
from collections import Counter
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

import yaml

from core.audit.keep_terms import looks_untranslated
from core.findings import FindingIds, make_finding

AUDITOR = "repo-audit"
REDIRECTS = "Redirects.json"
LIVE_SAMPLE = 40
MAX_LOCATIONS = 40  # per finding; the run report keeps every issue
MAX_HISTORY = 30  # Redirects.json commits walked back to find the one that broke it
_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
_PAIR = re.compile(r'^\s*"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"')
_FM = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)
_NAME = re.compile(r"^index(?:\.[A-Za-z]{2,3}(?:-[A-Za-z]+)?)?\.md$")
_NON_ASCII = re.compile(r"[^\x00-\x7f]")
_TEXT_KEYS = re.compile(r"^(seoTitle|title|description|summary):")
TEMPLATES = {"llms_txt_outdated": "host", "llms_txt_charset": "host", "menu_id_invalid": "config",
             "menu_id_missing": "config",
             "menu_id_wrong_script": "config",
             "language_name_wrong": "config", "rtl_direction_missing": "config", "slash_redirect_temporary": "host",
             "section_index_untranslated": "listing", "category_page_unused": "listing"}
STALE_SIMILARITY = 0.75  # below this the English title or description counts as rewritten, not trimmed
RTL = {"ar", "fa", "he", "ur", "ps", "yi"}
# Native language names accepted in a language menu (casefolded); a code not listed here is not checked.
NATIVE_NAMES = {
    "en": ["english"], "ar": ["العربية", "عربي"], "bg": ["български"], "cs": ["čeština"], "da": ["dansk"],
    "de": ["deutsch"], "el": ["ελληνικά"], "es": ["español"], "fa": ["فارسی"], "fi": ["suomi"],
    "fr": ["français"], "he": ["עברית"], "hi": ["हिन्दी", "हिंदी"], "hu": ["magyar"], "id": ["bahasa indonesia"],
    "it": ["italiano"], "ja": ["日本語"], "ko": ["한국어"], "ms": ["bahasa melayu"], "nl": ["nederlands"],
    "no": ["norsk"], "pl": ["polski"], "pt": ["português"], "ro": ["română"], "ru": ["русский"],
    "sk": ["slovenčina"], "sv": ["svenska"], "th": ["ไทย"], "tr": ["türkçe"], "uk": ["українська"],
    "vi": ["tiếng việt"], "zh": ["中文", "简体中文", "中文(简体)", "中文（简体）"],
    "zh-hant": ["繁體中文", "正體中文", "中文(繁體)", "中文（繁體）"], "zh-tw": ["繁體中文", "正體中文"],
}

# check -> (dimension, type, title, expected, fix_tier, effort)
CHECKS = {
    "redirect_file_invalid": ("crawl", "broken", "Redirects.json is not valid JSON",
                              "Redirects.json parses as JSON, checked before every merge", 1, "S"),
    "redirect_not_working": ("crawl", "broken", "Redirects in Redirects.json do not work on the live site",
                             "Every well-formed source answers with a redirect to its target", 3, "M"),
    # Internal name kept (finding keys and ledger items stay); since 2026-11-11 it covers every junk entry (SK's rule:
    # no redirect for junk URLs; every post URL is English, translations only add a language prefix).
    "redirect_key_malformed": ("crawl", "improvable", "Junk entries in Redirects.json",
                               "Every source is a real blog URL: an English path starting with /, without a host, "
                               "# fragment, query string, {{ placeholder }}, double slash or non-English slug, "
                               "not a redirect to the home page or an upper-case copy of its target", 1, "S"),
    "redirect_self_loop": ("crawl", "incorrect", "Redirects that point at themselves",
                           "A redirect's target differs from its source", 1, "S"),
    "redirect_target_bad": ("crawl", "improvable", "Redirect targets that are empty or not https",
                            "Every target is a full https URL", 1, "S"),
    # found by the hosting check on a .cloud blog, 11 Dec 2026: 8 keys sent existing translations (in the sitemap)
    # to the English post, so those pages could not be opened
    "redirect_hides_post": ("crawl", "broken", "Redirects that hide a published post",
                            "No Redirects.json source is the URL of a post the blog publishes (the redirect wins, the "
                            "post cannot be opened)", 1, "S"),
    "post_front_matter_broken": ("crawl", "broken", "Post files whose front matter does not parse",
                                 "Every post file starts with a valid front matter block", 1, "S"),
    "post_url_relative": ("crawl", "incorrect", "Post urls without a leading slash",
                          "A post's url starts with /", 1, "S"),
    # found by hand on blog.conholdate.com, 16 Nov 2026: two posts on one URL, Hugo publishes only one of them
    "post_url_duplicate": ("crawl", "broken", "Two posts published under the same URL",
                           "Every post folder has its own URL in every language", 1, "S"),
    # found on blog.conholdate.com, 13-16 Nov 2026: a '# Title' line under the title the theme already renders as H1
    "post_body_h1": ("onpage", "improvable", "Post bodies with their own H1 heading",
                     "A post body starts its headings at ## (the theme renders the title as the only H1)", 1, "S"),
    # found on blog.conholdate.com, 17 Nov 2026: an optimizer escaped {{< >}} to {{&lt; &gt;}}, a hand fix then dropped
    # the brackets; the pages showed '{{ gist … }}' as text, no images and no code examples
    "post_shortcode_as_text": ("onpage", "broken", "Shortcodes shown as text instead of images or code",
                               "Every shortcode is written {{< name … >}} (or {{% … %}}), never {{ name … }} or "
                               "{{&lt; … &gt;}}", 1, "S"),
    # found on blog.conholdate.com, 18 Nov 2026: '**' in descriptions, shown as is in the meta description, Open Graph,
    # JSON-LD and RSS (front matter is plain text; Hugo renders no Markdown there)
    "post_front_matter_markup": ("onpage", "improvable", "Markdown in post titles or descriptions",
                                 "title, seoTitle, description and summary are plain text: no **, __, ` or [x](url)",
                                 1, "S"),
    # found on blog.conholdate.com, 18 Nov 2026: 10 translated titles were the LLM's answer ("You can follow these steps
    # to convert …: 1. …", code), one description ran into hundreds of zero-width characters
    "translation_text_garbled": ("intl", "incorrect", "Translations whose title or description is not a translation",
                                 "A translation's title, seoTitle and description are one line about as long as the "
                                 "English value (not an answer, code, steps or repeated characters)", 3, "M"),
    # found on blog.conholdate.com, 19 Nov 2026: the 2025 translation pipeline wrote 'cover:' with image/alt/caption
    # not indented (some keys translated: capa, cobrir, キャプション, légende), so 424 translations had no cover image
    "post_cover_lost": ("onpage", "incorrect", "Translations without the English post's cover image",
                        "A translation keeps the English cover block: cover: with image, alt, caption indented under "
                        "it, keys in English", 1, "S"),
    # same pipeline: values written as \"…\" (a plain YAML string with backslashes), shown as \"…\" in the page title
    "post_front_matter_escaped": ("onpage", "incorrect", "Front-matter values wrapped in \\\" … \\\"",
                                  "Front-matter strings are quoted \"…\" (or plain), never \\\"…\\\"", 1, "S"),
    # found on blog.conholdate.com, 19 Nov 2026: the Blog Optimization Agent cut 3 English posts mid-word (154 -> 70
    # lines, ...); their queued retranslation would have copied the cut text into every language
    # found on blog.groupdocs.cloud, 26 Nov 2026 (Shoaib Khan + agent): the post generator writes a bare ``` after each
    # closing fence (text after every snippet showed inside a code block); a 2018 post had a closing fence glued to
    # its caption (```.NET SDK example), shifting every block after it
    "code_fence_misplaced": ("onpage", "broken", "Code fences that shift the code blocks after them",
                             "Every code block opens and closes once: no bare ``` right after a closing fence, no text "
                             "after a closing ```", 1, "S"),
    # found on blog.groupdocs.cloud, 27 Nov 2026: a translation run committed unresolved stash conflicts into 4 files
    "post_merge_conflict": ("onpage", "broken", "Git conflict markers committed in posts",
                            "No <<<<<<< / >>>>>>> conflict markers in any post file", 1, "S"),
    # found on blog.groupdocs.cloud, 27 Nov 2026: 49 English posts carried another post's seoTitle (the search result
    # showed "Sign PDF with Stamp … Node.js" for a Python merge post); first seen 22 Oct on another blog (632 posts)
    "post_seo_title_copied": ("onpage", "incorrect", "Posts whose search title belongs to another post",
                              "Every post has its own seoTitle (or none: the theme then uses the title)", 1, "S"),
    # found on blog.groupdocs.cloud, 26-27 Nov 2026 (Shoaib Khan): an API client id/secret in a cURL example and in gist
    # code inlined by translations (clientSecret1, client_secret, ClientSecret ...): 1,500 files
    "post_secret_literal": ("onpage", "broken", "API keys or secrets written out in posts",
                            "Code samples use placeholders (YOUR_CLIENT_ID, YOUR_CLIENT_SECRET), never a real id or "
                            "secret", 1, "S"),
    # same day (found by Shoaib Khan in review): an older translation run split URLs; the link kept the start and the
    # rest landed after the sentence as text (' -API/)', ' -python/)', '/)')
    "link_split_remainder": ("onpage", "incorrect", "Text after a link that is the rest of a split URL",
                             "A link's URL is complete inside the link; no '…/)' remainder later on the line", 1, "S"),
    "post_body_cut_off": ("onpage", "broken", "Posts that end mid-sentence (text cut off)",
                          "A post ends with a finished sentence, list item, link definition or shortcode, and every "
                          "code block is closed", 1, "S"),
    # same day: '**<input>** element' renders as an empty bold, Hugo drops raw HTML outside code (goldmark default)
    "post_raw_html_dropped": ("onpage", "improvable", "HTML tags in the text that the page does not show",
                              "An HTML tag meant as text is written in backticks: **`<input>`**", 1, "S"),
    # found by Shoaib Khan on blog.groupdocs.cloud, 26 Nov 2026: tags '.NET rewriter SDK' build /tag/.net-…/ pages that
    # 404 live (the deploy upload skips dot folders); 'c# ai summarization' links /tag/c#-…/, cut at '#' by the
    # browser; escaped tags \"x\" give /tag/\x\/ (backslashes become '/'). Hugo keeps . # \ in slugs.
    "url_part_unsafe": ("crawl", "broken", "Tag, category or post URLs that cannot be opened",
                        "No tag, category or post url starts a path part with a dot or holds #, a backslash or "
                        "quotes ('.NET x' -> drop the dot, 'c# x' -> 'csharp x', \\\"x\\\" -> x)", 1, "S"),
    # same day: tags and categories are never translated (the translation agent's translatable_fields; Shoaib Khan);
    # the 2025 pipeline translated them in 29 posts, or wrote the key itself translated ('теги:'), which Hugo ignores
    "translation_taxonomy_differs": ("intl", "incorrect",
                                     "Translations whose tags or category differ from the English post",
                                     "A translation has exactly the English post's tags and categories, under the "
                                     "keys 'tags' and 'categories'", 1, "S"),
    "translated_url_mismatch": ("intl", "incorrect",
                                "Translations published under a different URL than the English post",
                                "A translation's URL is the English post's URL with only its language prefix added",
                                3, "M"),
    "post_title_length": ("onpage", "improvable", "Post search titles too long or too short",
                          "Every post's search title (seoTitle, else title) is 10-70 characters wide "
                          "(CJK count double)",
                          1, "S"),
    "post_description_length": ("onpage", "improvable", "Post descriptions too long or too short",
                                "Every post's description (description, else summary) is 50-170 characters wide",
                                1, "S"),
    "post_text_untranslated": ("intl", "incorrect", "Translations that keep the English title or description",
                               "A translation's seoTitle, title and description are in its own language", 3, "M"),
    "post_outside_main_sections": ("crawl", "incorrect", "Posts outside the home page's sections",
                                   "Every post folder is under a section listed in params.mainSections", 1, "S"),
    "translation_stale": ("intl", "improvable", "Translations older than the English title or description",
                          "A translation is updated whenever the English title or description changes", 3, "M"),
    "section_index_untranslated": ("intl", "incorrect", "Section pages with an English-only _index.md",
                                   "A section with _index.md has _index.<lang>.md for every language it has posts in",
                                   1, "S"),
    "language_name_wrong": ("intl", "incorrect", "Language menu shows a wrong language name",
                            "Each language's languageName is its own name in that language (日本語, not 日本)", 1, "S"),
    "rtl_direction_missing": ("intl", "improvable", "Right-to-left languages render left to right",
                              "Arabic, Persian, Hebrew (and other RTL languages) set languageDirection: rtl", 1, "S"),
    # the company menu bar a menu service draws from params.dynamicmenuid (12 Nov 2026: missing on zh-hant pages)
    "menu_id_invalid": ("ux", "incorrect", "Company menu bar missing in a language",
                        "Each language's menu id is <venture>-<language>, two parts: the menu script rejects more",
                        1, "S"),
    "menu_id_missing": ("ux", "improvable", "Company menu bar in English on translated pages",
                        "Every language has its own menu id in params.dynamicmenuid", 1, "S"),
    "menu_id_wrong_script": ("ux", "improvable", "Traditional Chinese pages show the Simplified Chinese menu",
                             "zh-hant / zh-tw pages use the Traditional Chinese menu (<venture>-zht)", 1, "S"),
    "llms_txt_outdated": ("ai", "improvable", "llms.txt misses the newest posts",
                          "llms.txt lists the newest posts (built from the content on every deploy)", 1, "S"),
    "llms_txt_charset": ("ai", "improvable", "llms.txt served without charset=utf-8",
                         "llms.txt is served as text/plain; charset=utf-8 when it holds non-ASCII text", 1, "S"),
    "category_page_unused": ("crawl", "improvable", "Category pages no post uses",
                             "Every content/categories/<name>/_index.md belongs to a category that posts use", 1, "S"),
    # found by Shoaib Khan on a .cloud blog, 4 Dec 2026: old WordPress addresses (/2021/06/09/<slug>/) live on as
    # links and as posts' own url; they only work while a redirect exists, and Shoaib Khan removes such redirects
    "link_date_url": ("crawl", "improvable", "Posts link to old dated URLs",
                      "Internal links use the post's current URL, never /YYYY/MM/DD/<slug>/", 1, "S"),
    "post_url_dated": ("crawl", "not_optimized", "Posts published under an old dated URL",
                       "A post's url is /<section>/<english-slug>/, not /YYYY/MM/DD/…", 1, "S"),
    # same day: Hugo publishes /x/ either way, but the written address (link or url:) answers 302 to /x/ first
    "link_no_trailing_slash": ("crawl", "improvable", "Internal links without the trailing slash",
                               "Internal links to pages end with / (the no-slash address answers a redirect)", 1, "S"),
    "post_url_no_trailing_slash": ("crawl", "improvable", "Post urls written without the trailing slash",
                                   "A post's url ends with /, as Hugo publishes it", 1, "S"),
    # same day: an English post needs an English URL (no –, ®, ’ or Japanese); a post written in Japanese or Chinese
    # may keep a URL in that language (Shoaib Khan)
    "post_url_not_english": ("crawl", "incorrect", "English posts with non-English characters in their URL",
                             "An English post's url holds only a-z, 0-9, '-', '.' and '/'", 1, "S"),
    # found by Shoaib Khan, 5 Dec 2026: 47 translations with bare CR line endings render as one paragraph (no headings,
    # tables or lists) although the text is complete
    "post_line_endings_cr": ("onpage", "broken", "Posts that show as one paragraph (bare CR line endings)",
                             "Post files use LF (or CRLF) line endings, never a bare CR", 1, "S"),
    # found by Shoaib Khan, 5 Dec 2026: a Hebrew translation wrote the email abbreviation with a plain " inside
    # alt="…" and the deploy stopped ("got positional parameter"); older Hebrew files translated caption= itself
    "post_shortcode_param_broken": ("onpage", "broken", "Shortcode parameters broken by a quote or a translated name",
                                    "Shortcode parameter names stay English and values hold no plain \"", 1, "S"),
    # the next five: found by hand on a .cloud blog, 15-16 Dec 2026 (titles, FAQ, covers and tags round)
    "post_cover_file_missing": ("onpage", "broken", "Posts whose cover image file does not exist",
                                "cover.image names a file in the post's folder (or a full https URL)", 1, "S"),
    "post_faq_damaged": ("onpage", "incorrect", "Posts with damaged FAQ or steps data",
                         "faqs is a list of question and answer pairs and steps a list of texts, as many as in the "
                         "English post, without \\\"", 1, "S"),
    "post_tag_untidy": ("crawl", "improvable", "Tags that are double, empty or hold symbols",
                        "Each tag once per post, plain words: csharp, dotnet, nodejs, cpp, PDF-A, no brackets or ?",
                        1, "S"),
    "post_front_matter_key_twice": ("onpage", "improvable", "Front-matter keys written twice in a post",
                                    "Every front-matter key appears once (the last one silently wins)", 1, "S"),
    "translation_mixed_script": ("intl", "incorrect", "Translated posts with words in another script",
                                 "title, seoTitle, description and the text use the page language's own script (and "
                                 "Latin for product names)", 1, "S"),
    "post_link_text_replaced": ("onpage", "broken", "List links whose text was replaced by code or an answer",
                                "Each contents or Related link is one line: [text](#id) or [title](url)", 1, "S"),
    "post_heading_id_broken": ("onpage", "incorrect", "Headings with a miswritten {#id}",
                               "A heading id is written {#id}; contents links point to it", 1, "S"),
    "slash_redirect_temporary": ("crawl", "improvable", "URLs without the trailing slash don't forward with a 301",
                                 "A URL without its trailing slash answers a permanent redirect (301/308)", 3, "S"),
}


DATED_PATH = re.compile(r"^/(?:[a-z]{2,3}(?:-[a-z]+)?/)?(?:19|20)\d\d/[01]\d/(?:[0-3]\d/)?", re.I)
_CJK = re.compile(r"[぀-ヿ㐀-䶿一-鿿가-힯]")
_PAGE_EXT = re.compile(r"\.(html?|php|aspx?)$", re.I)


def link_url_problems(text: str, start: int, host: str) -> list[tuple[str, str, int]]:
    """(check, raw link, line) for internal links that are dated (link_date_url) or lack the trailing slash
    (link_no_trailing_slash); links in code and to files are skipped (links.internal_links)."""
    from core.audit.links import internal_links

    out = []
    for raw, _path, line in internal_links(text, start, host):
        bare = (urlsplit(raw).path if raw.startswith(("http://", "https://")) else raw).split("#", 1)[0]
        bare = bare.split("?", 1)[0]
        if not bare or bare == "/":
            continue
        if DATED_PATH.match(unquote(bare)):
            out.append(("link_date_url", raw, line))
        elif not bare.endswith("/") and not _PAGE_EXT.search(bare):
            out.append(("link_no_trailing_slash", raw, line))
    return out


def url_not_english(url: str, body: str) -> str | None:
    """Why an English post's url is not plain English (None when fine). A post written mostly in Japanese, Chinese or
    Korean keeps a URL in its own language (Shoaib Khan, 4 Dec 2026)."""
    u = unquote(url)
    odd = sorted({c for c in u if ord(c) > 127})
    if not odd:
        return None
    from core.audit.links import mask_code

    prose = re.sub(r"\]\([^)]*\)|https?://\S+|<[^>]+>|\{\{.*?\}\}", " ", mask_code(body), flags=re.S)
    letters = re.findall(r"[A-Za-z]", prose)
    cjk = _CJK.findall(prose)
    if len(cjk) > 0.05 * (len(cjk) + len(letters)):  # newsletters in Japanese/Chinese: 15-50%; English posts: 0
        return None
    return "characters " + " ".join(odd[:6])


def effective_path(url: str, lang: str) -> str:
    """The path Hugo publishes a post under: a url without a leading slash gets the language prefix added."""
    p = url if url.startswith("/") else (f"/{lang}/" if lang else "/") + url
    return "/" + p.strip("/")


_FENCE = re.compile(r"^\s*(```|~~~)")
_MD_H1 = re.compile(r"^#[ \t]+\S")
_HTML_H1 = re.compile(r"<h1[\s>]", re.I)


def body_h1(body: str) -> list[tuple[int, str]]:
    """(line within the body, heading) of every H1 a post body adds: '# ' lines and <h1> tags outside code fences
    and indented code. Line 1 is the first line after the front matter."""
    out, fence = [], None
    for n, ln in enumerate(body.split("\n"), 1):
        f = _FENCE.match(ln)
        if f:
            fence = None if fence == f[1] else (fence or f[1])
            continue
        if fence or ln.startswith(("    ", "\t")):
            continue
        if _MD_H1.match(ln) or _HTML_H1.search(ln):
            out.append((n, ln.strip()))
    return out


HUGO_SHORTCODES = {"figure", "gist", "youtube", "vimeo", "tweet", "x", "instagram", "highlight", "param", "ref",
                   "relref", "qr"}
_INLINE_CODE = re.compile(r"`[^`]*`")


def shortcode_names(repo: Path) -> set[str]:
    """Hugo's built-in shortcodes plus every layouts/shortcodes/<name>.html of the site and its themes."""
    names = set(HUGO_SHORTCODES)
    for p in list(repo.glob("layouts/shortcodes/*.html")) + list(repo.glob("themes/*/layouts/shortcodes/*.html")):
        names.add(p.stem)
    return names


def shortcodes_as_text(body: str, names: set[str]) -> list[tuple[int, str]]:
    """(line within the body, text) of every shortcode Hugo would print as text: '{{ name …}}' or '{{&lt; name …'
    for a known shortcode name, outside code fences, indented code and `inline code`."""
    alt = "|".join(sorted(map(re.escape, names), key=len, reverse=True))
    pat = re.compile(r"\{\{(?:\s*|&lt;\s*|&#60;\s*)(?:" + alt + r")(?=[\s}])")
    out, fence = [], None
    for n, ln in enumerate(body.split("\n"), 1):
        f = _FENCE.match(ln)
        if f:
            fence = None if fence == f[1] else (fence or f[1])
            continue
        if fence or ln.startswith(("    ", "\t")):
            continue
        m = pat.search(_INLINE_CODE.sub("", ln))
        if m:
            out.append((n, ln.strip()[:100]))
    return out


_SC_CALL = re.compile(r"\{\{[<%](.*?)[>%]\}\}")
_SC_GLUED = re.compile(r'="[^"]*"([^\s/>%"])')
_SC_NAME = re.compile(r'(?:^|\s|")([^\s="]+)="')


def shortcode_params_broken(body: str) -> list[tuple[int, str, str]]:
    """(line within the body, problem, shortcode) for each shortcode call whose parameters Hugo cannot read as meant,
    outside code: a plain " inside a quoted value (the value ends early; Hugo stops the build with "got positional
    parameter" or mixes the rest into other parameters), or a parameter name that is not ASCII (a translated
    caption=, which the theme never reads)."""
    out, fence = [], None
    for n, ln in enumerate(body.split("\n"), 1):
        f = _FENCE.match(ln)
        if f:
            fence = None if fence == f[1] else (fence or f[1])
            continue
        if fence or ln.startswith(("    ", "\t")):
            continue
        for m in _SC_CALL.finditer(_INLINE_CODE.sub("", ln)):
            call = m.group(1)
            names = [x for x in _SC_NAME.findall(call) if not x.isascii()]
            if names:
                out.append((n, f"parameter name {names[0]!r} is translated", m.group(0)[:100]))
            elif _SC_GLUED.search(call):
                out.append((n, 'plain " inside a quoted value', m.group(0)[:100]))
    return out


FM_TEXT_FIELDS = ("title", "seoTitle", "description", "summary")
_FM_MARKUP = (("**", re.compile(r"\*\*")), ("__", re.compile(r"(?<![\w])__\w|\w__(?![\w])")),
              ("`", re.compile(r"`")), ("[x](url)", re.compile(r"\[[^\]]+\]\([^)]+\)")))


def front_matter_markup(data: dict) -> list[tuple[str, str, str]]:
    """(field, markup, value) for each plain-text front-matter field that carries Markdown. Hugo puts these values into
    the meta description, Open Graph, JSON-LD and RSS as they are, so '**' shows up in search snippets. summary counts
    only without a description: the theme falls back to it there, and renders it as Markdown on list cards (18 Nov,
    blog.conholdate.cloud: `/cells` in a summary showed as <code>, harmless). Single * and _ are left out (C*,
    file_name)."""
    out = []
    for field in FM_TEXT_FIELDS:
        val = data.get(field)
        if not isinstance(val, str):
            continue
        if field == "summary" and str(data.get("description") or "").strip():
            continue
        marks = [name for name, pat in _FM_MARKUP if pat.search(val)]
        if marks:
            out.append((field, ", ".join(marks), val))
    return out


_END_OK = re.compile(r"""[.!?:;)\]>}"'`*|。！？]$|^\s*\[[^\]]+\]:\s*\S+$|^\{\{.*\}\}$|^-{3,}$""")
_BOLD_TAG = re.compile(r"\*\*<[A-Za-z/][^>*]*>\*\*")


def body_cut_off(body: str) -> str | None:
    """Why a post body looks cut off, or None: an unclosed code block, or a last line without an ending (no
    punctuation, not a list item / link definition / shortcode)."""
    lines = [ln for ln in body.rstrip().split("\n") if ln.strip()]
    if not lines:
        return None
    if sum(1 for ln in body.split("\n") if _FENCE.match(ln)) % 2:
        return "a code block is never closed"
    last = lines[-1].strip()
    if re.search(r"(?i)\b(regards|team|thanks|cheers)\W*$", last):  # a letter's sign-off (2015 newsletter, 26 Nov)
        return None
    return None if _END_OK.search(last) else f"ends with {last[-60:]!r}"


def fence_problems(body: str) -> list[tuple[int, str]]:
    """(line, why) for fences that shift the code blocks after them: a bare ``` directly after a closing fence, or
    text glued to a closing fence (Markdown then keeps the block open)."""
    lines = body.split("\n")
    out, inside, last_close = [], False, -2
    for n, ln in enumerate(lines, 1):
        m = re.match(r"^\s*```(.*)$", ln)
        if not m:
            continue
        rest = m.group(1).strip()
        if inside:
            if rest:
                out.append((n, f"closing fence with text after it: {ln.strip()[:40]!r}"))
                continue  # Markdown does not close the block here
            inside, last_close = False, n
            continue
        inside = True
        if not rest and last_close == n - 1:
            # two blocks in a row are fine; a stray shows as an empty block or one holding a marker comment / prose
            j = n
            while j < len(lines) and not re.match(r"^\s*```", lines[j]):
                j += 1
            block = [x for x in lines[n:j] if x.strip()]
            if not block or any("<!--" in x for x in block):
                out.append((n, "bare ``` right after a closing fence opens a stray block"))
    return out


def fence_count(body: str) -> int:
    return sum(1 for ln in body.split("\n") if re.match(r"^\s*```", ln))


_LIST_LINK_OPEN = re.compile(r"^\s*[*-]\s+\[")
_LINK_CLOSE = re.compile(r"\]\((#|https?://|/)[^)\s]*\)")


def link_text_replaced(body: str) -> list[tuple[int, int]]:
    """(first line, lines spanned) of list links whose text holds a code fence or a heading: the model took the link
    title for a question and answered it (30 Dec 2026: invented unoconv / OpenXml code in contents and
    "Related" lists, with a fence that shifts every code block after it)."""
    lines, out, inside = body.split("\n"), [], False
    for i, ln in enumerate(lines):
        if re.match(r"^\s*```", ln):
            inside = not inside
            continue
        if inside or not _LIST_LINK_OPEN.match(ln) or "]" in ln[ln.index("[") + 1:]:  # "- [ ] task" is no link
            continue
        for k in range(i + 1, min(i + 80, len(lines))):
            if _LINK_CLOSE.search(lines[k]) or _LIST_LINK_OPEN.match(lines[k]):
                break
        else:
            continue
        if _LINK_CLOSE.search(lines[k]) and any(re.match(r"^\s*(```|#{1,6} )", x) for x in lines[i + 1:k]):
            out.append((i + 1, k - i + 1))
    return out


def heading_id_broken(body: str) -> list[tuple[int, str]]:
    """(line, heading) for headings whose {#id} is miswritten ({(#id)}, { #id}, {#id )…): Hugo then shows it as text and
    the contents link to it has no target."""
    out, inside = [], False
    for n, ln in enumerate(body.split("\n"), 1):
        if re.match(r"^\s*```", ln):
            inside = not inside
            continue
        if (not inside and re.match(r"^#{1,6} ", ln) and re.search(r"\{[^{}]*#[^{}]*\}\s*$", ln)
                and not re.search(r"\{#[^\s{}()#]+\}\s*$", ln)):
            out.append((n, ln.strip()[:90]))
    return out


_PROSE_STRIP = (re.compile(r"^\s*(```|~~~).*?^\s*\1\s*$", re.S | re.M), re.compile(r"`[^`\n]*`"),
                re.compile(r"\{\{[<%].*?[%>]\}\}", re.S), re.compile(r"<!--.*?-->", re.S),
                re.compile(r"\]\([^)]*\)"), re.compile(r"https?://\S+"), re.compile(r"^\s*\[[^\]]+\]:.*$", re.M))


def body_foreign_script(body: str, lang: str) -> tuple[int, str] | None:
    """(line, why) of the first word in the body text (code, links and shortcodes left out) written in a script the
    page language does not use, e.g. Greek words in a Georgian post (30 Dec 2026: 16 posts on one blog)."""
    text = body
    for rx in _PROSE_STRIP:
        text = rx.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    for n, ln in enumerate(text.split("\n"), 1):
        if why := foreign_script(ln, lang):
            return n, why
    return None


_SPLIT_LINK = re.compile(r"\]\([^)\s]+\)[^\[\]()]*?\S/\)\s*$")


def split_link_remainders(body: str) -> list[tuple[int, str]]:
    """(line, text) where a link is followed later on the line by a '…/)' that is the rest of a split URL."""
    return [(n, ln.strip()[-60:]) for n, ln in enumerate(body.split("\n"), 1) if _SPLIT_LINK.search(ln)]


_SECRET = re.compile(r"""(?i)\b\w*(?:secret|client_?id|app_?sid|app_?key|api_?key|access_?token)\w*"""
                     r"""\s*["'\]]?\s*(?:=>|=|:)\s*["']?"""
                     r"([0-9a-f]{32}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b")


_KEY = r"(?:[0-9a-f]{32}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"
# two keys passed to an API client without names: PdfApi("<id>", "<secret>")
_SECRET_PAIR = re.compile(rf"""(?i)\b(\w*Api(?:Client)?)\(\s*["']{_KEY}["']\s*,\s*["']{_KEY}["']""")


def secret_literals(body: str) -> list[tuple[int, str]]:
    """(line, name) where a credential-like name is given a real-looking id or secret (32 hex or a UUID)."""
    out = []
    for n, ln in enumerate(body.split("\n"), 1):
        if m := _SECRET.search(ln):
            out.append((n, m.group(0).split("=")[0].split(":")[0].strip()[:40]))
        elif m := _SECRET_PAIR.search(ln):
            out.append((n, m.group(1)[:40]))
    return out


def raw_html_dropped(body: str) -> list[tuple[int, str]]:
    """(line within the body, text) of bolded raw HTML tags outside code: Hugo drops the tag, an empty bold shows."""
    out, fence = [], None
    for n, ln in enumerate(body.split("\n"), 1):
        f = _FENCE.match(ln)
        if f:
            fence = None if fence == f[1] else (fence or f[1])
            continue
        if not fence and _BOLD_TAG.search(_INLINE_CODE.sub("", ln)):
            out.append((n, ln.strip()[:100]))
    return out


def escaped_values(data: dict) -> list[str]:
    """Keys (top level and under cover) whose string value starts with a backslash-quote: written \\"…\\" in YAML."""
    out = [k for k, v in data.items() if isinstance(v, str) and v.startswith('\\"')]
    cover = data.get("cover")
    if isinstance(cover, dict):
        out += [f"cover.{k}" for k, v in cover.items() if isinstance(v, str) and v.startswith('\\"')]
    return out


# translated key names for tags / categories seen in translations (blog.groupdocs.cloud, 26 Nov 2026)
TRANSLATED_TAXONOMY_KEYS = {"теги", "категории", "etiketler", "kategoriler", "برچسب‌ها", "دسته‌ها",
                            "étiquettes", "catégories", "etiquetas", "categorías", "categorias", "タグ", "カテゴリー",
                            "태그", "카테고리", "标签", "分类", "標籤", "分類"}
UNSAFE_FIX = {"starts with a dot": "drop the leading dot ('.NET x' -> 'NET x', or merge into an existing tag)",
              "holds #": "write it without '#' ('c# x' -> 'csharp x')",
              "holds a backslash or quotes": "remove the escaped quotes (\\\"x\\\" -> x)"}


def unsafe_part(value: str, url: bool = False) -> str | None:
    """Why a tag/category value (or a post url) gives a URL that cannot be opened, or None. Hugo keeps '.', '#' and
    '\\' in slugs: a leading-dot folder is not uploaded (404), the browser cuts at '#', backslashes become '/'."""
    s = value.strip()
    parts = [p for p in s.split("/") if p] if url else [s]
    if any(p.startswith(".") for p in parts):
        return "starts with a dot"
    if "#" in s:
        return "holds #"
    if re.search(r'[\\"“”]', s):
        return "holds a backslash or quotes"
    return None


def cover_file_missing(repo: Path, folder: Path, image: str | None, url: str | None = None,
                       lang: str | None = None) -> bool:
    """True when a cover.image is neither in the post's folder nor in static/ (full URLs are not checked).
    A site path that starts with the post's own URL ("/annotation/<post>/images/x.png", blog.groupdocs.com, 22 Dec
    2026) is the bundle's published copy: it is looked up in the post's folder (a translation may name the English
    URL, without its language prefix)."""
    if not image or re.match(r"^(?:https?:)?//", image):
        return False
    rel = unquote(image).lstrip("/")
    if (folder / rel).is_file() or (repo / "static" / rel).is_file():
        return False
    base = str(url or "").strip().strip("/")
    if lang and base.startswith(lang + "/"):
        base = base[len(lang) + 1:]
    for prefix in {base, str(url or "").strip().strip("/")} - {""}:
        if rel.startswith(prefix + "/") and (folder / rel[len(prefix) + 1:]).is_file():
            return False
    return True


def faq_problem(data: dict, english: dict | None = None) -> str | None:
    """What is wrong with a post's faqs / steps data, compared with the English post's; None when fine."""
    faqs, steps = data.get("faqs"), data.get("steps")
    if "q" in data or "a" in data:
        return "a question or answer outside the faqs list"
    if faqs is not None and not (isinstance(faqs, list) and all(
            isinstance(x, dict) and set(x) == {"q", "a"} and all(str(v or "").strip() for v in x.values())
            for x in faqs)):
        return "faqs is not a list of question and answer pairs"
    if steps is not None and not (isinstance(steps, list) and all(str(x or "").strip() for x in steps)):
        return "steps is not a list of texts"
    if '\\"' in f"{[list(x.values()) for x in faqs or []]}{steps or ''}".replace("\\\\", "\\"):
        return 'values hold \\"'
    for key, here in (("faqs", faqs), ("steps", steps)):
        there = (english or {}).get(key)
        if isinstance(there, list) and len(here or []) != len(there):
            return f"{len(here or [])} {key}, the English post has {len(there)}"
    return None


# symbols Hugo drops, keeps or turns into a folder in /tag/<slug>/; '#', quotes and a leading dot: unsafe_part
_TAG_SYMBOL = re.compile(r"(?i)(?<=\s)\.[a-z]|csharp\.net\b|\bnode\.js\b|[+()?]|&\w+;|/")


def tag_problem(tags: list) -> str | None:
    """Why a post's tag list is untidy: the same tag twice, an empty tag or a symbol that blurs the tag URL."""
    seen: set[str] = set()
    for t in ("" if t is None else str(t) for t in tags):
        slug = "-".join(t.lower().split())
        if not slug:
            return "empty tag"
        if slug in seen:
            return f"{t.strip()!r} is there twice"
        seen.add(slug)
        if _TAG_SYMBOL.search(t):
            return f"{t.strip()!r} holds a symbol"
    return None


_TOP_KEY = re.compile(r"^([^\s#:\"'\-\[\]{}][^:\n]*?)[ \t]*:(?:[ \t]|$)", re.M)


def keys_twice(front_matter: str) -> list[str]:
    return [k for k, n in Counter(_TOP_KEY.findall(front_matter)).items() if n > 1]


_SCRIPTS = {"Cyrillic": "Ѐ-ԯ", "Arabic": "ء-يٱ-ۓ", "Hebrew": "א-ת", "Georgian": "ა-ჿᲐ-Ჿ", "Thai": "ก-๛",
            "Hangul": "가-힣", "Kana": "ぁ-ゖァ-ヺ", "Chinese": "㐀-䶿一-鿿", "Greek": "Α-Ωά-ώ", "Devanagari": "ऀ-ॿ"}
_OWN_SCRIPT = {"ru": {"Cyrillic"}, "uk": {"Cyrillic"}, "bg": {"Cyrillic"}, "sr": {"Cyrillic"}, "ar": {"Arabic"},
               "fa": {"Arabic"}, "ur": {"Arabic"}, "he": {"Hebrew"}, "ka": {"Georgian"}, "th": {"Thai"},
               "ko": {"Hangul", "Chinese"}, "ja": {"Kana", "Chinese"}, "zh": {"Chinese"}, "el": {"Greek"},
               "hi": {"Devanagari"}}
_SCRIPT_RES = {name: re.compile(f"[{chars}]+") for name, chars in _SCRIPTS.items()}


def foreign_script(value: str, lang: str) -> str | None:
    """The first word of a script the language does not use (Latin is always fine), e.g. Chinese in a Thai title."""
    own = _OWN_SCRIPT.get(lang.lower().split("-")[0], set())
    for name, rx in _SCRIPT_RES.items():
        if name not in own and (m := rx.search(value)):
            return f"{name} {m.group(0)[:20]!r}"
    return None


def cover_image(data: dict) -> str | None:
    cover = data.get("cover")
    return str(cover["image"]) if isinstance(cover, dict) and cover.get("image") else None


GARBLED_RATIO = 6  # translation width / English width; real translations stay under 4 (blog.conholdate.com, 18 Nov)
_ZERO_WIDTH_RUN = re.compile(r"[​-‍⁠﻿]{5,}")


def garbled_text(value: str, english: str) -> str | None:
    """Why a translated title or description is not a translation, or None: a line break the English value does not
    have (the LLM answered with steps or code), a run of zero-width characters, or a width >= GARBLED_RATIO times the
    English one."""
    from core.audit.crawl import display_len

    v, e = value.strip(), english.strip()
    if not v or not e:
        return None
    if "\n" in v and "\n" not in e:
        return "several lines (an answer, steps or code instead of a translation)"
    if _ZERO_WIDTH_RUN.search(v):
        return "a run of zero-width characters"
    ratio = display_len(v) / max(display_len(e), 1)
    if ratio >= GARBLED_RATIO:
        return f"{ratio:.0f}x as long as the English value"
    return None


def iso_date(value) -> str | None:
    """YYYY-MM-DD from a front-matter date: a YAML date/datetime, an ISO string or an RFC 2822 string such as
    'Thu, 25 Jan 2024 10:00:00 +0000' (13 Nov 2026: cutting that to 10 characters gave 'Thu, 25 Ja', which sorted
    as the newest post)."""
    import datetime as _dt
    from email.utils import parsedate_to_datetime

    if isinstance(value, (_dt.date, _dt.datetime)):
        return value.isoformat()[:10]
    text = str(value).strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", text):
        return text[:10]
    try:
        return parsedate_to_datetime(text).date().isoformat()
    except (TypeError, ValueError, IndexError):
        return None


def key_problem(key: str, target: str | None = None, host: str | None = None) -> str | None:
    """Why a redirect source is a junk entry, or None (SK, 2026-11-11: junk URLs get no redirect).

    Some can never match a request (placeholder, host, fragment, query string); the others may still redirect (a
    double slash answers 301 on every blog; non-ASCII slugs do on some), but no real blog URL looks like that. Junk
    entries are left out of the live redirect sample, so redirect_not_working measures real redirects only.
    With the target (SK, 2026-11-13, blog.conholdate.com): a redirect to the home page is a soft 404 for search
    engines (scanner URLs, other sites' pages, removed posts), and an upper-case copy of its own target is bot noise."""
    if "{{" in unquote(key) or "revealbuttonhref" in key.lower():  # raw or percent-encoded
        return "gist placeholder {{ revealButtonHref }}"
    if not key.startswith("/"):
        return "host or scheme in the key"
    if "#" in key or "%23" in key.lower():
        return "fragment in the key (#, never sent by browsers)"  # e.g. a copied #:~:text= scroll-to-text link
    if "?" in key:
        return "query string in the key (redirects match the path only)"
    if "//" in key:
        return "double slash"
    if _NON_ASCII.search(unquote(key)):
        return "non-English slug"
    if target:
        parts = urlsplit(target)
        path, same_site = parts.path, not parts.netloc or not host or parts.netloc == host
        if key.strip("/") and not path.strip("/") and same_site:  # another site's home page is a real redirect
            return "redirects to the home page (soft 404)"
        if key != key.lower() and unquote(key).lower().rstrip("/") == unquote(path).lower().rstrip("/"):
            return "upper-case copy of its target"
    return None


def parse_pairs(text: str) -> list[tuple[int, str, str]]:
    """(line, source, target) per entry, line by line, so an invalid file can still be read."""
    return [(n, m.group(1), m.group(2)) for n, line in enumerate(text.splitlines(), 1) if (m := _PAIR.match(line))]


def json_error(text: str) -> str | None:
    try:
        json.loads(text)
    except ValueError as e:
        return f"line {getattr(e, 'lineno', '?')}: {getattr(e, 'msg', e)}"
    return None


class RepoAudit:
    def __init__(self, tenant, fetcher, store, hosts=None, sample: int = LIVE_SAMPLE, log=print):
        self.tenant, self.fetcher, self.store, self.sample = tenant, fetcher, store, sample
        repos = {h["host"]: h.get("local_path") for h in tenant.hosts}
        self.hosts = [h for h in tenant.host_names if (not hosts or h in hosts) and repos.get(h)]
        self.repos = {h: Path(repos[h]) for h in self.hosts}
        self.fix_channels = {h["host"]: h.get("fix_channel") for h in tenant.hosts}
        self.log = log or (lambda *_: None)
        # Reviewed old URLs that look like junk but really existed (tenant audit.repo.redirect_keep: key + reason),
        # e.g. the old French-slug URLs of posts moved to /fr/<English url>/ (SK, 2026-11-13)
        keep = (((tenant.raw.get("audit") or {}).get("repo") or {}).get("redirect_keep")) or []
        self.redirect_keep = {unquote(k["key"] if isinstance(k, dict) else k) for k in keep}
        self.results: dict = {}
        self.run_id: int | None = None

    def junk(self, key: str, target: str, host: str) -> str | None:
        return None if unquote(key) in self.redirect_keep else key_problem(key, target, host)

    def git(self, host: str, *args: str) -> str:
        try:
            return subprocess.run(["git", "-C", str(self.repos[host]), *args], capture_output=True, text=True,
                                  errors="replace").stdout
        except OSError:
            return ""

    def broke_it(self, host: str) -> str | None:
        """The oldest commit of the current invalid stretch: id, date, message."""
        found = None
        for row in self.git(host, "log", f"-{MAX_HISTORY}", "--format=%h %cs %s", "--", REDIRECTS).splitlines():
            sha = row.split()[0]
            if not json_error(self.git(host, "show", f"{sha}:{REDIRECTS}").lstrip("﻿")):
                break
            found = row
        return found

    def last_commit(self, host: str, rel: str) -> str:
        return self.git(host, "log", "-1", "--format=%h %cs %s", "--", rel).strip()

    def line_commits(self, host: str) -> dict[int, str]:
        """Redirects.json line -> the commit that wrote it (git blame; no author)."""
        lines, cur = {}, {}
        for row in self.git(host, "blame", "--line-porcelain", REDIRECTS).splitlines():
            if re.match(r"^[0-9a-f]{40} \d+ \d+", row):
                sha, _, final = row.split()[:3]
                cur = {"sha": sha[:8], "line": int(final)}
            elif row.startswith("author-time "):
                cur["date"] = time.strftime("%Y-%m-%d", time.gmtime(int(row[12:])))
            elif row.startswith("summary "):
                cur["summary"] = row[8:]
            elif row.startswith("\t"):
                lines[cur["line"]] = f"{cur['sha']} {cur.get('date')}: {cur.get('summary', '')}"
        return lines

    def check_redirects(self, host: str) -> tuple[list[dict], dict]:
        f = self.repos[host] / REDIRECTS
        if not f.is_file():
            return [], {"present": False}
        text = f.read_text("utf-8", "replace").lstrip("﻿")
        pairs = parse_pairs(text)
        error = json_error(text)
        info: dict = {"present": True, "entries": len(pairs), "invalid": error, "broke_it": None}
        issues = []
        blame = self.line_commits(host)

        def add(check, line, link, note, fix=None):
            issues.append({"check": check, "file": REDIRECTS, "line": line, "link": link, "note": note, "fix": fix,
                           "page": f"https://{host}{link}" if link and link.startswith("/") else None,
                           "commit": blame.get(line)})

        if error:
            info["broke_it"] = self.broke_it(host)
            add("redirect_file_invalid", 0, None, f"{error}; since {info['broke_it'] or 'unknown'}")
        for line, src, target in pairs:
            problem = self.junk(src, target, host)
            if problem:
                add("redirect_key_malformed", line, src, problem, target)
            if not target.strip() or not target.startswith("https://"):
                add("redirect_target_bad", line, src, f"target: {target or 'empty'}")
            elif src.startswith("/") and urlsplit(target).netloc == host and urlsplit(target).path == src:
                add("redirect_self_loop", line, src, "target is the source")
        info["live"] = self.live_test(host, [(s, t) for _, s, t in pairs if not self.junk(s, t, host)])
        return issues, info

    def live_test(self, host: str, pairs: list[tuple[str, str]]) -> dict:
        """A fixed sample per host (same seed each run), so runs compare the same redirects while the file holds."""
        chosen = random.Random(host).sample(sorted(pairs), min(self.sample, len(pairs)))
        tally: Counter = Counter()
        failed = []
        for src, _ in chosen:
            res = self.fetcher.get(f"https://{host}{quote(src, safe='/%+.,~-_=&?:@!$()*;')}")
            if res.redirects:
                tally["redirected"] += 1
            elif res.status in (404, 410):
                tally["not_working"] += 1
                failed.append(src)
            else:
                tally["other"] += 1
        return {"eligible": len(pairs), "sampled": len(chosen), **tally, "failed": failed}

    def file_commits(self, host: str) -> dict[str, tuple[int, str]]:
        """content file -> (commit time, "sha date message") of its last commit: one git log pass, not one per file."""
        out: dict[str, tuple[int, str]] = {}
        cur = None
        for row in self.git(host, "log", "--format=%x00%ct %h %cs %s", "--name-only", "--", "content").splitlines():
            if row.startswith("\x00"):
                t, _, rest = row[1:].partition(" ")
                cur = (int(t), rest)
            elif row and cur and row not in out:
                out[row] = cur
        return out

    def text_changes(self, host: str) -> dict[str, int]:
        """English post file -> commit time of the last change to its title, seoTitle, description or summary line."""
        out: dict[str, int] = {}
        t = None
        for row in self.git(host, "log", "-G", _TEXT_KEYS.pattern, "--format=%x00%ct", "--name-only", "--",
                            "content").splitlines():
            if row.startswith("\x00"):
                t = int(row[1:])
            elif row.endswith("/index.md") and t and row not in out:
                out[row] = t
        return out

    def config(self, host: str) -> dict:
        f = self.repos[host] / "config.yml"
        try:
            data = yaml.load(f.read_text("utf-8", "replace"), Loader=_LOADER) if f.is_file() else None
        except yaml.YAMLError:
            return {}
        return data if isinstance(data, dict) else {}

    def check_posts(self, host: str) -> tuple[list[dict], int]:
        from core.audit.crawl import DESCRIPTION_LEN, TITLE_LEN, display_len

        repo = self.repos[host]
        issues, posts = [], 0
        commits = self.file_commits(host)
        cfg = self.config(host)
        main = [str(m).strip("/") for m in ((cfg.get("params") or {}).get("mainSections") or [])]
        langs = cfg.get("languages") if isinstance(cfg.get("languages"), dict) else {}
        default = str(cfg.get("defaultContentLanguage") or "en")

        def commit(rel):
            return commits.get(rel, (0, None))[1] or self.last_commit(host, rel)

        urls: dict[str, dict[str, tuple[str, str]]] = {}  # post folder -> language ("" = English) -> (url, file)
        section_langs: dict[str, set] = {}  # top-level and nested content dirs -> languages with posts there
        stale_candidates = []
        posts_by_date: list[tuple[str, str, str]] = []  # English posts: (date, page, file), for the llms.txt check
        texts: dict[str, dict[str, tuple[dict, str, str | None]]] = {}  # folder -> language -> (values, file, page)
        cats_used: set[str] = set()
        sc_names = shortcode_names(repo)
        covers: dict[str, dict[str, tuple]] = {}  # folder -> language -> (cover image, file, page)
        faqs_by: dict[str, dict[str, tuple]] = {}  # folder -> language -> (faqs and steps data, file, page)
        taxonomy: dict[str, dict[str, tuple]] = {}  # folder -> language -> (tags, categories, translated keys, ...)
        for f in sorted(repo.glob("content/**/index*.md")):
            if not _NAME.match(f.name):
                continue
            posts += 1
            rel = str(f.relative_to(repo))
            raw_bytes = f.read_bytes()
            bare_cr = raw_bytes.count(b"\r") - raw_bytes.count(b"\r\n")
            if bare_cr > 2 and bare_cr > raw_bytes.count(b"\n"):
                issues.append({"check": "post_line_endings_cr", "file": rel, "line": 1, "link": None, "page": None,
                               "fix": "convert line endings to LF (text unchanged)",
                               "note": f"{bare_cr} bare CR line breaks, no LF", "commit": commit(rel)})
            text = raw_bytes.decode("utf-8", "replace").lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
            m = _FM.match(text)
            if not m:
                first = text.split("\n", 1)[0][:40]
                issues.append({"check": "post_front_matter_broken", "file": rel, "line": 1, "link": None, "page": None,
                               "fix": None, "note": f"no front matter block; line 1: {first!r}", "commit": commit(rel)})
                continue
            try:
                data = yaml.load(m.group(1), Loader=_LOADER)
            except yaml.YAMLError as e:
                issues.append({"check": "post_front_matter_broken", "file": rel, "line": 1, "link": None, "page": None,
                               "fix": None, "note": str(e).splitlines()[0][:100], "commit": commit(rel)})
                continue
            if not isinstance(data, dict) or data.get("draft"):
                continue
            lang = f.name[len("index."):-len(".md")] if f.name != "index.md" else ""
            url = data.get("url")
            if url and not str(url).startswith("/"):
                issues.append({"check": "post_url_relative", "file": rel, "line": 1, "link": str(url), "fix": f"/{url}",
                               "page": None, "note": "published under a doubled language", "commit": commit(rel)})
            page = f"https://{host}{url}" if url and str(url).startswith("/") else None
            if url and str(url).startswith("/"):
                u = str(url).strip()
                if DATED_PATH.match(unquote(u)):
                    issues.append({"check": "post_url_dated", "file": rel, "line": 1, "link": u, "page": page,
                                   "fix": "url: /<section>/<english-slug>/ (no redirect needed when nothing links it)",
                                   "note": "dated WordPress address", "commit": commit(rel)})
                if not u.endswith("/") and not _PAGE_EXT.search(u):
                    issues.append({"check": "post_url_no_trailing_slash", "file": rel, "line": 1, "link": u,
                                   "page": page, "fix": f"url: {u}/", "note": "written without the trailing slash",
                                   "commit": commit(rel)})
                if not lang and (why := url_not_english(u, text[m.end():])):
                    issues.append({"check": "post_url_not_english", "file": rel, "line": 1, "link": u, "page": page,
                                   "fix": "drop the characters (– -> -, ® ’ removed); a new slug for a non-English one",
                                   "note": why, "commit": commit(rel)})
            for check, raw, n in link_url_problems(text, m.end(), host):
                fix = None
                if check == "link_no_trailing_slash":
                    fix = raw.split("#", 1)[0].split("?", 1)[0] + "/"
                issues.append({"check": check, "file": rel, "line": n, "link": raw, "page": page, "fix": fix,
                               "note": None, "commit": commit(rel)})
            if url and (unsafe_part(str(url), url=True)):
                issues.append({"check": "url_part_unsafe", "file": rel, "line": 1, "link": str(url), "page": page,
                               "fix": "remove the leading dot, # or backslash from the url",
                               "note": f"post url: {unsafe_part(str(url), url=True)}", "commit": commit(rel)})
            for key, base in (("tags", "tag"), ("categories", "categories")):
                for value in data.get(key) or []:
                    why = unsafe_part(str(value))
                    if why:
                        slug = "-".join(str(value).strip().lower().split())
                        issues.append({"check": "url_part_unsafe", "file": rel, "line": 1,
                                       "link": f"/{lang + '/' if lang else ''}{base}/{slug}/", "page": page,
                                       "fix": UNSAFE_FIX[why], "note": f"{key[:-1] if key == 'tags' else 'category'} "
                                                                      f"{str(value).strip()!r}: {why}",
                                       "commit": commit(rel)})
            taxonomy.setdefault(str(f.parent.relative_to(repo)), {})[lang] = (
                [str(t).strip() for t in data.get("tags") or []],
                [str(c).strip() for c in data.get("categories") or []],
                [k for k in data if k in TRANSLATED_TAXONOMY_KEYS], rel, page)
            fm_lines = m.group(0).count("\n")
            for n, head in body_h1(text[m.end():]):
                issues.append({"check": "post_body_h1", "file": rel, "line": fm_lines + n, "link": None, "page": page,
                               "fix": "make it ## or remove it when it repeats the title", "note": head[:80],
                               "commit": commit(rel)})
            for n, line in shortcodes_as_text(text[m.end():], sc_names):
                issues.append({"check": "post_shortcode_as_text", "file": rel, "line": fm_lines + n, "link": None,
                               "page": page, "fix": "write it {{< … >}}", "note": line, "commit": commit(rel)})
            for n, why, call in shortcode_params_broken(text[m.end():]):
                issues.append({"check": "post_shortcode_param_broken", "file": rel, "line": fm_lines + n,
                               "link": None, "page": page, "note": f"{why}: {call}", "commit": commit(rel),
                               "fix": "use the English parameter names of the English post" if "name" in why
                               else 'write the quote as the language\'s own mark (״, “ ”, «») or &quot;'})
            body = text[m.end():]
            if not lang and (why := body_cut_off(body)):
                issues.append({"check": "post_body_cut_off", "file": rel, "line": text.count("\n") + 1, "link": None,
                               "page": page, "fix": "restore the rest from the last version before the cut (git log)",
                               "note": why, "commit": commit(rel)})
            if lang and fence_count(body) % 2:  # English posts: post_body_cut_off
                issues.append({"check": "code_fence_misplaced", "file": rel, "line": 1, "link": None, "page": page,
                               "fix": "retranslate, or close the block as in the English post",
                               "note": "a code block is never closed", "commit": commit(rel)})
            for n, why in fence_problems(body):
                issues.append({"check": "code_fence_misplaced", "file": rel, "line": fm_lines + n, "link": None,
                               "page": page, "fix": "remove the stray ``` / put the text on its own line",
                               "note": why, "commit": commit(rel)})
            for n, span in link_text_replaced(body):
                issues.append({"check": "post_link_text_replaced", "file": rel, "line": fm_lines + n, "link": None,
                               "page": page, "note": f"link text runs {span} lines and holds code or a heading",
                               "fix": "write the link as one line: [the heading's text](#id) or "
                                      "[the post's title](url)",
                               "commit": commit(rel)})
            for n, heading in heading_id_broken(body):
                issues.append({"check": "post_heading_id_broken", "file": rel, "line": fm_lines + n, "link": None,
                               "page": page, "note": heading, "fix": "write the id as {#id} after the heading text",
                               "commit": commit(rel)})
            if lang and (hit := body_foreign_script(body, lang)):
                issues.append({"check": "translation_mixed_script", "file": rel, "line": fm_lines + hit[0],
                               "link": None, "page": page, "fix": "translate the word into the page's language",
                               "note": f"body: {hit[1]}", "commit": commit(rel)})
            for n, line in enumerate(text.split("\n"), 1):
                if line.startswith(("<<<<<<< ", ">>>>>>> ")):
                    issues.append({"check": "post_merge_conflict", "file": rel, "line": n, "link": None, "page": page,
                                   "fix": "resolve the conflict (keep the side that matches the English post)",
                                   "note": line[:60], "commit": commit(rel)})
            for n, name in secret_literals(body):
                issues.append({"check": "post_secret_literal", "file": rel, "line": fm_lines + n, "link": None,
                               "page": page, "fix": "replace with YOUR_CLIENT_ID / YOUR_CLIENT_SECRET; rotate the key",
                               "note": f"{name} = <value>", "commit": commit(rel)})
            for n, line in split_link_remainders(body):
                issues.append({"check": "link_split_remainder", "file": rel, "line": fm_lines + n, "link": None,
                               "page": page, "fix": "complete the link's URL, remove the remainder text",
                               "note": line, "commit": commit(rel)})
            for n, line in raw_html_dropped(body):
                issues.append({"check": "post_raw_html_dropped", "file": rel, "line": fm_lines + n, "link": None,
                               "page": page, "fix": "write the tag in backticks: **`<tag>`**", "note": line,
                               "commit": commit(rel)})
            esc = escaped_values(data)
            if esc:
                issues.append({"check": "post_front_matter_escaped", "file": rel, "line": 1, "link": None,
                               "page": page, "fix": 'write the value as "…"',
                               "note": f"{', '.join(esc)}: {str(data.get(esc[0].split('.')[-1]) or '')[:60]!r}",
                               "commit": commit(rel)})
            covers.setdefault(str(f.parent.relative_to(repo)), {})[lang] = (cover_image(data), rel, page)
            if cover_file_missing(repo, f.parent, cover_image(data), data.get("url"), lang):
                issues.append({"check": "post_cover_file_missing", "file": rel, "line": 1, "link": None, "page": page,
                               "fix": "add the file or name the one that exists (the English post's image)",
                               "note": cover_image(data), "commit": commit(rel)})
            if isinstance(data.get("tags"), list) and (why := tag_problem(data["tags"])):
                issues.append({"check": "post_tag_untidy", "file": rel, "line": 1, "link": None, "page": page,
                               "fix": "scripts/ops/tag_names.py --symbols, then --duplicates", "note": why,
                               "commit": commit(rel)})
            for k in keys_twice(m.group(1)):
                issues.append({"check": "post_front_matter_key_twice", "file": rel, "line": 1, "link": None,
                               "page": page, "fix": "keep the right line, delete the other", "note": f"{k}: twice",
                               "commit": commit(rel)})
            faqs_by.setdefault(str(f.parent.relative_to(repo)), {})[lang] = (
                {k: data[k] for k in ("faqs", "steps", "q", "a") if k in data}, rel, page)
            for field in ("title", "seoTitle", "description"):
                if lang and (why := foreign_script(str(data.get(field) or ""), lang)):
                    issues.append({"check": "translation_mixed_script", "file": rel, "line": 1, "link": None,
                                   "page": page, "fix": "translate the word into the page's language",
                                   "note": f"{field}: {why}", "commit": commit(rel)})
            for field, marks, val in front_matter_markup(data):
                issues.append({"check": "post_front_matter_markup", "file": rel, "line": 1, "link": None,
                               "page": page, "fix": f"remove {marks} from {field}",
                               "note": f"{field}: {val[:90]!r}", "commit": commit(rel)})
            if url:
                urls.setdefault(str(f.parent.relative_to(repo)), {})[lang] = (str(url).strip(), rel)
            for cat in data.get("categories") or []:
                cats_used.add(str(cat).strip().lower())
            title = str(data.get("seoTitle") or data.get("title") or "")
            desc = str(data.get("description") or data.get("summary") or "")
            for check, val, (lo, hi) in (("post_title_length", title, TITLE_LEN),
                                         ("post_description_length", desc, DESCRIPTION_LEN)):
                w = display_len(val)
                if not lo <= w <= hi:
                    issues.append({"check": check, "file": rel, "line": 1, "link": None, "page": page, "fix": None,
                                   "note": f"{'too long' if w > hi else 'too short'} (width {w}): {val[:80]!r}",
                                   "commit": commit(rel)})
            parts = Path(rel).parts[1:-1]  # under content/, without the file
            if main and parts and parts[0] not in main:
                issues.append({"check": "post_outside_main_sections", "file": rel, "line": 1, "link": None,
                               "page": page, "fix": f"move under content/{main[0]}/ (its url keeps the URL)",
                               "note": f"in content/{parts[0]}/; mainSections: {', '.join(main)}",
                               "commit": commit(rel)})
            for i in range(1, len(parts)):
                section_langs.setdefault("/".join(parts[:i]), set()).add(lang or default)
            if lang:
                stale_candidates.append((rel, str(f.parent.relative_to(repo) / "index.md"), page))
            elif page and data.get("date") and (d := iso_date(data["date"])):
                posts_by_date.append((d, page, rel))
            texts.setdefault(str(f.parent.relative_to(repo)), {})[lang] = (
                {k: str(data.get(k) or "") for k in ("seoTitle", "title", "description")}, rel, page)
        for _folder, by in sorted(covers.items()):
            en_img = (by.get("") or (None,))[0]
            for lang, (img, rel, page) in sorted(by.items()):
                if lang and en_img and not img:
                    issues.append({"check": "post_cover_lost", "file": rel, "line": 1, "link": None, "page": page,
                                   "fix": f"cover: with image: {en_img} (and alt, caption) indented under it",
                                   "note": "no cover image; the English post has one", "commit": commit(rel)})
        for _folder, by in sorted(faqs_by.items()):
            for lang, (data, rel, page) in sorted(by.items()):
                if why := faq_problem(data, by[""][0] if lang and "" in by else None):
                    issues.append({"check": "post_faq_damaged", "file": rel, "line": 1, "link": None, "page": page,
                                   "fix": "write faqs and steps in the structure of the English post", "note": why,
                                   "commit": commit(rel)})
        for _folder, by in sorted(taxonomy.items()):
            if "" not in by:
                continue
            en_tags, en_cats = by[""][0], by[""][1]
            for lang, (tags, cats, tkeys, rel, page) in sorted(by.items()):
                if not lang:
                    continue
                parts = []
                if tkeys:
                    parts.append(f"translated key {', '.join(tkeys)} (Hugo ignores it)")
                if en_tags and tags != en_tags:
                    parts.append("tags missing" if not tags else "tags differ")
                if en_cats and cats != en_cats:
                    parts.append("category missing" if not cats else f"category {', '.join(cats)!r}")
                if parts:
                    issues.append({"check": "translation_taxonomy_differs", "file": rel, "line": 1, "link": None,
                                   "page": page, "fix": "use the English post's tags and categories (keys in English)",
                                   "note": "; ".join(parts), "commit": commit(rel)})
        by_slug: dict[str, list[dict[str, str]]] = {}  # last url part -> [language -> url] of posts with that slug
        for by in urls.values():
            if "" in by:
                slug = by[""][0].strip("/").rsplit("/", 1)[-1].lower()
                by_slug.setdefault(slug, []).append({lg: u for lg, (u, _r) in by.items()})
        for it in issues:
            if it["check"] == "link_date_url" and not it["fix"]:
                p = unquote(urlsplit(it["link"]).path)
                lg = re.match(r"^/([a-z]{2,3}(?:-[a-z]+)?)/(?:19|20)\d\d/", p, re.I)
                hits = by_slug.get(p.strip("/").rsplit("/", 1)[-1].lower(), [])
                if len(hits) == 1:
                    found, code = hits[0], (lg.group(1) if lg else "")
                    target = effective_path(found[code], code) if code in found else found[""]
                    it["fix"] = target if target.endswith("/") else target + "/"
        issues += self.check_seo_titles_copied(host, texts, commit)
        issues += self.check_translated_urls(host, urls, commit)
        issues += self.check_duplicate_urls(host, urls, commit)
        issues += self.check_redirect_hides_post(host, urls)
        issues += self.check_stale(host, stale_candidates, commits, commit)
        issues += self.check_untranslated(host, texts, commit)
        issues += self.check_sections(host, section_langs, langs, default, commit)
        issues += self.check_categories(host, cats_used, commit)
        issues += self.check_languages(host, langs)
        issues += self.check_menu_ids(host, langs, (cfg.get("params") or {}).get("dynamicmenuid"))
        issues += self.check_slash(host, urls)
        issues += self.check_llms(host, posts_by_date)
        return issues, posts

    def front_matter_at(self, host: str, rev: str, rel: str) -> dict:
        text = self.git(host, "show", f"{rev}:{rel}").lstrip("\ufeff").replace("\r\n", "\n")
        m = _FM.match(text)
        try:
            data = yaml.load(m.group(1), Loader=_LOADER) if m else None
        except yaml.YAMLError:
            return {}
        return data if isinstance(data, dict) else {}

    def check_stale(self, host, candidates, commits, commit) -> list[dict]:
        """A translation whose English title or description was rewritten after the translation's last commit (the
        Blog Optimization Agent rewrote blog.conholdate.com's English titles in March 2026; the translations kept the
        old ones). The dates only pick candidates; the English values at the translation's last commit are then
        compared with today's, and only a rewrite counts (similarity below STALE_SIMILARITY), not a trim or a
        reformatting of the same text."""
        from difflib import SequenceMatcher

        if not candidates:
            return []
        changed = self.text_changes(host)
        repo, out, now_cache, then_cache = self.repos[host], [], {}, {}
        for rel, en, page in candidates:
            en_t, (tr_t, tr_commit) = changed.get(en), commits.get(rel, (0, None))
            if not (en_t and tr_t and tr_t < en_t and tr_commit):
                continue
            sha = tr_commit.split()[0]
            if en not in now_cache:
                now_cache[en] = self.front_matter_at(host, "HEAD", en) if (repo / en).is_file() else {}
            if (sha, en) not in then_cache:
                then_cache[(sha, en)] = self.front_matter_at(host, sha, en)
            now, then = now_cache[en], then_cache[(sha, en)]
            if not then:
                continue  # the English file did not exist (or sat elsewhere) at the translation's commit
            rewritten = []
            for keys in (("seoTitle", "title"), ("description", "summary")):
                old = str(next((then[k] for k in keys if then.get(k)), "") or "")
                new = str(next((now[k] for k in keys if now.get(k)), "") or "")
                if old and new and old != new and SequenceMatcher(None, old, new).ratio() < STALE_SIMILARITY:
                    rewritten.append(f"{keys[0]}: {old[:50]!r} -> {new[:50]!r}")
            if rewritten:
                out.append({"check": "translation_stale", "file": rel, "line": 1, "link": None, "page": page,
                            "fix": f"re-translate from {en}",
                            "note": f"English rewritten {time.strftime('%Y-%m-%d', time.gmtime(en_t))} after the "
                                    f"translation ({time.strftime('%Y-%m-%d', time.gmtime(tr_t))}); "
                                    + "; ".join(rewritten),
                            "commit": commit(rel)})
        return out

    def check_untranslated(self, host, texts, commit) -> list[dict]:
        """A translation whose seoTitle, title or description is the English value word for word (the crawl check
        title_untranslated sees only crawled pages; this reads every file). Words a translation keeps in English do not
        count (core/audit/keep_terms.py)."""
        keep = ((self.tenant.raw.get("audit") or {}).get("translation") or {}).get("keep_terms")
        out = []
        for folder in sorted(texts):
            by = texts[folder]
            if "" not in by:
                continue
            en = by[""][0]
            for lang, (vals, rel, page) in sorted(by.items()):
                if not lang:
                    continue
                same = [k for k, v in vals.items() if v and v == en.get(k) and looks_untranslated(v, host, keep)]
                if same:
                    out.append({"check": "post_text_untranslated", "file": rel, "line": 1, "link": None, "page": page,
                                "fix": f"translate {', '.join(same)}",
                                "note": "; ".join(f"{k} in English: {vals[k][:60]!r}" for k in same),
                                "commit": commit(rel)})
                bad = [(k, why) for k, v in vals.items() if (why := garbled_text(v, en.get(k) or ""))]
                if bad:
                    out.append({"check": "translation_text_garbled", "file": rel, "line": 1, "link": None,
                                "page": page, "fix": "retranslate the post (queue it in the translation sheet)",
                                "note": "; ".join(f"{k}: {why}: {vals[k][:60]!r}" for k, why in bad),
                                "commit": commit(rel)})
        return out

    def check_sections(self, host, section_langs, langs, default, commit) -> list[dict]:
        """A section whose _index.md exists only in English: Hugo builds the other languages' section pages on its own,
        and those are not linked to the English one as translations (no hreflang, no x-default; blog.conholdate.cloud
        titled them "Conholdate.Clouds")."""
        if any(isinstance(v, dict) and v.get("contentDir") for v in langs.values()):
            return []  # one folder per language: translations pair by path, not by file name
        repo, out = self.repos[host], []
        for section, have in sorted(section_langs.items()):
            d = repo / "content" / section
            if section.split("/")[0] in ("categories", "tags") or not (d / "_index.md").is_file():
                continue
            missing = sorted(lang for lang in have if lang != default and not (d / f"_index.{lang}.md").is_file())
            for lang in missing:
                rel = f"content/{section}/_index.md"
                out.append({"check": "section_index_untranslated", "file": f"content/{section}/_index.{lang}.md",
                            "line": 0, "link": None, "page": None, "fix": f"add content/{section}/_index.{lang}.md",
                            "note": f"{lang} posts in a section whose _index.md is English only",
                            "commit": commit(rel)})
        return out

    def check_categories(self, host, used, commit) -> list[dict]:
        out = []
        for f in sorted((self.repos[host] / "content" / "categories").glob("*/_index*.md")):
            rel = str(f.relative_to(self.repos[host]))
            text = f.read_text("utf-8", "replace")
            m = _FM.match(text.lstrip("\ufeff").replace("\r\n", "\n"))
            try:
                title = str((yaml.load(m.group(1), Loader=_LOADER) or {}).get("title") or "") if m else ""
            except yaml.YAMLError:
                title = ""
            names = {f.parent.name.lower(), title.strip().lower(), f.parent.name.lower().replace("-", " ")}
            if not names & used and not any(n.replace(" ", "-") == f.parent.name.lower() for n in used):
                out.append({"check": "category_page_unused", "file": rel, "line": 1, "link": None,
                            "page": f"https://{host}/categories/{f.parent.name}/", "fix": "delete the file",
                            "note": f"no post has category {title or f.parent.name!r}", "commit": commit(rel)})
        return out

    def check_languages(self, host, langs) -> list[dict]:
        out = []
        for code, v in langs.items():
            v = v if isinstance(v, dict) else {}
            code = str(code).lower()
            name = str(v.get("languageName") or "").strip()
            accepted = NATIVE_NAMES.get(code)
            if accepted and name and name.casefold() not in accepted:
                out.append({"check": "language_name_wrong", "file": "config.yml", "line": 0, "link": code,
                            "page": None, "fix": accepted[0][:1].upper() + accepted[0][1:],
                            "note": f"{code}: languageName {name!r}", "commit": None})
            if code.split("-")[0] in RTL and str(v.get("languageDirection") or "").lower() != "rtl":
                out.append({"check": "rtl_direction_missing", "file": "config.yml", "line": 0, "link": code,
                            "page": f"https://{host}/{code}/", "fix": "languageDirection: rtl",
                            "note": f"{code}: languageDirection {v.get('languageDirection') or 'not set'}",
                            "commit": None})
        return out

    def check_menu_ids(self, host, langs, ids) -> list[dict]:
        """The theme looks up params.dynamicmenuid by each language's languageCode and hands it to a menu script that
        splits it on "-" and accepts exactly two parts (venture, language): "x-zh-hant" draws no bar at all. A
        language without an id gets the default (English) menu."""
        if not isinstance(ids, dict) or not ids:
            return []
        out = []
        for code, v in langs.items():
            v = v if isinstance(v, dict) else {}
            key = str(v.get("languageCode") or code)
            mid = ids.get(key)
            page = f"https://{host}/{code}/" if code != "en" else f"https://{host}/"
            if mid is None:
                if str(code) != "en":
                    out.append({"check": "menu_id_missing", "file": "config.yml", "line": 0, "link": str(code),
                                "page": page, "fix": f"params.dynamicmenuid.{key}: <venture>-{key}",
                                "note": f"{code}: no menu id, so the English menu is shown", "commit": None})
                continue
            parts = str(mid).split("-")
            if len(parts) != 2:
                fix = f"{parts[0]}-zht" if key.lower() in ("zh-hant", "zh-tw") else f"{parts[0]}-{''.join(parts[1:])}"
                out.append({"check": "menu_id_invalid", "file": "config.yml", "line": 0, "link": str(code),
                            "page": page,
                            "fix": fix, "note": f"{code}: menu id {mid!r} has {len(parts)} parts; the menu script "
                            "rejects it and draws no bar", "commit": None})
            elif key.lower() in ("zh-hant", "zh-tw") and parts[1].lower() == "zh":
                out.append({"check": "menu_id_wrong_script", "file": "config.yml", "line": 0, "link": str(code),
                            "page": page, "fix": f"{parts[0]}-zht",
                            "note": f"{code}: menu id {mid!r} is the Simplified Chinese menu", "commit": None})
        return out

    def check_seo_titles_copied(self, host: str, texts: dict, commit) -> list[dict]:
        """English posts sharing one seoTitle: the post whose own title is closest keeps it, the others copied it."""
        import difflib

        groups: dict = {}
        for by in texts.values():
            if "" in by and by[""][0].get("seoTitle"):
                vals, rel, page = by[""]
                groups.setdefault(vals["seoTitle"].strip().lower(), []).append((vals, rel, page))
        out = []
        for posts in groups.values():
            if len(posts) < 2:
                continue
            posts.sort(key=lambda p: -difflib.SequenceMatcher(None, p[0]["title"].lower(),
                                                              p[0]["seoTitle"].lower()).ratio())
            for vals, rel, page in posts[1:]:
                out.append({"check": "post_seo_title_copied", "file": rel, "line": 1, "link": None, "page": page,
                            "fix": "remove the seoTitle (English and translations) or write one for this post",
                            "note": f"seoTitle {vals['seoTitle'][:60]!r} is also on {posts[0][1].split('/')[-2]}",
                            "commit": commit(rel)})
        return out

    def check_llms(self, host: str, posts: list) -> list[dict]:
        """The live llms.txt lists N posts; the newest N English posts should all be among them (12 Nov 2026: a
        hand-made file goes stale as posts and translations land daily). No llms.txt: the AI audit reports that."""
        if not posts:
            return []
        res = self.fetcher.get(f"https://{host}/llms.txt")
        body = res.body.decode("utf-8", "replace") if res.status == 200 and res.body else ""
        if not body or "<html" in body[:500].lower():
            return []
        out = []
        ctype = (res.headers or {}).get("content-type", "")
        if _NON_ASCII.search(body) and "charset" not in ctype.lower():  # browsers then guess and garble it
            out.append({"check": "llms_txt_charset", "file": "llms.txt", "line": 0, "link": f"https://{host}/llms.txt",
                        "page": f"https://{host}/llms.txt", "fix": "serve .txt as text/plain; charset=utf-8",
                        "note": f"content-type {ctype or 'missing'} for a file with non-ASCII text", "commit": None})
        listed = {u.rstrip("/") + "/" for u in re.findall(r"\]\((https?://[^)\s]+)\)", body)}
        # a file with "## Most read" first (26 Nov 2026) lists the newest posts only under "## Newest": count those
        section = re.search(r"^## Newest\n(.*?)(?=^## |\Z)", body, re.M | re.S)
        in_newest = ({u.rstrip("/") + "/" for u in re.findall(r"\]\((https?://[^)\s]+)\)", section.group(1))}
                     if section else listed)
        n = sum(1 for _, page, _ in posts if page.rstrip("/") + "/" in in_newest)
        newest = sorted(posts, reverse=True)[:max(n, 1)]
        return out + [{"check": "llms_txt_outdated", "file": "llms.txt", "line": 0, "link": page, "page": page,
                       "fix": "list it (generate llms.txt from the content at build)",
                       "note": f"post of {d} missing from llms.txt ({n} posts listed)", "commit": None}
                      for d, page, _ in newest if page.rstrip("/") + "/" not in listed]

    def check_slash(self, host: str, urls: dict) -> list[dict]:
        """A few URLs without their trailing slash (a post, the tags list): does the host forward them with a permanent
        redirect? S3 website hosting answers 302 for folders; Ceph behind BunnyCDN serves the page itself with 200
        (14 Dec 2026: the check then closed the issue on four blogs although nothing forwards)."""
        en = sorted(u for by in urls.values() if "" in by and (u := by[""][0]).startswith("/") and u != "/")
        paths = ([en[0]] if en else []) + ["/tags/"]
        out = []
        for p in paths:
            bare = "/" + p.strip("/")
            res = self.fetcher.get(f"https://{host}{quote(bare, safe='/%-._~')}")
            codes = res.redirect_statuses
            temporary = bool(codes) and codes[0] in (302, 307) and res.status == 200
            no_redirect = not codes and res.status == 200
            if temporary or no_redirect:
                out.append({"check": "slash_redirect_temporary", "file": "(host)", "line": 0, "link": bare,
                            "page": f"https://{host}{bare}", "fix": "301 to the URL with /",
                            "note": f"{codes[0]} to {res.final_url}" if temporary else "200 without a redirect",
                            "commit": None})
        return out

    def check_duplicate_urls(self, host: str, urls: dict[str, dict[str, tuple[str, str]]], commit=None) -> list[dict]:
        """Post files of different folders published under one path: Hugo writes only one of them, and which one can
        differ by language and build (blog.conholdate.com, 16 Nov 2026). One item per file, naming the other folder."""
        by_path: dict[str, list[tuple[str, str]]] = {}
        for folder, by in urls.items():
            for lang, (url, rel) in by.items():
                by_path.setdefault(effective_path(url, lang), []).append((folder, rel))
        issues = []
        for p, files in sorted(by_path.items()):
            if len({f for f, _ in files}) < 2:
                continue
            for folder, rel in sorted(files, key=lambda x: x[1]):
                others = sorted({f.rsplit("/", 1)[-1] for f, _ in files if f != folder})
                issues.append({"check": "post_url_duplicate", "file": rel, "line": 1, "link": p + "/",
                               "fix": "keep one post (delete or give the other its own url)",
                               "page": f"https://{host}{p}/", "note": "same URL as " + ", ".join(others),
                               "commit": commit(rel) if commit else self.last_commit(host, rel)})
        return issues

    def check_redirect_hides_post(self, host: str, urls: dict[str, dict[str, tuple[str, str]]]) -> list[dict]:
        """A Redirects.json source that is a published post URL: the redirect is answered before the page, so the post
        (often a translation added after the redirect, when the language page was still missing) cannot be opened.
        Self-redirects are reported as redirect_self_loop."""
        f = self.repos[host] / REDIRECTS
        if not f.is_file():
            return []
        posts: dict[str, tuple[str, str]] = {}
        for by in urls.values():
            for lang, (url, rel) in by.items():
                posts[effective_path(url, lang)] = (lang or "en", rel)
        blame = None
        issues = []
        for line, src, target in parse_pairs(f.read_text("utf-8", "replace").lstrip("\ufeff")):
            if not src.startswith("/"):
                continue
            path = "/" + unquote(urlsplit(src).path).strip("/")
            if path not in posts or (urlsplit(target).netloc == host
                                     and "/" + unquote(urlsplit(target).path).strip("/") == path):
                continue
            blame = blame if blame is not None else self.line_commits(host)
            lang, rel = posts[path]
            issues.append({"check": "redirect_hides_post", "file": REDIRECTS, "line": line, "link": src,
                           "page": f"https://{host}{path}/", "fix": "remove the entry",
                           "note": f"{lang} post {rel.rsplit('/', 2)[-2]} is published here; redirects to {target}",
                           "commit": blame.get(line)})
        return issues

    def check_translated_urls(self, host: str, urls: dict[str, dict[str, tuple[str, str]]], commit=None) -> list[dict]:
        """A translation is published at the English post's URL with only its language prefix added (SK, 2026-11-11:
        every post URL is English; a translated slug or another prefix is an error). Hugo adds the language prefix
        itself to a url without a leading slash, so effective paths are compared, not the raw front matter."""
        path = effective_path
        issues = []
        for folder in sorted(urls):
            by = urls[folder]
            if "" not in by:
                continue
            en = path(by[""][0], "")
            for lang, (url, rel) in sorted(by.items()):
                if not lang or not url.startswith("/"):
                    continue  # a url without a leading slash is reported once, as post_url_relative
                got, want = path(url, lang), f"/{lang}{en}"
                if got == want:
                    continue
                first, _, rest = got.lstrip("/").partition("/")
                if got == en:
                    note = "same URL as the English post (no language prefix)"
                elif first == lang:
                    note = "own slug (translated or changed)"
                elif "/" + rest == en:
                    note = f"language prefix {first} on a {lang} post"
                else:
                    note = "other"
                issues.append({"check": "translated_url_mismatch", "file": rel, "line": 1, "link": url,
                               "fix": want + "/", "page": f"https://{host}{got}/", "note": note,
                               "commit": commit(rel) if commit else self.last_commit(host, rel)})
        return issues

    def run(self) -> dict:
        started = time.monotonic()
        params = {"hosts": self.hosts, "sample": self.sample}
        self.run_id = self.store.start_run(self.tenant.property, AUDITOR, params)
        for host in self.hosts:
            red_issues, redirects = self.check_redirects(host)
            post_issues, posts = self.check_posts(host)
            issues = red_issues + post_issues
            self.results[host] = {"commit": self.last_commit(host, "."), "posts": posts, "redirects": redirects,
                                  "issues": issues}
            self.log(f"{host}: {len(issues)} issues, {posts} post files, redirects {redirects.get('live')}")
        report = {"tenant": self.tenant.property, "auditor": AUDITOR, "run_id": self.run_id, "params": params,
                  "requests": self.fetcher.requests, "duration_s": round(time.monotonic() - started, 1),
                  "stopped_early": False, "summary": summarize(self.results)}
        report["findings"] = self.findings()
        self.store.finish_run(self.run_id, {k: v for k, v in report.items() if k != "findings"})
        report["hosts"] = self.results
        return report

    def _finding(self, ids, check, host, urls, observed, locations, affected) -> dict:
        dimension, ftype, title, expected, tier, effort = CHECKS[check]
        template = (REDIRECTS if check.startswith("redirect") else TEMPLATES.get(check, "post"))
        f = make_finding(ids=ids, tenant=self.tenant.property, subdomain=host, template=template, dimension=dimension,
                         type=ftype, check=check, title=title, urls=urls, observed=observed, expected=expected,
                         affected_pages=affected, effort=effort, fix_tier=tier, fix_channel=self.fix_channels.get(host))
        f["evidence"]["locations"] = locations[:MAX_LOCATIONS]
        return f

    def findings(self) -> list[dict]:
        ids = FindingIds()
        out = []
        for host, r in sorted(self.results.items()):
            redirects = r["redirects"]
            entries = redirects.get("entries") or 0
            by_check: dict = {}
            for i in r["issues"]:
                by_check.setdefault(i["check"], []).append(i)
            for check, items in by_check.items():
                if check == "slash_redirect_temporary":  # a live request, not a file: show the URL to try
                    locs = [{"role": "live test", "url": i["page"], "note": f"answers {i['note']}; try: curl -I "
                             f"{i['page']}", "fix": i["fix"]} for i in items]
                else:
                    locs = [{"role": "file", "url": i["page"] or f"https://{host}/", "file": i["file"],
                             "line": i["line"], "note": i["note"], "fix": i["fix"], "commit": i.get("commit")}
                            for i in items]
                urls = [i["page"] for i in items if i["page"]][:10] or [f"https://{host}/"]
                notes = Counter(i["note"] for i in items).most_common(4)
                observed = (items[0]["note"] if check == "redirect_file_invalid" else
                            "Live test (CDN, not a repo file): " + "; ".join(f"{i['page']} answers {i['note']}"
                                                                              for i in items)
                            if check == "slash_redirect_temporary" else
                            f"{len(items):,} entries or files; " + ", ".join(f"{n}: {c:,}" for n, c in notes))
                affected = entries if check == "redirect_file_invalid" else len(items)
                out.append(self._finding(ids, check, host, urls, observed, locs, affected))
            live = redirects.get("live") or {}
            if live.get("not_working"):
                share = live["not_working"] / live["sampled"]
                urls = [f"https://{host}{s}" for s in live["failed"][:10]]
                observed = (f"{live['not_working']} of {live['sampled']} sampled sources return 404 without a redirect "
                            f"({live.get('redirected', 0)} redirect, {live.get('other', 0)} other); "
                            f"{live['eligible']:,} well-formed entries")
                locs = [{"role": "redirect", "url": f"https://{host}{s}", "note": "404, no redirect"}
                        for s in live["failed"]]
                f = self._finding(ids, "redirect_not_working", host, urls, observed, locs,
                                  round(live["eligible"] * share))
                f["evidence"]["live_sample"] = [live["not_working"], live["sampled"]]
                out.append(f)
        return out


def summarize(results: dict) -> dict:
    return {host: {"commit": r["commit"], "posts": r["posts"], "entries": r["redirects"].get("entries"),
                   "invalid": r["redirects"].get("invalid"), "broke_it": r["redirects"].get("broke_it"),
                   "live": {k: v for k, v in (r["redirects"].get("live") or {}).items() if k != "failed"},
                   "by_check": dict(Counter(i["check"] for i in r["issues"]))} for host, r in results.items()}


def audit(tenant, fetcher, store, **kw) -> dict:
    return RepoAudit(tenant, fetcher, store, **kw).run()


def import_report(findings_store, report: dict) -> dict:
    """Record a repo-file report in the findings store; the run checked its hosts in full."""
    return findings_store.import_run(report["findings"], f"{AUDITOR}-run{report['run_id']}", AUDITOR,
                                     hosts=report["params"]["hosts"], resolve_unsectioned=True)
