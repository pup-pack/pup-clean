# pup-clean

<img src="images/pup.png" alt="pup-clean logo" width="110">

Opinionated professional Python repository cleaner.

## Purpose

`pup-clean` removes known disposable development artifacts from Python
repositories to save space, recreate clean environments, and prepare
projects for release, distribution, archival, or reuse.

Clean a single repository or recursively clean an entire collection of
Git repositories.

Dry run is the default.
Nothing is deleted unless `--delete` is provided.

## Cleanup Model

`pup-clean` supports two complementary cleanup mechanisms.

### Known Development Artifacts (Default)

Default cleanup includes known disposable development artifacts such as:

- project logs
- virtual environments
- development caches
- test, lint, and coverage artifacts
- build and distribution output
- generated documentation sites

Cleanup targets are defined in:

- [`cleanup_defaults.toml`](https://github.com/pup-pack/pup-clean/blob/main/src/pup_clean/data/cleanup_defaults.toml)

```shell
# preview cleanup targets
uvx pup-clean@latest

# delete detected cleanup targets
uvx pup-clean@latest --delete

# preview specified cleanup targets
uvx pup-clean@latest project.log .venv

# delete specified detected cleanup targets
uvx pup-clean@latest --delete project.log .venv
```

### Source-Discovered Artifacts (Opt-In)

Use `--generated` to extend cleanup beyond known development artifacts.

Source inspection examines Python files under `src/` to identify
statically resolvable paths associated with known data-writing,
database connection, and image-writing operations.

These may include:

- generated data files
- databases and data warehouses
- generated charts and images

Source inspection rules are defined in:

- [`generated_defaults.toml`](https://github.com/pup-pack/pup-clean/blob/main/src/pup_clean/data/generated_defaults.toml)

```shell
# preview known and source-discovered artifacts
uvx pup-clean@latest --generated

# delete known and source-discovered artifacts
uvx pup-clean@latest --generated --delete
```

Source inspection enables project-specific cleanup rather than relying
on assumptions about directory names.

For example, `data/prepared/` may contain generated output in one project
and input files in another. The directory name alone does not determine
whether its contents are cleanup targets.

This capability is particularly useful when preparing reproducible projects
for release, distribution, archival, or reuse.

Generated artifacts may contain valuable persistent data.
Source inspection identifies potential outputs but does not establish
whether they are disposable or reproducible.

Review the dry-run results before deleting these artifacts.

## Recursive Cleanup

Use `--recursive` to discover and process Git repositories beneath
a directory, such as an organization folder or a collection of repositories.

```shell
# preview cleanup across repositories
uvx pup-clean@latest --recursive

# delete detected cleanup targets across repositories
uvx pup-clean@latest --recursive --delete

# preview cleanup across repositories in the parent directory
uvx pup-clean@latest --recursive --root ..

# preview cleanup across repositories in a specified directory
uvx pup-clean@latest --recursive --root ~/repos

# preview only virtual environments across repositories
uvx pup-clean@latest --recursive .venv

# include source-discovered artifacts across repositories
uvx pup-clean@latest --recursive --generated
```

Recursive cleanup:

- Discovers Git repositories at arbitrary directory depths.
- Processes repositories independently in alphabetical order.
- Stops discovery at repository boundaries.
- Skips symbolic links and directory junctions during discovery.
- Preserves ordinary organizational folders.
- Continues processing after individual repository failures.
- Reports aggregate cleanup totals and failures.
- Returns a nonzero exit code if discovery or cleanup fails.

## Command Options

| Option | Description |
| --- | --- |
| `--help` | Display command help. |
| `--version` | Display the version. |
| `--root PATH` | Specify the repository or recursive search root. |
| `--recursive` | Discover and process Git repositories recursively. |
| `--generated` | Include artifacts discovered through static Python source inspection. |
| `--delete` | Apply cleanup. Without this flag, nothing is deleted. |
| `paths ...` | Restrict cleanup to specified repository-relative targets. |

Positional paths restrict cleanup to eligible targets.
Source-discovered artifacts require `--generated`, even when explicitly named.
A path that matches no cleanup target is reported.

Combine options to control cleanup location, scope, eligibility,
target selection, and execution.

## Safety Model

The cleanup model provides several explicit controls:

- Dry run is the default.
- Deletion requires `--delete`.
- Recursive discovery requires `--recursive`.
- Source inspection requires `--generated`.
- Positional paths cannot make otherwise ineligible artifacts eligible.
- Dynamically constructed or otherwise unresolved output paths are not guessed.

Source inspection identifies individual files.
It does not remove a parent directory merely because that directory
contains a generated file.

For example, if project code generates:

```text
docs/images/sales_by_region.png
```

that file may be identified for cleanup without making the entire
`docs/images/` directory a cleanup target.

Use `uvx` rather than `uv run` when deleting virtual environments to avoid
running the utility from an environment being removed.

Always review the dry-run results before applying cleanup.

## Shared Infrastructure

Repository detection and safe repository-relative path handling are provided by
[`pup-core`](https://github.com/pup-pack/pup-core).

## See Also

- [Alternatives](./alternatives.md)
- [API Reference](./api.md)
- [Source Repository](https://github.com/pup-pack/pup-clean)
- [PyPI Package](https://pypi.org/project/pup-clean/)
- [Contributing](https://github.com/pup-pack/pup-clean/blob/main/CONTRIBUTING.md)
- [Changelog](https://github.com/pup-pack/pup-clean/blob/main/CHANGELOG.md)

## PUP Pack

This command-line tool is part of the
[Professional Upkeep of Projects (PUP) tools](https://github.com/pup-pack).
