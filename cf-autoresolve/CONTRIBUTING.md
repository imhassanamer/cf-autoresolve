# Contributing

Contributors may use any coding tool. The submitting human owns every line,
must understand the design, must align on an accepted issue before large
refactors, and must pass CI (ruff, mypy, pytest) before requesting review.

1. Open or find an issue describing the change.
2. Fork, branch from `main`, open a PR referencing the issue.
3. Ensure `uv run ruff check . && uv run ruff format --check . && uv run mypy src tests && uv run pytest` passes.
4. Explain the design in the PR description in your own words.
