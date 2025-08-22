**Last updated:** 22 Aug 2025

---

These instructions guide Copilot to follow our repository’s coding, testing, and Azure best practices:

Check for and activate a Python virtual environment before running Python commands. If none exists, recommend creating one.
Use Python 3.11, type hints, Ruff for formatting and linting, and Google-style docstrings where possible.
Prefer official Azure SDKs, authenticate with DefaultAzureCredential, and avoid hard-coding secrets.
Keep source files under 400 lines of code, mirror structure in /tests, and include a py.typed marker.
Use Pytest for tests, mock cloud calls, and aim for at least 90% coverage. For every feature, add tests for happy path, edge cases, and expected failures.
Manage dependencies with UV (or pip-tools as a fallback), and pin direct dependencies.
Use Pandas or Polars for data, MLflow for experiments, and stream Azure OpenAI responses with back-off.
Update documentation with API or setup changes and add # Reason: comments for non-obvious logic.
Ask clarifying questions if requirements are ambiguous, reference only documented packages, verify file and module paths, and avoid leaking sensitive data.
Always use the Context7 MCP server to confirm and validate methods, namespaces, and functionality before suggesting or running code, unless you already have verified current information.

---
