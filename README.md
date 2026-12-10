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
uv run waitsowi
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



## Waitsowi 0.2.0 — Module library / Biblioteca de módulos

A biblioteca lateral agora possui categorias expansíveis e pesquisa instantânea
por nome, categoria, nome do arquivo e palavras-chave (português e inglês,
sem distinção de acentos). Duplo clique ou Enter insere o módulo selecionado.
O menu superior **Módulos** oferece as mesmas categorias e permite ocultar ou
mostrar a biblioteca. O botão direito em uma área vazia do diagrama abre um
menu de inserção; o bloco é colocado na posição do cursor quando há espaço.
Durante uma conexão ou sobre um elemento, o botão direito mantém o cancelamento
anterior. Esc também cancela. Nenhum identificador de plugin ou formato JSON
foi alterado.

Para categorizar um novo plugin, declare na classe `Plugin`:

```python
category: ClassVar[str] = 'Análise espectral'
keywords: ClassVar[tuple[str, ...]] = ('spectrum', 'frequência')
```

Importe `ClassVar` de `typing`. Plugins sem categoria aparecem em
**Não classificados**. Traduções de novos nomes e categorias ficam em `i18n.py`.
A descoberta automática atualiza a árvore e os menus.

Execute na raiz do projeto:

```bash
uv sync --locked
uv run python src/waitsowi/main.py
uv run python src/waitsowi/main.py --version
bash src/waitsowi/gera_appimage.sh
```

Testes do catálogo: `cd src/waitsowi && uv run python -m unittest test_library_catalog -v`.
