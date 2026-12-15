# Changelog

## [Unreleased]

## [0.3.0]

### Added

- Bilingual offline Markdown help, contextual F1 and documentation checks.

- Cumulative Energy time-domain plugin with calibrated trapezoidal integration, Portuguese/English localization and numerical regression tests.

### Fixed

- Corrected default acquisition cutoff metadata: high-pass 20 Hz and low-pass 5000 Hz; existing saved values are not rewritten.
- Added a regression test for the corrected defaults and their HDF5 round trip.
- Updated the technical data-format, plugin API, architecture and integration documentation.
- Restored the original Gain plugin supplied by the maintainer, retaining the preprocessing category and bilingual help.
- Added dedicated Gain regression tests for calibration, metadata, zero and negative gains, registration and invalid inputs.
- Inferred missing axis units for time, frequency and lag signals.
- Made scientific regression tests mandatory in CI and release audits.
- Corrected catalog test isolation.

- Restored reading of older HDF5 records with missing acquisition metadata using NaN for unknown values; preserved existing attributes and source files.
- Updated the metadata editor, bilingual HDF5 help and regression tests, including nested Signal2D origins.

### Known limitations

- Backward compatibility covers native schema-1 files missing acquisition cutoff/gain or axis metadata; unrelated historical layouts remain unsupported unless separately validated.
- Historical cutoff metadata must be checked against acquisition records.
- Python 3.12 is recommended for development; release scripts require at least Python 3.11.

## [0.2.1]

### Added

- Automated release validation through `scripts/verifica_versao.py`.
- Automated consistency checks for application version, package metadata, documentation and dependency lockfile.
- Separate GitHub Actions workflows for continuous integration, experimental builds and official releases.
- Release readiness checks for repository state and version tag availability.

### Changed

- Improved version management through `scripts/nova_versao.py`.
- Allowed dry-run version simulations with pending working tree changes.
- Made the release checklist independent of specific version numbers.
- Improved documentation for software distribution and release preparation.
- Updated the release management process to use protected branches and pull requests.

### Fixed

- Corrected release validation for uv virtual projects that do not require installed package metadata.
- Improved consistency between application version, package configuration and scientific citation metadata.

### Validation

- Application version and documentation consistency checks passed.
- Python source syntax checks passed.
- Dependency lockfile and installed dependency compatibility checks passed.
- Git repository integrity checks passed.
- Application release self-test passed.
- Virtual project detection passed.
- Git release state and tag availability checks passed during the pre-release audit.

### Known Limitations

- Automated scientific regression test coverage is not yet available.
- macOS distribution is not currently supported.
- Windows executables do not currently include native Authenticode signing.



## [0.2.0]

### Added

- Searchable hierarchical plugin library.
- Plugin selection through the main menu.
- Context menu for plugin insertion.

### Changed

- Improved plugin navigation.
- Improved organization of processing modules.

## [0.1.0]

### Added

- Explicit software version identification.
- Version information in the application interface.
- Versioned AppImage distribution.
