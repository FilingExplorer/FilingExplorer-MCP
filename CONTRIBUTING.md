# Contributing

Thanks for your interest in the FilingExplorer MCP server. Bug reports and pull requests are
welcome.

## Setup

```bash
uv sync --all-groups
sh scripts/install-hooks.sh
```

`install-hooks.sh` points git at the hooks in `.githooks/`:

- **pre-commit** checks the lines you are adding and any new file names.
- **commit-msg** checks the commit message.
- **pre-push** checks every commit you push, and only allows pushes of `main` and tags.

The hooks run `scripts/scrub_check.py`, which looks for content that does not belong in a public
repository: personal file paths, local tool directories, credentials and tokens, email addresses,
issue numbers from other trackers, and commit trailers. Maintainers run additional checks
before merging. To run the built-in checks yourself:

```bash
python3 scripts/scrub_check.py --staged --generic-only
python3 scripts/scrub_check.py --tree --generic-only
```

## Commits

- Commits on `main` use the project identity, `Giant Octopus, LLC <hello@giantoctopus.ink>`.
  A maintainer applies it when merging an outside contribution.
- Do not add trailers to commit messages (co-author, session or tool lines).
- Do not reference issue numbers in commit messages. Describe the change a user would notice.

## Pull requests

- Run `uv run ruff check .`, `uv run ruff format --check .` and `uv run pytest -m "not live"` before opening a
  pull request.
- Live checks are separate and consume API requests. The full live suite also modifies a
  temporary watchlist; see the read-only check in [Development](README.md#development).
- Every pull request needs a maintainer's publication review before it is merged. The reviewer
  checks the diff, the commit messages and the commit identities, and runs the full check.
- Fill in the checklist in the pull request template.

## Releases (maintainers)

1. Update the version in `pyproject.toml` and `src/filingexplorer_mcp/__init__.py`, and move
   the changelog entry from "unreleased" to the release date. Merge that to `main`.
2. Tag the merge commit on `main` and push the tag: `git tag v0.1.0 && git push origin v0.1.0`.
3. The release workflow checks that the tag matches both versions and is on `main`, runs the
   full publication check, lint and tests, builds, and publishes to PyPI through trusted
   publishing. Publishing waits for approval in the `pypi` environment.

## License

By contributing you agree that your contribution is licensed under the Apache License 2.0.
