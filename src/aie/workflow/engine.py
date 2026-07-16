"""Workflow orchestration engine"""

import asyncio
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from aie.collectors.web_collector import WebCollector
from aie.knowledge.graph_engine import GraphEngine
from aie.models import (
    AnalysisRequest,
    Job,
    JobStatus,
    KnowledgeGraph,
    Report,
)
from aie.parsers.tech_detector import TechnologyDetector
from aie.reasoning.engine import ReasoningEngine


class WorkflowEngine:
    """Orchestrates the analysis workflow"""

    def __init__(self):
        self.collector = WebCollector()
        self.graph_engine = GraphEngine()
        self.tech_detector = TechnologyDetector()
        self.reasoning_engine = ReasoningEngine()
        self._storage: Dict[str, Tuple[Optional[KnowledgeGraph], Optional[Report]]] = {}

    def set_reasoning_provider(self, provider) -> None:
        """Set the AI reasoning provider"""
        self.reasoning_engine.set_provider(provider)

    async def analyze(
        self,
        request: AnalysisRequest,
        progress_callback: Optional[Callable[[float, str], None]] = None,
    ) -> Tuple[KnowledgeGraph, Report]:
        """
        Run full analysis workflow:
        1. Collect pages
        2. Detect technologies
        3. Build knowledge graph
        4. Generate report
        """
        url = str(request.url)

        # Step 1: Collect pages
        if progress_callback:
            progress_callback(0.1, "Collecting pages...")
        else:
            print(f"[1/4] Collecting pages from {url}...")

        pages = await self.collector.collect(url)

        if progress_callback:
            progress_callback(0.3, f"Collected {len(pages)} pages")
        else:
            print(f"[2/4] Collected {len(pages)} pages, detecting technologies...")

        # Step 2: Detect technologies
        all_html = " ".join(p.html for p in pages)
        all_scripts: List[str] = []
        for p in pages:
            all_scripts.extend(p.scripts)

        technologies = self.tech_detector.detect(all_html, all_scripts)

        if progress_callback:
            progress_callback(0.5, f"Detected {len(technologies)} technologies")
        else:
            print(f"[3/4] Detected {len(technologies)} technologies")

        # Step 3: Build knowledge graph
        if progress_callback:
            progress_callback(0.6, "Building knowledge graph...")
        else:
            print("[4/4] Building knowledge graph...")

        graph = await self.graph_engine.build_graph(url, pages, technologies)

        # Step 4: Generate report
        if progress_callback:
            progress_callback(0.8, "Generating report...")
        else:
            print("[5/5] Generating AI-powered report...")

        report = await self.reasoning_engine.generate_report(graph)

        if progress_callback:
            progress_callback(1.0, "Analysis complete")
        else:
            print(f"[DONE] Analysis complete!")

        # Store results
        self._storage[graph.id] = (graph, report)
        report.knowledge_graph_id = graph.id

        return graph, report

    def get_graph(self, graph_id: str) -> Optional[KnowledgeGraph]:
        """Retrieve stored knowledge graph"""
        if result := self._storage.get(graph_id):
            return result[0]
        return None

    def get_report(self, graph_id: str) -> Optional[Report]:
        """Retrieve stored report"""
        if result := self._storage.get(graph_id):
            return result[1]
        return None

    def get_statistics(self, graph_id: str) -> Optional[Dict[str, Any]]:
        """Get graph statistics"""
        if graph := self.get_graph(graph_id):
            return self.graph_engine.get_statistics(graph)
        return None


class JobManager:
    """Manages analysis jobs"""

    def __init__(self, workflow_engine: WorkflowEngine):
        self.workflow_engine = workflow_engine
        self._jobs: Dict[str, Job] = {}
        self._background_tasks: Dict[str, asyncio.Task] = {}

    async def create_job(self, request: AnalysisRequest) -> Job:
        """Create a new analysis job"""
        job = Job(request=request)
        self._jobs[job.id] = job
        return job

    async def start_job(self, job_id: str) -> None:
        """Start job execution in background"""
        if job_id not in self._jobs:
            raise ValueError(f"Job {job_id} not found")

        job = self._jobs[job_id]
        job.status = JobStatus.RUNNING
        job.started_at = datetime.utcnow()

        async def run_analysis():
            try:
                # Update progress
                async def progress(p: float, step: str):
                    job.progress = p
                    job.current_step = step

                graph, report = await self.workflow_engine.analyze(
                    job.request,
                    progress_callback=progress,
                )

                job.status = JobStatus.COMPLETED
                job.report_id = report.id
                job.graph_id = graph.id
                job.completed_at = datetime.utcnow()

            except Exception as e:
                job.status = JobStatus.FAILED
                job.error = str(e)
                job.completed_at = datetime.utcnow()

        self._background_tasks[job_id] = asyncio.create_task(run_analysis())

    def get_job(self, job_id: str) -> Optional[Job]:
        """Get job by ID"""
        return self._jobs.get(job_id)

    def list_jobs(self) -> List[Job]:
        """List all jobs"""
        return list(self._jobs.values())
