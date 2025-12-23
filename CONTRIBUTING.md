# Contributing to SolutionHub

Thank you for your interest in contributing to SolutionHub! This document provides guidelines and instructions for contributing.

## Code of Conduct

Be respectful, inclusive, and professional in all interactions.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/solutionhub.git`
3. Add upstream remote: `git remote add upstream https://github.com/original/solutionhub.git`
4. Create a feature branch: `git checkout -b feature/your-feature-name`

## Development Setup

```bash
# Install dependencies
pipenv install --dev

# Create .env file
cp .env.example .env

# Run database migrations
alembic upgrade head

# Run tests
pytest tests/ -v
```

## Making Changes

### Code Style

We use [Ruff](https://github.com/astral-sh/ruff) for code formatting and linting.

```bash
# Format code
ruff format src/ tests/

# Check linting
ruff check src/ tests/ --fix
```

### Commit Messages

Follow conventional commits format:

```
feat: add new feature
fix: resolve bug
docs: update documentation
style: code style changes
refactor: code restructuring
test: add or update tests
chore: maintenance tasks
```

Example:
```
feat: add batch processing for multiple files

- Implement batch queue system
- Add progress tracking
- Update documentation
```

### Testing

All new features must include tests:

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_specific.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

Test file naming: `test_*.py` or `*_test.py`

## Database Migrations

When modifying models:

```bash
# Auto-generate migration
alembic revision --autogenerate -m "Your migration description"

# Apply migration
alembic upgrade head

# Rollback (if needed)
alembic downgrade -1
```

## Pull Request Process

1. Update your fork: `git fetch upstream && git rebase upstream/main`
2. Push to your fork: `git push origin feature/your-feature-name`
3. Open Pull Request on GitHub
4. PR title should follow conventional commits
5. Describe changes and link related issues

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Changes Made
- Change 1
- Change 2

## Testing
- [ ] Unit tests added
- [ ] Integration tests added
- [ ] All tests passing

## Related Issues
Fixes #(issue number)

## Screenshots (if applicable)
```

## Documentation

- Update README.md for major changes
- Add docstrings to all functions
- Update API docs for endpoint changes
- Keep CHANGELOG.md updated

### Docstring Format

```python
def function_name(param1: str, param2: int) -> bool:
    """Brief description.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    
    Returns:
        Description of return value
    
    Raises:
        ValueError: When something is wrong
    
    Examples:
        >>> function_name("test", 42)
        True
    """
```

## Review Process

- At least one approval required
- All CI/CD checks must pass
- Code coverage maintained above 80%
- No merge conflicts

## Reporting Issues

### Bug Reports

Include:
- Python version
- Operating system
- Steps to reproduce
- Expected behavior
- Actual behavior
- Error messages/traceback

### Feature Requests

Include:
- Clear description of feature
- Use cases
- Proposed implementation (optional)
- Examples

## Questions?

- Check existing [Issues](https://github.com/yourusername/solutionhub/issues)
- Read [Documentation](docs/)
- Start a [Discussion](https://github.com/yourusername/solutionhub/discussions)

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing! 🎉
