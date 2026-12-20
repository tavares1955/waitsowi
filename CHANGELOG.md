# Changelog

All notable changes to Waitsowi are documented in this file.

## [0.6.0]

### Added

- Editor Signal1D / Signal1D Editor in Preprocessing, with one input and one output.
- Interactive bilingual scrolling metadata form, showing all stored metadata and read-only sample count, spacing and applicable time-derived quantities; raw sample values are not displayed.
- Update validates and closes the dialog, yielding a new Signal1D with identical samples and spacing. Cancel, Escape and window close discard all edits and propagate the original input.
- Optional metadata-only execution callback, backwards compatible with existing plugin signatures; example diagram, contextual help, translations and automated tests.

### Compatibility

- Existing JSON/HDF5 schemas, dependencies and signal-processing algorithms unchanged. The editor has no persistent parameters; Save HDF5 can persist resulting metadata without automatically rewriting the source.

### Validation
- All 139 scientific regression tests passed on Linux.
- All 57 bilingual help topics validated successfully.
- Signal1D metadata editor tests passed.
- HDF5 and WFDB compatibility tests passed.
- Sonification and wavelet memory management tests passed.
- Application self-test passed.
- Dependency and version consistency checks passed.


## [0.5.4] — local development, not published

### Changed

- Increased the maximum uncompressed complex128 CWT matrix size from 512 MiB to 2 GiB; CWT calculation and Signal2D HDF5 reading and writing share one hard cap.
- Added native OS RAM queries and estimates for CWT, inverse, power, scalogram and Signal2D HDF5 operations, with a 25% margin plus 64 MiB. Existing matrices are not counted twice in incremental workspace estimates. The cap remains active if memory information is unavailable.
- Added Portuguese/English memory diagnostics (sample and scale counts, matrix size, estimated additional RAM and available RAM), MemoryError handling, and cleanup of partially built scalogram windows.
- Preserved numerical algorithms, complex128 precision, synchronous execution and JSON/HDF5 schemas. Previous versions may reject HDF5 matrices above the old limit. No new dependencies or changes to dependency pins.

### Validation

- Nine new tests passed, including exact limit arithmetic, simulated insufficient RAM and allocation failures, bilingual messages, graph recovery, mocked Windows/macOS queries and numerical reconstruction. One HDF5-specific test was skipped (h5py unavailable).
- A real 2 GiB CWT (2048 scales, 65,536 samples) and inverse passed in the Linux test environment; maximum absolute reconstruction error 3.56e-15 or less.
- Full scientific suite: 96 entries, 89 passed, 1 skipped and the same 6 dependency errors (h5py/wfdb) observed with the supplied 0.5.3 base.
- Version consistency, offline lock check, all 56 bilingual help topics and source syntax passed. Actual HDF5 round trips, GUI rendering, packaged builds and native Windows/macOS memory queries require local validation.

## [0.5.3] — local development, not published

### Changed

- Increased the Sonify (Sonificar) maximum output duration from 120 to 600 seconds (10 minutes), after applying playback speed.
- Retained mono 44.1 kHz PCM16 conversion, asynchronous playback, Stop audio, existing speed and volume settings, and unchanged JSON/HDF5 schemas.
- Updated Portuguese and English messages, contextual help and technical documentation; documented the memory requirement and synchronous audio preparation.
- No new dependencies or changes to the locked dependency versions.

### Validation

- All 10 Sonify tests passed, including the 599/600/601-second boundaries and generation of a real 600-second mono WAV (52,920,044 bytes) from a 1200-second signal at 2x speed.
- Scientific regression suite: 86 entries, 80 passed; the same six missing-dependency errors (h5py and wfdb) as the supplied 0.5.2 base.
- All 56 help topics in both languages, source compilation, version consistency and the offline lock check passed.
- Real audio-device playback, interactive GUI and lower-memory hardware performance must be tested locally. No GitHub changes or packaged builds.

## [0.5.2]

### Added

- Sonify (Sonificar), a terminal Signal1D audio output in Input and output.
- Adjustable volume and playback speed, 44.1 kHz mono PCM conversion, asynchronous native playback, and Stop audio.
- Bilingual contextual help, example diagram and automated conversion/playback lifecycle tests.
- No new Python dependencies or JSON/HDF5 format changes; Linux needs the host paplay utility.

### Validation

- Eight new tests passed. Full suite: 84 entries, 78 passed and the same six missing-dependency errors as the supplied 0.5.1 base (h5py and wfdb). All 56 bilingual help topics and the offline lock check passed. Audible playback, interactive GUI and packaged builds require local validation.

