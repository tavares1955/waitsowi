"""Read a local WFDB waveform as a single calibrated Signal1D."""
from datetime import date
import json
import logging
from pathlib import Path
from typing import ClassVar

import numpy as np
import wfdb

from i18n import LocalizedError
from module_api import ModuleBase, Params, Signal, Viewer
from signal1d import Signal1D

# Nominal storage width, used only when the header has no positive ADC resolution.
FORMAT_BITS = {'8': 8, '16': 16, '24': 24, '32': 32, '61': 16,
               '80': 8, '160': 16, '212': 12, '310': 10, '311': 10,
               '508': 8, '516': 16, '524': 24}


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Lê WFDB'
    category: ClassVar[str] = 'Entrada e saída'
    keywords: ClassVar[tuple[str, ...]] = ('physionet', 'ecg', 'eeg', 'emg', 'eletrocardiograma', 'waveform')
    inputs: ClassVar[int] = 0
    has_output: ClassVar[bool] = True
    defaults: ClassVar[Params] = {
        'arquivo': '', 'canal': 0, 'quadro_inicial': 0, 'quadro_final': 0,
    }

    def funcao_executiva(self, entrada: Signal | None = None,
                         *outras: Signal, viewer: Viewer | None = None) -> Signal1D:
        p = self.params
        raw_path = str(p['arquivo']).strip()
        if not raw_path:
            raise LocalizedError('Configure o arquivo de cabeçalho WFDB (.hea).')
        try:
            header_path = Path(raw_path).expanduser()
            if header_path.suffix != '.hea':
                header_path = Path(str(header_path) + '.hea')
            header_path = header_path.absolute()
            if not header_path.is_file():
                raise LocalizedError('Cabeçalho WFDB não encontrado.')
            # rdheader/rdrecord expect the record path WITHOUT the .hea suffix.
            record_path = str(header_path.with_suffix(''))
            header = wfdb.rdheader(record_path)
        except LocalizedError:
            raise
        except Exception as exc:
            logging.warning('WFDB header: %s', exc)
            raise LocalizedError('Não foi possível ler o cabeçalho WFDB.') from exc

        if not isinstance(header, wfdb.Record):
            raise LocalizedError('Registros WFDB multissegmento não são suportados nesta versão.')
        channel, start, end = (p[k] for k in ('canal', 'quadro_inicial', 'quadro_final'))
        if type(channel) is not int or not 0 <= channel < header.n_sig:
            raise LocalizedError('Canal inválido.')
        if (type(start) is not int or type(end) is not int or start < 0 or end < 0
                or (end != 0 and end <= start)
                or (header.sig_len is not None and
                    (start >= header.sig_len or end > header.sig_len))):
            raise LocalizedError('Intervalo de quadros WFDB inválido.')
        try:
            # Read only local files associated with the selected signal group.
            # Avoid passing remote URLs or external paths from the header to WFDB.
            filename = header.file_name[channel]
            directory = header_path.parent.resolve()
            data_path = (directory / filename).resolve()
            if (Path(filename).is_absolute() or not data_path.is_relative_to(directory)
                    or not data_path.is_file()):
                raise LocalizedError('Arquivo de amostras WFDB ausente ou fora da pasta do registro.')
            fs = float(header.fs)
            spf = int(header.samps_per_frame[channel])
            if not np.isfinite(fs) or fs <= 0 or spf <= 0 or not np.isfinite(fs * spf):
                raise LocalizedError('Amostragem ou duração inválida.')
            # Expanded data preserves every acquired sample (no frame averaging).
            record = wfdb.rdrecord(record_path, channels=[channel], sampfrom=start,
                                   sampto=end or None, physical=True, smooth_frames=False,
                                   ignore_skew=False, return_res=64)
            values = np.asarray(record.e_p_signal[0], dtype=np.float64)
            if (values.ndim != 1 or not values.size
                    or values.size != record.sig_len * spf
                    or (end and record.sig_len != end - start)
                    or (not end and header.sig_len is not None and record.sig_len != header.sig_len - start)):
                raise LocalizedError('Dados WFDB vazios ou incompletos.')
            if not np.all(np.isfinite(values)):
                raise LocalizedError('O trecho WFDB contém amostras ausentes ou não finitas.')
            fmt = str(header.fmt[channel])
            adc_res = int(header.adc_res[channel] or 0)
            bits = adc_res if adc_res > 0 else FORMAT_BITS[fmt]
            name = header.sig_name[channel] or str(channel)
            base_date = header.base_date
            base_time = header.base_time
            metadata = {
                'record': header.record_name, 'channel': channel, 'signal_name': name,
                'format': fmt, 'frame_rate_hz': fs, 'samples_per_frame': spf,
                'start_frame': start, 'stop_frame_exclusive': start + record.sig_len,
                'adc_gain': float(header.adc_gain[channel]), 'baseline': int(header.baseline[channel]),
                'adc_resolution_bits': adc_res if adc_res > 0 else None,
                'base_date': base_date.isoformat() if base_date else None,
                'base_time': base_time.isoformat() if base_time else None,
            }
            return Signal1D(
                valores=values, intervalo=1 / (fs * spf), inicio_eixo=start / fs,
                unidade=str(header.units[channel] or 'mV'), unidade_eixo='s',
                resolucao=bits, inclinacao=1.0, offset=0.0,
                fc_pb=float('nan'), fc_pa=float('nan'), ganho_amplificador=float('nan'),
                data_aquisicao=base_date or date.min,
                identificacao=f'{header.record_name}: {name}',
                campo1=str(header_path), campo2=json.dumps(metadata, ensure_ascii=False),
            )
        except LocalizedError:
            raise
        except Exception as exc:
            logging.warning('WFDB record: %s', exc)
            raise LocalizedError('Não foi possível ler os dados WFDB. Confira os arquivos e o intervalo.') from exc
