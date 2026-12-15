# Waitsowi Architecture

**Software version:** 0.3.0
**Status:** implementation reference for the local 0.3.0 release candidate, revised from RC3. No Git commit hash is available in the source archive.

Waitsowi is a desktop environment for constructing scientific digital signal processing workflows. It separates the graphical editor, graph execution, plugin contract and persistence. This document describes the inspected implementation, not a promise of a stable API before 1.0.

## 1. Runtime and repository layout

Python 3.10 or later is declared in `pyproject.toml`, but development and release scripts import `tomllib` and therefore need Python 3.11 or later. Python 3.12 is recommended for development; the declared requirement and lockfile have not been changed in this revision. CustomTkinter/Tk provide the interface; NumPy, SciPy and PyWavelets support numerical processing; Matplotlib supports visualization; h5py handles HDF5. Nuitka is a declared packaging dependency. uv manages dependencies and the environment (`package = false` in the inspected project configuration).

```text
waitsowi/
  pyproject.toml
  uv.lock
  docs/
  scripts/              # tests, validation and packaging
  .github/workflows/    # CI, documentation, builds and release
  exemplos/
  src/waitsowi/
    main.py             # desktop editor
    model.py            # blocks, edges, graph execution
    module_api.py       # plugin contract and shared helpers
    modules.py          # discovery and registries
    library_catalog.py  # plugin catalog grouping
    persistence.py      # JSON diagrams
    signal1d.py         # one-dimensional data
    signal2d.py         # CWT representation
    pulse_stats.py      # statistical display data
    i18n.py             # localization
    version.py          # application version
    plugins/            # processing modules and helpers
    help_system.py      # offline contextual help
    help_docs/          # Portuguese and English Markdown
    test_*.py           # automated regression tests
```

From the repository root:

```bash
uv sync --locked
uv run python src/waitsowi/main.py
uv run python src/waitsowi/main.py --version
```

Use the explicit script entry point: the inspected `pyproject.toml` does not declare a console-script entry point. Use `uv run --locked python src/waitsowi/main.py` from the repository root.

## 2. Component relationships

```mermaid
flowchart TD
    UI[Editor: main.py] --> CAT[library_catalog.py]
    UI --> G[Graph: model.py]
    UI --> J[persistence.py]
    UI --> L[i18n.py]
    CAT --> R[modules.py: registry]
    G --> R
    J --> G
    R --> P[plugins/*.py]
    P --> A[module_api.py]
    A --> S1[Signal1D]
    A --> S2[Signal2D]
    A --> PS[PulseStats]
    P --> H[plugins/_hdf5.py]
    H --> F[(HDF5 files)]
    J --> D[(JSON diagrams)]
```

The editor handles interactions and display callbacks. The graph owns workflow state. Plugins implement algorithms through a common contract rather than directly manipulating the canvas. See [PLUGIN_API.md](PLUGIN_API.md) and [DATA_FORMAT.md](DATA_FORMAT.md).

## 3. Graph model and execution

A `Block` contains a stable UUID-like identifier, plugin kind, canvas coordinates, configuration dictionary and saved port layout. It holds a plugin instance. A `Connection` identifies the source, target and zero-based target input. Optional Bézier control offsets describe its appearance and are not numerical processing parameters.

The graph supports at most 20 blocks. A plugin may declare 0–20 inputs and at most one output. Outputs can feed multiple blocks. Each input accepts only one incoming edge. Self-connections and cycles are rejected, making the workflow a directed acyclic graph (DAG).

Execution starts explicitly at a zero-input source. A FIFO queue propagates returned signals. Each downstream block accumulates values by input index and executes once all declared inputs are available; arguments are ordered by port number. Its input buffer is then cleared. Multi-input buffers may survive separate source executions, so experiments should control which source runs supply each input. Exceptions clear buffers and propagate to the caller; this is not a transactional rollback of earlier side effects. Connecting or removing blocks also clears buffers.

```mermaid
flowchart LR
    A[Source A] --> C[Two-input processing]
    B[Source B] --> C
    C --> D[Visualization]
    C --> E[HDF5 export]
```

