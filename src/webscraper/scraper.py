#!/usr/bin/env python3
"""Simple web scraper: fetch a single webpage and render it as Markdown.

Supports both static HTML scraping and browser automation for JavaScript-heavy sites.

Usage:
    python -m webscraper <url> [-o output.md] [--browser] [--headless] [--wait SECONDS]

This module provides `main()` which the package runner calls.
"""
from __future__ import annotations

import argparse
import sys
import time
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


def fetch_html(url: str, timeout: int = 10) -> str:
    """Fetch HTML using simple HTTP requests (for static content)."""
    headers = {"User-Agent": "python-webscraper/1.0 (+https://github.com/)"}
    try:
        resp = requests.get(url, timeout=timeout, headers=headers)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as exc:
        # Add context and re-raise so callers can decide how to handle it
        raise requests.RequestException(f"Failed to fetch '{url}': {exc}") from exc


def fetch_html_with_browser(
    url: str, 
    headless: bool = True, 
    wait_time: int = 3,
    timeout: int = 30
) -> str:
    """Fetch HTML using browser automation (for JavaScript-heavy sites).
    
    Args:
        url: URL to fetch
        headless: Whether to run browser in headless mode
        wait_time: Seconds to wait for JavaScript to load
        timeout: Browser timeout in seconds
        
    Returns:
        Rendered HTML after JavaScript execution
        
    Raises:
        RuntimeError: If browser setup or page loading fails
    """
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service
    except ImportError as exc:
        raise RuntimeError(
            "Browser automation requires 'selenium' and 'webdriver-manager'. "
            "Install them from requirements.txt"
        ) from exc

    driver = None
    try:
        # Set up Chrome options
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Set up the driver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_page_load_timeout(timeout)
        
        # Navigate to the page
        driver.get(url)
        
        # Wait for the page to load and JavaScript to execute
        time.sleep(wait_time)
        
        # Try to wait for body element to be present (basic check)
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
        except Exception:
            # If explicit wait fails, continue anyway
            pass
            
        # Get the rendered HTML
        html = driver.page_source
        return html
        
    except Exception as exc:
        raise RuntimeError(f"Browser automation failed for '{url}': {exc}") from exc
    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass  # Ignore cleanup errors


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
    """Parse command-line arguments."""
    p = argparse.ArgumentParser(description="Fetch a webpage and render it as Markdown.")
    p.add_argument("url", help="The URL of the webpage to fetch")
    p.add_argument("-o", "--output", help="Output markdown file path (defaults to <host>_<path>.md)")
    p.add_argument("--browser", action="store_true", 
                   help="Use browser automation for JavaScript-heavy sites (slower but more complete)")
    p.add_argument("--headless", action="store_true", default=True,
                   help="Run browser in headless mode (default: True)")
    p.add_argument("--no-headless", dest="headless", action="store_false",
                   help="Run browser with GUI (for debugging)")
    p.add_argument("--wait", type=int, default=3, metavar="SECONDS",
                   help="Seconds to wait for JavaScript to load when using --browser (default: 3)")
    return p.parse_args()


def main() -> int:
    """Main entry point for the webscraper."""
    try:
        args = parse_args()
        url = args.url
        out = make_output_filename(url, args.output)

        # Choose fetching method based on arguments
        if args.browser:
            print("Using browser automation...")
            html = fetch_html_with_browser(url, headless=args.headless, wait_time=args.wait)
        else:
            print("Using simple HTTP request...")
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
