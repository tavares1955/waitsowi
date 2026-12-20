# Waitsowi Plugin API

**Software version:** 0.6.0
**Status:** published release.

## 1. Location and discovery

Place a trusted Python module in `src/waitsowi/plugins/`. Files beginning with `_` are excluded from discovery and may hold shared helpers. Each discoverable file exports a concrete class named `Plugin`, derived from `module_api.ModuleBase`. No manual menu registration is needed. Imports follow the existing script-based layout (`from signal1d import Signal1D`, for example).

## 2. Class contract

| Attribute | Type | Meaning |
|---|---|---|
| `kind` | str | Unique, nonempty persistent identifier; never use the reserved `Nenhum processamento` |
| `category` | str | Library group; defaults to `Não classificados` |
| `hidden_from_catalog` | bool | Optional compatibility flag; true hides insertion menus but retains registry and persistence |
| `keywords` | tuple[str, ...] | Optional search aliases |
| `inputs` | int | Number of inputs, from 0 to 20; default 1 |
| `has_output` | bool | Whether the block has an output; default True |
| `defaults` | dict[str, int \| float \| str] | Default configuration; default empty dict |

Use `ClassVar` for class metadata. Boolean values, lists, nested dictionaries and non-finite floating-point defaults are not accepted by the current registry. The plugin constructor receives the block's parameter dictionary and stores it as `self.params`. Do not change shared class defaults during execution.

`module_api.py` defines these type aliases:

| Alias | Meaning |
|---|---|
| `Signal` | Signal1D or Signal2D |
| `Value` | int, float or str |
| `Params` | dictionary with string keys and Value values |
| `Dialog` | callable receiving title and Params, returning Params or None |
| `DisplayData` | Signal, PulseStats or TemporalReport |
| `Viewer` | callable receiving DisplayData and returning None |
| `MetadataEditor` | callable receiving editable and read-only string dictionaries, returning edited dictionary or None |

## 3. Execution and configuration

The abstract execution method is:

```python
def funcao_executiva(self, entrada: Signal | None = None,
                     *outras: Signal,
                     viewer: Viewer | None = None) -> Signal | None:
    ...
```

Sources declare zero inputs; they generate data when explicitly executed. A unary processor receives its input in `entrada`; a multi-input processor receives later ports in `outras`, in input-index order. Return a signal to propagate data through the output. Returning None produces no downstream data. A sink can display data via the optional viewer callback or write a file; declare no output if it should terminate the branch.

The inherited `config(dialog)` calls the dialog using a copy of the parameters. Cancellation returns False; acceptance updates the dictionary and returns True. Override this method for specialized configuration or validation, preserving its Boolean return contract. Validate parameters again at execution time because they can originate from saved diagrams.

## 4. Worked example: calibrated offset plugin

The following proposed new plugin adds a constant to calibrated values. It is a documentation example, not an existing built-in or a runtime-tested addition. Save as `plugins/example_calibrated_offset.py`.

```python
from dataclasses import replace
from typing import ClassVar
import math

from i18n import LocalizedError
from module_api import ModuleBase, Params, Signal, Viewer, samples
from signal1d import Signal1D


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Deslocamento calibrado (exemplo)'
    category: ClassVar[str] = 'Pré-processamento'
    keywords: ClassVar[tuple[str, ...]] = ('offset', 'calibration')
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = True
    defaults: ClassVar[Params] = {'delta': 0.0}

    def funcao_executiva(
        self, entrada: Signal | None = None,
        *outras: Signal, viewer: Viewer | None = None,
    ) -> Signal1D:
        if not isinstance(entrada, Signal1D):
            raise LocalizedError('Sinal de entrada ausente ou vazio.')
        delta = float(self.params['delta'])
        if not math.isfinite(delta):
            raise LocalizedError('Deslocamento deve ser finito.')
        values = samples(entrada) + delta
        return replace(entrada, valores=values,
                       inclinacao=1.0, offset=0.0)
```

Add the new kind, parameter label and error to the existing translation mechanism in `i18n.py`. Suggested English text: `Calibrated offset (example)`, `Offset increment`, `Offset must be finite`. Inspect existing entries before adding translations; no dictionary layout is prescribed here.

The example deliberately resets calibration after computing calibrated values. Otherwise, a downstream call to `valores_calibrados` could apply the original calibration a second time. The output unit and axis remain unchanged.

## 5. Numerical helpers and data contracts

`module_api.samples(entrada, temporal=False)` requires a nonempty Signal1D and returns calibrated samples. Setting `temporal=True` also requires `dominio == 'tempo'`. It does not by itself guarantee finite sample values.

`second_samples(entrada, outras)` expects exactly one additional Signal1D with matching length, unit, domain and spacing (relative tolerance 1e-9, absolute tolerance zero). It returns its calibrated values. Validate the first signal before calling it. This helper does not compare `inicio_eixo` or `unidade_eixo`; algorithms requiring aligned coordinates must validate them explicitly. Equal sampling intervals do not establish experimental synchronization.

