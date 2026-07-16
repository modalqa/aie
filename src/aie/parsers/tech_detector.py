"""Technology detection from web pages"""

import re
from typing import Dict, List, Optional, Set, Tuple

from bs4 import BeautifulSoup

from aie.core.base import PluginConfig
from aie.models import Technology


class TechnologyDetector:
    """Detect technologies used by a web application"""

    # Technology signatures: name -> (category, patterns)
    SIGNATURES: Dict[str, Tuple[str, List[str]]] = {
        # JavaScript Frameworks
        "React": ("Frontend Framework", [r"react", r"react\.dom", r"_react_root"]),
        "Vue.js": ("Frontend Framework", [r"vue\.", r"__vue__", r"vue-app"]),
        "Angular": ("Frontend Framework", [r"ng-app", r"angular", r"@angular/core"]),
        "Next.js": ("Frontend Framework", [r"next", r"__NEXT_DATA__", r"nextjs"]),
        "Nuxt.js": ("Frontend Framework", [r"nuxt", r"__NUXT__", r"nuxtjs"]),
        "Svelte": ("Frontend Framework", [r"svelte", r"_svelte"]),

        # Backend Frameworks
        "Express": ("Backend Framework", [r"express", r"node_modules/express"]),
        "Django": ("Backend Framework", [r"django", r"csrfmiddlewaretoken"]),
        "Flask": ("Backend Framework", [r"flask", r"jinja2"]),
        "FastAPI": ("Backend Framework", [r"fastapi", r"swagger-ui"]),
        "Rails": ("Backend Framework", [r"rails", r"data-turbolinks"]),
        "Laravel": ("Backend Framework", [r"laravel", r"_token"]),

        # CMS
        "WordPress": ("CMS", [r"wp-content", r"wp-includes", r"wordpress"]),
        "Shopify": ("E-commerce", [r"shopify", r"cdn\.shopify\.com"]),
        "Wix": ("CMS", [r"wix", r"wixstatic\.com"]),
        "Squarespace": ("CMS", [r"squarespace", r"squarespace\.com"]),

        # UI Libraries
        "Bootstrap": ("UI Framework", [r"bootstrap", r"cdn.*bootstrap"]),
        "Tailwind CSS": ("CSS Framework", [r"tailwind", r"tailwindcss"]),
        "Material UI": ("UI Framework", [r"@mui", r"material-ui", r"mui"]),
        "Ant Design": ("UI Framework", [r"ant-design", r"antd"]),
        "Chakra UI": ("UI Framework", [r"@chakra-ui", r"chakra-ui"]),

        # Analytics
        "Google Analytics": ("Analytics", [r"google-analytics\.com", r"gtag", r"ga\("]),
        "Segment": ("Analytics", [r"segment\.io", r"segment\.com", r"analytics\.js"]),
        "Mixpanel": ("Analytics", [r"mixpanel", r"cdn\.mxpnl\.com"]),
        "Hotjar": ("Analytics", [r"hotjar", r"static\.hotjar\.com"]),

        # CDN
        "Cloudflare": ("CDN", [r"cloudflare", r"cloudflarenoir\.com"]),
        "AWS CloudFront": ("CDN", [r"cloudfront\.net"]),
        "Akamai": ("CDN", [r"akamaized\.net", r"akamai"]),

        # Hosting/Cloud
        "Vercel": ("Hosting", [r"vercel", r"vercel\.app"]),
        "Netlify": ("Hosting", [r"netlify", r"netlify\.app"]),
        "AWS": ("Cloud", [r"aws-sdk", r"amazonaws\.com"]),
        "Google Cloud": ("Cloud", [r"googleapis\.com", r"gcp"]),
        "Azure": ("Cloud", [r"azure", r"windows\.net"]),

        # Databases (usually backend, but sometimes detectable)
        "Firebase": ("Backend", [r"firebase", r"firebaseapp\.com"]),
        "Supabase": ("Backend", [r"supabase", r"supabase\.co"]),

        # Authentication
        "Auth0": ("Authentication", [r"auth0", r"auth0\.com"]),
        "Okta": ("Authentication", [r"okta", r"oktacdn\.com"]),
        "Firebase Auth": ("Authentication", [r"firebase/auth"]),

        # Payment
        "Stripe": ("Payment", [r"stripe", r"js\.stripe\.com"]),
        "PayPal": ("Payment", [r"paypal", r"paypalobjects\.com"]),

        # Search
        "Algolia": ("Search", [r"algolia", r"algolianet"]),
        "Elasticsearch": ("Search", [r"elasticsearch", r"_elastic"]),
    }

    def __init__(self, config: Optional[PluginConfig] = None):
        self.config = config or PluginConfig()

    def detect(self, html: str, scripts: Optional[List[str]] = None) -> List[Technology]:
        """Detect technologies from HTML and scripts"""
        technologies: List[Technology] = []
        detected: Set[str] = set()

        soup = BeautifulSoup(html, "lxml")

        # Get all text to search
        search_text = html
        if scripts:
            search_text += " " + " ".join(scripts)

        # Check signatures
        for name, (category, patterns) in self.SIGNATURES.items():
            for pattern in patterns:
                if re.search(pattern, search_text, re.IGNORECASE):
                    if name not in detected:
                        technologies.append(Technology(
                            name=name,
                            category=category,
                            confidence=0.9,
                        ))
                        detected.add(name)
                    break

        # Additional detection from meta tags
        technologies.extend(self._detect_from_meta(soup))

        return technologies

    def _detect_from_meta(self, soup: BeautifulSoup) -> List[Technology]:
        """Detect technologies from meta tags"""
        technologies: List[Technology] = []

        generator = soup.find("meta", attrs={"name": "generator"})
        if generator:
            content = generator.get("content", "").lower()
            if "wordpress" in content:
                technologies.append(Technology(name="WordPress", category="CMS", confidence=0.95))
            elif "drupal" in content:
                technologies.append(Technology(name="Drupal", category="CMS", confidence=0.95))
            elif "joomla" in content:
                technologies.append(Technology(name="Joomla", category="CMS", confidence=0.95))

        return technologies
