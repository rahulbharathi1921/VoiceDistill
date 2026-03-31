# Contributing to VoiceDistill

Thank you for your interest in contributing to VoiceDistill! We welcome contributions from the community.

## Code of Conduct

By participating in this project, you agree to abide by our Code of Conduct. Please be respectful and inclusive in all interactions.

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:
- A clear, descriptive title
- Steps to reproduce the issue
- Expected behavior vs actual behavior
- Your environment (OS, Python version, PyTorch version)
- Any relevant error messages or logs

### Suggesting Features

Feature suggestions are welcome! Please open an issue with:
- A clear description of the feature
- The motivation for the feature
- Any relevant examples or references

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Create a virtual environment** and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -e ".[dev]"
   ```
3. **Make your changes** following the coding guidelines
4. **Add tests** for any new functionality
5. **Run the test suite**:
   ```bash
   pytest tests/
   ```
6. **Ensure code quality**:
   ```bash
   black src/ tests/
   isort src/ tests/
   ruff check src/ tests/
   ```
7. **Update documentation** if needed
8. **Submit your pull request** with a clear description of changes

## Coding Guidelines

### Style

- Follow PEP 8 conventions
- Use `black` for code formatting (line length: 100)
- Use `isort` for import sorting
- Use `ruff` for linting
- Use type hints where possible

### Documentation

- Write docstrings for all public functions, classes, and methods
- Use Google-style docstrings
- Keep README and documentation up to date

### Testing

- Write unit tests for new functionality
- Aim for high test coverage
- Tests should be deterministic and not depend on external resources

### Commit Messages

Follow conventional commit format:
```
type(scope): description

[optional body]

[optional footer]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

## Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/VoiceDistill.git
cd VoiceDistill

# Install in development mode with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Build documentation
cd docs && make html
```

## License

By contributing to VoiceDistill, you agree that your contributions will be licensed under the MIT License.
