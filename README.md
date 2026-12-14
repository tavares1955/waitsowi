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
- JSON workflow persistence.
- Fourier analysis.
- Power spectral density estimation using periodogram and Welch methods.
- Continuous wavelet transform.
- Correlation and autocorrelation analysis.
- Pulse interval statistics.
- Signal generation and visualization.
- English and Brazilian Portuguese interfaces.

## Requirements

- Python 3.10 or later.
- uv package and environment manager.
- Tk-compatible graphical environment.

See the installation documentation for supported Python versions and operating system dependencies.

## Installation

```bash
git clone https://github.com/tavares1955/waitsowi.git
cd waitsowi
uv sync --locked
```

## Running

Use `uv` with an explicit working directory pointing to the root of the cloned repository (the directory containing `pyproject.toml` and `uv.lock`). This allows Waitsowi to be launched from any terminal directory without manually activating a virtual environment.

### Linux and macOS (Bash-compatible shell)

```bash
uv --directory "/absolute/path/to/waitsowi" run --locked python src/waitsowi/main.py
```

### Windows (PowerShell)

```powershell
uv --directory "C:\Projects\waitsowi" run --locked python src/waitsowi/main.py
```

Replace the example path with the actual absolute path of your local repository. Keep the quotation marks if the path contains spaces.

To check the installed software version without opening the graphical interface:

```bash
uv --directory "/absolute/path/to/waitsowi" run --locked python src/waitsowi/main.py --version
```

The `--directory` option sets the working directory before execution, and `--locked` prevents automatic changes to the dependency lockfile. The project's virtual environment is managed by `uv`.

## Quick Start — Using Waitsowi

Waitsowi workflows are built by placing modules (blocks) on the canvas and connecting their output and input ports.

### Basic mouse controls

| Action | Mouse or keyboard operation |
| --- | --- |
| Add a module | Double-click a module in the searchable library, or select it and press `Enter`. |
| Move a block | Hold the left mouse button on the body of the block, drag it to the desired position and release. Existing connections follow the block. |
| Configure a block | Double-click its body with the left mouse button. Edit the available parameters and save the configuration. |
| Execute a source block | Single-click the body of a block with no input ports, such as a signal generator or HDF5 reader. |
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

Example datasets and workflows are provided in the `exemplos/` directory.

## Plugin Development

New processing algorithms can be implemented as independent Python plugins.

See the plugin development documentation for API specifications and implementation examples.

## Citation

If you use Waitsowi in scientific research, please cite the corresponding software release.

Citation information is available in CITATION.cff.

## Contributing

Contributions from researchers, developers and students are welcome.

Please refer to CONTRIBUTING.md before submitting changes.

## License

See the LICENSE file for licensing information.


## Documentation

- [Software Architecture](ARCHITECTURE.md)
- [Plugin Development API](PLUGIN_API.md)
- [Data Formats and Interoperability](DATA_FORMAT.md)
- [Contribution Guidelines](CONTRIBUTING.md)
