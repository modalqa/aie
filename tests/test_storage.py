"""Tests for storage"""

import json
import tempfile
from pathlib import Path

import pytest

from aie.workflow.storage import Storage
from aie.models import KnowledgeGraph, Report, Entity, EntityType


class TestStorage:
    """Tests for Storage"""

    @pytest.fixture
    def storage(self):
        """Create storage with temp directory"""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Storage(tmpdir)

    @pytest.fixture
    def sample_graph(self):
        """Create a sample knowledge graph"""
        return KnowledgeGraph(
            application_url="https://example.com",
            entities=[
                Entity(type=EntityType.PAGE, name="Home", url="https://example.com/"),
            ],
        )

    @pytest.fixture
    def sample_report(self):
        """Create a sample report"""
        return Report(
            application_url="https://example.com",
            summary="Test summary",
            knowledge_graph_id="test-graph-id",
        )

    def test_save_and_load_graph(self, storage, sample_graph):
        """Test saving and loading a graph"""
        path = storage.save_graph(sample_graph)

        assert Path(path).exists()

        loaded = storage.load_graph(sample_graph.id)
        assert loaded is not None
        assert loaded.application_url == "https://example.com"
        assert len(loaded.entities) == 1

    def test_save_and_load_report(self, storage, sample_report):
        """Test saving and loading a report"""
        path = storage.save_report(sample_report)

        assert Path(path).exists()

        loaded = storage.load_report(sample_report.id)
        assert loaded is not None
        assert loaded.summary == "Test summary"

    def test_load_nonexistent_graph(self, storage):
        """Test loading a graph that doesn't exist"""
        result = storage.load_graph("nonexistent-id")
        assert result is None

    def test_load_nonexistent_report(self, storage):
        """Test loading a report that doesn't exist"""
        result = storage.load_report("nonexistent-id")
        assert result is None

    def test_list_graphs(self, storage, sample_graph):
        """Test listing saved graphs"""
        storage.save_graph(sample_graph)

        graphs = storage.list_graphs()
        assert sample_graph.id in graphs

    def test_list_reports(self, storage, sample_report):
        """Test listing saved reports"""
        storage.save_report(sample_report)

        reports = storage.list_reports()
        assert sample_report.id in reports

    def test_delete_graph(self, storage, sample_graph):
        """Test deleting a graph"""
        storage.save_graph(sample_graph)
        assert storage.load_graph(sample_graph.id) is not None

        result = storage.delete_graph(sample_graph.id)
        assert result is True
        assert storage.load_graph(sample_graph.id) is None

    def test_delete_report(self, storage, sample_report):
        """Test deleting a report"""
        storage.save_report(sample_report)
        assert storage.load_report(sample_report.id) is not None

        result = storage.delete_report(sample_report.id)
        assert result is True
        assert storage.load_report(sample_report.id) is None

    def test_delete_nonexistent(self, storage):
        """Test deleting something that doesn't exist"""
        result = storage.delete_graph("nonexistent")
        assert result is False

    def test_storage_dir_creation(self, storage):
        """Test that storage directories are created"""
        assert storage.graphs_dir.exists()
        assert storage.reports_dir.exists()
