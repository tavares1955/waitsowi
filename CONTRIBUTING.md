# Contributing to Waitsowi

Thank you for your interest in contributing to Waitsowi, an open-source visual environment for digital signal processing and scientific research.

Contributions from researchers, students, engineers and software developers are welcome. You can contribute code, signal processing algorithms, documentation, translations, examples, tests and bug reports.

## 1. Ways to contribute

- Report bugs and suggest improvements.
- Develop new signal processing plugins.
- Improve existing algorithms and visualization tools.
- Add automated tests and reproducible scientific examples.
- Improve documentation and Portuguese or English translations.
- Suggest improvements to performance, usability and data interoperability.

## 2. Development environment

Waitsowi is developed primarily on Linux using Python, CustomTkinter and uv. Ubuntu is the reference development platform.

Install Git, Python, the required system Tk support and uv. Follow the installation instructions in [README.md](README.md) and respect the Python version declared in `pyproject.toml`.

Fork the repository on GitHub, then clone your fork:

```bash
git clone https://github.com/YOUR_USERNAME/waitsowi.git
cd waitsowi
git remote add upstream https://github.com/tavares1955/waitsowi.git
uv sync
```

Run the application from the repository root:

```bash
uv run python src/waitsowi/main.py
```

If the application entry point changes, follow the README instructions instead. The virtual environment should be managed at the project root. Do not commit `.venv`, caches, local configuration, generated executables or temporary files.

Add required dependencies using `uv add <package>` and development dependencies using `uv add --dev <package>`. Include relevant changes to `pyproject.toml` and `uv.lock` in your contribution.

## 3. Development workflow

Keep your local main branch synchronized with the upstream repository:

```bash
git switch main
git fetch upstream
git merge --ff-only upstream/main
```

Create a dedicated branch for each contribution:

```bash
git switch -c feat/butterworth-filter
```

Suggested branch prefixes are `feat/`, `fix/`, `docs/`, `test/` and `refactor/`.

Avoid unrelated changes in the same branch. Test your modifications before submitting them.

## 4. Coding standards

- Follow PEP 8 and use descriptive identifiers.
- Use Python type hints for function parameters and return values.
- Preserve the existing public API unless a change has been discussed.
- Document nontrivial algorithms and public functions with docstrings.
- Avoid mutable class defaults unless intentionally shared and explicitly documented.
- Separate numerical processing from graphical interface code where practical.
- Use NumPy and SciPy operations when appropriate, without sacrificing numerical correctness.
- Avoid unnecessary dependencies and platform-specific absolute paths.
- Respect the existing naming conventions, including Portuguese identifiers in the public API.

## 5. Developing plugins

Waitsowi uses a modular architecture with automatically discovered processing plugins.

Before creating a plugin, inspect the existing plugins and follow their registration, configuration and execution interfaces. Place the new module in the existing plugin directory.

A new plugin should:

- Have a stable identifier, a descriptive display name and an appropriate library category.
- Declare its input and output requirements, including supported signal types.
- Follow the current execution and configuration API, including `funcao_executiva` and `config` where applicable.
- Validate configuration parameters and input signals.
- Provide sensible default parameters and useful error messages.
- Preserve input data unless in-place modification is explicitly part of the API.
- Avoid blocking the graphical interface unnecessarily during expensive computations.
- Integrate with automatic discovery, the searchable plugin library and the available menus.
- Support diagram serialization and restoration through the existing JSON mechanism.
- Include documentation, translations and validation examples.

Test connections, repeated execution, configuration changes and missing or incompatible inputs. Do not require manual registration unless the existing architecture explicitly requires it.

## 6. Signal data and compatibility

Use the existing `Signal1D` and `Signal2D` data structures instead of introducing incompatible representations without prior discussion.

Preserve relevant acquisition metadata and correctly update derived metadata, including axis origin, spacing, units, calibration and dimensionality. A uniformly sampled axis is not necessarily a time axis: it may represent frequency, lag or another physical quantity.

Avoid applying calibration more than once. Clearly distinguish raw samples from calibrated values and derived quantities.

Changes affecting HDF5 storage, signal structures or JSON diagrams must consider backward compatibility. Document format changes and provide migration support when necessary.

## 7. Scientific correctness and reproducibility

Scientific validity is a primary requirement of Waitsowi.

For new or modified numerical algorithms, document:

- The mathematical definition and relevant scientific references.
- Input assumptions, parameters and default values.
- Output units, normalization and scaling conventions.
- Boundary handling, numerical limitations and expected behavior.
- Sampling requirements and the interpretation of the results.

