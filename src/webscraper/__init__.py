"""webscraper package init.

This file re-exports the `main` function from `scraper` so the package can be
invoked via `python -m webscraper`.
"""
from .scraper import main

__all__ = ["main"]
