# Waitsowi Data Formats

**Software version:** 0.6.0
**HDF5 schema:** 1  
**JSON diagram schema:** 2  
**Status:** published release.

## 1. Signal1D

`signal1d.py` defines the dataclass `signal1D` and exports its alias `Signal1D`. Arrays are converted to NumPy float64. The constructor requires a one-dimensional array, finite positive spacing and positive resolution. An empty vector is permitted. It does not reject all non-finite sample values or validate every metadata field.

| Field | Type | Default | Meaning |
|---|---|---|---|
| `versao` | int | 1 | Class/schema metadata |
| `dominio` | str | `tempo` | Domain identifier |
| `valores` | float64 ndarray | empty | Sample vector |
| `resolucao` | int | 12 | ADC resolution in bits |
| `intervalo` | float | 0.001 | Uniform spacing; seconds for time data |
| `fc_pb` | float | 5000.0 | Acquisition low-pass cutoff metadata, Hz |
| `fc_pa` | float | 20.0 | Acquisition high-pass cutoff metadata, Hz |
| `inicio_eixo` | float | 0.0 | Coordinate of the first sample |
| `unidade_eixo` | str | inferred | Coordinate unit: s for tempo/deslocamento, Hz for frequencia; empty for other domains unless supplied |
| `inclinacao` | float | 1.0 | Linear calibration slope |
| `offset` | float | 0.0 | Linear calibration intercept |
| `unidade` | str | V | Physical value unit |
| `ganho_amplificador` | float | 1000.0 | Amplifier gain metadata |
| `data_aquisicao` | date | current date | Acquisition date |
| `local_aquisicao` | str | empty | Acquisition location |
| `identificacao` | str | empty | Signal identifier |
| `pesquisador` | str | empty | Researcher |
| `campo1`, `campo2`, `campo3` | str | empty | Free metadata |

The corrected defaults describe a nominal acquisition passband from 20 Hz (high-pass) to 5000 Hz (low-pass). These are acquisition metadata, not digital filter settings, and are not evidence of actual experimental conditions. The constructor does not enforce cutoff ordering. Existing HDF5 attributes and explicit constructor values are preserved, even if they contain the former reversed defaults. Review acquisition records before correcting historical metadata; no automatic swap is performed.

### Coordinates and calibration

For N samples and spacing Δ, `eixo` returns `inicio_eixo + i * intervalo` for i = 0,...,N−1. The legacy `tempo` property is an alias for `eixo`. Missing or empty axis units are inferred from the domain: `tempo` and `deslocamento` use seconds, `frequencia` uses Hz. Explicit nonempty units are preserved. The axis supports uniform spacing only, including negative initial lags and nonzero initial frequencies. The sample value unit (`unidade`) is independent of the coordinate unit (`unidade_eixo`).

For temporal data, `frequencia_amostragem` = 1/Δ, `frequencia_nyquist` = 1/(2Δ), and `duracao` = NΔ (nominal duration, distinct from the last sample coordinate). These names are time-specific; do not interpret them as Hz or seconds for non-temporal data. `numero_amostras` gives N.

`valores_calibrados` computes slope × stored values + offset. Amplifier gain is metadata and is not automatically divided out by this property. `data_formatada` formats dates as DD/MM/YY; HDF5 stores ISO dates instead. When storing already calibrated derived values, use identity calibration unless another documented mapping is intended.

## 2. Signal2D: complex CWT representation

The current class is a specialized reconstructable wavelet representation, not a generic image or arbitrary matrix container. Let M be the number of frequencies/scales and N the number of time samples.

| Field | Type / shape | Meaning |
|---|---|---|
| `valores` | complex128, (M,N) | CWT coefficients |
| `frequencias` | float64, (M,) | Increasing frequencies in Hz |
| `escalas` | float64, (M,) | Decreasing positive scales |
| `residual` | complex128, (floor(N/2)+1,) | Complementary spectral data for reconstruction |
| `origem` | Signal1D | Source metadata with empty sample array |
| `b` | float, default 1.5 | Morlet bandwidth parameter |
| `c` | float, default 1.0 | Morlet center parameter |
| `versao` | int, default 1 | Representation version |
| `metodo` | str | `morlet_fft_periodico_v1` |