For stochastic algorithms, provide a reproducible random seed when applicable.

Validate algorithms against analytical solutions, established implementations or independently verified reference data. Use synthetic signals with known properties whenever possible.

For example, spectral analysis plugins should be checked using known sinusoidal frequencies, documented amplitude or power normalization, and appropriate frequency units. Pulse analysis plugins should be checked against signals with known pulse intervals.

Include the parameters and software revision required to reproduce published examples. Do not present unvalidated results as scientifically established conclusions.

## 8. Testing

Before opening a pull request, verify that:

- The application starts successfully in the supported environment.
- New and existing plugins can be discovered and executed.
- Numerical results agree with expected values within justified tolerances.
- Empty signals, invalid parameters and relevant edge cases are handled appropriately.
- Diagram saving and loading still work when affected by the change.
- HDF5 reading and writing remain compatible when affected by the change.
- Portuguese and English interfaces display correctly.

Add automated regression tests when possible. If pytest is configured in the project, run:

```bash
uv run pytest
```

If no automated test infrastructure is available for the affected component, provide clear manual validation steps and expected results in the pull request.

## 9. Internationalization

Waitsowi supports Portuguese and English.

All new user-facing strings must be integrated with the existing translation mechanism in `i18n.py`. Include translations for both supported languages, following the existing dictionary conventions.

Translate plugin names, categories, parameter labels, dialog titles, buttons and error messages. Do not translate stable internal plugin identifiers or persisted configuration keys.

English is preferred for public documentation, commit messages and pull requests to facilitate international collaboration.

## 10. Commit messages

Use descriptive commit messages following the Conventional Commits style:

```text
<type>(optional-scope): <description>
```

Examples:

```text
feat(plugins): add Butterworth filter
fix(fft): correct amplitude normalization
docs: correct spelling in README
test(welch): validate power spectral density
refactor: simplify plugin discovery
build: improve AppImage packaging
```

Keep commits focused on a single logical change.

## 11. Submitting a pull request

Review and commit your changes:

```bash
git status
git diff
git add path/to/changed_file.py
git commit -m "feat(plugins): add Butterworth filter"
git push -u origin feat/butterworth-filter
```

Open a pull request from your fork to the upstream `main` branch on GitHub.

Include:

- A concise description and motivation.
- Related issue numbers, if any.
- Implementation details and compatibility implications.
- Tests performed and expected results.
- Scientific references or validation results, where applicable.
- Screenshots for significant interface changes.

Maintainers may request changes before merging. Keep discussions respectful and focused on technical and scientific issues.

## 12. Reporting bugs

Open an issue at https://github.com/tavares1955/waitsowi/issues.

Include the Waitsowi version or Git commit, operating system, Python version, installation method, steps to reproduce, expected and observed behavior, and relevant error messages.

For numerical problems, provide a minimal reproducible signal or synthetic dataset, algorithm parameters, expected results and the basis for those expectations.

Remove credentials, personal information and confidential research data from attachments and logs.

## 13. Versioning and releases

Waitsowi uses a `MAJOR.MINOR.PATCH` versioning scheme inspired by Semantic Versioning.

- PATCH: published backward-compatible bug fixes.
- MINOR: published backward-compatible functionality and new plugins.
- MAJOR: incompatible changes after the stable public API is established.

During initial `0.x.y` development, the public API may change. Maintainers determine the appropriate version for each release and document incompatible changes.

Documentation corrections and ordinary development commits do not require a version change or a new release.

Do not independently change the application version, create release tags or publish AppImage binaries as part of an ordinary contribution. Release management is the responsibility of the maintainers.

Published tags should remain immutable. For research reproducibility, record the exact release tag or Git commit used in an analysis.

## 14. Licensing and research data

By submitting a contribution, you confirm that you have the right to submit it under the project's applicable license. Consult the repository's license before contributing third-party code or datasets.

Respect third-party copyrights, data licenses, research confidentiality and applicable ethical requirements. Do not upload unpublished or restricted datasets without authorization.

Prefer synthetic or openly licensed datasets for examples and tests. Provide attribution and references for external algorithms and data.

## 15. Citation and acknowledgment

When using Waitsowi in scientific research, follow the citation information in `CITATION.cff`, if available in the repository. Record the software version or exact Git commit, together with relevant processing parameters.

Contributors are encouraged to provide appropriate scientific references and acknowledge the original authors of algorithms.

Thank you for helping improve Waitsowi and supporting open, reproducible scientific research.
