"""Modal metadata form. The GUI receives only strings, never sample arrays."""
from __future__ import annotations
import customtkinter as ctk
from i18n import LocalizedError, tr
from plugins._signal1d_editor import EDITABLE, READONLY, parse_metadata


def edit_metadata(parent, editable: dict[str, str],
                  readonly: dict[str, str]) -> dict[str, str] | None:
    dialog = ctk.CTkToplevel(parent)
    dialog.title(tr('Editor Signal1D'))
    dialog.transient(parent)
    width = min(780, max(440, parent.winfo_screenwidth()-80))
    height = min(760, max(410, parent.winfo_screenheight()-100))
    dialog.geometry(f'{width}x{height}')
    dialog.minsize(min(500,width), min(400,height))
    dialog.grid_columnconfigure(0, weight=1)
    dialog.grid_rowconfigure(1, weight=1)
    result = None

    ctk.CTkLabel(dialog, text=tr('Edite somente os metadados. Alterar domínio, unidade ou calibração não converte as amostras.'),
                 wraplength=max(300,width-60), justify='left').grid(
                     row=0, column=0, sticky='ew', padx=16, pady=(12,8))
    form = ctk.CTkScrollableFrame(dialog)
    form.grid(row=1,column=0,padx=12,pady=4,sticky='nsew')
    form.grid_columnconfigure(1, weight=1)

    def section(row, title):
        ctk.CTkLabel(form, text=tr(title), font=ctk.CTkFont(weight='bold')).grid(
            row=row,column=0,columnspan=2,sticky='w',padx=6,pady=(8,4))

    section(0, 'Somente leitura')
    row = 1
    for key, label in READONLY.items():
        ctk.CTkLabel(form, text=tr(label), wraplength=280, justify='left').grid(
            row=row,column=0,padx=6,pady=4,sticky='w')
        field = ctk.CTkEntry(form)
        field.insert(0, readonly[key]); field.configure(state='disabled')
        field.grid(row=row,column=1,padx=6,pady=4,sticky='ew')
        row += 1
    section(row, 'Metadados editáveis')
    row += 1
    widgets = {}
    multiline = {'local_aquisicao','identificacao','pesquisador','campo1','campo2','campo3'}
    for key, label in EDITABLE.items():
        ctk.CTkLabel(form, text=tr(label), wraplength=280, justify='left').grid(
            row=row,column=0,padx=6,pady=4,sticky='w')
        if key in multiline:
            field = ctk.CTkTextbox(form,height=65,wrap='word')
            field.insert('1.0',editable[key])
        else:
            field = ctk.CTkEntry(form)
            field.insert(0,editable[key])
        field.grid(row=row,column=1,padx=6,pady=4,sticky='ew')
        widgets[key] = field
        row += 1

    error = ctk.CTkLabel(dialog,text='',text_color='orange',wraplength=max(300,width-60))
    error.grid(row=2,column=0,padx=12,sticky='ew')
    footer = ctk.CTkFrame(dialog,fg_color='transparent')
    footer.grid(row=3,column=0,sticky='ew',padx=12,pady=(4,12))
    footer.grid_columnconfigure(0,weight=1)
    footer.grid_columnconfigure(1,weight=1)

    def update():
        nonlocal result
        draft = {k: w.get('1.0','end-1c') if k in multiline else w.get()
                 for k,w in widgets.items()}
        try:
            parse_metadata(draft)
        except LocalizedError as exc:
            error.configure(text=str(exc)); return
        result = draft
        dialog.destroy()

    def cancel(event=None):
        dialog.destroy()

    ctk.CTkButton(footer,text=tr('Atualizar'),command=update).grid(row=0,column=0,padx=8,sticky='e')
    ctk.CTkButton(footer,text=tr('Cancelar'),command=cancel).grid(row=0,column=1,padx=8,sticky='w')
    dialog.protocol('WM_DELETE_WINDOW',cancel)
    dialog.bind('<Escape>',cancel)
    dialog.wait_visibility()
    dialog.grab_set()
    parent.wait_window(dialog)
    return result
