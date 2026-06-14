#!/usr/bin/env python3
"""Extract the main readable content from an article URL and save it as clean text.

Strips navigation, ads, newsletter signups, share buttons, related-post widgets,
and comment sections, keeping just the title, body, and basic metadata.

Primary extractor is `trafilatura` (auto-installed on first run if missing).
If that's unavailable, a dependency-free heuristic fallback is used so the
script never hard-fails.

Usage:
    python3 extract_article.py URL [URL ...] [-o OUT] [--format md|txt] [--stdout]
"""
import argparse
import os
import re
import subprocess
import sys
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urlparse

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/123.0 Safari/537.36"
)


# --------------------------------------------------------------------------- #
# trafilatura path (preferred)                                                #
# --------------------------------------------------------------------------- #
def _try_import_trafilatura(allow_install=True):
    try:
        import trafilatura  # noqa: F401
        return trafilatura
    except ImportError:
        pass
    if not allow_install:
        return None
    # Quiet best-effort install. Fall back silently if it fails.
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--quiet", "trafilatura"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=180,
        )
        import trafilatura  # noqa: F401
        return trafilatura
    except Exception:
        return None


def extract_with_trafilatura(traf, url, fmt):
    downloaded = traf.fetch_url(url)
    if not downloaded:
        return None
    output_format = "txt" if fmt == "txt" else "markdown"
    body = traf.extract(
        downloaded,
        output_format=output_format,
        include_links=(fmt != "txt"),
        include_comments=False,
        include_tables=True,
        favor_precision=True,
    )
    if not body or not body.strip():
        return None
    meta = {}
    try:
        md = traf.extract_metadata(downloaded)
        if md:
            meta = {
                "title": md.title,
                "author": md.author,
                "date": md.date,
            }
    except Exception:
        pass
    return {"body": body.strip(), "meta": meta}


# --------------------------------------------------------------------------- #
# Dependency-free fallback                                                     #
# --------------------------------------------------------------------------- #
_DROP_TAGS = {"script", "style", "nav", "header", "footer", "aside", "form",
              "noscript", "svg", "button", "iframe"}
_BLOCK_TAGS = {"p", "div", "section", "article", "li", "br", "h1", "h2", "h3",
               "h4", "h5", "h6", "tr", "blockquote"}


