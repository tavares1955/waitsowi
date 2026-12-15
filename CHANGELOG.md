# Changelog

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
