"""FastAPI REST API routes"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from aie.models import (
    AnalysisRequest,
    Job,
    JobStatus,
    KnowledgeGraph,
    Report,
)
from aie.output.exporter import OutputExporter
from aie.reasoning.providers import get_default_provider
from aie.workflow.engine import JobManager, WorkflowEngine
from aie.workflow.storage import Storage


# Global instances
workflow_engine: WorkflowEngine | None = None
job_manager: JobManager | None = None
storage: Storage | None = None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Application lifespan manager"""
    global workflow_engine, job_manager, storage

    workflow_engine = WorkflowEngine()
    job_manager = JobManager(workflow_engine)
    storage = Storage()

    # Set AI provider from environment (uses DEFAULT_AI_PROVIDER env var)
    try:
        ai_provider = get_default_provider()
        workflow_engine.set_reasoning_provider(ai_provider)
    except Exception:
        pass  # AI provider not configured, will use basic reasoning

    yield

    # Cleanup
    workflow_engine = None
    job_manager = None
    storage = None


def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""
    app = FastAPI(
        title="AIE - Application Intelligence Engine",
        description="Transform software into structured intelligence",
        version="0.1.0",
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Health check
    @app.get("/health")
    async def health():
        return {"status": "healthy", "service": "AIE"}

    # Analysis endpoints
    @app.post("/analyze", response_model=dict)
    async def analyze(request: AnalysisRequest, background_tasks: BackgroundTasks):
        """Start a new analysis job"""
        if not job_manager:
            raise HTTPException(status_code=503, detail="Service not ready")

        job = await job_manager.create_job(request)
        await job_manager.start_job(job.id)

        return {
            "job_id": job.id,
            "status": job.status,
            "message": "Analysis started",
        }

    # Jobs endpoints
    @app.get("/jobs", response_model=list[dict])
    async def list_jobs():
        """List all jobs"""
        if not job_manager:
            raise HTTPException(status_code=503, detail="Service not ready")

        jobs = job_manager.list_jobs()
        return [
            {
                "id": j.id,
                "status": j.status,
                "url": str(j.request.url),
                "progress": j.progress,
                "current_step": j.current_step,
                "created_at": j.created_at.isoformat(),
            }
            for j in jobs
        ]

    @app.get("/jobs/{job_id}", response_model=dict)
    async def get_job(job_id: str):
        """Get job status"""
        if not job_manager:
            raise HTTPException(status_code=503, detail="Service not ready")

        job = job_manager.get_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        return {
            "id": job.id,
            "status": job.status,
            "url": str(job.request.url),
            "progress": job.progress,
            "current_step": job.current_step,
            "report_id": job.report_id,
            "graph_id": job.graph_id,
            "error": job.error,
            "created_at": job.created_at.isoformat(),
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
        }

    # Reports endpoints
    @app.get("/reports/{report_id}", response_model=dict)
    async def get_report(report_id: str):
        """Get a report"""
        if not workflow_engine:
            raise HTTPException(status_code=503, detail="Service not ready")

        # Try in-memory first
        for graph_id, (_, report) in workflow_engine._storage.items():
            if report and report.id == report_id:
                return report.model_dump(mode="json")

        # Try storage
        if storage:
            report = storage.load_report(report_id)
            if report:
                return report.model_dump(mode="json")

        raise HTTPException(status_code=404, detail="Report not found")

    @app.get("/reports/{report_id}/export")
    async def export_report(report_id: str, format: str = "markdown"):
        """Export report in various formats"""
        if not workflow_engine:
            raise HTTPException(status_code=503, detail="Service not ready")

        # Find report
        report = None
        for graph_id, (_, r) in workflow_engine._storage.items():
            if r and r.id == report_id:
                report = r
                break

        if not report and storage:
            report = storage.load_report(report_id)

        if not report:
            raise HTTPException(status_code=404, detail="Report not found")

        exporter = OutputExporter()
        content = await exporter.export_report(report, format)

        return {
            "report_id": report_id,
            "format": format,
            "content": content,
        }

    # Graph endpoints
    @app.get("/graph/{graph_id}", response_model=dict)
    async def get_graph(graph_id: str):
        """Get a knowledge graph"""
        if not workflow_engine:
            raise HTTPException(status_code=503, detail="Service not ready")

        graph = workflow_engine.get_graph(graph_id)
        if not graph and storage:
            graph = storage.load_graph(graph_id)

        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")

        return graph.model_dump(mode="json")

    @app.get("/graph/{graph_id}/statistics")
    async def get_graph_statistics(graph_id: str):
        """Get graph statistics"""
        if not workflow_engine:
            raise HTTPException(status_code=503, detail="Service not ready")

        stats = workflow_engine.get_statistics(graph_id)
        if not stats:
            raise HTTPException(status_code=404, detail="Graph not found")

        return stats

    @app.get("/graph/{graph_id}/export")
    async def export_graph(graph_id: str, format: str = "json"):
        """Export graph in various formats"""
        if not workflow_engine:
            raise HTTPException(status_code=503, detail="Service not ready")

        graph = workflow_engine.get_graph(graph_id)
        if not graph and storage:
            graph = storage.load_graph(graph_id)

        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")

        exporter = OutputExporter()
        content = await exporter.export_graph(graph, format)

        return {
            "graph_id": graph_id,
            "format": format,
            "content": content,
        }

    # Applications endpoints
    @app.get("/applications/{application_id}", response_model=dict)
    async def get_application(application_id: str):
        """Get application details"""
        if not workflow_engine:
            raise HTTPException(status_code=503, detail="Service not ready")

        graph = workflow_engine.get_graph(application_id)
        if not graph and storage:
            graph = storage.load_graph(application_id)

        if not graph:
            raise HTTPException(status_code=404, detail="Application not found")

        stats = workflow_engine.get_statistics(application_id)

        return {
            "id": graph.id,
            "url": graph.application_url,
            "entities_count": len(graph.entities),
            "relationships_count": len(graph.relationships),
            "statistics": stats,
            "created_at": graph.created_at.isoformat(),
        }

    return app


# For running directly
if __name__ == "__main__":
    import uvicorn

    app = create_app()
    uvicorn.run(app, host="0.0.0.0", port=8000)
