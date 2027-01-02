# pup-clean: Professional Python Project Cleaner

[![PyPI](https://img.shields.io/pypi/v/pup-clean?logo=pypi&label=pypi)](https://pypi.org/project/pup-clean/)
[![Docs Site](https://img.shields.io/badge/docs-site-blue?logo=github)](https://pup-pack.github.io/pup-clean/)
[![Repo](https://img.shields.io/badge/repo-GitHub-black?logo=github)](https://github.com/pup-pack/pup-clean)
[![uv managed](https://img.shields.io/badge/uv-managed-DE5FE9)](https://docs.astral.sh/uv/)
[![ty type checked](https://img.shields.io/badge/ty-type_checked-2F80ED)](https://docs.astral.sh/ty/)
[![Zensical docs](https://img.shields.io/badge/Zensical-docs-purple)](https://zensical.org/)
[![MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](https://github.com/pup-pack/pup-clean/blob/main/LICENSE)

[![CI](https://github.com/pup-pack/pup-clean/actions/workflows/ci-python-zensical.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-clean/actions/workflows/ci-python-zensical.yml)
[![Docs-Deploy](https://github.com/pup-pack/pup-clean/actions/workflows/deploy-zensical.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-clean/actions/workflows/deploy-zensical.yml)
[![Pre-Release](https://github.com/pup-pack/pup-clean/actions/workflows/pre-release.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-clean/actions/workflows/pre-release.yml)
[![Release](https://github.com/pup-pack/pup-clean/actions/workflows/release-pypi.yml/badge.svg)](https://github.com/pup-pack/pup-clean/actions/workflows/release-pypi.yml)
[![Links](https://github.com/pup-pack/pup-clean/actions/workflows/links.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-clean/actions/workflows/links.yml)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-brightgreen.svg)](https://github.com/pup-pack/pup-clean/security)

<img
src="https://raw.githubusercontent.com/pup-pack/pup-clean/main/docs/images/pup.png"
alt="pup logo"
width="110">

> Clean Python repositories safely before release, distribution, or archival.

Part of the PUP Pack (Professional Upkeep of Projects).

## Purpose

`pup-clean` removes disposable development artifacts from Python repositories
to reclaim disk space, recreate clean environments, and prepare projects
for release, distribution, or archival.

## Features

- Preview cleanup targets without deleting files.
- Remove configured disposable development artifacts.
- Clean individual repositories or entire collections of Git repositories.
- Optionally discover potential generated artifacts through source inspection.
- Restrict cleanup by repository location or target path.
- Run without a separate installation using `uvx`.

Default cleanup includes only targets defined in `cleanup_defaults.toml`.
Dry run is the default.
Nothing is deleted unless `--delete` is provided.
Logs, such as `project.log`, are never cleanup targets.

## Quick Start

| Command                                     | Purpose                                        |
| ------------------------------------------- | ---------------------------------------------- |
| `uvx pup-clean@latest`                      | Preview cleanup.                               |
| `uvx pup-clean@latest --delete`             | Apply cleanup.                                 |
| `uvx pup-clean@latest --recursive`          | Preview cleanup across repositories.           |
| `uvx pup-clean@latest --recursive --delete` | Apply cleanup across repositories.             |
| `uvx pup-clean@latest --generated`          | Preview including source-discovered artifacts. |
| `uvx pup-clean@latest --help`               | Display command help.                          |

Always review the preview before applying cleanup.

## Clean a Repository

Run from a repository folder.

```shell
# preview cleanup targets (dry run, the default)
uvx pup-clean@latest

# delete detected cleanup targets (CAUTION: DESTRUCTIVE)
uvx pup-clean@latest --delete

# include source-discovered artifacts in the preview
uvx pup-clean@latest --generated

# delete them only after reviewing the preview
uvx pup-clean@latest --generated --delete

# preview only specified cleanup targets
uvx pup-clean@latest .coverage .venv

# delete only specified detected cleanup targets
uvx pup-clean@latest --delete .coverage .venv
```

## Clean Multiple Repositories

Use `--recursive` to discover and clean Git repositories beneath a directory.
Each repository is processed independently using the same cleanup rules.

Run from an organization folder or a directory containing multiple repositories.

```shell
# preview cleanup across repositories
uvx pup-clean@latest --recursive

# delete detected cleanup targets across repositories (CAUTION: DESTRUCTIVE)
uvx pup-clean@latest --recursive --delete

# include source-discovered artifacts across repositories
uvx pup-clean@latest --recursive --generated

# preview cleanup across repositories in the parent directory
uvx pup-clean@latest --recursive --root ..

# preview cleanup across repositories in a specified directory
uvx pup-clean@latest --recursive --root ~/repos

# preview only virtual environments across repositories
uvx pup-clean@latest --recursive .venv
```

Recursive discovery stops at repository boundaries and does not follow symbolic
links or directory junctions. An aggregate summary reports repositories
processed, cleanup targets, and failures.

Use `uvx` rather than `uv run` when deleting virtual environments to avoid
running the utility from an environment being removed.

## Clean Generated Artifacts (Opt-In)

Use `--generated` to extend cleanup beyond known development artifacts.

`pup-clean` inspects Python source code under `src/` to identify
statically resolvable output paths for generated data files, databases,
charts, and images.

This is useful when preparing reproducible projects for release,
distribution, archival, or reuse.

```shell
# preview known and source-discovered artifacts
uvx pup-clean@latest --generated

# delete known and source-discovered artifacts
uvx pup-clean@latest --generated --delete
```

Generated artifacts may contain valuable persistent data.
Source inspection identifies potential outputs but does not establish
whether they are disposable or reproducible.

Review the dry-run results before deleting these artifacts.

## Command Options

| Option        | Description                                                                |
| ------------- | -------------------------------------------------------------------------- |
| `--help`      | Display command help.                                                      |
| `--version`   | Display the version.                                                       |
| `--root PATH` | Specify the repository or recursive search root.                           |
| `--recursive` | Discover and process Git repositories recursively.                         |
| `--generated` | Include source-discovered artifacts; review valuable data before deletion. |
| `--delete`    | Apply cleanup. Without this flag, nothing is deleted.                      |
| `paths ...`   | Restrict cleanup to specified repository-relative targets.                 |

Positional paths only filter eligible targets; they cannot enable source inspection
or bypass `--generated`.
A path that matches no cleanup target is reported.
All flags compose with `--root` and `--recursive`.

Always review the dry-run results before applying cleanup.

## Annotations

[.annotations/annotations.md](https://github.com/pup-pack/pup-clean/blob/main/.annotations/annotations.md)

## Changelog

[Changelog](https://github.com/pup-pack/pup-clean/blob/main/CHANGELOG.md)

## Citation

[CITATION.cff](https://github.com/pup-pack/pup-clean/blob/main/CITATION.cff)

## Contributing

[CONTRIBUTING.md](https://github.com/pup-pack/pup-clean/blob/main/CONTRIBUTING.md)

## Documentation

- [Documentation](https://pup-pack.github.io/pup-clean/)
- [cleanup_defaults](https://github.com/pup-pack/pup-clean/blob/main/src/pup_clean/data/cleanup_defaults.toml)
- [generated_defaults](https://github.com/pup-pack/pup-clean/blob/main/src/pup_clean/data/generated_defaults.toml)

## License

[MIT](https://github.com/pup-pack/pup-clean/blob/main/LICENSE)

## PUP Pack

This command-line tool is part of the
[Professional Upkeep of Projects (PUP) tools](https://github.com/pup-pack).