## [0.5.1]

### Changed

- TODO: document changes and validation results before tagging.

## [0.5.0]


### Added

- WFDB waveform file support.
- Time-domain analysis module category.
- Temporal and windowed statistics.
- Event detection and inter-event interval analysis.
- Signal concatenation (Join).
- Synthetic noise module category.
- White, pink, brown, blue and violet noise.
- Impulse noise and baseline drift.
- Updated bilingual contextual help.
- New examples and scientific regression tests.

### Changed

- Improved module organization.
- Updated Portuguese and English translations.
- Updated software architecture and plugin documentation.

### Compatibility

- Preserved existing JSON and HDF5 data schemas.
- Retained legacy plugin identifiers for existing diagrams.


## [0.4.5] — local development, not published

### Added

- Noise / Ruído category with White, Pink, Brown, Blue, Violet and Impulse noise plus Baseline drift sources.
- Configurable sampling rate, duration, signal unit, RMS or event/peak amplitude, seed, event probability and drift settings as appropriate.
- Shared spectral shaping, validation in the configuration dialog and plugin execution, and finite-sample checks.
- PT/EN catalog labels, errors, contextual help, example diagram `exemplos/ruido.json` and 11 dedicated tests.

### Compatibility

- Existing Noise generator remains registered with unchanged behavior for legacy JSON, but is hidden from insertion. No changes to JSON/HDF5 schemas or dependency requirements.
- No GitHub updates, tags, packaged executables or releases.

### Validation

- Python 3.12.16 / NumPy 2.3.5 / SciPy 1.17.0 in the available Linux environment: all 11 new tests passed; 55 bilingual help topics validated; offline lock check and version consistency passed.
- Full suite: 76 test entries, 70 passed and six dependency-related errors (missing h5py and wfdb); the same six errors occurred on the reconstructed 0.4.2 base. The locked dependency set could not be installed offline; the application self-test is blocked by those missing dependencies. Full locked-environment regression and interactive GUI validation remain for the local machine.

## [0.4.2] — local development, not published

### Added

- Juntar / Join, in Preprocessing: concatenates two compatible nonempty Signal1D inputs, in port order, allowing unequal lengths and producing N1 + N2 samples.
- Independent input calibration, a uniform output axis starting at the first input origin, and immediate placement of the second segment after the first; no resampling or smoothing.
- Bilingual labels, validation errors, offline contextual help, example workflow `exemplos/juntar.json` and 11 dedicated regression tests.

### Compatibility and limitations

- Existing JSON schema 2, HDF5 schema 1, plugin identifiers and dependencies remain unchanged. The join retains the first input's acquisition metadata; the original second origin and acquisition metadata are not stored separately.
- Both inputs must have matching domain, axis/value units and spacing. Existing NaN samples are preserved.
- No GitHub changes, tags, distribution binaries or releases.

### Validation

- Linux / Python 3.12.16: 101 scientific regression tests and 48 bilingual help topics passed; version consistency, offline lock check and source application self-test passed.
- Interactive GUI and Windows/macOS not tested.

## [0.4.1] — local development, not published

### Added

- Temporal statistics for calibrated signals and windowed statistics with configurable measure, duration and step.
- Event detection (positive/negative/absolute peaks and rising/falling threshold crossings), producing a uniform binary mask.
- Event statistics using original signal and aligned event mask; inter-event interval statistics and histogram.
- Bilingual configuration choices, reports, help pages, synthetic 10 Hz example workflow, and numerical and compatibility tests.

### Changed

- Grouped the nine requested time-domain modules in all three insertion surfaces; cross-correlation and autocorrelation moved to Time-domain analysis, preserving identifiers.
- Cross-correlation now has an explicit display label in both languages.
- Legacy Pulse statistics is hidden from insertion menus but remains operational in existing diagrams.
- Marker visualization preserves isolated event samples (up to 100000 markers); multi-input blocks indicate waiting status.

### Compatibility and limitations

- Unchanged JSON schema 2, HDF5 schema 1, dependencies and saved plugin IDs.
- Event masks indicate instants, not durations; no specialized clinical QRS detector.
- Complete windows only; undefined measures are NaN in windowed outputs, unavailable in report tables. No remote Git changes or binary releases.

### Validation

- Linux / Python 3.12.16: 90 scientific regression tests and 47 bilingual help topics passed; version, lock and source application self-test checked.
- Interactive GUI, distribution binaries and Windows/macOS not tested in this local source update.

## [0.4.0] — local development, not published

### Added

