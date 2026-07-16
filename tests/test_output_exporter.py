"""Tests for output exporter"""

import pytest

from aie.output.exporter import OutputExporter
from aie.models import Report, Insight, KnowledgeGraph, Entity, EntityType


class TestOutputExporter:
    """Tests for OutputExporter"""

    @pytest.fixture
    def exporter(self):
        """Create exporter instance"""
        return OutputExporter()

    @pytest.fixture
    def sample_report(self):
        """Create a sample report"""
        return Report(
            application_url="https://example.com",
            summary="This is a test application with React frontend.",
            technologies=["React", "Node.js", "PostgreSQL"],
            pages_discovered=10,
            apis_discovered=5,
            forms_discovered=3,
            insights=[
                Insight(
                    type="security",
                    title="HTTPS Available",
                    description="The application uses HTTPS",
                    severity="low",
                    recommendation="Consider enabling HSTS",
                )
            ],
            knowledge_graph_id="test-graph-id",
        )

    @pytest.fixture
    def sample_graph(self):
        """Create a sample knowledge graph"""
        graph = KnowledgeGraph(application_url="https://example.com")

        # Add entities
        app = Entity(type=EntityType.APPLICATION, name="Example App", url="https://example.com")
        page = Entity(type=EntityType.PAGE, name="Home", url="https://example.com/")

        graph.add_entity(app)
        graph.add_entity(page)

        return graph

    @pytest.mark.asyncio
    async def test_export_report_json(self, exporter, sample_report):
        """Test exporting report as JSON"""
        result = await exporter.export_report(sample_report, "json")

        assert "application_url" in result
        assert "example.com" in result
        assert "summary" in result

    @pytest.mark.asyncio
    async def test_export_report_markdown(self, exporter, sample_report):
        """Test exporting report as Markdown"""
        result = await exporter.export_report(sample_report, "markdown")

        assert "# Analysis Report" in result
        assert "## Summary" in result
        assert "## Statistics" in result
        assert "React" in result
        assert "Pages Discovered" in result

    @pytest.mark.asyncio
    async def test_export_report_html(self, exporter, sample_report):
        """Test exporting report as HTML"""
        result = await exporter.export_report(sample_report, "html")

        assert "<!DOCTYPE html>" in result
        assert "<html" in result
        assert "Analysis Report" in result

    @pytest.mark.asyncio
    async def test_export_graph_json(self, exporter, sample_graph):
        """Test exporting graph as JSON"""
        result = await exporter.export_graph(sample_graph, "json")

        assert "application_url" in result
        assert "entities" in result

    @pytest.mark.asyncio
    async def test_export_graph_mermaid(self, exporter, sample_graph):
        """Test exporting graph as Mermaid"""
        result = await exporter.export_graph(sample_graph, "mermaid")

        assert "```mermaid" in result
        assert "flowchart" in result
        assert "```" in result

    @pytest.mark.asyncio
    async def test_export_graph_plantuml(self, exporter, sample_graph):
        """Test exporting graph as PlantUML"""
        result = await exporter.export_graph(sample_graph, "plantuml")

        assert "@startuml" in result
        assert "@enduml" in result

    @pytest.mark.asyncio
    async def test_unsupported_format_raises_error(self, exporter, sample_report):
        """Test that unsupported format raises error"""
        with pytest.raises(ValueError):
            await exporter.export_report(sample_report, "xml")

    def test_supported_formats(self, exporter):
        """Test supported formats list"""
        assert "json" in OutputExporter.SUPPORTED_FORMATS
        assert "markdown" in OutputExporter.SUPPORTED_FORMATS
        assert "html" in OutputExporter.SUPPORTED_FORMATS
        assert "plantuml" in OutputExporter.SUPPORTED_FORMATS
        assert "mermaid" in OutputExporter.SUPPORTED_FORMATS
