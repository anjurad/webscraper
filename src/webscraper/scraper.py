#!/usr/bin/env python3
"""Simple web scraper: fetch a single webpage and render it as Markdown.

Usage:
    python -m webscraper <url> [-o output.md]

This module provides `main()` which the package runner calls.
"""
from __future__ import annotations

import argparse
import sys
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


def fetch_html(url: str, timeout: int = 10) -> str:
    headers = {"User-Agent": "python-webscraper/1.0 (+https://github.com/)"}
    try:
        resp = requests.get(url, timeout=timeout, headers=headers)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as exc:
        # Add context and re-raise so callers can decide how to handle it
        raise requests.RequestException(f"Failed to fetch '{url}': {exc}") from exc


def clean_html(html: str) -> str:
    try:
        soup = BeautifulSoup(html, "html.parser")
        for el in soup(["script", "style", "noscript", "iframe"]):
            el.decompose()
        from bs4 import Comment
        for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
            comment.extract()
        return str(soup)
    except Exception as exc:
        # Parsing should rarely fail, but surface a clear error if it does
        raise RuntimeError(f"Error cleaning/parsing HTML: {exc}") from exc


def html_to_markdown(html: str) -> str:
    try:
        from markdownify import markdownify as md
    except Exception as exc:
        raise RuntimeError("The 'markdownify' package is required. Install it from requirements.txt") from exc
    return md(html, heading_style="ATX")


def make_output_filename(url: str, explicit_out: str | None) -> str:
    if explicit_out:
        return explicit_out
    parsed = urlparse(url)
    # Basic validation - ensure we have at least a network location
    if not parsed.netloc:
        raise ValueError(f"Invalid URL, cannot determine output filename: '{url}'")
    netloc = parsed.netloc.replace(":", "_")
    path = parsed.path.strip("/").replace("/", "_")
    name = netloc + ("_" + path if path else "")
    if not name:
        name = "output"
    if not name.endswith(".md"):
        name = name + ".md"
    return name


def write_file(path: str, content: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Fetch a webpage and render it as Markdown.")
    p.add_argument("url", help="The URL of the webpage to fetch")
    p.add_argument("-o", "--output", help="Output markdown file path (defaults to <host>_<path>.md)")
    return p.parse_args()


def main() -> int:
    try:
        args = parse_args()
        url = args.url
        out = make_output_filename(url, args.output)

        html = fetch_html(url)
        cleaned = clean_html(html)
        md_text = html_to_markdown(cleaned)

        write_file(out, md_text)

    except SystemExit:
        # argparse may call SystemExit on bad args; propagate the same exit code
        raise
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}", file=sys.stderr)
        return 2
    except ValueError as e:
        print(f"Invalid input: {e}", file=sys.stderr)
        return 2
    except RuntimeError as e:
        print(f"Processing error: {e}", file=sys.stderr)
        return 4
    except OSError as e:
        print(f"Error writing output file: {e}", file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        print("Operation cancelled by user", file=sys.stderr)
        return 130
    except Exception as e:
        # Catch-all for unexpected errors
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1

    print(f"Saved Markdown to: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
