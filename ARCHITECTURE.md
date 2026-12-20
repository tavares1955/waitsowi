# Waitsowi Architecture

**Software version:** 0.6.0
**Status:**  published release.

Waitsowi is a desktop environment for constructing scientific digital signal processing workflows. It separates the graphical editor, graph execution, plugin contract and persistence. This document describes the inspected implementation, not a promise of a stable API before 1.0.

## 1. Runtime and repository layout

Python 3.12.x is required by pyproject.toml and uv.lock. CustomTkinter/Tk provide the interface; NumPy, SciPy and PyWavelets support numerical processing; Matplotlib supports visualization; h5py handles HDF5; wfdb 4.x handles local Waveform Database input. Nuitka is a declared packaging dependency. uv manages dependencies and the environment (`package = false` in the inspected project configuration).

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
    pulse_stats.py      # legacy pulse report and interval formulas
    temporal_stats.py   # general time statistics and event markers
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
    A --> PS[PulseStats / TemporalReport]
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

The software version (0.6.0), diagram schema (2) and HDF5 schema (1) are independent. Do not change schema identifiers merely for a software release. The schema-1 HDF5 reader supports missing axis metadata and acquisition cutoff/gain attributes (NaN for unknown acquisition values), including nested Signal2D origins; it never rewrites the input file.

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

## Offline documentation

`help_system.py` resolves topic identifiers in `help_docs/{pt,en}` using the
interface language at the time the help window is opened. Help is rendered in a
Tk window with a navigation list; no network or Markdown dependency is needed.
The Linux and Windows build scripts include these files in Nuitka data. The
release self-test checks that every built-in module has readable bilingual help.
The documentation checker runs independently of scientific dependencies.

## WFDB input (0.4.0)

`plugins/le_wfdb.py` declares a zero-input source and one Signal1D output.
Its file picker selects a local .hea header, and the standard module
configuration stores the channel and frame range as primitive JSON values.
The official wfdb library decodes the selected channel and applies WFDB
calibration. Expanded samples are preserved and mapped to a uniform time axis.
No change is needed to graph execution, the persistence schemas or the registry.
Multi-segment records and annotations are outside the initial scope.

## Time-domain analysis (0.4.1)

All insertion surfaces share grouped_plugins. The existing correlation IDs are preserved, with Correlação displayed as Cross-correlation / Correlação cruzada. Legacy Pulse statistics remains discoverable for saved diagrams but is excluded from insertion menus. The temporal_stats module is independent of GUI and provides calibrated descriptive statistics, window summaries, binary event masks and reports. TemporalReport is viewer-only; interval histograms render in main.py. Two-input event statistics consumes the source and the aligned mask. The numerical functions use NumPy and SciPy already in the dependency lock.

## Signal concatenation (0.4.2)

`plugins/juntar.py` registers Juntar (Join) under Preprocessing via the existing automatic discovery and shared catalog. It has two input ports, one output, and no configuration parameters. Graph's existing multi-input buffer waits for both signals and passes them in port order, independent of source execution order. The plugin validates compatibility and constructs a fresh calibrated Signal1D via NumPy concatenation; it uses the first input's origin and spacing without alignment to the second origin. No graph, UI, plugin-discovery or interchange schema change is needed.

## Synthetic noise sources (0.4.5)

Seven independent, zero-input sources in the Noise category are discovered automatically; the catalog groups and orders them identically in both languages. The private `plugins/_noise.py` helper centralizes validation, seeded NumPy random generation, finite-record Fourier shaping and Signal1D creation. It is not itself a catalog plugin. Colored sources weight FFT amplitudes by k^(-beta/2), remove DC and normalize finite-record RMS; beta = 0, 1, 2, -1, -2, respectively. Impulse noise uses independent Bernoulli event sampling and equiprobable signs. Baseline drift is deterministic, with sinusoidal and linear components. The old `ruido.py` identifier and behavior remain registered but hidden from insertion. No new dependency or schema is required.

## Direct audio output (0.5.3)

The automatically discovered Sonificar sink accepts one temporal Signal1D and
has no output port. The private plugins/_audio.py helper validates and converts
calibrated samples to normalized PCM16 mono at 44.1 kHz using NumPy/SciPy.
It writes a temporary WAV and launches the platform's default-device player
(paplay, Windows PowerShell SoundPlayer, or afplay) without a shell. Only one
process is active; the GUI polls its completion and reports errors, stops it
on demand and on confirmed exit, and cleans temporary resources. The graph
remains synchronous during conversion, but playback is asynchronous.
The duration limit applies to the output after dividing the nominal input
duration by playback speed: 600 s (26,460,000 samples at 44.1 kHz).
The complete record is resampled in memory and a temporary WAV of up to
52,920,044 bytes is written; intermediate arrays use additional memory.
Long conversions can temporarily block the editor.
No Python dependency or interchange schema changes are required. Linux
requires paplay on the host even when using an AppImage.

## Wavelet memory protection (0.5.4)

The internal helper `plugins/_memory.py` centralizes the 2 GiB complex128 coefficient limit and estimates additional RAM requirements. It reads Linux MemAvailable (and finite limits on standard cgroup v2 mounts), Windows GlobalMemoryStatusEx or macOS vm_stat. macOS is a page-based approximation; an unavailable measurement leaves the static cap and exception handling active. A 25% margin plus 64 MiB is added to each operation's estimated additional allocations. CWT includes its new matrix and FFT scratch space; HDF5 reading includes its matrix and auxiliary datasets; saving and operations on an existing Signal2D budget incremental workspace, not a second full matrix. Scalogram rendering budgets row temporaries and the reduced display grid. Estimates do not reserve RAM and cannot guarantee that allocation succeeds. MemoryError is translated to an actionable message, graph buffers are cleared on failure, and a partially built scalogram window is destroyed on rendering exceptions. Execution remains synchronous and numerical algorithms, precision and schemas are unchanged.

## Interactive Signal1D metadata editor (0.6.0)

The automatically discovered `plugins/editor_signal1d.py` is a one-input, one-output Preprocessing block. `Graph.execute` accepts an optional `metadata_editor` callback and passes it to `ModuleBase.execute_with_context`; the default hook delegates to the existing `funcao_executiva` without additional arguments, preserving existing plugins. The Editor supplies a modal GUI callback implemented in `plugins/_signal1d_editor_dialog.py`. `plugins/_signal1d_editor.py` builds metadata-only string snapshots, validates complete edits, and produces a fresh Signal1D with an independent, identical raw sample array and original interval. Cancel returns the incoming signal, allowing the graph to continue. Dialog fields and read-only quantities are not persisted in the workflow. No file is rewritten automatically; Save HDF5 can persist the resulting signal.
