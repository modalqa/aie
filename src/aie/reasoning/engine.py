"""AI Provider agnostic reasoning engine"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from aie.models import Insight, KnowledgeGraph, Report
from aie.knowledge.graph_engine import GraphEngine


class AIProvider(ABC):
    """Abstract base class for AI providers"""

    @abstractmethod
    async def complete(self, prompt: str, system: Optional[str] = None) -> str:
        """Generate completion from prompt"""
        pass

    @abstractmethod
    async def analyze(self, knowledge: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze knowledge graph and return insights"""
        pass


class ReasoningEngine:
    """AI-agnostic reasoning engine"""

    def __init__(self, provider: Optional[AIProvider] = None):
        self.provider = provider
        self.graph_engine = GraphEngine()

    def set_provider(self, provider: AIProvider) -> None:
        """Set the AI provider"""
        self.provider = provider

    async def generate_summary(self, graph: KnowledgeGraph) -> str:
        """Generate a summary of the analyzed application"""
        if not self.provider:
            return self._generate_basic_summary(graph)

        stats = self.graph_engine.get_statistics(graph)
        prompt = f"""Analyze this web application and provide a concise summary.

Application: {graph.application_url}
Pages discovered: {stats['total_entities']}
Relationships: {stats['total_relationships']}
Technologies: {[e.name for e in graph.get_entities_by_type('technology')]}

Provide a 2-3 paragraph summary covering:
1. What the application appears to be
2. Key technologies detected
3. Notable findings
"""

        return await self.provider.complete(prompt, system="You are a software architecture analyst.")

    async def generate_insights(self, graph: KnowledgeGraph) -> List[Insight]:
        """Generate actionable insights from the knowledge graph"""
        if not self.provider:
            return self._generate_basic_insights(graph)

        stats = self.graph_engine.get_statistics(graph)

        prompt = f"""Analyze this web application and identify key insights.

Application: {graph.application_url}
Entity Types: {stats['entity_types']}

Identify:
1. Security considerations
2. Architecture patterns
3. Potential issues
4. Recommendations

Return as JSON array of insights with fields: type, title, description, severity (low/medium/high), recommendation
"""

        result = await self.provider.complete(prompt)

        # Parse insights (simplified - in production use structured output)
        insights: List[Insight] = []
        if "json" in result.lower():
            import json
            import re

            json_match = re.search(r"\[[\s\S]*\]", result)
            if json_match:
                try:
                    data = json.loads(json_match.group())
                    for item in data:
                        insights.append(Insight(**item))
                except Exception:
                    pass

        return insights or self._generate_basic_insights(graph)

    async def generate_report(self, graph: KnowledgeGraph) -> Report:
        """Generate a complete analysis report"""
        summary = await self.generate_summary(graph)
        insights = await self.generate_insights(graph)
        stats = self.graph_engine.get_statistics(graph)

        technologies = [
            e.name for e in graph.get_entities_by_type("technology")
        ]

        return Report(
            application_url=graph.application_url,
            summary=summary,
            technologies=technologies,
            pages_discovered=stats["entity_types"].get("page", 0),
            apis_discovered=stats["entity_types"].get("api", 0),
            forms_discovered=stats["entity_types"].get("form", 0),
            insights=insights,
            knowledge_graph_id=graph.id,
        )

    def _generate_basic_summary(self, graph: KnowledgeGraph) -> str:
        """Generate a basic summary without AI"""
        stats = self.graph_engine.get_statistics(graph)
        technologies = [e.name for e in graph.get_entities_by_type("technology")]

        summary = f"""# Analysis Summary

## Application: {graph.application_url}

### Statistics
- Total Entities: {stats['total_entities']}
- Total Relationships: {stats['total_relationships']}
- Pages Discovered: {stats['entity_types'].get('page', 0)}
- APIs Discovered: {stats['entity_types'].get('api', 0)}
- Forms Discovered: {stats['entity_types'].get('form', 0)}

### Technologies Detected
{', '.join(technologies) if technologies else 'None detected'}

### Entity Distribution
"""

        for etype, count in stats["entity_types"].items():
            if count > 0:
                summary += f"- {etype.replace('_', ' ').title()}: {count}\n"

        return summary

    def _generate_basic_insights(self, graph: KnowledgeGraph) -> List[Insight]:
        """Generate basic insights without AI"""
        insights: List[Insight] = []

        # Check for forms without HTTPS
        for entity in graph.entities:
            if entity.type == "form":
                action = entity.properties.get("action", "")
                if action and not action.startswith("https://"):
                    insights.append(Insight(
                        type="security",
                        title="Form submitting over HTTP",
                        description=f"Form on {entity.url} submits to non-HTTPS endpoint",
                        evidence=[action],
                        severity="medium",
                        recommendation="Consider using HTTPS for form submissions",
                    ))

        # Check for external links
        external_links = 0
        for rel in graph.relationships:
            if rel.type == "links_to":
                external_links += 1

        if external_links > 50:
            insights.append(Insight(
                type="architecture",
                title="High number of external links",
                description=f"Found {external_links} external links",
                severity="low",
                recommendation="Review link structure for better organization",
            ))

        return insights
