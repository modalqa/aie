# AIE - Application Intelligence Engine

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-blue.svg)
![Tests](https://img.shields.io/badge/Tests-45%20passed-green.svg)

> Transform unstructured software assets into structured knowledge that AI can understand and reason about.

## 🎯 Overview

AIE (Application Intelligence Engine) is a modular engine that crawls, analyzes, and understands web applications. It builds a knowledge graph of entities and relationships, powered by AI for intelligent insights.

## ✨ Features

- **🌐 Website Intelligence** - Crawl, screenshot, and analyze web applications with Playwright
- **🔍 Technology Detection** - Identify 50+ frameworks, libraries, and technologies
- **📊 Knowledge Graph** - Build structured relationships between pages, APIs, forms, and more
- **🤖 AI Reasoning** - Generate insights with configurable AI providers
- **📤 Multiple Outputs** - Export to JSON, Markdown, HTML, Mermaid, PlantUML
- **⚡ REST API** - FastAPI-based API for programmatic access
- **🖥️ CLI Tool** - Easy command-line interface

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/username/aie.git
cd aie

# Install dependencies
pip install -e .

# Install Playwright browsers
playwright install chromium
```

### Configuration

Create a `.env` file or set environment variables:

```bash
# AI Provider (required for AI-powered analysis)
SUMOPOD_API_KEY=sk-your-api-key
SUMOPOD_MODEL=gpt-4o-mini
DEFAULT_AI_PROVIDER=sumopod

# Or use other providers:
# OPENAI_API_KEY=sk-your-key
# ANTHROPIC_API_KEY=sk-ant-your-key
```

### Usage

**CLI:**
```bash
# Analyze a website
aie analyze https://example.com

# With custom settings
aie analyze https://example.com --max-pages 100 --format markdown

# Start API server
aie serve

# Check status
aie status
```

**Python:**
```python
from aie.workflow.engine import WorkflowEngine
from aie.models import AnalysisRequest

engine = WorkflowEngine()
request = AnalysisRequest(url="https://example.com")
graph, report = await engine.analyze(request)
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      CLI / API / MCP                         │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                   AIE Core Engine                            │
├──────────────┬──────────────┬──────────────┬────────────────┤
│  Collector   │   Parser    │  Knowledge   │   Reasoning    │
├──────────────┼──────────────┼──────────────┼────────────────┤
│  - Playwright│  - HTML     │  - Graph     │  - OpenAI      │
│  - HTTP      │  - Tech     │  - NetworkX  │  - Anthropic   │
│              │  - API      │              │  - MiniMax     │
└──────────────┴──────────────┴──────────────┴────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                      Output Layer                            │
│              JSON | Markdown | HTML | Mermaid | PlantUML     │
└─────────────────────────────────────────────────────────────┘
```

## 🤖 AI Providers

| Provider | Model | Compatible |
|----------|-------|------------|
| SumoPod | gpt-4o-mini, etc. | ✅ OpenAI-compatible |
| OpenAI | GPT-4, GPT-3.5 | ✅ Native |
| Anthropic | Claude-3 | ✅ Native |
| MiniMax | abab6-chat | ✅ Custom API |

## 📁 Project Structure

```
aie/
├── src/aie/           # Source code
│   ├── core/          # Base classes
│   ├── collectors/     # Web collectors
│   ├── parsers/       # HTML & tech parsers
│   ├── knowledge/     # Knowledge graph
│   ├── reasoning/     # AI reasoning
│   ├── workflow/      # Orchestration
│   ├── api/          # REST API
│   ├── cli/           # CLI tool
│   └── output/        # Exporters
├── tests/             # Unit tests
├── LICENSE            # MIT License
├── CONTRIBUTING.md     # Contribution guide
└── CHANGELOG.md       # Version history
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=aie

# Run specific test
pytest tests/test_models.py -v
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/), [Playwright](https://playwright.dev/), [NetworkX](https://networkx.org/), and [Pydantic](https://docs.pydantic.dev/)
- Inspired by the need to understand software systems at scale
