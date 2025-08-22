# Simple Webscraper -> Markdown

A Python utility that fetches webpages and renders them as Markdown, with support for both static HTML and JavaScript-heavy sites.

## Features

- **Static HTML scraping**: Fast HTTP-based scraping for simple websites
- **Browser automation**: Selenium-based scraping for JavaScript-heavy sites (LinkedIn, SPAs, etc.)
- **Flexible output**: Automatic filename generation or custom output paths
- **Clean conversion**: Strips scripts, styles, and comments before Markdown conversion
- **Error handling**: Comprehensive error handling with specific return codes

## Requirements

- Python 3.11+
- Chrome browser (for browser automation)
- Create a virtual environment and install dependencies from `requirements.txt`

## Installation

```bash
# Create a virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# (optional) Install the package in editable mode
pip install -e .
```

## Usage

### Basic Static Scraping (Fast)

For simple websites with static HTML content:

```bash
python -m webscraper "https://example.com/article" -o article.md
```

### Browser Automation (JavaScript Support)

For JavaScript-heavy sites like LinkedIn, SPAs, or dynamic content:

```bash
# Basic browser automation
python -m webscraper "https://www.linkedin.com/in/username/" --browser

# With custom options
python -m webscraper "https://dynamic-site.com" --browser --headless --wait 5 -o output.md

# Non-headless mode (for debugging)
python -m webscraper "https://site.com" --browser --no-headless --wait 3
```

### Command-Line Options

- `--browser`: Use browser automation instead of simple HTTP requests
- `--headless`: Run browser in headless mode (default: True)
- `--no-headless`: Run browser with GUI (useful for debugging)
- `--wait SECONDS`: Time to wait for JavaScript to load (default: 3)
- `-o, --output FILE`: Specify output file path

## Examples

```bash
# Static scraping (fastest)
python -m webscraper "https://example.com"

# Browser automation for LinkedIn profile
python -m webscraper "https://www.linkedin.com/in/username/" --browser --wait 5

# Debug mode with visible browser
python -m webscraper "https://spa-app.com" --browser --no-headless --wait 10
```

## Development

### Running Tests

```bash
# From the project root with the venv activated
pytest -v
```

### Project Structure

```
src/webscraper/
├── __init__.py
├── __main__.py      # Package entry point
└── scraper.py       # Main scraping logic
tests/
└── test_scraper.py  # Test suite
```

## Notes

- **Static scraping** is faster and suitable for simple HTML sites
- **Browser automation** is slower but handles JavaScript, authentication walls, and dynamic content
- LinkedIn and similar professional networks often require authentication for full access
- The scraper strips scripts, styles, and comments before converting to Markdown
- Chrome browser is required for browser automation features

## Common Use Cases

| Website Type | Recommended Mode | Example |
|--------------|------------------|---------|
| Blog posts, news articles | Static | `python -m webscraper "https://blog.com/post"` |
| LinkedIn profiles | Browser | `python -m webscraper "https://linkedin.com/in/user" --browser` |
| Single Page Apps (SPAs) | Browser | `python -m webscraper "https://app.com" --browser --wait 5` |
| Documentation sites | Static | `python -m webscraper "https://docs.site.com/guide"` |
| Dynamic dashboards | Browser | `python -m webscraper "https://dashboard.com" --browser --wait 10` |
