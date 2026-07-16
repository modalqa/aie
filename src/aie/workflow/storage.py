"""Storage layer for persisting data"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from aie.models import KnowledgeGraph, Report


class Storage:
    """Simple file-based storage for graphs and reports"""

    def __init__(self, storage_dir: Optional[str] = None):
        self.storage_dir = Path(storage_dir or ".aie_storage")
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self.graphs_dir = self.storage_dir / "graphs"
        self.reports_dir = self.storage_dir / "reports"
        self.graphs_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def save_graph(self, graph: KnowledgeGraph) -> str:
        """Save knowledge graph to disk"""
        path = self.graphs_dir / f"{graph.id}.json"
        data = graph.model_dump(mode="json")
        with open(path, "w") as f:
            json.dump(data, f, indent=2, default=str)
        return str(path)

    def load_graph(self, graph_id: str) -> Optional[KnowledgeGraph]:
        """Load knowledge graph from disk"""
        path = self.graphs_dir / f"{graph_id}.json"
        if not path.exists():
            return None

        with open(path) as f:
            data = json.load(f)
        return KnowledgeGraph(**data)

    def save_report(self, report: Report) -> str:
        """Save report to disk"""
        path = self.reports_dir / f"{report.id}.json"
        data = report.model_dump(mode="json")
        with open(path, "w") as f:
            json.dump(data, f, indent=2, default=str)
        return str(path)

    def load_report(self, report_id: str) -> Optional[Report]:
        """Load report from disk"""
        path = self.reports_dir / f"{report_id}.json"
        if not path.exists():
            return None

        with open(path) as f:
            data = json.load(f)
        return Report(**data)

    def list_graphs(self) -> List[str]:
        """List all saved graph IDs"""
        return [p.stem for p in self.graphs_dir.glob("*.json")]

    def list_reports(self) -> List[str]:
        """List all saved report IDs"""
        return [p.stem for p in self.reports_dir.glob("*.json")]

    def delete_graph(self, graph_id: str) -> bool:
        """Delete a graph"""
        path = self.graphs_dir / f"{graph_id}.json"
        if path.exists():
            path.unlink()
            return True
        return False

    def delete_report(self, report_id: str) -> bool:
        """Delete a report"""
        path = self.reports_dir / f"{report_id}.json"
        if path.exists():
            path.unlink()
            return True
        return False
