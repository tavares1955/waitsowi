"""Diálogo bilingue de configuração dos estimadores PSD."""
from __future__ import annotations
import customtkinter as ctk
from i18n import tr, LocalizedError
from module_api import Params
from plugins._psd import WINDOWS, DETREND, AVERAGE, validate


def configure_psd(parent: ctk.CTk, kind: str, params: Params) -> Params | None:
    d = ctk.CTkToplevel(parent)
    d.title(tr(kind)); d.transient(parent); d.resizable(False, False)
    choices = {'tipo_janela': WINDOWS, 'detrend_psd': DETREND, 'media_psd': AVERAGE}
    labels = {'tipo_janela': 'Tipo de janela', 'detrend_psd': 'Remoção de tendência',
              'nfft_psd': 'Pontos FFT (0 = automático)', 'duracao_segmento': 'Duração do segmento (s)',
              'sobreposicao_psd': 'Sobreposição (%)', 'media_psd': 'Método de média'}
    widgets: dict[str, ctk.CTkEntry | ctk.CTkOptionMenu] = {}
    reverse: dict[str, dict[str, str]] = {}
    result: Params | None = None
    for row, (key, value) in enumerate(params.items()):
        ctk.CTkLabel(d, text=tr(labels.get(key, key))).grid(row=row, column=0, padx=12, pady=7, sticky='w')
        if key in choices:
            options = choices[key]
            reverse[key] = {tr(label): code for code, label in options.items()}
            widget = ctk.CTkOptionMenu(d, values=list(reverse[key]), width=230)
            widget.set(tr(options.get(str(value), str(value))))
        else:
            widget = ctk.CTkEntry(d, width=230); widget.insert(0, str(value))
        widget.grid(row=row, column=1, padx=12, pady=7)
        widgets[key] = widget
    row = len(params)
    error = ctk.CTkLabel(d, text='', text_color='orange', wraplength=460)
    error.grid(row=row, column=0, columnspan=2, padx=12)
    def save() -> None:
        nonlocal result
        try:
            values: Params = {k: reverse[k][widgets[k].get()] if k in reverse else type(v)(widgets[k].get()) for k,v in params.items()}
            validate(values, kind == 'PSD Welch')
        except (ValueError, KeyError) as exc:
            error.configure(text=str(exc) if isinstance(exc, LocalizedError) else tr('Parâmetro inválido.')); return
        result = values; d.destroy()
    ctk.CTkButton(d, text=tr('Salvar'), command=save).grid(row=row+1,column=0,padx=12,pady=12)
    ctk.CTkButton(d, text=tr('Cancelar'), command=d.destroy).grid(row=row+1,column=1,padx=12,pady=12)
    d.bind('<Escape>', lambda _: d.destroy())
    d.wait_visibility(); d.grab_set(); parent.wait_window(d)
    return result
