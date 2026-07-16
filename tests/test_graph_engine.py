"""Tests for graph engine"""

import pytest

from aie.knowledge.graph_engine import GraphEngine
from aie.models import PageData, Technology, KnowledgeGraph


class TestGraphEngine:
    """Tests for GraphEngine"""

    @pytest.fixture
    def graph_engine(self):
        """Create a fresh graph engine"""
        return GraphEngine()

    @pytest.fixture
    def sample_pages(self):
        """Create sample page data"""
        return [
            PageData(
                url="https://example.com",
                title="Home",
                html="<html><body><a href='/about'>About</a><a href='/contact'>Contact</a></body></html>",
            ),
            PageData(
                url="https://example.com/about",
                title="About",
                html="<html><body><h1>About Us</h1></body></html>",
            ),
        ]

    @pytest.mark.asyncio
    async def test_build_graph_from_pages(self, graph_engine, sample_pages):
        """Test building a graph from pages"""
        graph = await graph_engine.build_graph("https://example.com", sample_pages)

        assert graph.application_url == "https://example.com"
        assert len(graph.entities) >= 3  # App + pages

        # Check for page entities
        from aie.models import EntityType
        page_entities = graph.get_entities_by_type(EntityType.PAGE)
        assert len(page_entities) >= 2  # At least the two sample pages

    @pytest.mark.asyncio
    async def test_build_graph_with_technologies(self, graph_engine):
        """Test building a graph with technologies"""
        pages = [
            PageData(
                url="https://example.com",
                title="Home",
                html="<html><body></body></html>",
            )
        ]
        technologies = [
            Technology(name="React", category="Frontend", confidence=0.95),
            Technology(name="Node.js", category="Backend", confidence=0.9),
        ]

        graph = await graph_engine.build_graph("https://example.com", pages, technologies)

        tech_entities = graph.get_entities_by_type("technology")
        assert len(tech_entities) == 2

    @pytest.mark.asyncio
    async def test_graph_statistics(self, graph_engine, sample_pages):
        """Test graph statistics calculation"""
        graph = await graph_engine.build_graph("https://example.com", sample_pages)
        stats = graph_engine.get_statistics(graph)

        assert "total_entities" in stats
        assert "total_relationships" in stats
        assert "entity_types" in stats
        assert stats["total_entities"] >= 3

    def test_to_networkx(self, graph_engine, sample_pages):
        """Test conversion to NetworkX graph"""
        import asyncio

        graph = asyncio.run(graph_engine.build_graph("https://example.com", sample_pages))
        nx_graph = graph_engine.to_networkx(graph)

        assert nx_graph.number_of_nodes() >= 3
        assert nx_graph.number_of_edges() >= 2

    @pytest.mark.asyncio
    async def test_form_entities(self, graph_engine):
        """Test that forms are properly converted to entities"""
        pages = [
            PageData(
                url="https://example.com/contact",
                title="Contact",
                html="""
                <html>
                <body>
                    <form action="/submit" method="POST">
                        <input name="email" type="email">
                        <input name="message" type="text">
                        <button type="submit">Send</button>
                    </form>
                </body>
                </html>
                """,
            )
        ]

        graph = await graph_engine.build_graph("https://example.com", pages)

        form_entities = graph.get_entities_by_type("form")
        assert len(form_entities) == 1
        assert "email" in str(form_entities[0].properties)

    @pytest.mark.asyncio
    async def test_relationships(self, graph_engine, sample_pages):
        """Test that relationships are created"""
        graph = await graph_engine.build_graph("https://example.com", sample_pages)

        assert len(graph.relationships) > 0

        # Check for contains relationship
        rel_type = lambda r: r.type if isinstance(r.type, str) else r.type.value
        contains_rels = [r for r in graph.relationships if rel_type(r) == "contains"]
        assert len(contains_rels) >= 2
