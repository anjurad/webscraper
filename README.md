# Simple Webscraper -> Markdown

A very small Python utility that fetches a single webpage and renders it as Markdown.

Requirements
- Python 3.x
- Install dependencies from `requirements.txt` (see below)

```markdown
# Simple Webscraper -> Markdown

A very small Python utility that fetches a single webpage and renders it as Markdown.

Requirements
- Python 3.11+
- Create a virtual environment and install dependencies from `requirements.txt` (see below)

Development install

```bash
# create a venv in the project (recommended)
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt

# (optional) install the package in editable mode so you can run it via `python -m webscraper`
python -m pip install -e .
```

Usage

Run the installed package as a module (recommended):

```bash
python -m webscraper "https://example.com/article" -o article.md
```

Or run the script directly (without installing the package):

```bash
python src/webscraper/scraper.py "https://example.com/article" -o article.md
```

Testing

```bash
# from the project root with the venv activated
python -m pip install pytest
pytest -q
```

Notes
- The scraper strips scripts/styles before converting HTML to Markdown.
- If you want features like image downloading, link rewriting, or concurrency, we can add them.

```