Use `dataclasses.replace` to preserve relevant metadata when producing derived data. Never modify shared arrays in place. Signal2D arrays can be read-only. When changing domain, spacing or physical units, explicitly update `dominio`, `intervalo`, `inicio_eixo`, `unidade_eixo` and `unidade` as appropriate. In particular, `replace` retains nonempty axis units, so changing the domain alone does not infer a new unit. Preserve acquisition metadata (`fc_pa`, `fc_pb`, `ganho_amplificador`); digital processing does not change the historical acquisition conditions. Document the mathematical convention. See [DATA_FORMAT.md](DATA_FORMAT.md).

## 6. Visualization and errors

A viewer receives Signal1D, Signal2D, PulseStats or TemporalReport. PulseStats and TemporalReport are display data, not supported signal types for propagation. Check that `viewer` is available before calling it. The graph supplies a wrapper that also selects the visualization mode from the block's `modo` parameter, with `grafico` as fallback.

Use `LocalizedError` for meaningful user-facing failures. Do not silently return plausible-looking numerical results after invalid inputs. Document any intentional None return. Computationally expensive algorithms execute synchronously in the graph; avoid assuming background execution or thread-safe UI access.

## 7. Compatibility and security

Acquisition metadata (`fc_pb`, `fc_pa`, `ganho_amplificador`) may be NaN when reading historical HDF5 files. Preserve unknown values in derived signals unless a documented operation supplies actual acquisition information. Do not use these metadata as implicit numerical processing parameters.

Plugin identity is `kind`, not the translated label. Saved diagrams also contain the port layout and parameter values. Keep names and parameter keys stable. Changes to port definitions or parameter schemas can cause stubs or rejected diagrams. Add migrations when deliberately changing the contract.

Local plugins are executable Python and are not sandboxed. Review source code before installation. Avoid importing code specified by untrusted workflow parameters.

## 8. Example validation

After creating the example module, run from the source directory:

```bash
cd src/waitsowi
uv run python - <<'PY'
import numpy as np
from signal1d import Signal1D
from plugins.example_calibrated_offset import Plugin

s = Signal1D(valores=np.array([1., 2., 3.]),
             inclinacao=2., offset=1.)
p = Plugin({'delta': 4.})
r = p.funcao_executiva(s)
np.testing.assert_allclose(r.valores_calibrados, [7., 9., 11.])
np.testing.assert_allclose(s.valores, [1., 2., 3.])
assert r.intervalo == s.intervalo
assert r.unidade == s.unidade
PY
```

This is an example test for the proposed plugin, not part of the built-in suite. From the repository root, run the existing mandatory regression suite with `uv run --locked python scripts/testes_cientificos.py`. The runner fails if no tests are discovered or a test fails. Also verify discovery, both interface languages, canceling configuration, invalid inputs, fan-out, saved workflow reopening and numerical accuracy. For scientific algorithms provide references, units, normalization, boundary conditions and reproducible fixtures.

## 9. Source references

