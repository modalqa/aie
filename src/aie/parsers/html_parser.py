"""HTML parser for extracting structured data from web pages"""

import re
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from aie.core.base import BaseParser, PluginConfig
from aie.models import APIEndpoint, PageData


class HTMLParserConfig(PluginConfig):
    """Configuration for HTML parser"""
    extract_metadata: bool = True
    extract_opengraph: bool = True
    extract_json_ld: bool = True
    detect_api_patterns: bool = True


class FormData(BaseParser):
    """Extract form details from HTML"""

    name = "form_parser"
    version = "0.1.0"

    def __init__(self, config: Optional[HTMLParserConfig] = None):
        super().__init__(config)

    def parse(self, html: str, base_url: str) -> List[Dict[str, Any]]:
        """Extract forms from HTML"""
        soup = BeautifulSoup(html, "lxml")
        forms = []

        for form in soup.find_all("form"):
            form_data: Dict[str, Any] = {
                "action": urljoin(base_url, form.get("action", "")),
                "method": form.get("method", "get").upper(),
                "enctype": form.get("enctype", "application/x-www-form-urlencoded"),
                "id": form.get("id"),
                "class": form.get("class", []),
                "inputs": [],
                "buttons": [],
                "fieldsets": [],
            }

            # Extract inputs
            for inp in form.find_all(["input", "textarea", "select"]):
                input_data: Dict[str, Any] = {
                    "name": inp.get("name"),
                    "type": inp.get("type", "text"),
                    "id": inp.get("id"),
                    "class": inp.get("class", []),
                    "placeholder": inp.get("placeholder"),
                    "required": inp.has_attr("required"),
                    "autocomplete": inp.get("autocomplete"),
                }

                # Handle select options
                if inp.name == "select":
                    input_data["options"] = [
                        {"value": opt.get("value", ""), "text": opt.get_text(strip=True)}
                        for opt in inp.find_all("option")
                    ]

                form_data["inputs"].append(input_data)

            # Extract buttons
            for btn in form.find_all("button"):
                form_data["buttons"].append({
                    "type": btn.get("type", "submit"),
                    "text": btn.get_text(strip=True),
                })

            forms.append(form_data)

        return forms


class HTMLParser(BaseParser[PageData, Dict[str, Any]]):
    """Parse HTML pages into structured data"""

    name = "html_parser"
    version = "0.1.0"

    def __init__(self, config: Optional[HTMLParserConfig] = None):
        super().__init__(config)
        self.config = config or HTMLParserConfig()
        self._form_parser = FormData()

    async def parse(self, page: PageData) -> Dict[str, Any]:
        """Parse a PageData object into structured data"""
        soup = BeautifulSoup(page.html, "lxml")

        result: Dict[str, Any] = {
            "url": page.url,
            "title": page.title or self._extract_title(soup),
            "metadata": {},
            "opengraph": {},
            "json_ld": [],
            "links": [],
            "forms": [],
            "scripts": page.scripts,
            "stylesheets": page.stylesheets,
            "images": page.images,
            "apis": [],
        }

        # Extract metadata
        if self.config.extract_metadata:
            result["metadata"] = self._extract_metadata(soup)

        # Extract OpenGraph
        if self.config.extract_opengraph:
            result["opengraph"] = self._extract_opengraph(soup)

        # Extract JSON-LD
        if self.config.extract_json_ld:
            result["json_ld"] = self._extract_json_ld(soup)

        # Extract forms
        result["forms"] = self._form_parser.parse(page.html, page.url)

        # Extract links
        result["links"] = self._extract_links(soup, page.url)

        # Detect API patterns
        if self.config.detect_api_patterns:
            result["apis"] = self._detect_api_patterns(soup, page.url)

        return result

    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract page title"""
        title_tag = soup.find("title")
        return title_tag.get_text(strip=True) if title_tag else None

    def _extract_metadata(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract meta tags"""
        metadata: Dict[str, str] = {}

        # Standard meta tags
        for meta in soup.find_all("meta"):
            name = meta.get("name") or meta.get("property", "")
            content = meta.get("content", "")
            if name:
                metadata[name] = content

        # Links
        for link in soup.find_all("link"):
            rel = link.get("rel", [])
            if isinstance(rel, str):
                rel = [rel]
            if "canonical" in rel:
                metadata["canonical"] = link.get("href", "")

        return metadata

    def _extract_opengraph(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract OpenGraph meta tags"""
        opengraph: Dict[str, str] = {}

        for meta in soup.find_all("meta", property=re.compile(r"^og:")):
            property_name = meta.get("property", "").replace("og:", "")
            content = meta.get("content", "")
            opengraph[property_name] = content

        return opengraph

    def _extract_json_ld(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract JSON-LD structured data"""
        json_ld: List[Dict[str, Any]] = []

        for script in soup.find_all("script", type="application/ld+json"):
            try:
                import json
                data = json.loads(script.string or "")
                if isinstance(data, list):
                    json_ld.extend(data)
                else:
                    json_ld.append(data)
            except Exception:
                pass

        return json_ld

    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, Any]]:
        """Extract links with metadata"""
        links: List[Dict[str, Any]] = []
        base_domain = urlparse(base_url).netloc

        for a in soup.find_all("a", href=True):
            href = urljoin(base_url, a["href"])

            # Only include same-domain links for now
            if urlparse(href).netloc == base_domain:
                link_data: Dict[str, Any] = {
                    "url": href,
                    "text": a.get_text(strip=True),
                    "rel": a.get("rel", []),
                    "id": a.get("id"),
                    "class": a.get("class", []),
                }
                links.append(link_data)

        return links

    def _detect_api_patterns(self, soup: BeautifulSoup, base_url: str) -> List[APIEndpoint]:
        """Detect potential API endpoints from the page"""
        apis: List[APIEndpoint] = []
        base_domain = urlparse(base_url).netloc

        # Common API URL patterns
        api_patterns = [
            r"/api/v\d*/?",
            r"/api/[\w\-]+",
            r"/graphql",
            r"/rest/[\w\-]+",
            r"/wp-json/",
            r"/swagger",
            r"/openapi",
            r"/favicon\.ico",  # API discovery hints
        ]

        # Check scripts for API calls
        for script in soup.find_all("script"):
            if not script.string:
                continue

            for pattern in api_patterns:
                matches = re.findall(
                    rf'["\']?({re.escape(base_domain)}{pattern}[^"\'\\s]*)["\']?',
                    script.string,
                    re.IGNORECASE,
                )
                for match in matches:
                    apis.append(APIEndpoint(
                        url=match if match.startswith("http") else f"https://{match}",
                        path=match.split(base_domain)[-1] if base_domain in match else match,
                        discovered_from="javascript",
                    ))

        # Check links for API endpoints
        for a in soup.find_all("a", href=True):
            href = a["href"]
            for pattern in api_patterns:
                if re.search(pattern, href, re.IGNORECASE):
                    apis.append(APIEndpoint(
                        url=urljoin(base_url, href),
                        path=href,
                        discovered_from="link",
                    ))

        return apis
