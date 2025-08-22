import types

from webscraper import scraper


class DummyResponse:
    def __init__(self, text, status_code=200):
        self.text = text
        self.status_code = status_code

    def raise_for_status(self):
        if not (200 <= self.status_code < 300):
            raise Exception("status")


def test_happy_path_static(tmp_path, monkeypatch):
    """Test basic static HTML scraping."""
    html = "<html><body><h1>Hi</h1><p>Hello</p></body></html>"

    def fake_get(url, timeout, headers):
        return DummyResponse(html)

    monkeypatch.setattr(scraper.requests, "get", fake_get)

    out_file = tmp_path / "out.md"
    args = types.SimpleNamespace(
        url="http://example.com", 
        output=str(out_file),
        browser=False,  # Use static scraping
        headless=True,
        wait=3
    )
    monkeypatch.setattr(scraper, "parse_args", lambda: args)

    result = scraper.main()
    assert result == 0
    assert out_file.exists()
    content = out_file.read_text(encoding="utf-8")
    assert "# Hi" in content or "Hi" in content


def test_happy_path_browser(tmp_path, monkeypatch):
    """Test browser automation scraping with mocked Selenium."""
    html = "<html><body><h1>Browser Content</h1><p>JavaScript loaded</p></body></html>"
    
    class MockDriver:
        def __init__(self, service=None, options=None):
            pass
        
        def get(self, url):
            pass
        
        def set_page_load_timeout(self, timeout):
            pass
            
        @property
        def page_source(self):
            return html
            
        def quit(self):
            pass
    
    class MockWebDriverWait:
        def __init__(self, driver, timeout):
            pass
        
        def until(self, condition):
            pass
    
    class MockService:
        def __init__(self, path):
            pass
    
    class MockOptions:
        def add_argument(self, arg):
            pass
    
    class MockChromeDriverManager:
        def install(self):
            return "/fake/chromedriver"
    
    # Mock all Selenium imports
    mock_modules = {
        'selenium': types.ModuleType('selenium'),
        'selenium.webdriver': types.ModuleType('selenium.webdriver'),
        'selenium.webdriver.chrome': types.ModuleType('selenium.webdriver.chrome'),
        'selenium.webdriver.chrome.options': types.ModuleType('selenium.webdriver.chrome.options'),
        'selenium.webdriver.chrome.service': types.ModuleType('selenium.webdriver.chrome.service'),
        'selenium.webdriver.common': types.ModuleType('selenium.webdriver.common'),
        'selenium.webdriver.common.by': types.ModuleType('selenium.webdriver.common.by'),
        'selenium.webdriver.support': types.ModuleType('selenium.webdriver.support'),
        'selenium.webdriver.support.ui': types.ModuleType('selenium.webdriver.support.ui'),
        'selenium.webdriver.support.expected_conditions': types.ModuleType('selenium.webdriver.support.expected_conditions'),
        'webdriver_manager': types.ModuleType('webdriver_manager'),
        'webdriver_manager.chrome': types.ModuleType('webdriver_manager.chrome'),
    }
    
    for name, module in mock_modules.items():
        monkeypatch.setitem(__import__("sys").modules, name, module)
    
    # Set up the mocked attributes
    setattr(mock_modules['selenium.webdriver'], 'Chrome', MockDriver)
    setattr(mock_modules['selenium.webdriver.chrome.options'], 'Options', MockOptions)
    setattr(mock_modules['selenium.webdriver.chrome.service'], 'Service', MockService)
    setattr(mock_modules['selenium.webdriver.support.ui'], 'WebDriverWait', MockWebDriverWait)
    setattr(mock_modules['webdriver_manager.chrome'], 'ChromeDriverManager', MockChromeDriverManager)
    setattr(mock_modules['selenium.webdriver.common.by'], 'By', types.SimpleNamespace(TAG_NAME="tag_name"))
    
    # Mock time.sleep to speed up tests
    monkeypatch.setattr("time.sleep", lambda x: None)

    out_file = tmp_path / "out.md"
    args = types.SimpleNamespace(
        url="http://example.com", 
        output=str(out_file),
        browser=True,  # Use browser automation
        headless=True,
        wait=3
    )
    monkeypatch.setattr(scraper, "parse_args", lambda: args)

    result = scraper.main()
    assert result == 0
    assert out_file.exists()
    content = out_file.read_text(encoding="utf-8")
    assert "Browser Content" in content or "JavaScript loaded" in content


def test_fetch_error(monkeypatch):
    """Test error handling for failed HTTP requests."""
    def fake_get(url, timeout, headers):
        raise scraper.requests.RequestException("boom")

    monkeypatch.setattr(scraper.requests, "get", fake_get)
    args = types.SimpleNamespace(
        url="http://example.com", 
        output=None,
        browser=False,  # Use static scraping
        headless=True,
        wait=3
    )
    monkeypatch.setattr(scraper, "parse_args", lambda: args)

    rc = scraper.main()
    # Should return code 2 for fetch errors
    assert rc == 2


def test_browser_import_error(monkeypatch, tmp_path):
    """Test error handling when Selenium is not available."""
    # Simulate missing Selenium by making import fail
    def mock_fetch_with_browser(*args, **kwargs):
        raise RuntimeError("Browser automation requires 'selenium' and 'webdriver-manager'. Install them from requirements.txt")
    
    monkeypatch.setattr(scraper, "fetch_html_with_browser", mock_fetch_with_browser)
    
    out_file = tmp_path / "out.md"
    args = types.SimpleNamespace(
        url="http://example.com", 
        output=str(out_file),
        browser=True,  # Try to use browser automation
        headless=True,
        wait=3
    )
    monkeypatch.setattr(scraper, "parse_args", lambda: args)

    rc = scraper.main()
    # Should return code 4 for processing errors (RuntimeError)
    assert rc == 4


def test_markdownify_missing(monkeypatch, tmp_path):
    """Test error handling when markdownify is not available."""
    # Mock html_to_markdown to raise the expected RuntimeError
    def mock_html_to_markdown(html):
        raise RuntimeError("The 'markdownify' package is required. Install it from requirements.txt")
    
    monkeypatch.setattr(scraper, "html_to_markdown", mock_html_to_markdown)
    
    # Make requests return minimal html
    monkeypatch.setattr(scraper.requests, "get", lambda url, timeout, headers: DummyResponse("<p>x</p>"))

    out_file = tmp_path / "out.md"
    args = types.SimpleNamespace(
        url="http://example.com", 
        output=str(out_file),
        browser=False,  # Use static scraping
        headless=True,
        wait=3
    )
    monkeypatch.setattr(scraper, "parse_args", lambda: args)

    # Running main should surface our RuntimeError for missing markdownify
    rc = scraper.main()
    # Since html_to_markdown raises RuntimeError, main returns 4
    assert rc == 4