[Repository](https://github.com/tavares1955/waitsowi): `src/waitsowi/module_api.py`, `modules.py`, `model.py`, `plugins/media_zero.py`, `persistence.py`, and README. See [ARCHITECTURE.md](ARCHITECTURE.md). This reference does not certify each existing plugin's numerical correctness.

## Contextual help

A plugin may optionally declare `HELP_ID = 'modulos/my_plugin'`. Otherwise the
help system derives its identifier from the plugin filename (without `.py`).
Add matching UTF-8 Markdown pages to `src/waitsowi/help_docs/pt/` and `en/`.
Use the same identifier and the four section headings of an existing module.
The offline viewer supports headings, paragraphs and lists; inline links are
shown as labels, and navigation is through the topic list. The same Markdown
files have clickable links when rendered by GitHub. Run
`python scripts/verifica_documentacao.py` before submitting changes.

## Built-in examples in 0.3.0

`Ganho` (`plugins/ganho.py`) multiplies calibrated samples by `ganho` (default 2.0), resets calibration to identity and preserves the axis and acquisition metadata. `Energia Acumulada` integrates squared calibrated temporal samples using the trapezoidal rule, starts at zero at the first sample, preserves the axis, and changes the value unit to the squared input unit times seconds. Neither plugin changes acquisition filter metadata. Both have bilingual help and regression tests.

## WFDB source example (0.4.0)

`plugins/le_wfdb.py` defines kind `Lê WFDB` (English: Read WFDB), category
`Entrada e saída`, zero inputs and one output. Defaults are
`{'arquivo': '', 'canal': 0, 'quadro_inicial': 0, 'quadro_final': 0}`.
Frame indices are zero-based, the end is exclusive and 0 means through EOF.
The plugin uses `wfdb.rdheader` and `wfdb.rdrecord` with physical values and
expanded frames, and returns a fully calibrated temporal Signal1D.
The core contract is unchanged. The GUI's existing file dialog has a .hea
filter; errors use LocalizedError and both help pages are discovered automatically.
See DATA_FORMAT.md for the mapping and limitations, and test_le_wfdb.py for
independent binary fixtures, graph execution and HDF5 export tests.

## Temporal reports and events (0.4.1)

TemporalReport(title, rows, unit, intervals, note) is a GUI-independent dataclass; rows map stable translation keys to int, float or None. Optional intervals contain millisecond values for histogram rendering. A table sink declares has_output=False and invokes viewer(report). For event pipelines return the standard Signal1D mask (unit 1, binary calibrated values, original axis), not a new irregular signal type. Port 1 of Event statistics is the original signal and port 2 is the mask. Existing PulseStats and its identifier remain unchanged.

## Concatenating compatible signals (0.4.2)

`plugins/juntar.py` exposes `kind = 'Juntar'`, `inputs = 2`, `has_output = True`, `defaults = {}` and category `Pré-processamento`. Calling `Plugin({}).funcao_executiva(a, b)` returns a new Signal1D. Unlike `second_samples` for elementwise arithmetic, Join permits different sample counts. Both inputs must be nonempty Signal1D instances with matching domain, value unit, axis unit and positive finite spacing (relative tolerance 1e-9, zero absolute tolerance); the first axis origin must be finite. Each input is calibrated separately, concatenated in port order, and stored with identity calibration. The first input supplies the remaining metadata. Existing NaN samples are retained. Errors use LocalizedError and bilingual messages. There is no change to the general plugin API.

## Noise sources (0.4.5)

The seven plugins expose zero inputs and one temporal Signal1D output. They inherit `NoiseSource` from the private `plugins/_noise.py` helper and validate settings both at configuration and execution. All have sample rate, duration and `unidade_ruido` (physical unit). Colored sources additionally use `rms_ruido` and `semente_ruido` (-1 for fresh entropy or 0..4294967295 for seeded NumPy RNG). Impulse noise uses `amplitude_impulso`, `probabilidade_impulso` and the same seed field. Baseline drift uses `amplitude_deriva`, `frequencia_deriva` and `taxa_deriva` (unit/s). Output has identity calibration, origin zero, temporal domain and unknown acquisition filter cutoffs. Serialized identifiers are Portuguese and remain stable independently of display language.

## Sonify sink (0.5.3)

The stable kind is Sonificar (English: Sonify), category Entrada e saída.
It accepts one temporal Signal1D, inputs=1, has_output=False, returns None
and does not invoke the viewer. Defaults: volume_audio=0.2 and
velocidade_audio=1.0. The helper plugins/_audio.py validates both settings
and audio input; the GUI validates settings before saving configuration,
and polls the single playback manager for asynchronous errors and completion.
No audio device is opened at plugin import/discovery time. The helper rejects
output durations above 600 s (nominal Signal1D duration divided by playback
speed). Preparation remains synchronous; playback is asynchronous.

## Wavelet memory management (0.5.4)

Wavelet CWT, inverse, wavelet power and Signal2D HDF5 use the internal shared coefficient cap of 2 GiB (N x scales x 16 bytes). The viewer estimates its reduced-grid and row workspace. Before large allocations, `plugins/_memory.py` checks estimated additional memory against OS availability when known. Its `allocation_guard` converts MemoryError to LocalizedError; do not assume that a successful estimate guarantees allocation. The LocalizedError constructor now accepts optional keyword values for delayed translation of formatted diagnostics. Existing single-key usage remains unchanged. Signal2D coefficients remain complex128 and the graph must continue sharing them read-only rather than creating full copies.

## Interactive runtime metadata context (0.6.0)

The optional `MetadataEditor` callback accepts two dictionaries of strings (editable fields, read-only fields); it returns a complete dictionary of revised editable fields or None for cancel. `Graph.execute(source_id, viewer, metadata_editor=callback)` passes it to `Block.funcao_executiva` and the new overridable `ModuleBase.execute_with_context` hook. Its inherited implementation calls the unchanged legacy `funcao_executiva(..., viewer=viewer)`. Ordinary plugins require no changes. The built-in Editor Signal1D overrides the hook and exposes the optional callback to its execution method directly; without it, a localized error is raised. Its stable kind is Editor Signal1D, English display Signal1D Editor, category Pré-processamento, one input and one output, defaults empty. It accepts Signal1D only, including empty signals. Cancel returns the unchanged input. Valid updates produce a separate Signal1D with unchanged raw values and spacing; fields are validated before output. No GUI dependency is imported by plugin discovery.
