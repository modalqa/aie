# Contributing to AIE

Thank you for your interest in contributing to AIE (Application Intelligence Engine)!

## How to Contribute

### Reporting Bugs

- Before creating a bug report, search existing issues
- Create a new issue with a clear title and description
- Include steps to reproduce, expected behavior, and actual behavior
- Add screenshots or error logs if applicable

### Suggesting Features

- Search existing issues before suggesting
- Create a new issue with `feature-request` label
- Explain the use case and why it would benefit the project

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
   - Follow the existing code style
   - Add tests for new functionality
   - Update documentation as needed

4. **Commit your changes**
   ```bash
   git commit -m "Add: brief description of your changes"
   ```
   
   Commit message format:
   - `Add:` New feature
   - `Fix:` Bug fix
   - `Update:` Update existing feature
   - `Docs:` Documentation changes
   - `Refactor:` Code refactoring
   - `Test:` Adding or updating tests

5. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Open a Pull Request**
   - Fill in the PR template
   - Link related issues
   - Request review from maintainers

## Development Setup

### Prerequisites

- Python 3.9+
- Git

### Setup Development Environment

```bash
# Clone your fork
git clone https://github.com/your-username/aie.git
cd aie

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Install Playwright browsers (for web crawling)
playwright install chromium
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=aie

# Run specific test file
pytest tests/test_models.py
```

### Code Style

- Follow PEP 8
- Use type hints
- Write docstrings for public functions
- Keep lines under 100 characters

## Project Structure

```
aie/
├── src/aie/           # Main source code
│   ├── core/          # Base classes
│   ├── collectors/    # Data collectors
│   ├── parsers/       # Data parsers
│   ├── knowledge/     # Knowledge graph
│   ├── reasoning/     # AI reasoning
│   ├── workflow/       # Orchestration
│   ├── api/           # REST API
│   ├── cli/            # CLI
│   └── output/         # Exporters
├── tests/             # Test files
└── docs/              # Documentation
```

## Questions?

- Open an issue for bugs or feature requests
- Join discussions in GitHub Discussions
- Check existing documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