Signal1D branches receive independent sample-array copies. For Signal2D, large arrays are shared read-only and source metadata is copied, reducing memory pressure. Plugins must not assume they can mutate their input. The graph execution loop is synchronous; parallel processing and continuous streaming are not guaranteed capabilities.

## 4. Plugin discovery and library

The registry loads local Python files from `plugins/`, skipping names beginning with `_`. Each candidate exposes a concrete `Plugin` subclass of `ModuleBase`. Invalid candidates and duplicate kinds are reported through discovery errors and logging. Plugin kinds serve as persistent identifiers; filenames and localized labels must not be confused with identity.

The 0.2.0 editor adds a searchable hierarchical library, insertion through the Modules menu and insertion through the context menu on an empty canvas. Double-click or Enter selects a module from the library. Search covers names, categories, filenames and keywords across supported languages, with accent-insensitive matching. The discovery signature tracks filenames, modification times and sizes.

Discovery executes Python source with application privileges. Install only trusted plugins. JSON files do not specify arbitrary imports.

## 5. Missing and incompatible modules

When a plugin is absent or a block's saved port or parameter contract no longer matches, the model can use a stub labeled `Nenhum processamento`. The stub forwards the first input without waiting for other ports. It cannot generate source data. A missing module is not a scientifically equivalent replacement; inspect every restored workflow for stubs before using results. Some incompatible saved parameter schemas are rejected during JSON validation instead of being replaced.

## 6. Persistence boundaries

JSON stores graph topology, positions, connections, port definitions and parameters; it does not store live input buffers or numerical results. HDF5 stores signal arrays and metadata. Both writers use temporary files in the destination directory followed by replacement. Diagram loading constructs and validates a new graph without executing its modules.

The software version (0.3.0), diagram schema (2) and HDF5 schema (1) are independent. Do not change schema identifiers merely for a software release. The schema-1 HDF5 reader supports missing axis metadata and acquisition cutoff/gain attributes (NaN for unknown acquisition values), including nested Signal2D origins; it never rewrites the input file.

## 7. Localization and distribution

Portuguese and English are supported via `i18n.py`. Translate labels, categories, configuration labels and errors while preserving persistent identifiers. The desktop title displays the application version; the repository README documents the AppImage build command:

```bash
bash src/waitsowi/gera_appimage.sh
```

AppImage portability should be tested on target distributions; it is not a guarantee of compatibility with every Linux system.

## 8. Scientific reproducibility and maintenance

Preserve the exact Git revision, software release, lockfile, workflow, datasets, plugin configuration, calibration, and random seeds where relevant. Validate numerical plugins with known signals and explicit tolerances. Record external file paths and ensure they can be resolved on another workstation. A saved diagram alone is not a complete research archive.

Recommended checks include discovery, branching, multiple-input execution, missing plugins, HDF5 round trips, JSON migration, translation, and numerical regression tests. The central regression runner discovers `src/waitsowi/test_*.py` and fails on errors or zero tests:

```bash
uv run --locked python scripts/testes_cientificos.py
uv run --locked python scripts/verifica_documentacao.py
```

The CI workflow runs the regression runner on Ubuntu and Windows; `docs.yml` validates documentation separately. Experimental binary builds and official releases use separate workflows. Passing source tests does not establish binary portability or validate historical datasets.

## 9. Source references and scope

Source: [public repository](https://github.com/tavares1955/waitsowi). Principal inspected files: `main.py` (editor initialization), `model.py`, `modules.py`, `module_api.py`, `persistence.py`, `signal1d.py`, `signal2d.py`, `plugins/_hdf5.py`, `pyproject.toml`, and README. This is a source inspection, not a runtime test or exhaustive audit of every plugin. Consult the corresponding release source before depending on undocumented behavior.

## Offline documentation (0.3.0)

`help_system.py` resolves topic identifiers in `help_docs/{pt,en}` using the
interface language at the time the help window is opened. Help is rendered in a
Tk window with a navigation list; no network or Markdown dependency is needed.
The Linux and Windows build scripts include these files in Nuitka data. The
release self-test checks that every built-in module has readable bilingual help.
The documentation checker runs independently of scientific dependencies.
