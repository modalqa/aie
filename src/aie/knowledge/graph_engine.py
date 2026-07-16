"""Knowledge graph engine - transforms parsed data into structured entities"""

from typing import Any, Dict, List, Optional

import networkx as nx
from urllib.parse import urlparse

from aie.models import (
    Entity,
    EntityType,
    KnowledgeGraph,
    PageData,
    Relationship,
    RelationshipType,
    Technology,
    APIEndpoint,
)
from aie.parsers.html_parser import HTMLParser
from aie.parsers.tech_detector import TechnologyDetector


class GraphEngine:
    """Builds and manages the knowledge graph"""

    def __init__(self):
        self.parser = HTMLParser()
        self.tech_detector = TechnologyDetector()
        self._entity_index: Dict[str, Entity] = {}

    async def build_graph(
        self,
        url: str,
        pages: List[PageData],
        technologies: Optional[List[Technology]] = None,
        apis: Optional[List[APIEndpoint]] = None,
    ) -> KnowledgeGraph:
        """Build a knowledge graph from collected pages"""
        graph = KnowledgeGraph(application_url=url)
        self._entity_index = {}

        # Create application entity
        app_entity = Entity(
            type=EntityType.APPLICATION,
            name=urlparse(url).netloc,
            url=url,
            properties={"root_url": url},
        )
        graph.add_entity(app_entity)
        self._entity_index[url] = app_entity

        # Process each page
        for page in pages:
            await self._process_page(graph, page, app_entity.id)

        # Add technologies
        if technologies:
            for tech in technologies:
                tech_entity = Entity(
                    type=EntityType.TECHNOLOGY,
                    name=tech.name,
                    properties={
                        "version": tech.version,
                        "category": tech.category,
                        "confidence": tech.confidence,
                    },
                )
                graph.add_entity(tech_entity)
                graph.add_relationship(Relationship(
                    source_id=app_entity.id,
                    target_id=tech_entity.id,
                    type=RelationshipType.USES,
                ))

        # Add APIs
        if apis:
            for api in apis:
                api_entity = Entity(
                    type=EntityType.API,
                    name=api.path,
                    url=api.url,
                    properties={
                        "method": api.method,
                        "parameters": api.parameters,
                    },
                )
                graph.add_entity(api_entity)
                graph.add_relationship(Relationship(
                    source_id=app_entity.id,
                    target_id=api_entity.id,
                    type=RelationshipType.CONTAINS,
                ))

        return graph

    async def _process_page(
        self,
        graph: KnowledgeGraph,
        page: PageData,
        app_id: str,
    ) -> None:
        """Process a single page and add to graph"""
        parsed = await self.parser.parse(page)

        # Create page entity
        page_entity = Entity(
            type=EntityType.PAGE,
            name=parsed.get("title") or page.url,
            url=page.url,
            properties={
                "status": parsed.get("metadata", {}).get("status", 200),
                "metadata": parsed.get("metadata", {}),
                "opengraph": parsed.get("opengraph", {}),
                "scripts_count": len(parsed.get("scripts", [])),
                "stylesheets_count": len(parsed.get("stylesheets", [])),
            },
        )
        graph.add_entity(page_entity)
        self._entity_index[page.url] = page_entity

        # Link to application
        graph.add_relationship(Relationship(
            source_id=app_id,
            target_id=page_entity.id,
            type=RelationshipType.CONTAINS,
        ))

        # Process forms
        for form in parsed.get("forms", []):
            form_entity = Entity(
                type=EntityType.FORM,
                name=f"Form on {page.url}",
                url=page.url,
                properties={
                    "action": form.get("action"),
                    "method": form.get("method"),
                    "inputs": form.get("inputs", []),
                },
            )
            graph.add_entity(form_entity)

            # Form is on this page
            graph.add_relationship(Relationship(
                source_id=page_entity.id,
                target_id=form_entity.id,
                type=RelationshipType.CONTAINS,
            ))

            # Form submits to action
            if form.get("action"):
                action_url = form.get("action")
                if action_url in self._entity_index:
                    graph.add_relationship(Relationship(
                        source_id=form_entity.id,
                        target_id=self._entity_index[action_url].id,
                        type=RelationshipType.SUBMITS_TO,
                    ))

        # Process links (create relationships between pages)
        for link in parsed.get("links", [])[:50]:  # Limit to prevent explosion
            link_url = link.get("url")
            if not link_url:
                continue

            if link_url not in self._entity_index:
                # Create linked page entity (even if not crawled)
                linked_page = Entity(
                    type=EntityType.PAGE,
                    name=link.get("text") or link_url,
                    url=link_url,
                    properties={"discovered_from": page.url},
                )
                graph.add_entity(linked_page)
                self._entity_index[link_url] = linked_page

            graph.add_relationship(Relationship(
                source_id=page_entity.id,
                target_id=self._entity_index[link_url].id,
                type=RelationshipType.LINKS_TO,
            ))

    def to_networkx(self, graph: KnowledgeGraph) -> nx.DiGraph:
        """Convert to NetworkX graph for analysis"""
        nx_graph = nx.DiGraph()

        # Add nodes
        for entity in graph.entities:
            node_attrs: Dict[str, Any] = {
                "entity_type": entity.type if isinstance(entity.type, str) else entity.type.value,
                "name": entity.name,
                "url": entity.url,
            }
            node_attrs.update(entity.properties)
            nx_graph.add_node(entity.id, **node_attrs)

        # Add edges
        for rel in graph.relationships:
            rel_type = rel.type if isinstance(rel.type, str) else rel.type.value
            edge_attrs: Dict[str, Any] = {"relationship": rel_type}
            edge_attrs.update(rel.properties)
            nx_graph.add_edge(rel.source_id, rel.target_id, **edge_attrs)

        return nx_graph

    def get_statistics(self, graph: KnowledgeGraph) -> Dict[str, Any]:
        """Get graph statistics"""
        nx_graph = self.to_networkx(graph)

        return {
            "total_entities": len(graph.entities),
            "total_relationships": len(graph.relationships),
            "entity_types": {
                etype.value if isinstance(etype, EntityType) else etype: len(graph.get_entities_by_type(etype))
                for etype in EntityType
            },
            "graph_density": nx.density(nx_graph) if len(nx_graph) > 1 else 0,
            "is_connected": nx.is_weakly_connected(nx_graph) if len(nx_graph) > 1 else True,
            "diameter": (
                max(nx.dag_longest_path_length(nx_graph), 0)
                if nx.is_directed_acyclic_graph(nx_graph)
                else 0
            ),
        }
