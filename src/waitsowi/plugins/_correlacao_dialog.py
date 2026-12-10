from typing import Any
import math
import customtkinter as ctk
from i18n import tr
from module_api import Params
from plugins._correlacao import METODOS

def configura_correlacao(parent: Any, kind: str, params: Params) -> Params | None:
    dialog = ctk.CTkToplevel(parent)
    dialog.title(tr(kind)); dialog.transient(parent)
    result: Params | None = None
    pt = {'bruta':'Bruta', 'normalizada_global':'Normalização global', 'normalizada_local':'Normalização local', 'pearson_local':'Pearson local'}
    labels = {tr(pt[m]):m for m in METODOS}
    metodo = ctk.CTkOptionMenu(dialog,values=list(labels))
    metodo.set(tr(pt.get(str(params['metodo']), 'Normalização global')))
    ctk.CTkLabel(dialog,text=tr('Método de correlação')).grid(row=0,column=0,padx=12,pady=8)
    metodo.grid(row=0,column=1,padx=12,pady=8)
    entries = {}; checks = {}
    for row,(key,value) in enumerate(params.items(),1):
        if key=='metodo': continue
        if key in ('remover_media','lags_positivos'):
            w=ctk.CTkCheckBox(dialog,text=tr({'remover_media':'Remover média', 'lags_positivos':'Somente lags não negativos', 'lag_maximo':'Lag máximo (s; 0 = todos)', 'sobreposicao_minima':'Sobreposição mínima (métodos locais)'}.get(key,key))); w.grid(row=row,column=0,columnspan=2,padx=12,pady=8,sticky='w')
            if value: w.select()
            checks[key]=w
        else:
            ctk.CTkLabel(dialog,text=tr({'remover_media':'Remover média', 'lags_positivos':'Somente lags não negativos', 'lag_maximo':'Lag máximo (s; 0 = todos)', 'sobreposicao_minima':'Sobreposição mínima (métodos locais)'}.get(key,key))).grid(row=row,column=0,padx=12,pady=8)
            w=ctk.CTkEntry(dialog); w.insert(0,str(value)); w.grid(row=row,column=1,padx=12,pady=8); entries[key]=w
    error=ctk.CTkLabel(dialog,text='',text_color='orange'); error.grid(row=len(params)+1,column=0,columnspan=2)
    def save() -> None:
        nonlocal result
        try:
            v: Params = {'metodo':labels[metodo.get()], **{k:int(w.get()) for k,w in checks.items()}, **{k:type(params[k])(w.get()) for k,w in entries.items()}}
            if not math.isfinite(float(v['lag_maximo'])) or v['lag_maximo']<0 or v['sobreposicao_minima']<1: raise ValueError()
        except (ValueError,KeyError):
            error.configure(text=tr('Parâmetro de correlação inválido.')); return
        result=v; dialog.destroy()
    ctk.CTkButton(dialog,text=tr('Salvar'),command=save).grid(row=len(params)+2,column=0,padx=12,pady=10)
    ctk.CTkButton(dialog,text=tr('Cancelar'),command=dialog.destroy).grid(row=len(params)+2,column=1,padx=12,pady=10)
    dialog.wait_visibility(); dialog.grab_set(); parent.wait_window(dialog)
    return result
