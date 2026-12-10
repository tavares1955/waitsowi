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

- Python.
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

```bash
uv run main.py
```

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

Example datasets and workflows are provided in the examples directory.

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
