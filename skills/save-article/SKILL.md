---
name: save-article
description: Extract the main readable content from a web article or blog post URL and save it as clean text, stripping navigation, ads, newsletter signups, related-post widgets, comment sections, and other clutter. Use this skill whenever the user gives a URL and wants to read it later, save it, archive it, clip it, get a clean/reader version, "declutter" a page, pull out just the article text, or convert a blog post or news story to Markdown or plain text — even if they don't say the word "extract." Also use for batches of article URLs.
license: Proprietary.
---

# Save Article

Turn a messy web article or blog post into clean, readable text — just the body, the title, and basic metadata, with the navigation, ads, popups, share buttons, newsletter forms, "related articles," and comment threads removed.

## When to use this

Trigger on any request that boils down to "give me the readable content of this page": save/clip/archive an article, make a reader-mode version, "get the text of this URL," convert a post to Markdown, or strip the clutter from a link. Works for a single URL or a list of them.

This is for *articles* — news stories, blog posts, essays, documentation pages, long-form writing. It is not the right tool for extracting structured data from arbitrary pages (product listings, tables, search results); for those, fetch and parse directly.

## Quick start

Run the bundled script with the URL:

```bash
python3 scripts/extract_article.py "https://example.com/some-article"
```

It fetches the page, extracts the main content, and saves a Markdown file in the current directory named after the article slug (e.g. `some-article.md`). The file starts with a small header (title, source URL, author, date when available) followed by the clean body.

The script prints a one-line summary to stderr — where it saved the file and the word count — so you can confirm and relay it to the user.

### Common options

- **Choose the output path:** `-o path/to/file.md` (the directory is created if needed).
- **Plain text instead of Markdown:** `--format txt`. Use this when the user explicitly wants plain text with no Markdown syntax; otherwise prefer Markdown, which keeps headings, lists, and links readable.
- **Print to stdout instead of saving:** `--stdout`. Useful when the user wants the text shown inline in the conversation rather than written to a file, or when you need to read and summarize it yourself.
- **Several URLs at once:** pass them all as arguments — `python3 scripts/extract_article.py URL1 URL2 URL3`. Each is saved to its own file.

## How it works (and what to do when it struggles)

The script uses [`trafilatura`](https://trafilatura.readthedocs.io/), a library purpose-built for main-content extraction, and will auto-install it on first run if it's missing (a quiet `pip install`). If installation isn't possible, it falls back to a built-in heuristic that strips `script`, `style`, `nav`, `header`, `footer`, `aside`, and `form` elements and keeps the largest article-like block — lower quality, but it still produces usable text without any dependencies.

A few situations need judgment rather than a rerun:

- **The output looks empty or truncated.** Many sites render the body with JavaScript or sit behind a paywall/consent wall, so the raw HTML the script sees has little real content. When this happens, fetch the page with the `WebFetch` tool instead — it renders more like a browser — and save its returned text yourself. Mention to the user that the page needed the fallback (e.g. paywalled or JS-rendered) so the result isn't a surprise.
- **The script reports a fetch error (403/blocked, timeout).** The site may be blocking automated requests. Try `WebFetch` as above before giving up.
- **The user wants a summary, not the full text.** Extract first (use `--stdout` so you get the text directly), then summarize from the clean content — it's far better input than raw HTML.

## Output format

Saved files use this shape so they're self-contained and easy to scan:

```markdown
# Article Title

> Source: https://original-url.com/article
> Author: Jane Doe · Published: 2026-01-15

[clean article body, with headings, paragraphs, lists, and links preserved]
```

Omit the author/date line fields that aren't available rather than printing blanks. For `--format txt`, the same header is rendered as plain lines without Markdown syntax.

After saving, tell the user the file path and a one-line confirmation (title and word count). Don't paste the entire article back into the conversation unless they asked to see it inline.