M and N must each be at least two. Frequencies/scales are finite, positive and strictly ordered; their products must agree with c/Δ within NumPy's default `allclose` tolerances. The maximum frequency cannot exceed source Nyquist. The source must be temporal with finite nonzero slope and finite offset. The residual must be finite; b and c must be finite and positive. The constructor does not explicitly check all coefficient values for finiteness. Only the named method and version 1 are accepted.

Rows are frequencies/scales and columns are time samples. `tempos` returns zero-based time coordinates. `intervalo`, `unidade` and `identificacao` derive from `origem`. Preserve complex coefficients, residual, parameters and source metadata to support inverse processing. A magnitude scalogram alone is not sufficient. The exact inversion algorithm and reconstruction error bounds are outside this reference; consult and validate the corresponding wavelet implementation.

## 3. HDF5 schema version 1

The helper `plugins/_hdf5.py` provides `save_signal(path, signal)` and `load_signal(path)`. It supports Signal1D and Signal2D, with dispatch based on the root `format` attribute. It uses a temporary file, flushes file data and replaces the destination. Existing destinations can be overwritten; retain original acquisition files separately.

### Signal1D layout

```text
/                              @format = waitsowi.signal1d
                               @format_version = 1
/signal1d                      @all Signal1D fields except valores
/signal1d/valores              float64 [N]
```

Here `@` denotes an HDF5 attribute, not a dataset. The metadata table in section 1 lists the group attributes; `inicio_eixo`, `unidade_eixo`, `fc_pb`, `fc_pa` and `ganho_amplificador` are optional when reading older files. Dates are stored as YYYY-MM-DD; string attributes use text encoding supported by h5py. Nonempty arrays are written with gzip level 4, shuffle and Fletcher32; empty arrays omit these options. The reader requires an eight-byte floating dataset of rank one and all current dataclass metadata attributes except the five optional attributes listed above. Missing axis attributes fall back to the class defaults; missing acquisition cutoff and gain attributes become IEEE NaN. Extra attributes are not used by the constructor.

**Backward compatibility:** schema version 1 is retained. Missing `fc_pb`, `fc_pa` or `ganho_amplificador` means unknown, represented by IEEE NaN in memory and in newly saved files. Existing values are preserved independently. Loading does not modify the source file. The same rules apply to Signal1D metadata nested in Signal2D. The metadata editor accepts `nan` only for these three fields and displays it as unknown; absent attributes remain absent until explicitly edited or the signal is exported. Required metadata and unsupported schema versions are still rejected. This compatibility applies to native Waitsowi schema-1 files, not arbitrary HDF5 layouts.

### Signal2D layout

```text
/                                  @format = waitsowi.signal2d
                                   @format_version = 1
/signal2d                          @b, @c, @versao, @metodo
/signal2d/valores                  complex128 [M,N]
/signal2d/frequencias              float64 [M]
/signal2d/escalas                  float64 [M]
/signal2d/residual                 complex128 [floor(N/2)+1]
/signal2d/origem                   @format = waitsowi.signal1d
                                   @format_version = 1
/signal2d/origem/signal1d          @all Signal1D metadata
/signal2d/origem/signal1d/valores   float64 [0]
```

The four main datasets use gzip level 4, shuffle and Fletcher32. The CWT calculation and HDF5 reader/writer share a 2 GiB limit (2,147,483,648 bytes) for the uncompressed complex128 coefficient matrix, including exactly 2 GiB. Auxiliary dataset kinds and shapes are checked, then converted by Signal2D; the origin contains metadata only. RAM preflight estimates additional allocations before reading/writing and allocation errors are localized. The matrix limit is not a total process memory limit; compressed file size does not determine memory needs. The schema is unchanged; earlier versions with the 512 MiB reader cap may reject larger files.

### Reading a file from Python

From `src/waitsowi`:

