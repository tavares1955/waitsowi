"""Metadata-only editor for Signal1D; numerical samples never enter the form."""
from dataclasses import replace
from datetime import date, datetime
import math
from collections.abc import Mapping

from signal1d import Signal1D
from i18n import LocalizedError, tr

# Every stored Signal1D field except the sample vector and uniform spacing.
EDITABLE = {
    'versao': 'Versão dos metadados Signal1D',
    'dominio': 'Domínio do sinal (código)',
    'resolucao': 'Resolução do conversor A/D (bits)',
    'fc_pb': 'Corte passa-baixas (Hz)',
    'fc_pa': 'Corte passa-altas (Hz)',
    'inicio_eixo': 'Origem do eixo',
    'unidade_eixo': 'Unidade do eixo',
    'inclinacao': 'Inclinação da calibração',
    'offset': 'Offset da calibração',
    'unidade': 'Unidade física do sinal',
    'ganho_amplificador': 'Ganho do amplificador',
    'data_aquisicao': 'Data de aquisição (AAAA-MM-DD)',
    'local_aquisicao': 'Local de aquisição',
    'identificacao': 'Identificação',
    'pesquisador': 'Pesquisador',
    'campo1': 'Campo livre 1',
    'campo2': 'Campo livre 2',
    'campo3': 'Campo livre 3',
}
READONLY = {
    'numero_amostras': 'Quantidade de valores',
    'intervalo': 'Intervalo entre amostras (unidade do eixo)',
    'frequencia_amostragem': 'Taxa de amostragem (Hz; eixo temporal em s)',
    'frequencia_nyquist': 'Frequência de Nyquist (Hz; eixo temporal em s)',
    'duracao': 'Duração nominal (s; eixo temporal em s)',
}
UNKNOWN = frozenset(('fc_pb', 'fc_pa', 'ganho_amplificador'))
TEXT_FIELDS = frozenset(k for k in EDITABLE if k not in (
    'versao', 'resolucao', 'fc_pb', 'fc_pa', 'inicio_eixo', 'inclinacao',
    'offset', 'ganho_amplificador', 'data_aquisicao'))


def snapshots(signal: Signal1D) -> tuple[dict[str, str], dict[str, str]]:
    if not isinstance(signal, Signal1D):
        raise LocalizedError('Editor Signal1D exige uma entrada Signal1D.')
    values = {key: str(getattr(signal, key)) for key in EDITABLE}
    readonly = {
        'numero_amostras': str(signal.numero_amostras),
        'intervalo': str(signal.intervalo),
    }
    seconds = signal.dominio == 'tempo' and signal.unidade_eixo == 's'
    for field in ('frequencia_amostragem', 'frequencia_nyquist', 'duracao'):
        readonly[field] = str(getattr(signal, field)) if seconds else tr('Não se aplica')
    return values, readonly


def parse_metadata(values: Mapping[str, str]) -> dict[str, str | int | float | date]:
    """Validate a complete form; never accept sample or interval changes."""
    if set(values) != set(EDITABLE):
        raise LocalizedError('Campos de metadados inválidos ou não editáveis.')
    result: dict[str, str | int | float | date] = {}
    for key, label in EDITABLE.items():
        text = values[key]
        try:
            if not isinstance(text, str) or '\x00' in text:
                raise ValueError
            if key in TEXT_FIELDS:
                value = text
            elif key in ('versao', 'resolucao'):
                value = int(text)
                if not 0 < value <= 2**63-1:
                    raise ValueError
            elif key == 'data_aquisicao':
                for fmt in ('%Y-%m-%d', '%d/%m/%Y'):
                    try:
                        value = datetime.strptime(text.strip(), fmt).date()
                        break
                    except ValueError:
                        continue
                else:
                    raise ValueError
            else:
                value = float(text.strip().replace(',', '.'))
                if not math.isfinite(value) and not (key in UNKNOWN and math.isnan(value)):
                    raise ValueError
                if key in ('fc_pb', 'fc_pa') and value < 0:
                    raise ValueError
            result[key] = value
        except (ValueError, OverflowError):
            # Label is translated when the error is created; no file is modified.
            raise LocalizedError('Valor inválido no campo: {field}.', field=tr(label)) from None
    return result


def apply_metadata(signal: Signal1D, values: Mapping[str, str]) -> Signal1D:
    if not isinstance(signal, Signal1D):
        raise LocalizedError('Editor Signal1D exige uma entrada Signal1D.')
    changes = parse_metadata(values)
    # No calibration is applied to raw values; downstream calibrated values
    # will reflect new slope/offset. Copy so the resulting Signal1D is independent.
    return replace(signal, valores=signal.valores.copy(), **changes)
