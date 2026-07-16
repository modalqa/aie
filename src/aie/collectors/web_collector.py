"""Website collector using Playwright and HTTP client"""

import asyncio
from typing import Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse

import httpx

from aie.core.base import BaseCollector, PluginConfig
from aie.models import PageData


class WebCollectorConfig(PluginConfig):
    """Configuration for web collector"""
    user_agent: str = "AIE/0.1 (Application Intelligence Engine)"
    timeout: int = 30
    max_concurrent: int = 5
    respect_robots: bool = True


class WebCollector(BaseCollector[str, List[PageData]]):
    """Collects web pages using Playwright and HTTP client"""

    name = "web_collector"
    version = "0.1.0"

    def __init__(self, config: Optional[WebCollectorConfig] = None):
        super().__init__(config)
        self.config = config or WebCollectorConfig()
        self._visited: Set[str] = set()
        self._playwright = None
        self._browser = None

    async def collect(self, start_url: str) -> List[PageData]:
        """Crawl a website starting from the given URL"""
        self._visited = set()
        pages: List[PageData] = []

        # Try Playwright first for JS-rendered content
        try:
            pages = await self._crawl_with_playwright(start_url)
        except ImportError:
            # Fallback to HTTP client
            pages = await self._crawl_with_httpx(start_url)

        return pages

    async def _crawl_with_playwright(self, start_url: str) -> List[PageData]:
        """Crawl using Playwright for JavaScript-rendered content"""
        from playwright.async_api import async_playwright

        pages: List[PageData] = []
        playwright = await async_playwright().start()

        try:
            browser = await playwright.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent=self.config.user_agent,
                ignore_https_errors=True,
            )
            page = await context.new_page()

            # Set timeout
            page.set_default_timeout(self.config.timeout * 1000)

            await self._crawl_page_playwright(
                page, start_url, pages, depth=0, max_depth=3
            )

        finally:
            await playwright.stop()

        return pages

    async def _crawl_page_playwright(
        self,
        page,
        url: str,
        pages: List[PageData],
        depth: int,
        max_depth: int,
    ) -> None:
        """Recursively crawl a page with Playwright"""
        if url in self._visited or depth > max_depth:
            return

        self._visited.add(url)

        try:
            response = await page.goto(url, wait_until="networkidle")
            if not response or response.status >= 400:
                return

            # Get page content
            html = await page.content()
            title = await page.title()

            # Extract links
            links = await page.query_selector_all("a[href]")
            extracted_links: List[str] = []
            for link in links:
                href = await link.get_attribute("href")
                if href:
                    full_url = urljoin(url, href)
                    if self._is_same_domain(full_url, url):
                        extracted_links.append(full_url)

            # Extract forms
            form_elements = await page.query_selector_all("form")
            forms: List[Dict[str, any]] = []
            for form in form_elements:
                form_data: Dict[str, any] = {
                    "action": await form.get_attribute("action"),
                    "method": await form.get_attribute("method") or "get",
                    "inputs": [],
                }
                inputs = await form.query_selector_all("input")
                for inp in inputs:
                    form_data["inputs"].append({
                        "name": await inp.get_attribute("name"),
                        "type": await inp.get_attribute("type") or "text",
                        "id": await inp.get_attribute("id"),
                    })
                forms.append(form_data)

            # Extract scripts
            scripts = await page.query_selector_all("script[src]")
            script_srcs: List[str] = []
            for script in scripts:
                src = await script.get_attribute("src")
                if src:
                    script_srcs.append(urljoin(url, src))

            # Extract stylesheets
            styles = await page.query_selector_all('link[rel="stylesheet"]')
            style_srcs: List[str] = []
            for style in styles:
                href = await style.get_attribute("href")
                if href:
                    style_srcs.append(urljoin(url, href))

            # Extract images
            images = await page.query_selector_all("img[src]")
            image_srcs: List[str] = []
            for img in images:
                src = await img.get_attribute("src")
                if src:
                    image_srcs.append(urljoin(url, src))

            page_data = PageData(
                url=url,
                title=title,
                html=html,
                links=extracted_links,
                forms=forms,
                scripts=script_srcs,
                stylesheets=style_srcs,
                images=image_srcs,
                metadata={
                    "status": response.status,
                    "content_type": response.headers.get("content-type", ""),
                },
            )
            pages.append(page_data)

            # Crawl linked pages
            for link in extracted_links[:10]:  # Limit concurrent crawls
                if link not in self._visited:
                    try:
                        await page.goto(link, wait_until="domcontentloaded")
                        await asyncio.sleep(0.5)  # Rate limiting
                        await self._crawl_page_playwright(
                            page, link, pages, depth + 1, max_depth
                        )
                    except Exception:
                        continue

        except Exception:
            pass

    async def _crawl_with_httpx(self, start_url: str) -> List[PageData]:
        """Fallback HTTP-based crawler"""
        pages: List[PageData] = []
        async with httpx.AsyncClient(
            timeout=self.config.timeout,
            headers={"User-Agent": self.config.user_agent},
            follow_redirects=True,
        ) as client:
            await self._crawl_page_httpx(client, start_url, pages, depth=0)
        return pages

    async def _crawl_page_httpx(
        self,
        client: httpx.AsyncClient,
        url: str,
        pages: List[PageData],
        depth: int,
        max_depth: int = 2,
    ) -> None:
        """Recursively crawl a page with httpx"""
        if url in self._visited or depth > max_depth:
            return

        self._visited.add(url)

        try:
            response = await client.get(url)
            if response.status_code >= 400:
                return

            page_data = PageData(
                url=str(response.url),
                html=response.text,
                metadata={
                    "status": response.status_code,
                    "content_type": response.headers.get("content-type", ""),
                },
            )
            pages.append(page_data)

            # Extract links from HTML
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, "lxml")

            links: List[str] = []
            for a in soup.find_all("a", href=True):
                full_url = urljoin(str(response.url), a["href"])
                if self._is_same_domain(full_url, str(response.url)):
                    links.append(full_url)

            # Crawl linked pages
            for link in list(set(links))[:20]:
                if link not in self._visited:
                    await self._crawl_page_httpx(client, link, pages, depth + 1)

        except Exception:
            pass

    def _is_same_domain(self, url1: str, url2: str) -> bool:
        """Check if two URLs are from the same domain"""
        try:
            parsed1 = urlparse(url1)
            parsed2 = urlparse(url2)
            return parsed1.netloc == parsed2.netloc
        except Exception:
            return False


class ScreenshotCollector(BaseCollector[str, bytes]):
    """Captures screenshots of web pages"""

    name = "screenshot_collector"
    version = "0.1.0"

    def __init__(self, config: Optional[WebCollectorConfig] = None):
        super().__init__(config)
        self.config = config or WebCollectorConfig()

    async def collect(self, url: str) -> bytes:
        """Capture a screenshot of the given URL"""
        try:
            from playwright.async_api import async_playwright

            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto(url, wait_until="networkidle")
                screenshot = await page.screenshot(full_page=True)
                await browser.close()
                return screenshot
        except ImportError:
            raise RuntimeError(
                "Playwright not installed. Install with: pip install playwright && playwright install"
            )
