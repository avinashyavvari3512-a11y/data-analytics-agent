# Contributing to Autonomous Data Analytics Agent

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/data-analytics-agent.git`
3. Install dependencies:
   - Backend: `cd backend && pip install -r requirements.txt`
   - Frontend: `cd frontend && npm install`
   - Agents: `cd agents && pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and configure

## Code Style

- **Python**: Follow PEP 8, use `black` and `isort` for formatting
- **TypeScript**: Follow the project's ESLint configuration
- **Commit Messages**: Use conventional commits (feat:, fix:, docs:, refactor:, test:)

## Testing

- Write tests for new features
- Run the full test suite before submitting PR
- Maintain >80% code coverage

## Pull Request Process

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes with clear commit messages
3. Add tests and documentation
4. Run linting and tests
5. Push to your fork and create a Pull Request
6. Ensure CI passes before requesting review

## Architecture Guidelines

- Follow SOLID principles
- Use dependency injection
- Write type hints for all Python functions
- Document public APIs with docstrings
- Keep functions focused and under 50 lines when possible

## Security

- Never commit secrets or API keys
- Report security vulnerabilities privately
- Follow OWASP guidelines for web security

## Questions?

Open an issue or join our discussions.