```python
from plugins._hdf5 import load_signal
from signal1d import Signal1D

s = load_signal('recording.h5')
if isinstance(s, Signal1D):
    print(s.numero_amostras, s.unidade)
    y = s.valores_calibrados
```

To inspect external HDF5 without importing the application:

```python
import h5py

with h5py.File('recording.h5', 'r') as f:
    print(dict(f.attrs))
    f.visititems(lambda name, obj: print(name, getattr(obj, 'shape', 'group')))
```

Complex HDF5 data may require special handling in non-Python readers. Prefer the application helper for native round trips. Arbitrary HDF5 files are not necessarily Waitsowi-compatible.

## 4. JSON workflow schema version 2

A workflow uses UTF-8 JSON with root fields `format`, `version`, `blocks` and `connections`. It stores configuration and graphical topology, not signal arrays or execution state.

Example structural fragment (complete valid empty graph):

```json
{
  "format": "waitsowi.diagram",
  "version": 2,
  "blocks": [],
  "connections": []
}
```

A block record contains `id` (nonempty string), `kind` (persistent plugin identifier), finite numeric `x` and `y`, `params` (string keys and finite numbers or strings), `inputs` (integer 0–20), and `has_output` (Boolean). For example, an inspected built-in unary block has this record:

```json
{
  "id": "mean-zero-1",
  "kind": "Média zero",
  "x": 100.0,
  "y": 120.0,
  "params": {},
  "inputs": 1,
  "has_output": true
}
```

A connection record contains `id`, `source`, `target`, zero-based integer `input_index`, and `c1`/`c2` (null or two finite numbers describing relative Bézier controls). Both endpoints must exist. The graph rejects duplicate identifiers within each collection, cycles, self-connections, invalid ports, multiple edges to one input and more than 20 blocks. The JSON reader also rejects duplicate object keys. Known plugins with matching port layouts require matching parameter keys and compatible value types.

The reader accepts versions 1 and 2. Version 1 port layouts are inferred using legacy definitions, the registry or incoming connection indices. Writers emit version 2. Missing plugins may become stubs; incompatible parameter records may be rejected. Loading a diagram does not execute it.

## 5. Reproducible research archives

Store the original HDF5 dataset, diagram JSON, exact Git revision and software version, dependency lockfile, configuration and any external paths/parameters. Retain calibration and acquisition metadata; distinguish raw and derived data. Record transformations, units and statistical conventions in the research protocol. The current schema supports uniform axes with configurable origin and unit, but does not automatically provide full provenance or arbitrary nonuniform coordinate axes. Validate round-trip equality, calibration, shapes and metadata before relying on archived results.

## 6. Source references and limitations

