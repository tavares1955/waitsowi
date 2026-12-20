# Waitsowi

**Modular Digital Signal Processing Platform for Scientific Research**

## Overview

Waitsowi is an open-source graphical platform for scientific digital signal processing, designed to support reproducible research and the development of custom signal processing workflows.

The software provides a modular, node-based graphical environment in which researchers can connect processing blocks to construct experimental workflows without writing additional code.

Although originally motivated by the analysis of weakly electric fish signals, Waitsowi is designed as a general-purpose scientific signal processing platform.

## Features

- Graphical node-based signal processing.
- Modular and extensible plugin architecture.
- One-dimensional and two-dimensional signal representations.
- HDF5 data storage.
- Local WFDB signal input (introduced in 0.4.0).
- JSON workflow persistence.
- Fourier analysis.
- Power spectral density estimation using periodogram and Welch methods.
- Continuous wavelet transform.
- Correlation and autocorrelation analysis.
- Time-domain analysis: descriptive and windowed statistics, event detection, event amplitudes/rates and inter-event intervals with histogram.
- Signal generation and visualization.
- Join two compatible Signal1D segments in sequence.
- Interactive Signal1D metadata editor.
- English and Brazilian Portuguese interfaces.

## Download and Installation

Official binaries, when released, are available from [GitHub Releases](https://github.com/tavares1955/waitsowi/releases). The source in this update is **0.6.0**. The binary filenames below are templates;  Python is not required to run the packaged applications.

| Platform | Package (release version) |
|---|---|
| Linux x86-64 | `Waitsowi-VERSION-x86_64.AppImage` |
| Windows x86-64 | `Waitsowi-VERSION-windows-x86_64-setup.exe` |
| Source | Git clone or source archive from the release |

### Linux — AppImage (x86-64)

Download the AppImage, its `.asc` signature and the public key from the same release. Independently confirm the official key fingerprint listed under [Code Signing and Verification](#code-signing-and-verification) before importing it.

```bash
gpg --show-keys --with-fingerprint waitsowi-release-key.asc
gpg --import waitsowi-release-key.asc
gpg --verify Waitsowi-VERSION-x86_64.AppImage.asc Waitsowi-VERSION-x86_64.AppImage
```

Only proceed if the signature is valid and belongs to the confirmed release key.

```bash
chmod +x Waitsowi-VERSION-x86_64.AppImage
./Waitsowi-VERSION-x86_64.AppImage
```

If FUSE is unavailable, use `APPIMAGE_EXTRACT_AND_RUN=1 ./Waitsowi-VERSION-x86_64.AppImage`. To uninstall, remove the AppImage.

### Windows — Inno Setup Installer (x86-64)

Download the installer, its `.asc` signature and the public key. Install GnuPG for Windows (for example, [Gpg4win](https://www.gpg4win.org/)). Independently confirm the official fingerprint before importing the key. GnuPG is needed only to verify signatures, not to run Waitsowi.

```powershell
gpg --show-keys --with-fingerprint waitsowi-release-key.asc
gpg --import waitsowi-release-key.asc
gpg --verify Waitsowi-VERSION-windows-x86_64-setup.exe.asc Waitsowi-VERSION-windows-x86_64-setup.exe
```

Only run the installer after successfully verifying its signature and signer. Follow the installation wizard.

The installer has a detached OpenPGP signature, not an Authenticode signature. Windows may warn or block installation; follow your organization's security policy and do not disable security protections. Uninstall using Windows Settings > Apps.

## Installation from Source

### Requirements

- Python 3.12.x (required by the project).
- uv package and environment manager.
- Tk-compatible graphical environment.

See the installation documentation for supported Python versions and operating system dependencies.

### Install dependencies

```bash
cd /absolute/path/to/waitsowi
uv sync --locked
```

For the local 0.4.5 update, apply the incremental archive over a complete 0.4.2 source tree; see [ATUALIZACAO_0.4.5.md](ATUALIZACAO_0.4.5.md). A remote clone is not required.

### Running from source

Use `uv` with an explicit working directory pointing to the root of the cloned repository (the directory containing `pyproject.toml` and `uv.lock`). This allows Waitsowi to be launched from any terminal directory without manually activating a virtual environment.

#### Linux and macOS (Bash-compatible shell)

```bash
uv --directory "/absolute/path/to/waitsowi" run --locked python src/waitsowi/main.py
```

#### Windows (PowerShell)

```powershell
uv --directory "C:\Projects\waitsowi" run --locked python src/waitsowi/main.py
```

Replace the example path with the actual absolute path of your local repository. Keep the quotation marks if the path contains spaces.

To check the installed software version without opening the graphical interface:

```bash
uv --directory "/absolute/path/to/waitsowi" run --locked python src/waitsowi/main.py --version
```

The `--directory` option sets the working directory before execution, and `--locked` prevents automatic changes to the dependency lockfile. The project's virtual environment is managed by `uv`.

## Code Signing and Verification

The planned binary distribution uses OpenPGP signatures for both Linux and Windows packages and for the `SHA256SUMS` checksum manifest.

**Official release signing key fingerprint:**

```text
C43A BE85 AFF8 ECE8 9772 D0D4 D378 16B3 1B57 411C
```

The maintainer must confirm this fingerprint before publishing signed releases. Users should confirm it independently through a trusted project communication channel. A valid signature alone does not establish the identity of an unknown key.

| Release asset | Verification method |
| --- | --- |
| Linux AppImage | Detached OpenPGP signature (`.asc`); embedded signature also planned |
| Windows installer | Detached OpenPGP signature (`.asc`) |
| `SHA256SUMS` | Detached OpenPGP signature (`SHA256SUMS.asc`) |
| `waitsowi-release-key.asc` | Compare the public key fingerprint with the trusted official fingerprint |

### Verify release checksums

Download `SHA256SUMS` and `SHA256SUMS.asc` from the same release as the package. After confirming and importing the public key, verify the manifest before trusting its hashes:

```bash
gpg --verify SHA256SUMS.asc SHA256SUMS
```

On Linux, check the downloaded files against the verified manifest:

```bash
sha256sum --ignore-missing -c SHA256SUMS
```

Confirm that the intended AppImage is explicitly reported as `OK`.

On Windows, calculate the installer hash in PowerShell:

```powershell
Get-FileHash .\Waitsowi-VERSION-windows-x86_64-setup.exe -Algorithm SHA256
```

Compare the result with the corresponding entry in the verified `SHA256SUMS` file. Stop if a signature is invalid, the signer does not match the trusted key, or a checksum differs.

### Windows signing limitations

The Windows installer does not have an Authenticode signature under the planned OpenPGP-only policy. Its detached signature authenticates the distributed installer, not individual installed files. Windows does not automatically recognize OpenPGP signatures as trusted publisher signatures. SignPath is not required for this release.

## Quick Start — Using Waitsowi

Waitsowi workflows are built by placing modules (blocks) on the canvas and connecting their output and input ports.

### Basic mouse controls

| Action | Mouse or keyboard operation |
| --- | --- |
| Add a module | Double-click a module in the searchable library, or select it and press `Enter`. |
| Move a block | Hold the left mouse button on the body of the block, drag it to the desired position and release. Existing connections follow the block. |
| Configure a block | Double-click its body with the left mouse button. Edit the available parameters and save the configuration. |
| Execute a source block | Single-click the body of a block with no input ports, such as a signal generator or HDF5/WFDB reader. |
| Execute a processing block | Supply signals through its connected inputs. It executes automatically when the required input data are available. |
| Connect two blocks | Click the green output port of the first block, then click the desired blue input port of the second block. Alternatively, drag from the output port to the input port and release. |
| Cancel a pending connection | Press `Esc`. |
| Adjust a connection curve | Select the connection and drag its yellow control handles. |
| Move around the canvas | Hold the middle mouse button and drag. |
| Open the context menu | Right-click on the canvas or a block to access contextual actions. |
| Delete a block or connection | Select it and press `Delete`. |

### Creating your first workflow

1. Add a signal generator, a zero-mean processing module and a signal visualization module using the module library.
2. Arrange the three blocks from left to right on the canvas.
3. Double-click the generator and configure its signal parameters.
4. Connect the generator output to the processing module input, then connect the processing module output to the visualization module input.
5. Single-click the generator to start the workflow. The signal propagates through the connected modules and the visualization module displays the result.
6. Use the File menu to save the workflow as a JSON file for later reuse.

```text
[Signal generator] --> [Zero-mean processing] --> [Signal visualization]
```

After changing a module's parameters, execute the source again to process the signal using the updated configuration. For modules with multiple inputs, connect all required inputs and execute the corresponding sources.

## Scientific Applications

Waitsowi can be used in:

- Bioelectric signal processing.
- Weakly electric fish research.
- Electrophysiology.
- Time-frequency analysis.
- Spectral characterization.
- Experimental signal analysis.
- Digital signal processing education.

## Reproducible Research

Experimental workflows can be saved as JSON files and shared alongside HDF5 datasets, allowing other researchers to reproduce signal processing procedures.

For reproducibility, record the exact software release and processing parameters alongside the shared datasets and workflows.

Example datasets and workflows are provided in the `exemplos/` directory.

## Cumulative Energy

The **Energia Acumulada / Cumulative Energy** module is available under Time-domain analysis. Connect a temporal `Signal1D` source to this module and connect its output to a viewer or HDF5 writer. No configuration is required.

The module integrates the squared calibrated samples using the cumulative trapezoidal rule, starting at zero at the first sample. It preserves the sampling interval and number of samples, resets the output calibration to unity gain (slope 1) and zero offset, and uses squared input units times seconds (e.g. V²·s). The DC component is included. The result represents signal energy, not necessarily physical energy in joules.

## Plugin Development

New processing algorithms can be implemented as independent Python plugins.

See the plugin development documentation for API specifications and implementation examples.

## Citation

If you use Waitsowi in scientific research, please cite the corresponding software release.

Citation information is available in [CITATION.cff](CITATION.cff).

## Contributing

Contributions from researchers, developers and students are welcome.

Please refer to [CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes.

## License

See the [LICENSE](LICENSE) file for licensing information.


## Documentation

- [Software Architecture](ARCHITECTURE.md)
- [Plugin Development API](PLUGIN_API.md)
- [Data Formats and Interoperability](DATA_FORMAT.md)
- [Contribution Guidelines](CONTRIBUTING.md)
- [Release Checklist](docs/RELEASE_CHECKLIST.md)

## Bilingual offline help / Ajuda bilíngue offline

Open **Help / Ajuda** in the menu, or select a block and press **F1**.
The documentation uses the current interface language when opened.
Read the editable Markdown sources: [Português](src/waitsowi/help_docs/pt/index.md)
| [English](src/waitsowi/help_docs/en/index.md).

Validate documentation before committing:

```bash
uv run --locked python scripts/verifica_documentacao.py
```

## Importing WFDB signals (local 0.4.0)

Download a waveform record from [PhysioNet](https://physionet.org/) and keep its
.hea header and associated signal files in the same directory. Search for
Read WFDB (Lê WFDB in Portuguese) in Input and output. Configure the .hea
file, zero-based channel index, and optional frame range (end exclusive, 0
means through end of record). Connect to Signal viewer or Save HDF5, then
click the reader body. Values are physical, in the channel unit; the sample
rate and time origin are retained. This initial version does not import
multi-segment records, annotations or missing samples. See the
[offline module help](src/waitsowi/help_docs/en/modulos/le_wfdb.md).

## Time-domain analysis (local 0.4.1)

The Time-domain analysis group contains Temporal statistics, Windowed statistics, Event detection, Event statistics, Inter-event interval analysis, Cumulative Energy, Moving power, Cross-correlation and Autocorrelation. The same group is available from the sidebar, Modules menu and canvas insertion menu. Open `exemplos/analise_temporal.json` for a synthetic 10 Hz sine workflow. Event detection creates a binary mask on the original time axis; connect the original signal to Event statistics port 1 and the mask to port 2. Inter-event interval analysis receives only the mask. The older Pulse statistics plugin remains available for existing diagrams, but is hidden in insertion menus. No clinical ECG detector or event duration estimator is supplied.

## Joining signals (local 0.4.2)

Find **Join (Juntar)** under Preprocessing. Wire the first signal to input 1 (upper port) and the second to input 2 (lower port), then execute both sources and view the result. Source lengths may differ. Matching domains, value units, axis units and sample spacings are required. The output contains N1 + N2 calibrated samples on the first input's uniform axis; the second starts immediately after the first, independently of its original origin. No interpolation, resampling or smoothing is performed. The first input supplies the remaining metadata; keep the originals for traceability. Open `exemplos/juntar.json` for a 1.5-second synthetic example. See the [module help](src/waitsowi/help_docs/en/modulos/juntar.md).

## Synthetic noise (local 0.4.5)

The new **Ruído / Noise** category contains seven zero-input Signal1D sources:

| Source | Model | Main settings |
|---|---|---|
| White noise | Flat PSD | RMS, seed |
| Pink noise | PSD ∝ 1/f | RMS, seed |
| Brown noise | PSD ∝ 1/f² | RMS, seed |
| Blue noise | PSD ∝ f | RMS, seed |
| Violet noise | PSD ∝ f² | RMS, seed |
| Impulse noise | Random signed single-sample impulses | magnitude, probability per sample, seed |
| Baseline drift | Slow sinusoid + linear trend | peak amplitude, drift frequency and slope |

All have configurable sample rate, duration and physical unit. A seed of -1 produces a new random record on each run; nonnegative integer seeds reproduce records with identical settings and NumPy environment. The colored spectra describe finite simulated records; Brown noise is not an unbounded random walk. The legacy Noise generator remains available to old diagrams without behavioral changes, but is hidden from new insertion menus.

Open `exemplos/ruido.json` to add reproducible pink noise to a sine wave and view the time-domain result and Welch PSD. Match record length, sampling interval and unit to use Adder with experimental signals. The example uses only existing dependencies and formats.

## Direct audio sonification (0.5.3)

**Sonify (Sonificar)** in **Input and output (Entrada e saída)** is a one-input terminal module for temporal Signal1D. It plays mono 44.1 kHz PCM16 audio on the computer's default device, without modifying the signal or saving a permanent audio file. Connect a source or processor and execute the source. Configure digital peak volume (0–1, default 0.2) and playback speed (0.01–1000×, default 1×). Faster playback raises pitch and shortens duration; the maximum output duration is 600 s (10 minutes) after applying playback speed. Preparation is synchronous and long records can temporarily block the editor and require more memory; playback itself is asynchronous. Stop audio interrupts playback; new audio replaces existing audio. Open [exemplos/sonificar.json](exemplos/sonificar.json) to hear a 440 Hz tone.

On Ubuntu/Linux Mint install the system playback utility if absent:

```bash
sudo apt install pulseaudio-utils
```

A working PulseAudio or compatible PipeWire user session is required (including for AppImage). Windows uses Windows PowerShell and System.Media.SoundPlayer, and macOS uses afplay when available. No additional Python packages are required. Start with low system volume. See the [English help](src/waitsowi/help_docs/en/modulos/sonificar.md) or [Portuguese help](src/waitsowi/help_docs/pt/modulos/sonificar.md) for conversion details and limitations.

## Wavelet memory protection (0.5.4)

CWT and Signal2D HDF5 read/write share a 2 GiB coefficient-matrix limit (complex128, 16 bytes per coefficient). RAM is estimated before CWT, inverse, wavelet power, scalogram rendering and Signal2D HDF5 operations. The estimate includes temporary allocations and a safety margin; if the OS cannot supply memory information, the hard cap and localized allocation-error handling remain in effect. No additional Python packages are required. The exact memory use depends on signal length and available resources; the OS can still terminate a process in extreme low-memory conditions. Use fewer scales or a shorter interval if needed.

## Signal1D Editor (0.6.0)

In **Preprocessing (Pré-processamento)**, insert **Signal1D Editor (Editor Signal1D)** between a Signal1D source/processor and a viewer or Save HDF5. Execute the source to open a modal metadata form. All 18 stored editable metadata fields are shown; sample count, interval, sample rate, Nyquist and nominal duration are read-only (time-specific quantities apply only to a time axis in seconds). No sample values are displayed. Update validates the form, closes the dialog and propagates an independent Signal1D with identical raw samples and spacing. Cancel, Escape or closing the window discard edits and propagate the unchanged input. Domain, axes and calibration edits change interpretation, not sample values or sampling; a blank axis unit is inferred by the constructor. The editor has no persistent diagram parameters and does not rewrite the source file. Connect Save HDF5 to persist changes. Open [exemplos/editor_signal1d.json](exemplos/editor_signal1d.json) for a working diagram.
