"""Tests for core data models"""

import pytest
from datetime import datetime

from aie.models import (
    Entity,
    EntityType,
    KnowledgeGraph,
    Relationship,
    RelationshipType,
    AnalysisRequest,
    Job,
    JobStatus,
    Report,
    Insight,
    PageData,
    Technology,
    APIEndpoint,
)


class TestEntity:
    """Tests for Entity model"""

    def test_entity_creation(self):
        """Test basic entity creation"""
        entity = Entity(
            type=EntityType.PAGE,
            name="Test Page",
            url="https://example.com/page",
        )

        assert entity.id is not None
        assert entity.type == EntityType.PAGE
        assert entity.name == "Test Page"
        assert entity.url == "https://example.com/page"
        assert entity.properties == {}
        assert entity.discovered_at is not None

    def test_entity_with_properties(self):
        """Test entity with properties"""
        entity = Entity(
            type=EntityType.TECHNOLOGY,
            name="React",
            properties={"version": "18.0.0", "category": "Frontend"},
        )

        assert entity.properties["version"] == "18.0.0"
        assert entity.properties["category"] == "Frontend"


class TestKnowledgeGraph:
    """Tests for KnowledgeGraph model"""

    def test_graph_creation(self):
        """Test graph creation"""
        graph = KnowledgeGraph(application_url="https://example.com")

        assert graph.id is not None
        assert graph.application_url == "https://example.com"
        assert graph.entities == []
        assert graph.relationships == []

    def test_add_entity(self):
        """Test adding entities to graph"""
        graph = KnowledgeGraph(application_url="https://example.com")
        entity = Entity(type=EntityType.PAGE, name="Home", url="https://example.com")

        graph.add_entity(entity)

        assert len(graph.entities) == 1
        assert graph.entities[0] == entity

    def test_add_relationship(self):
        """Test adding relationships to graph"""
        graph = KnowledgeGraph(application_url="https://example.com")

        entity1 = Entity(type=EntityType.APPLICATION, name="App", url="https://example.com")
        entity2 = Entity(type=EntityType.PAGE, name="Home", url="https://example.com/home")

        graph.add_entity(entity1)
        graph.add_entity(entity2)

        relationship = Relationship(
            source_id=entity1.id,
            target_id=entity2.id,
            type=RelationshipType.CONTAINS,
        )
        graph.add_relationship(relationship)

        assert len(graph.relationships) == 1

    def test_get_entities_by_type(self):
        """Test filtering entities by type"""
        graph = KnowledgeGraph(application_url="https://example.com")

        page1 = Entity(type=EntityType.PAGE, name="Page 1")
        page2 = Entity(type=EntityType.PAGE, name="Page 2")
        api = Entity(type=EntityType.API, name="API")

        graph.add_entity(page1)
        graph.add_entity(page2)
        graph.add_entity(api)

        pages = graph.get_entities_by_type(EntityType.PAGE)
        assert len(pages) == 2

        apis = graph.get_entities_by_type(EntityType.API)
        assert len(apis) == 1


class TestAnalysisRequest:
    """Tests for AnalysisRequest model"""

    def test_request_creation(self):
        """Test analysis request creation"""
        request = AnalysisRequest(
            url="https://example.com",
            max_pages=100,
            max_depth=5,
        )

        assert "example.com" in str(request.url)  # HttpUrl normalizes with trailing slash
        assert request.max_pages == 100
        assert request.max_depth == 5
        assert request.capture_screenshots is True
        assert request.discover_apis is True

    def test_request_defaults(self):
        """Test default values"""
        request = AnalysisRequest(url="https://example.com")

        assert request.max_pages == 50
        assert request.max_depth == 3
        assert request.capture_screenshots is True


class TestJob:
    """Tests for Job model"""

    def test_job_creation(self):
        """Test job creation"""
        request = AnalysisRequest(url="https://example.com")
        job = Job(request=request)

        assert job.id is not None
        assert job.status == JobStatus.PENDING
        assert job.progress == 0.0
        assert job.request == request

    def test_job_status_transitions(self):
        """Test job status transitions"""
        job = Job(request=AnalysisRequest(url="https://example.com"))

        job.status = JobStatus.RUNNING
        assert job.status == JobStatus.RUNNING

        job.status = JobStatus.COMPLETED
        assert job.status == JobStatus.COMPLETED


class TestReport:
    """Tests for Report model"""

    def test_report_creation(self):
        """Test report creation"""
        report = Report(
            application_url="https://example.com",
            summary="Test summary",
            pages_discovered=10,
            apis_discovered=5,
            forms_discovered=3,
            knowledge_graph_id="test-graph-id",
        )

        assert report.id is not None
        assert report.summary == "Test summary"
        assert report.pages_discovered == 10
        assert report.technologies == []


class TestInsight:
    """Tests for Insight model"""

    def test_insight_creation(self):
        """Test insight creation"""
        insight = Insight(
            type="security",
            title="HTTP Form",
            description="Form submits over HTTP",
            evidence=["https://example.com/form"],
            severity="medium",
            recommendation="Use HTTPS",
        )

        assert insight.type == "security"
        assert insight.severity == "medium"
        assert len(insight.evidence) == 1


class TestPageData:
    """Tests for PageData model"""

    def test_page_data_creation(self):
        """Test page data creation"""
        page = PageData(
            url="https://example.com",
            title="Example",
            html="<html><body>Test</body></html>",
            links=["https://example.com/page1"],
            forms=[{"action": "/submit", "method": "POST"}],
        )

        assert page.url == "https://example.com"
        assert len(page.links) == 1
        assert len(page.forms) == 1


class TestTechnology:
    """Tests for Technology model"""

    def test_technology_creation(self):
        """Test technology creation"""
        tech = Technology(
            name="React",
            version="18.0.0",
            category="Frontend Framework",
            confidence=0.95,
        )

        assert tech.name == "React"
        assert tech.version == "18.0.0"
        assert tech.confidence == 0.95


class TestAPIEndpoint:
    """Tests for APIEndpoint model"""

    def test_api_endpoint_creation(self):
        """Test API endpoint creation"""
        api = APIEndpoint(
            url="https://api.example.com/users",
            method="GET",
            path="/users",
        )

        assert api.url == "https://api.example.com/users"
        assert api.method == "GET"
        assert api.path == "/users"
