"""Dois diálogos modais; nenhuma alteração é efetivada até Salvar."""
from __future__ import annotations
import customtkinter as ctk
from i18n import tr, LocalizedError
from module_api import Params
from plugins.janelamento import (Plugin, JANELAS, ESPECIFICOS, NORMALIZACOES,
                                 PERIODICIDADE, valida_parametros)


def configura_janelamento(parent: ctk.CTk, params: Params) -> Params | None:
    p = Plugin.defaults | params
    escolha: str | None = None
    d = ctk.CTkToplevel(parent)
    d.title(tr('Escolher janela'))
    d.transient(parent)
    d.resizable(False, False)
    nomes = {tr(label): key for key, label in JANELAS.items()}
    ctk.CTkLabel(d, text=tr('Tipo de janela')).pack(padx=20, pady=(18, 6))
    menu = ctk.CTkOptionMenu(d, values=list(nomes), width=260)
    menu.set(tr(JANELAS.get(str(p['tipo_janela']), 'Hann')))
    menu.pack(padx=20, pady=8)
    def avancar() -> None:
        nonlocal escolha
        escolha = nomes[menu.get()]
        d.destroy()
    b = ctk.CTkFrame(d, fg_color='transparent'); b.pack(pady=14)
    ctk.CTkButton(b, text=tr('Avançar'), command=avancar).pack(side='left', padx=5)
    ctk.CTkButton(b, text=tr('Cancelar'), command=d.destroy).pack(side='left', padx=5)
    d.bind('<Escape>', lambda _: d.destroy())
    d.wait_visibility(); d.grab_set(); parent.wait_window(d)
    if escolha is None:
        return None
    p['tipo_janela'] = escolha
    result: Params | None = None
    d2 = ctk.CTkToplevel(parent)
    d2.title(tr('Configurar janela') + ' — ' + tr(JANELAS[escolha]))
    d2.transient(parent); d2.resizable(False, False)
    entries: dict[str, ctk.CTkEntry] = {}
    key = ESPECIFICOS.get(escolha)
    labels = {'beta': 'Beta (0–100)', 'alpha': 'Alpha (0–1)',
              'sigma_relativo': 'Sigma relativo ao comprimento (0–1]',
              'atenuacao_db': 'Atenuação (45–300 dB)', 'nw': 'NW (produto tempo-largura de banda)'}
    row = 0
    if key is not None:
        ctk.CTkLabel(d2, text=tr(labels[key])).grid(row=row, column=0, padx=12, pady=10)
        entry = ctk.CTkEntry(d2, width=210); entry.insert(0, str(p[key])); entry.grid(row=row, column=1, padx=12)
        entries[key] = entry; row += 1
    else:
        ctk.CTkLabel(d2, text=tr('Esta janela não possui parâmetros específicos.')).grid(row=row, column=0, columnspan=2, padx=12, pady=10)
        row += 1
    normas = {tr(v): k for k,v in NORMALIZACOES.items()}
    periodos = {tr(v): k for k,v in PERIODICIDADE.items()}
    ctk.CTkLabel(d2, text=tr('Normalização')).grid(row=row, column=0, padx=12, pady=8)
    norm = ctk.CTkOptionMenu(d2, values=list(normas), width=220)
    norm.set(tr(NORMALIZACOES.get(str(p['normalizacao']), 'Nenhuma'))); norm.grid(row=row, column=1, padx=12); row += 1
    ctk.CTkLabel(d2, text=tr('Simetria da janela')).grid(row=row, column=0, padx=12, pady=8)
    periodo = ctk.CTkOptionMenu(d2, values=list(periodos), width=220)
    periodo.set(tr(PERIODICIDADE.get(int(p['periodica']), 'Periódica (FFT)'))); periodo.grid(row=row, column=1, padx=12); row += 1
    erro = ctk.CTkLabel(d2, text='', text_color='orange', wraplength=450)
    erro.grid(row=row, column=0, columnspan=2, padx=10); row += 1
    def salvar() -> None:
        nonlocal result
        novo = p.copy()
        try:
            for k, entry in entries.items():
                novo[k] = float(entry.get())
            novo['normalizacao'] = normas[norm.get()]
            novo['periodica'] = periodos[periodo.get()]
            valida_parametros(novo)
        except LocalizedError as exc:
            erro.configure(text=str(exc)); return
        except ValueError:
            erro.configure(text=tr('Parâmetro inválido.')); return
        result = novo
        d2.destroy()
    ctk.CTkButton(d2, text=tr('Salvar'), command=salvar).grid(row=row, column=0, padx=12, pady=14)
    ctk.CTkButton(d2, text=tr('Cancelar'), command=d2.destroy).grid(row=row, column=1, padx=12, pady=14)
    d2.bind('<Escape>', lambda _: d2.destroy())
    d2.wait_visibility(); d2.grab_set(); parent.wait_window(d2)
    return result
