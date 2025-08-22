import builtins
import io
import os
import types

import pytest

from webscraper import scraper


class DummyResponse:
    def __init__(self, text, status_code=200):
        self.text = text
        self.status_code = status_code

    def raise_for_status(self):
        if not (200 <= self.status_code < 300):
            raise Exception("status")


def test_happy_path(tmp_path, monkeypatch):
    html = "<html><body><h1>Hi</h1><p>Hello</p></body></html>"

    def fake_get(url, timeout, headers):
        return DummyResponse(html)

    monkeypatch.setattr(scraper.requests, "get", fake_get)

    out_file = tmp_path / "out.md"
    rc = scraper.main.__call__ if hasattr(scraper.main, "__call__") else scraper.main
    # Call main via direct invocation path: call functions used by CLI
    args = types.SimpleNamespace(url="http://example.com", output=str(out_file))
    # Monkeypatch parse_args to return our args
    monkeypatch.setattr(scraper, "parse_args", lambda: args)

    result = scraper.main()
    assert result == 0
    assert out_file.exists()
    content = out_file.read_text(encoding="utf-8")
    assert "# Hi" in content or "Hi" in content


def test_fetch_error(monkeypatch):
    def fake_get(url, timeout, headers):
        raise scraper.requests.RequestException("boom")

    monkeypatch.setattr(scraper.requests, "get", fake_get)
    args = types.SimpleNamespace(url="http://example.com", output=None)
    monkeypatch.setattr(scraper, "parse_args", lambda: args)

    rc = scraper.main()
    # Should return code 2 for fetch errors
    assert rc == 2


def test_markdownify_missing(monkeypatch, tmp_path):
    # Simulate markdownify import error by injecting a module that raises on import
    real_modules = dict(sys_modules_backup=__import__("sys").modules.copy())
    # Remove markdownify if present
    import sys

    sys.modules.pop("markdownify", None)

    # Create a dummy that raises ImportError when accessed
    monkeypatch.setitem(sys.modules, "markdownify", None)

    # Make requests return minimal html
    monkeypatch.setattr(scraper.requests, "get", lambda url, timeout, headers: DummyResponse("<p>x</p>"))

    out_file = tmp_path / "out.md"
    args = types.SimpleNamespace(url="http://example.com", output=str(out_file))
    monkeypatch.setattr(scraper, "parse_args", lambda: args)

    # Running main should surface our RuntimeError for missing markdownify
    rc = scraper.main()
    # Since html_to_markdown raises RuntimeError, main returns 4
    assert rc == 4