class _TextExtractor(HTMLParser):
    """Collect visible text, skipping clutter tags. Tracks an 'article-ish'
    region so we can prefer the largest meaningful block."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.parts = []
        self.title = None
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in _DROP_TAGS:
            self.skip_depth += 1
        elif tag == "title":
            self._in_title = True
        elif tag in _BLOCK_TAGS and self.skip_depth == 0:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in _DROP_TAGS and self.skip_depth > 0:
            self.skip_depth -= 1
        elif tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title and not self.title:
            t = data.strip()
            if t:
                self.title = t
        if self.skip_depth == 0:
            text = data.strip()
            if text:
                self.parts.append(text + " ")


def extract_fallback(html, fmt):
    parser = _TextExtractor()
    try:
        parser.feed(html)
    except Exception:
        pass
    raw = "".join(parser.parts)
    # Collapse runs of blank lines and trailing spaces.
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in raw.split("\n")]
    lines = [ln for ln in lines if ln]
    body = "\n\n".join(lines)
    if not body.strip():
        return None
    return {"body": body.strip(), "meta": {"title": parser.title}}


def _ssl_context():
    import ssl
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        try:
            return ssl.create_default_context()
        except Exception:
            return None


def fetch_html(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    ctx = _ssl_context()
    try:
        with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.read().decode(charset, errors="replace")
    except urllib.error.URLError as e:
        # macOS python.org builds often ship without root certs. As a last
        # resort retry without verification so the fallback still works.
        if "CERTIFICATE_VERIFY_FAILED" in str(e):
            import ssl
            unverified = ssl._create_unverified_context()
            with urllib.request.urlopen(req, timeout=30, context=unverified) as resp:
                charset = resp.headers.get_content_charset() or "utf-8"
                return resp.read().decode(charset, errors="replace")
        raise


# --------------------------------------------------------------------------- #
# Output                                                                       #
# --------------------------------------------------------------------------- #
def slugify(text, fallback="article"):
    text = (text or "").lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text).strip("-")
    return (text or fallback)[:80]


def build_document(result, url, fmt):
    meta = result.get("meta") or {}
    title = (meta.get("title") or "").strip()
    author = (meta.get("author") or "").strip()
    date = (meta.get("date") or "").strip()
    body = result["body"]

    info = []
    info.append("Source: " + url)
    byline = []
    if author:
        byline.append("Author: " + author)
    if date:
        byline.append("Published: " + date)

    if fmt == "txt":
        head = []
        if title:
            head.append(title)
            head.append("=" * len(title))
        head.append("Source: " + url)
        if byline:
            head.append(" · ".join(byline))
        return "\n".join(head) + "\n\n" + body + "\n"

    # markdown
    head = []
    if title:
        head.append("# " + title)
        head.append("")
    head.append("> Source: " + url)
    if byline:
        head.append("> " + " · ".join(byline))
    head.append("")
    return "\n".join(head) + "\n" + body + "\n"


def default_path(result, url, fmt):
    meta = result.get("meta") or {}
    slug = meta.get("title")
    if not slug:
        path = urlparse(url).path.rstrip("/")
        slug = path.split("/")[-1] if path else urlparse(url).netloc
    ext = "txt" if fmt == "txt" else "md"
    return "{}.{}".format(slugify(slug), ext)


def process_url(url, traf, args, multi):
    fmt = args.format
    result = None
    if traf is not None:
        try:
            result = extract_with_trafilatura(traf, url, fmt)
        except Exception:
            result = None
    if result is None:
        try:
            html = fetch_html(url)
        except Exception as e:
            print("ERROR: could not fetch {} ({}). Try the WebFetch tool "
                  "for JS-rendered or blocked pages.".format(url, e),
                  file=sys.stderr)
            return False
        result = extract_fallback(html, fmt)
    if result is None or not result["body"].strip():
        print("ERROR: no readable content found at {}. The page may be "
              "paywalled or JavaScript-rendered — try the WebFetch tool."
              .format(url), file=sys.stderr)
        return False

    doc = build_document(result, url, fmt)
    word_count = len(result["body"].split())
    title = (result.get("meta") or {}).get("title") or "(untitled)"

    if args.stdout:
        sys.stdout.write(doc)
        if not doc.endswith("\n"):
            sys.stdout.write("\n")
        print("Extracted: {!r} ({} words) from {}".format(title, word_count, url),
              file=sys.stderr)
        return True

    if args.output and not multi:
        out_path = args.output
    elif args.output and multi:
        # Treat --output as a directory when multiple URLs are given.
        os.makedirs(args.output, exist_ok=True)
        out_path = os.path.join(args.output, default_path(result, url, fmt))
    else:
        out_path = default_path(result, url, fmt)

    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(doc)
    print("Saved: {} — {!r} ({} words)".format(out_path, title, word_count),
          file=sys.stderr)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+", help="One or more article URLs")
    ap.add_argument("-o", "--output",
                    help="Output file path (or directory when multiple URLs)")
    ap.add_argument("--format", choices=["md", "markdown", "txt"], default="md",
                    help="Output format (default: md)")
    ap.add_argument("--stdout", action="store_true",
                    help="Print extracted content to stdout instead of saving")
    ap.add_argument("--no-install", action="store_true",
                    help="Don't attempt to auto-install trafilatura")
    args = ap.parse_args()
    if args.format == "markdown":
        args.format = "md"

    traf = _try_import_trafilatura(allow_install=not args.no_install)
    if traf is None:
        print("Note: trafilatura unavailable; using built-in fallback "
              "extractor (lower quality).", file=sys.stderr)

    multi = len(args.urls) > 1
    ok = 0
    for url in args.urls:
        if process_url(url, traf, args, multi):
            ok += 1
    sys.exit(0 if ok == len(args.urls) else 1)


if __name__ == "__main__":
    main()