[Repository](https://github.com/tavares1955/waitsowi): `src/waitsowi/signal1d.py`, `signal2d.py`, `plugins/_hdf5.py`, `persistence.py`, `model.py`, and `module_api.py`. Regression tests cover simulated historical files, partial acquisition metadata, round trips, metadata editing and nested wavelet origins. A representative collection of actual historical files has not yet been tested. See [ARCHITECTURE.md](ARCHITECTURE.md) and [PLUGIN_API.md](PLUGIN_API.md).

## 8. Importing WFDB waveforms (0.4.0)

The Read WFDB source converts a local single-segment record to an independent
Signal1D per selected channel. WFDB header (.hea) and referenced waveform files
must remain together. The original record is read-only.

| WFDB field or operation | Signal1D mapping |
|---|---|
| ADC conversion (digital − baseline) / gain | Physical float64 values; identity slope and offset |
| Frame rate f, samples per frame m | intervalo = 1/(f × m); no frame averaging |
| First frame a | inicio_eixo = a/f seconds |
| Channel units | unidade (WFDB conventions for omitted metadata) |
| Positive ADC resolution, otherwise nominal encoding width | resolucao |
| Record and channel name | identificacao |
| Header date, or absent | data_aquisicao; 0001-01-01 denotes unknown for this importer |
| Unknown acquisition filter cutoffs and amplifier gain | NaN |
| Header path | campo1 |
| Record/channel, format, original ADC gain/baseline and resolution, base time/date, range and sampling info | campo2, JSON string |

WFDB's default gain of 200 ADU per physical unit and default unit mV may be
used by the library when omitted; they are conventions, not measurements.
Ranges with missing/nonfinite samples are rejected. Annotation and multi-segment
imports are not implemented. HDF5 schema 1 and diagram schema 2 are unchanged;
an imported Signal1D can be saved using the existing Save HDF5 module.

## 9. Temporal analysis outputs (0.4.1)

Event detection emits a normal Signal1D with original time origin, sample interval and count, calibrated 0/1 values and dimensionless unit 1. Each sample equal to 1 is an instantaneous event marker. Windowed statistics emits a uniformly sampled Signal1D, origin at the first full window center and interval equal to the rounded step. Only complete windows are included. Units depend on the selected statistic; undefined results are NaN. No new HDF5 or JSON schema is required. TemporalReport and PulseStats are display objects, not signals or persisted tables. Inter-event intervals are not represented on a fictitious uniform time axis.

## 10. Joined Signal1D output (0.4.2)

Join returns N = N1 + N2 float64 calibrated samples: first the calibrated values of input 1, then those of input 2. It retains the first signal's domain, units, interval and axis origin. The coordinate of the first sample from input 2 is `a.inicio_eixo + N1 * a.intervalo`; the original second origin is discarded. For temporal data the nominal duration is N × interval. Both inputs require the same domain, axis/value units and sample spacing (relative tolerance 1e-9). Calibration is reset to slope 1 and offset 0. Remaining acquisition and free metadata come from input 1; the result does not preserve separate acquisition records or clock gaps. Retain both sources for scientific provenance. The existing Signal1D HDF5 schema 1 and diagram schema 2 are unchanged; the JSON kind is Juntar with two inputs, one output and empty params.

## 11. Synthetic noise outputs (0.4.5)

All seven Noise sources return ordinary temporal Signal1D records with N = floor(sample rate × duration) float64 samples, zero axis origin, interval 1/fs, axis unit s, user-configured value unit and identity calibration. Synthetic acquisition cutoffs are unknown (NaN). Colored sources normalize the realized record to the requested RMS and remove DC. Impulse amplitude specifies the magnitude of one-sample events; baseline drift amplitude specifies the sinusoidal peak. JSON schema 2 preserves generator parameters, including the seed. HDF5 schema 1 stores the generated samples and normal metadata; it does not separately store the entire generating diagram or seed. Retain the JSON for provenance and use a fixed seed to regenerate random records.

## Sonification (0.5.3)

Sonificar consumes a calibrated Signal1D in the temporal domain with axis
unit s. Its transient mono PCM16 WAV is a playback representation only:
DC removal, Fourier resampling, peak normalization, volume and edge fades
are applied without mutating input data or its metadata. Playback duration
is approximately N * intervalo / velocidade_audio, limited to 600 s (10
minutes) before conversion to PCM16 at 44.1 kHz. The diagram records the
volume and speed parameters; neither HDF5 schema 1 nor diagram schema 2 is
changed. Audio normalization does not retain absolute physical amplitudes.

## Interactive Signal1D metadata edits (0.6.0)

The Editor Signal1D exposes every dataclass field other than `valores` and `intervalo` for editing, including the metadata `versao` (not the HDF5 root format version). Count, spacing and applicable temporal sample rate/Nyquist/duration are read-only; no sample vectors are exposed. Integers must be positive; dates accept YYYY-MM-DD or DD/MM/YYYY; numeric fields must be finite except NaN for unknown acquisition cutoffs and amplifier gain; cutoffs cannot be negative, and no cutoff swapping is performed. Changing slope or offset changes subsequent calibrated values, without changing raw samples. Changing domain or axis unit does not resample, convert axes or update numerical spacing; empty axis units are inferred as in the Signal1D constructor. Cancel does not change metadata and propagates input. A JSON diagram stores the editor block but no per-execution metadata changes. A downstream HDF5 writer can persist the modified signal with existing schema 1; no change to either data schema.