- Read WFDB (Lê WFDB), a zero-input source based on the official wfdb library.
- Local single-segment waveform import with zero-based channel and frame-range selection, original physical units, expanded frame samples, time origin and acquisition metadata.
- Bilingual configuration labels, errors, offline help, examples and scientific regression tests.
- Locked wfdb dependency and its transitive dependencies; updated packaging configuration for future binary builds.

### Compatibility

- Existing JSON schema 2, HDF5 schema 1, plugin identifiers and other modules remain unchanged.
- Annotation files, multi-segment records and remote downloads are not supported; missing/non-finite samples are rejected.
- For local validation only; no GitHub tag, binaries or release created.

### Local validation

- Linux / Python 3.12.16: 81 regression tests passed (9 WFDB tests), 42 bilingual help topics validated, version check, lockfile and application self-test passed.
- Synthetic two-channel example and real MIT-BIH record 100 (first 3600 samples) read successfully.
- Interactive GUI and binary distribution builds not tested; Windows/macOS validation remains for a future publication.

## [0.3.0]

### Added

- Bilingual offline Markdown help (Portuguese and English), contextual F1 access, and 41 documented topics covering the interface, scientific concepts and processing modules.
- Cumulative Energy time-domain plugin using trapezoidal integration of squared calibrated samples, with bilingual localization, help and numerical regression tests.
- Dedicated scientific regression tests for Gain, HDF5 backward compatibility, acquisition metadata and the help system.
- Central scientific test runner (`scripts/testes_cientificos.py`) and automated bilingual documentation checks.

### Changed

- Restored the maintainer's Gain plugin in the preprocessing library, with bilingual help and preservation of acquisition metadata. Digital gain is applied to calibrated samples.
- Standardized development, testing and build environments on Python 3.12.x; updated the project requirements, `.python-version` configuration and dependency lockfile.
- Made scientific regression tests mandatory in continuous integration on Ubuntu and Windows and in the release audit.
- Updated the README, technical data format, plugin API, architecture and integration documentation.
- Configured a seven-day retention period for intermediate GitHub Actions build and signed-release artifacts. Published release assets are not affected by this retention setting.
- Made Portuguese and English help resources mandatory in the Linux Nuitka build and added an executable self-test before AppImage packaging.

### Fixed

- Inferred missing `Signal1D` axis units for time (`s`), frequency (`Hz`) and lag (`s`), preserving explicitly supplied units and supporting correlation and spectral outputs.
- Corrected default acquisition cutoff metadata to high-pass 20 Hz (`fc_pa`) and low-pass 5000 Hz (`fc_pb`). Existing explicitly stored values are not rewritten. These fields describe acquisition metadata, not digital filtering operations.
- Restored reading of native schema-1 HDF5 records with missing acquisition cutoff or amplifier gain metadata. Missing values are represented by NaN rather than invented acquisition settings; missing axis origins default to zero and missing axis units are inferred.
- Extended backward-compatible metadata handling to original signals embedded in `Signal2D` wavelet records and updated the HDF5 metadata editor and bilingual help.
- Corrected HDF5 file synchronization on Windows by opening temporary files with read/write access before calling `os.fsync()`, both in the signal writer and metadata editor. Preserved atomic file replacement and synchronization.
- Corrected Linux AppImage packaging so offline help resources are included in the Nuitka onefile executable.
- Corrected scientific test discovery and catalog test isolation to respect the graph block limit.

### Validation and distribution

- All 72 automated scientific regression tests passed in the maintainer's Python 3.12.16 environment.
- All 41 bilingual help topics passed documentation checks with zero errors.
- Dependency consistency, source syntax, Git object integrity and application self-tests passed in the local audit.
- Linux and Windows builds and the signed-release workflow completed successfully for the tagged commit.
- Distribution assets include a Linux x86_64 AppImage, a Windows x86_64 installer, detached OpenPGP signatures, the public release key and signed SHA256 checksums.

### Known limitations

- Backward compatibility covers native schema-1 HDF5 records with missing acquisition or axis metadata; unrelated historical HDF5 layouts are not guaranteed to be supported. Historical records should be checked against their acquisition documentation.
- Automated tests of historical HDF5 compatibility use simulated legacy records; they do not establish compatibility with every experimental archive.
- The offline help renderer supports a subset of Markdown.
- Python source execution is restricted to Python 3.12.x for this release.
- macOS distribution is not currently supported.
- The Windows installer has an OpenPGP signature but no native Authenticode signature.
- Automated checks do not replace manual validation of scientific workflows, graphical interfaces and downloaded release artifacts.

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
