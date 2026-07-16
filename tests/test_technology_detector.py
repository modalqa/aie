"""Tests for technology detector"""

import pytest

from aie.parsers.tech_detector import TechnologyDetector
from aie.models import Technology


class TestTechnologyDetector:
    """Tests for TechnologyDetector"""

    def test_detect_react(self):
        """Test React detection"""
        detector = TechnologyDetector()
        html = """
        <html>
        <head>
            <script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
        </head>
        <body>
            <div id="root"></div>
        </body>
        </html>
        """
        technologies = detector.detect(html)

        assert any(t.name == "React" for t in technologies)

    def test_detect_bootstrap(self):
        """Test Bootstrap detection"""
        detector = TechnologyDetector()
        html = """
        <html>
        <head>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container"></div>
        </body>
        </html>
        """
        technologies = detector.detect(html)

        assert any(t.name == "Bootstrap" for t in technologies)

    def test_detect_wordpress(self):
        """Test WordPress detection from meta tag"""
        detector = TechnologyDetector()
        html = """
        <html>
        <head>
            <meta name="generator" content="WordPress 6.0">
        </head>
        <body></body>
        </html>
        """
        technologies = detector.detect(html)

        assert any(t.name == "WordPress" for t in technologies)

    def test_detect_multiple_technologies(self):
        """Test detecting multiple technologies"""
        detector = TechnologyDetector()
        html = """
        <html>
        <head>
            <meta name="generator" content="WordPress 6.0">
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
        </head>
        <body></body>
        </html>
        """
        technologies = detector.detect(html)

        assert len(technologies) >= 2

    def test_detect_from_scripts(self):
        """Test detection from script tags"""
        detector = TechnologyDetector()
        html = "<html><body></body></html>"
        scripts = [
            "https://cdn.jsdelivr.net/npm/vue@3/dist/vue.global.js",
        ]

        technologies = detector.detect(html, scripts)

        assert any(t.name == "Vue.js" for t in technologies)

    def test_no_false_positives(self):
        """Test that unrelated content doesn't trigger detection"""
        detector = TechnologyDetector()
        html = """
        <html>
        <head><title>Tutorial</title></head>
        <body>
            <p>This is a simple tutorial page.</p>
        </body>
        </html>
        """
        technologies = detector.detect(html)

        # Should not detect React when there's no React code
        react_count = sum(1 for t in technologies if t.name == "React")
        assert react_count == 0
