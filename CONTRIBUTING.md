<!-- CONTRIBUTING.md (CUSTOM) -->

# Contributing

Contributions are welcome.

Please open an issue or discussion before making substantial changes.

## Development Setup

Open a machine terminal where you want to clone the repository.

```shell
git clone https://github.com/pup-pack/pup-clean
cd pup-clean
code .
```

Open a VS Code terminal.

## Prepare the Environment

Install the required Python version and synchronize
the project environment with the committed lockfile.

```shell
uv sync
```

## Automated Quality Checks

Install and update the Git hooks.

```shell
uvx prek install --force
uvx prek update
```

Stage files and run the configured quality checks,
including Ruff formatting and linting.

```shell
git add .
uvx prek run --all-files
```

Some checks automatically correct files.
Review the changes, stage them, and run the checks again.

```shell
git add .
uvx prek run --all-files
```

## Validate

Check types, run tests, and build the documentation.

```shell
uv run ty check
uv run python -m pytest
uv run python -m zensical build
```

## Test the CLI

```shell
# display command help
uv run pup-clean --help

# preview cleanup in the current repository
uv run pup-clean

# preview source-discovered artifacts (review for valuable data)
uv run pup-clean --generated

# preview specified cleanup targets
uv run pup-clean project.log .venv

# preview recursive cleanup in the parent directory
uv run pup-clean --recursive --root ..

# preview recursive cleanup of virtual environments
uv run pup-clean --recursive --root .. .venv
```

Important: Use `uvx` rather than `uv run` when deleting virtual
environments to avoid running the utility from an environment
being removed.

Cleanup defaults are limited to `cleanup_defaults.toml`. Source inspection must
only run with `--generated`; generated files may contain valuable persistent data.
Keep tests for both categories, positional eligibility, and recursive flag
combinations. Destructive tests must use temporary directories; every deletion
requires `--delete`.

## Preview Documentation

```shell
uv run python -m zensical serve
```

Open the displayed local web address.
Press Ctrl+C to stop the server.

## Save Progress

Review all changes before committing and pushing.

```shell
git add .
git commit -m "Describe changes"
git push -u origin main
```

## Development Automation

An optional command automates the environment preparation,
quality checks, and validation steps described above.
It works the same on Windows, macOS, and Linux.

```shell
uvx pup-sit@latest
```

## Release

See the release procedure in [CHANGELOG.md](./CHANGELOG.md).
