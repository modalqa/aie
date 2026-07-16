"""Core data models for AIE"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
from uuid import uuid4

from pydantic import BaseModel, Field, HttpUrl


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class EntityType(str, Enum):
    APPLICATION = "application"
    PAGE = "page"
    API = "api"
    FORM = "form"
    ASSET = "asset"
    TECHNOLOGY = "technology"
    AUTHENTICATION = "authentication"
    INFRASTRUCTURE = "infrastructure"
    DOCUMENTATION = "documentation"


class RelationshipType(str, Enum):
    CONTAINS = "contains"
    LINKS_TO = "links_to"
    SUBMITS_TO = "submits_to"
    CALLS = "calls"
    USES = "uses"
    AUTHENTICATES_WITH = "authenticates_with"
    HOSTED_ON = "hosted_on"
    REFERENCES = "references"


# === Base Entity ===

class Entity(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    type: EntityType
    name: str
    url: Optional[str] = None
    properties: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    discovered_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        use_enum_values = True


class Relationship(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    source_id: str
    target_id: str
    type: RelationshipType
    properties: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        use_enum_values = True


# === Knowledge Graph ===

class KnowledgeGraph(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    application_url: str
    entities: List[Entity] = Field(default_factory=list)
    relationships: List[Relationship] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def add_entity(self, entity: Entity) -> None:
        self.entities.append(entity)
        self.updated_at = datetime.utcnow()

    def add_relationship(self, relationship: Relationship) -> None:
        self.relationships.append(relationship)
        self.updated_at = datetime.utcnow()

    def get_entities_by_type(self, entity_type: EntityType) -> List[Entity]:
        return [e for e in self.entities if e.type == entity_type]

    def get_related_entities(self, entity_id: str) -> List[Tuple[Entity, Relationship]]:
        results = []
        for rel in self.relationships:
            if rel.source_id == entity_id:
                if target := next((e for e in self.entities if e.id == rel.target_id), None):
                    results.append((target, rel))
            elif rel.target_id == entity_id:
                if source := next((e for e in self.entities if e.id == rel.source_id), None):
                    results.append((source, rel))
        return results


# === Analysis Job ===

class AnalysisRequest(BaseModel):
    url: HttpUrl
    max_pages: int = Field(default=50, ge=1, le=500)
    max_depth: int = Field(default=3, ge=1, le=10)
    capture_screenshots: bool = True
    discover_apis: bool = True
    detect_technologies: bool = True
    include_assets: bool = True


class Insight(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    type: str
    title: str
    description: str
    evidence: List[str] = Field(default_factory=list)
    severity: Optional[str] = None
    recommendation: Optional[str] = None


class Report(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    application_url: str
    summary: str
    architecture: Optional[str] = None
    technologies: List[str] = Field(default_factory=list)
    pages_discovered: int = 0
    apis_discovered: int = 0
    forms_discovered: int = 0
    insights: List[Insight] = Field(default_factory=list)
    knowledge_graph_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Job(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    status: JobStatus = JobStatus.PENDING
    request: AnalysisRequest
    progress: float = 0.0
    current_step: Optional[str] = None
    report_id: Optional[str] = None
    graph_id: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        use_enum_values = True


# === Collector Models ===

class PageData(BaseModel):
    url: str
    title: Optional[str] = None
    html: str
    screenshot: Optional[bytes] = None
    links: List[str] = Field(default_factory=list)
    forms: List[Dict[str, Any]] = Field(default_factory=list)
    scripts: List[str] = Field(default_factory=list)
    stylesheets: List[str] = Field(default_factory=list)
    images: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Technology(BaseModel):
    name: str
    version: Optional[str] = None
    category: str
    confidence: float = 1.0


class APIEndpoint(BaseModel):
    url: str
    method: str = "GET"
    path: str
    parameters: List[Dict[str, Any]] = Field(default_factory=list)
    request_body: Optional[Dict[str, Any]] = None
    responses: Optional[Dict[str, Any]] = None
    discovered_from: Optional[str] = None
