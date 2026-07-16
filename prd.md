# Product Requirements Document (PRD)

> Product Name: Application Intelligence Engine (AIE)
>
> Version: 0.1 (Draft)
>
> Status: Vision & MVP
>
> Author: Faris Kurnia
>
> Last Updated: July 2026

---

# 1. Vision

Build an engine that can understand any software system.

Rather than merely crawling websites or scanning source code, AIE continuously builds a structured understanding of applications, APIs, infrastructure, documentation, and public assets, enabling AI to reason over software as humans do.

The engine should become the foundation for multiple products including security analysis, architecture documentation, QA automation, compliance, and software discovery.

---

# 2. Mission

Transform unstructured software assets into structured knowledge that AI can understand and reason about.

---

# 3. Problem Statement

Modern software ecosystems contain massive amounts of information:

- Websites
- APIs
- Source Code
- Documentation
- Infrastructure
- Cloud Resources
- CI/CD
- Logs

Although these assets are accessible, there is no unified engine capable of continuously understanding how they relate to one another.

Existing tools specialize in isolated domains:

- Vulnerability scanners
- API scanners
- Documentation generators
- Architecture tools
- Source code analyzers

Very few systems build a continuously evolving knowledge graph representing an application's complete intelligence.

---

# 4. Vision Statement

AIE aims to become the "Operating System for Understanding Software."

---

# 5. Goals

Primary Goals

- Discover application assets
- Understand relationships
- Build knowledge graph
- Generate AI context
- Produce actionable insights
- Enable AI reasoning

Secondary Goals

- Plugin architecture
- Provider agnostic AI
- Headless engine
- API-first
- Event driven

---

# 6. Non Goals

The MVP will NOT include

- Vulnerability exploitation
- Active penetration testing
- Malware analysis
- Reverse engineering binaries
- Offensive security features

AIE focuses on understanding software systems.

---

# 7. Product Principles

## Engine First

Everything should be accessible via API.

Dashboard is optional.

---

## AI Provider Agnostic

The engine must support multiple AI providers.

Examples

- MiniMax
- GPT
- Claude
- Gemini
- Open Source Models

---

## Plugin Driven

Every capability is implemented as a plugin.

Examples

- Playwright
- GitHub
- GitLab
- Docker
- OpenAPI
- HAR
- APK
- Kubernetes

---

## Structured Knowledge

Never rely solely on AI memory.

Every discovered entity should become structured data.

---

## Explainable

Every insight should include evidence.

---

# 8. High Level Architecture

                  +--------------------+
                  |   API / CLI / MCP  |
                  +----------+---------+
                             |
                             ▼
                +---------------------------+
                | Application Intelligence  |
                |         Engine            |
                +-------------+-------------+
                              |
      ---------------------------------------------------------
      |            |            |            |                 |
      ▼            ▼            ▼            ▼                 ▼

 Collector    Parser      Knowledge     Reasoning       Workflow

      |            |            |            |                 |

      ---------------------------------------------------------

                              |
                              ▼

                         Output Layer

---

# 9. Core Components

## 9.1 Collector Engine

Responsibilities

- Crawl websites
- Visit pages
- Capture screenshots
- Collect HTML
- Collect JavaScript
- Discover forms
- Discover APIs
- Discover assets

Possible implementations

- Playwright
- HTTP Client

---

## 9.2 Parsing Engine

Responsibilities

Extract

- Pages
- Links
- Forms
- Headers
- Metadata
- JavaScript
- APIs
- Assets

Output

Structured JSON

---

## 9.3 Knowledge Engine

Transforms extracted data into entities.

Examples

Application

↓

Page

↓

Form

↓

API

↓

Authentication

↓

Upload

↓

Storage

Relationships are preserved.

---

## 9.4 Reasoning Engine

Consumes structured knowledge.

Produces

- Summary
- Architecture
- Risks
- Suggestions
- Documentation
- AI Context

Powered by configurable AI providers.

---

## 9.5 Workflow Engine

Coordinates long-running jobs.

Examples

Collect

↓

Parse

↓

Normalize

↓

Reason

↓

Store

↓

Notify

---

# 10. Knowledge Graph

Example

Application

├── Pages

├── APIs

├── Forms

├── Assets

├── Technologies

├── Authentication

├── Infrastructure

└── Documentation

Relationships

Page

↓

Form

↓

API

↓

Database

↓

Storage

↓

Cloud

---

# 11. Engine Outputs

JSON

Markdown

Graph

PlantUML

Mermaid

REST API

MCP Context

LLM Context

---

# 12. Example Workflow

User submits

https://example.com

↓

Collector

↓

HTML

↓

Parser

↓

Knowledge Graph

↓

Reasoning

↓

Report

↓

REST API

---

# 13. MVP Scope

Features

✓ Website crawler

✓ Screenshot capture

✓ HTML parser

✓ Technology detection

✓ Form discovery

✓ API discovery

✓ Knowledge graph

✓ AI summary

✓ Markdown report

✓ REST API

---

# 14. Out of Scope

Authentication bypass

Exploit generation

Brute force

Credential attacks

Port scanning

Network scanning

Malware execution

---

# 15. REST API

POST /analyze

POST /jobs

GET /jobs/{id}

GET /reports/{id}

GET /graph/{id}

GET /applications/{id}

---

# 16. Plugin Interface

Collector Plugin

collect()

Parser Plugin

parse()

Reasoning Plugin

reason()

Output Plugin

export()

---

# 17. Roadmap

Phase 1

- Website Intelligence
- API Intelligence
- Cloud Intelligence
- Application Intelligence Platform

Phase 2

- Container Intelligence
- Git Repository Intelligence
---

# 18. Future Products

The same engine can power

- Security Review
- Architecture Review
- QA Review
- AI Documentation
- API Explorer
- Compliance
- Software Inventory
- MCP Context Generator

---

# 19. Success Metrics

Average analysis time

Knowledge graph completeness

Supported plugins

AI reasoning accuracy

API response latency

Plugin ecosystem growth

---

# 20. Product Philosophy

Software should not merely be scanned.

Software should be understood.

Understanding software enables documentation, architecture analysis, AI assistance, security reviews, quality assurance, and future automation.

AIE exists to transform software into structured intelligence.