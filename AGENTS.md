# AIE - Application Intelligence Engine

## Project Overview
A modular engine that transforms unstructured software assets into structured knowledge that AI can understand and reason about.

## Architecture
```
aie/
├── core/           # Core engine base classes
├── collectors/     # Data collectors (web, API, etc.)
├── parsers/        # Data parsers
├── knowledge/      # Knowledge graph engine
├── reasoning/      # AI reasoning engine
├── workflow/       # Orchestration engine
├── api/            # REST API
├── cli/            # CLI entry point
└── output/         # Exporters (JSON, Markdown, Graph)
```

## Tech Stack
- **Runtime**: Python 3.11+
- **Web**: Playwright, httpx, BeautifulSoup4
- **API**: FastAPI + Uvicorn
- **Graph**: NetworkX
- **AI**: OpenAI, Anthropic, MiniMax SDKs
- **Storage**: SQLite (default), pluggable adapters

## Key Conventions
- Plugin-driven architecture — every capability is a plugin
- AI provider agnostic — support multiple AI providers via adapters
- Structured output always — never rely solely on AI memory
- Explainable insights — every insight includes evidence
