# Changelog

<!-- markdownlint-disable MD013 (long line) -->
<!-- markdownlint-disable MD024 (repeated sections) -->

All notable changes to this project will be documented in this file.

The format is based on **[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)**
and this project adheres to **[Semantic Versioning](https://semver.org/spec/v2.0.0.html)**.

---

## [Unreleased]

---

## [0.4.1] - 2027-01-02

### Changed

- Streamlined CHANGELOG.md.
- Release procedure commits changes, then previews and runs `pup-sit`.

### Fixed

- Never delete `project.log`. Logs may be important and cannot be recreated.

---

## [0.4.0] - 2026-12-30

### Added

- `--version` option.
- Note any path given that matches no cleanup target.

### Changed

- Updated README.md, docs/index.md, and project metadata files.
- Updated to pup-core v0.7.2.
- Updated `sit.ps1` and `sit.sh` to stop on type errors.

### Fixed

- `--recursive` continues with the other repositories when one cannot be inspected.
- Report a missing `--root` in one clear line instead of a traceback.
- sbom action provides inspectable artifacts

---

## [0.3.0] - 2026-12-11

### Changed

- Updated to new standard files with uvx pup-up.
- Updated contributing / developer documentation.
- Added --recursive option.
- Intentional safety change: cleanup now includes only `cleanup_defaults.toml`
  targets by default. Source inspection runs only with the new `--generated`
  flag, including in recursive mode. Source-discovered data, databases, and
  images may contain valuable persistent data and should be reviewed first.
- Positional targets cannot bypass this opt-in. Dry run remains the default;
  all deletion requires `--delete`. Terminal reporting shows the selected scope.

---

## [0.2.0] - 2026-08-26

### Changed

- Updated repository inspection and safe-path handling to use `pup-core` 0.2.0.
- Simplified the package structure by flattening cleanup reporting and
  generated-artifact inspection modules.
- Consolidated packaged cleanup configuration under `pup_clean/data/`.

### Removed

- Removed unnecessary `delete/` and `inspect/` package layers.

---

## [0.1.3] - 2026-08-13

- updated actions (one source of python version in project root)
- updated pyproject.toml
- deleted pyright; added ty and uv block in pyproject.toml

---

## [0.1.1] - 2026-08-10

- updated the organization

---

## [0.1.0] - 2026-08-10

- transferred to pup-pack

---

## [0.0.5] - 2026-08-09

- updated README and docs/

---

## [0.0.4] - 2026-08-09

### Added

- Initial release of `pup-clean`.
- Added cleanup support for preparing repositories for release.
- Added dry-run cleanup reporting by default with
  explicit `--delete` required for deletion.
- Added removal of known generated development artifacts such as `project.log`,
  coverage output, caches, build artifacts, and generated documentation output.
- Added Python source inspection to discover project-specific
  generated data, database, and image artifacts.
- Added static path resolution for generated artifacts referenced through literals,
  `Path` objects, and simple path composition.
- Added conservative cleanup behavior that deletes only explicitly configured
  or confidently discovered generated artifacts.
- Added shared repository detection and safe
  repository-relative path handling using `pup-core`.
- Added concise terminal reporting of cleanup targets and actions.

---

## Notes on Versioning and Releases

- We use **SemVer**:
  - **MAJOR** - breaking changes
  - **MINOR** - backward-compatible additions
  - **PATCH** - fixes, documentation, tooling
- Versions are driven by git tags.
- Tag `vX.Y.Z` to release.

## Release Procedure (Required)

Follow these steps exactly when creating a new release.

### Task 1. Update release metadata

1. Update `CITATION.cff`: change `version` and `date-released`
2. Update `CHANGELOG.md`: move from unreleased, add entry, update links
3. Update `pyproject.toml`: update `[tool.hatch.version] fallback-version`

### Task 2. Set Up & Validate

NOTE: These commands will update key project support
files to those maintained by the PUP pack projects
and get the project situated for pushing or releasing.
Informational and suppressed security findings are fine.
To run steps one at a time,
see [CONTRIBUTING.md](./CONTRIBUTING.md).

```shell
# Optional - helps with frequent uvx calls.
$env:GITHUB_TOKEN = gh auth token

# Update supporting files.
uvx pup-up@latest --write

# Commit first. pup-sit stops if there are uncommitted changes.
git add .
git commit -m "Update shared files"

# Preview the commands, then get project situated for pushing.
uvx pup-sit@latest
uvx pup-sit@latest --write

# Test the CUSTOM built package.
uvx --from (Get-Item dist/*.whl).FullName pup-clean --version
```

If `pup-sit` stops, fix the problem it shows, commit, and run it again.
Optional: Check the docs (CTRL+C to quit).

```shell
uv run python -m zensical serve
```

### Task 3. Commit, push, tag

```shell
git add .
git commit -m "Prepare X.Y.Z"
git push -u origin main
```

Verify actions run on GitHub. After success
the following commands are the equivalent of:

```shell
# git tag vX.Y.Z -m "X.Y.Z"
# git push origin vX.Y.Z
```

```shell
uvx pup-check@latest
if ($LASTEXITCODE -ne 0) { throw "Repository validation failed" }

$version = uv run --no-sync python -c "import tomllib; print(tomllib.load(open('pyproject.toml', 'rb'))['tool']['hatch']['version']['fallback-version'])"
if ($LASTEXITCODE -ne 0 -or -not $version) { throw "Cannot read project version" }

$tag = "v$version"

git tag -a $tag -m $version
if ($LASTEXITCODE -ne 0) { throw "Tag creation failed" }

git push origin $tag
```

### Task 4. Verify Publication

Verify that the GitHub Release and PyPI publication succeeded.
Confirm that PyPI serves the new version.

```shell
uvx pup-clean@latest --version
```

## Delete an Incorrect Tag (Only As Needed)

Use only to correct an erroneous tag, not to retry a failed workflow.
Do not reuse versions already published to PyPI or archived by Zenodo.
Do not delete a tag after its version is on PyPI.
Release a new version instead.

```shell
git tag -d vX.Y.Z
git push origin :refs/tags/vX.Y.Z
```

## Links

[Unreleased]: https://github.com/pup-pack/pup-clean/compare/v0.4.1...HEAD
[0.4.1]: https://github.com/pup-pack/pup-clean/releases/tag/v0.4.1
[0.4.0]: https://github.com/pup-pack/pup-clean/releases/tag/v0.4.0
[0.3.0]: https://github.com/pup-pack/pup-clean/releases/tag/v0.3.0
[0.2.0]: https://github.com/pup-pack/pup-clean/releases/tag/v0.2.0
[0.1.3]: https://github.com/pup-pack/pup-clean/releases/tag/v0.1.3
[0.1.1]: https://github.com/pup-pack/pup-clean/releases/tag/v0.1.1
[0.1.0]: https://github.com/pup-pack/pup-clean/releases/tag/v0.1.0
[0.0.5]: https://github.com/pup-pack/pup-clean/releases/tag/v0.0.5
[0.0.4]: https://github.com/pup-pack/pup-clean/releases/tag/v0.0.4

<!-- markdownlint-enable MD013 (long line) -->
<!-- markdownlint-enable MD024 (repeated sections) -->
