# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-15

### Added

- **Website Intelligence**
  - Web crawler using Playwright for JavaScript-rendered content
  - HTTP fallback crawler using httpx
  - Screenshot capture capability
  - HTML parser for extracting structured data (forms, links, metadata, OpenGraph, JSON-LD)

- **Technology Detection**
  - Detection of 50+ technologies and frameworks
  - Support for frontend, backend, CMS, CDN, and cloud detection
  - Meta tag analysis for CMS identification

- **Knowledge Graph**
  - Entity and relationship modeling
  - NetworkX integration for graph analysis
  - Page, form, API, and technology entity types

- **AI Reasoning**
  - Provider-agnostic reasoning engine
  - Support for multiple AI providers:
    - OpenAI (GPT-4)
    - Anthropic (Claude)
    - MiniMax
    - SumoPod (OpenAI-compatible)
  - Basic insights generation without AI
  - `check_provider_configured()` - Check if provider API key is configured
  - `get_default_provider()` - Get default provider from environment

- **Output Formats**
  - JSON export
  - Markdown report generation
  - HTML report export
  - Mermaid diagram export
  - PlantUML diagram export

- **REST API**
  - FastAPI-based API server
  - Endpoints for analysis, jobs, reports, and graphs
  - Background job processing

- **CLI Tool**
  - `aie analyze` - Analyze websites with progress tracking
  - `aie serve` - Start API server
  - `aie export-graph` - Export knowledge graphs
  - `aie list-reports` - List saved reports
  - `aie list-graphs` - List saved knowledge graphs
  - `aie status` - Show configuration status
  - `load_dotenv()` - Automatic .env file loading
  - Better error handling for AI providers

- **Configuration**
  - Environment-based configuration
  - Per-provider model selection (e.g., `SUMOPOD_MODEL`, `OPENAI_MODEL`)
  - `DEFAULT_AI_PROVIDER` - Set default AI provider
  - Provider configuration validation

- **Storage**
  - File-based storage for graphs and reports
  - JSON persistence

### Features

- Plugin-driven architecture
- Configurable via environment variables
- Async/await throughout the codebase
- Comprehensive test suite (45 tests)

## [Unreleased]

### Planned

- [ ] Docker containerization
- [ ] API Intelligence module
- [ ] Cloud Intelligence module
- [ ] Git Repository Intelligence
- [ ] Container Intelligence
- [ ] Database schema persistence
- [ ] WebSocket support for real-time updates
- [ ] MCP (Model Context Protocol) integration
- [ ] Plugin system for custom collectors
- [ ] Rate limiting and caching

---

## Versioning

This project uses [Semantic Versioning](https://semver.org/). For the versions available, see the [tags on this repository](https://github.com/username/aie/tags).

## Authors

- **Faris Kurnia** - *Initial work*

## Acknowledgments

- Thanks to all contributors
- Built with FastAPI, Playwright, NetworkX, and Pydantic
