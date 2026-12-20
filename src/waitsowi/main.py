from __future__ import annotations

import sys
from version import __version__

if __name__ == "__main__" and sys.argv[1:] == ["--version"]:
    print(f"Waitsowi {__version__}")
    raise SystemExit(0)

if __name__ == "__main__" and sys.argv[1:] == ["--release-self-test"]:
    from modules import REGISTRY, ERRORS, PLUGIN_DIR
    expected = [p for p in PLUGIN_DIR.glob("*.py") if not p.name.startswith("_")]
    if not expected or ERRORS or len(REGISTRY) != len(expected):
        print(f"Plugin discovery failed: {ERRORS}", file=sys.stderr)
        raise SystemExit(1)
    from help_system import PAGES, read_topic, module_topic
    try:
        for language in ('pt', 'en'):
            for topic in (*PAGES, *(module_topic(cls) for cls in REGISTRY.values())):
                if not read_topic(topic, language).startswith('# '):
                    raise ValueError(topic)
    except (OSError, ValueError) as exc:
        print(f'Help self-test failed: {exc}', file=sys.stderr)
        raise SystemExit(1)
    raise SystemExit(0)

import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any

import customtkinter as ctk
import numpy as np
from i18n import Language, LocalizedError, get_language, set_language, tr
from model import CATALOG, Graph, bezier
from modules import Params, discover, signature, REGISTRY
from library_catalog import grouped_plugins
from persistence import graph_to_dict, load_graph, save_graph
from signal1d import Signal1D
from signal2d import Signal2D
from module_api import Signal, DisplayData
from pulse_stats import PulseStats
from temporal_stats import TemporalReport, METRICS
from help_system import open_help, module_topic
from plugins._audio import PLAYBACK
from plugins._memory import allocation_guard, check_workspace
import webbrowser


class Editor(ctk.CTk):
    W, H = 2400, 1500
    def __init__(self) -> None:
        super().__init__()
        self.protocol("WM_DELETE_WINDOW", self.sair)

        self.title(f"Waitsowi {__version__} — {tr('DSP Studio — Analisador de sinais 1D')}")
        self.language_var = tk.StringVar(master=self, value=get_language())
        self.translatable_widgets: list[tuple[ctk.CTkLabel | ctk.CTkButton, str]] = []
        self.status_key = 'Adicione um módulo pela biblioteca.'
        self.status_values: dict[str, object] = {}

        # Obtém a largura e altura da tela em pixels
        largura = self.winfo_screenwidth()
        altura = self.winfo_screenheight()
        # Define a geometria para o tamanho total e posiciona no canto superior esquerdo (0, 0)
        self.geometry(f"{largura}x{altura}+0+0")

        self.minsize(850, 550)
        self.create_menu()
        self.graph = Graph()
        self.program_path: Path | None = None
        self.saved_diagram = graph_to_dict(self.graph)
        self.selected = None
        self.pending = None
        self.drag = None
        self.click_job: str | None = None
        self.press_xy: tuple[float, float] | None = None
        self.moved = False
        self.hit = {}
        self.cursor = None
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        side = ctk.CTkFrame(self, width=235)
        self.side = side
        side.grid(row=0, column=0, sticky='nsew', padx=(10,5), pady=10)
        ctk.CTkLabel(side, text='WAITSOWI', font=('Sans', 22, 'bold')).pack(pady=(15,3))
        ctk.CTkLabel(side, text=f'v{__version__}').pack(pady=(0, 5))
        widget = ctk.CTkLabel(side, text=tr('Biblioteca de módulos'))
        self.translatable_widgets.append((widget, 'Biblioteca de módulos'))
        widget.pack(pady=(0,10))
        self.search_var = tk.StringVar(master=self)
        self.search_label = ctk.CTkLabel(side, text=tr('Pesquisar módulos'))
        self.translatable_widgets.append((self.search_label, 'Pesquisar módulos'))
        self.search_label.pack(anchor='w', padx=10)
        self.search_entry = ctk.CTkEntry(side, textvariable=self.search_var)
        self.search_entry.pack(fill='x', padx=8, pady=(0, 6))
        library = ctk.CTkFrame(side)
        library.pack(fill='both', expand=True, padx=8)
        style = ttk.Style(self)
        style.configure('Waitsowi.Treeview', background='#202b36', fieldbackground='#202b36',
                        foreground='#eef4fa', rowheight=27, borderwidth=0)
        style.map('Waitsowi.Treeview', background=[('selected', '#285e88')],
                  foreground=[('selected', '#ffffff')])
        self.library = ttk.Treeview(library, show='tree', selectmode='browse',
                                    style='Waitsowi.Treeview', height=12)
        self.library.column('#0', width=245, minwidth=100, stretch=True)
        scroll = ctk.CTkScrollbar(library, command=self.library.yview)
        self.library.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        self.library.pack(side='left', fill='both', expand=True)
        self.library_items: dict[str, str] = {}
        self.library_categories: dict[str, str] = {}
        self.library.bind('<Double-1>', self.insert_tree_item)
        self.library.bind('<Return>', self.insert_tree_item)
        self.search_entry.bind('<Return>', self.insert_search_result)
        self.search_var.trace_add('write', self.filter_library)
        widget = ctk.CTkLabel(side, text=tr('Selecione um módulo e pressione Enter ou dê um duplo clique.'), wraplength=240)
        self.translatable_widgets.append((widget, 'Selecione um módulo e pressione Enter ou dê um duplo clique.'))
        widget.pack(padx=8, pady=4)
        self.plugin_signature = signature()
        self.rebuild_library()
        self.count = ctk.CTkLabel(side, text=tr('{count} / 20 blocos', count=0))
        self.count.pack(pady=8)
        widget = ctk.CTkButton(side, text=tr('Excluir selecionado'), command=self.delete)
        self.translatable_widgets.append((widget, 'Excluir selecionado'))
        widget.pack(fill='x', padx=10, pady=4)
        widget = ctk.CTkButton(side, text=tr('Restaurar curva'), command=self.reset_curve)
        self.translatable_widgets.append((widget, 'Restaurar curva'))
        widget.pack(fill='x', padx=10, pady=4)
        widget = ctk.CTkButton(side, text=tr('Limpar diagrama'), command=self.clear)
        self.translatable_widgets.append((widget, 'Limpar diagrama'))
        widget.pack(fill='x', padx=10, pady=(4,12))
        widget = ctk.CTkButton(side, text=tr('Parar áudio'), command=self.stop_audio)
        self.translatable_widgets.append((widget, 'Parar áudio'))
        widget.pack(fill='x', padx=10, pady=(0,12))
        work = ctk.CTkFrame(self)
        work.grid(row=0,column=1,sticky='nsew',padx=(5,10),pady=10)
        work.grid_rowconfigure(1,weight=1)
        work.grid_columnconfigure(0,weight=1)
        widget = ctk.CTkLabel(work,text=tr('Diagrama de fluxo  •  Saída → entrada'),font=('Sans',17,'bold'))
        self.translatable_widgets.append((widget, 'Diagrama de fluxo  •  Saída → entrada'))
        widget.grid(row=0,column=0,sticky='w',padx=12,pady=8)
        self.canvas = tk.Canvas(work,bg='#101923',highlightthickness=0,scrollregion=(0,0,self.W,self.H))
        self.canvas.grid(row=1,column=0,sticky='nsew')
        sx = ctk.CTkScrollbar(work,orientation='horizontal',command=self.canvas.xview)
        sy = ctk.CTkScrollbar(work,orientation='vertical',command=self.canvas.yview)
        sx.grid(row=2,column=0,sticky='ew'); sy.grid(row=1,column=1,sticky='ns')
        self.canvas.configure(xscrollcommand=sx.set,yscrollcommand=sy.set)
        self.status = ctk.CTkLabel(work,text=tr(self.status_key),anchor='w',wraplength=650)
        self.status.grid(row=3,column=0,sticky='ew',padx=10,pady=8)
        for event, handler in [('<Button-1>',self.press),('<B1-Motion>',self.motion),('<ButtonRelease-1>',self.release),('<Motion>',self.hover),('<Button-3>',self.context_menu),('<ButtonPress-2>',self.pan_start),('<B2-Motion>',self.pan_move)]:
            self.canvas.bind(event,handler)
        self.canvas.bind('<Double-Button-1>', self.double_click)
        self.bind('<Delete>', self.delete_event)
        self.bind('<Escape>',self.cancel)
        self.bind('<F1>', self.context_help)
        self.draw()
        self.after(1500, self.poll_plugins)
        self.after(200, self.poll_audio)

    def rebuild_library(self) -> None:
        self.filter_library()
        self.populate_module_menu(self.modules_menu)

    def filter_library(self, *_args: str) -> None:
        opened = {category for iid, category in self.library_categories.items()
                  if self.library.item(iid, 'open')}
        filtering = bool(self.search_var.get().strip())
        self.library.delete(*self.library.get_children())
        self.library_items.clear()
        self.library_categories.clear()
        groups = grouped_plugins(REGISTRY, self.search_var.get())
        for category, kinds in groups.items():
            parent = self.library.insert('', 'end', text=tr(category),
                                         open=filtering or category in opened)
            self.library_categories[parent] = category
            for kind in kinds:
                iid = self.library.insert(parent, 'end', text=tr(kind))
                self.library_items[iid] = kind
        if not groups:
            self.library.insert('', 'end', text=tr('Nenhum módulo encontrado.'))

    def insert_tree_item(self, event: tk.Event) -> str | None:
        iid = self.library.identify_row(event.y) if event.type == tk.EventType.ButtonPress else self.library.focus()
        if iid in self.library_items:
            self.add(self.library_items[iid])
            return 'break'
        if event.type == tk.EventType.KeyPress and iid in self.library_categories:
            self.library.item(iid, open=not self.library.item(iid, 'open'))
            return 'break'
        return None

    def insert_search_result(self, _event: tk.Event) -> str:
        if len(self.library_items) == 1:
            self.add(next(iter(self.library_items.values())))
        elif self.library_items:
            iid = next(iter(self.library_items))
            self.library.item(self.library.parent(iid), open=True)
            self.library.selection_set(iid)
            self.library.focus(iid)
            self.library.see(iid)
            self.library.focus_set()
        return 'break'

    def populate_module_menu(self, menu: tk.Menu,
                             position: tuple[float, float] | None = None) -> None:
        # Destroy old submenus as well as entries on plugin refresh.
        for child in menu.winfo_children():
            child.destroy()
        menu.delete(0, 'end')
        menu.add_command(label=tr('Pesquisar módulos'), command=self.focus_search)
        if menu is self.modules_menu:
            menu.add_command(label=tr('Mostrar/ocultar biblioteca'), command=self.toggle_library)
        menu.add_separator()
        for category, kinds in grouped_plugins(REGISTRY).items():
            submenu = tk.Menu(menu, tearoff=False)
            for kind in kinds:
                submenu.add_command(label=tr(kind),
                    command=lambda k=kind, p=position: self.add(k, p))
            menu.add_cascade(label=tr(category), menu=submenu)

    def toggle_library(self) -> None:
        if self.side.winfo_manager():
            self.side.grid_remove()
        else:
            self.side.grid()

    def focus_search(self) -> None:
        self.side.grid()
        self.search_entry.focus_set()
        self.search_entry.select_range(0, 'end')

    def context_menu(self, event: tk.Event) -> str:
        position = self.xy(event)
        hit = self.pick(*position)
        if not self.pending and not self.drag and hit and hit[0] == 'block':
            self.stop_click()
            self.selected = hit
            self.draw()
            menu = self.context_help_menu
            menu.delete(0, 'end')
            menu.add_command(label=tr('Ajuda sobre este módulo'), command=self.context_help)
            try: menu.tk_popup(event.x_root, event.y_root)
            finally: menu.grab_release()
            return 'break'
        if self.pending or self.drag or hit:
            self.cancel()
            return 'break'
        self.stop_click()
        menu = self.context_modules_menu
        self.populate_module_menu(menu, position)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return 'break'

    def poll_plugins(self) -> None:
        # Não modifica módulos durante um arraste ou diálogo modal.
        try:
            current = signature()
            if current != self.plugin_signature and self.drag is None and self.grab_current() is None:
                self.stop_click()
                discover()
                self.plugin_signature = current
                for block in self.graph.blocks.values():
                    block.refresh_plugin()
                self.graph.buffers.clear()
                self.rebuild_library()
                self.draw()
                self.say('Biblioteca atualizada.')
        except OSError:
            pass  # arquivo pode estar sendo movido; tentar novamente
        finally:
            self.after(1500, self.poll_plugins)

    def add_callback(self, kind: str) -> Callable[[], None]:
        def callback() -> None:
            self.add(kind)
        return callback

    def delete_event(self, e: tk.Event) -> None:
        if e.widget is self.search_entry or isinstance(e.widget, (tk.Entry, ttk.Entry)):
            return
        self.delete()

    def create_menu(self) -> None:
        """Cria os menus uma única vez; os rótulos são atualizados separadamente."""
        self.menu_bar = tk.Menu(self, tearoff=False)

        self.file_menu = tk.Menu(self.menu_bar, tearoff=False)

        self.file_menu.add_command(label=tr('Abrir programa'), command=self.abrir_programa)
        self.file_menu.add_command(label=tr('Salvar programa'), command=self.salvar_programa)
        self.file_menu.add_command(label=tr('Salvar programa como'), command=self.salvar_programa_como)
        self.file_menu.add_separator()
        self.file_menu.add_command(label=tr('Sair'), command=self.sair)

        self.menu_bar.add_cascade(label=tr('Arquivo'), menu=self.file_menu)

        self.config_menu = tk.Menu(self.menu_bar, tearoff=False)

        self.language_menu = tk.Menu(self.config_menu, tearoff=False)
        self.language_menu.add_radiobutton(label='English', value='en',
            variable=self.language_var, command=self.select_english)
        self.language_menu.add_radiobutton(label='Português', value='pt',
            variable=self.language_var, command=self.select_portuguese)
        
        self.config_menu.add_cascade(label=tr('Idioma'), menu=self.language_menu)
        
        self.menu_bar.add_cascade(label=tr('Configuração'), menu=self.config_menu)
        
        self.modules_menu = tk.Menu(self.menu_bar, tearoff=False)
        self.menu_bar.add_cascade(label=tr('Módulos'), menu=self.modules_menu)
        self.context_modules_menu = tk.Menu(self, tearoff=False)
        self.context_help_menu = tk.Menu(self, tearoff=False)
        self.help_menu = tk.Menu(self.menu_bar, tearoff=False)
        self.menu_bar.add_cascade(label=tr('Ajuda'), menu=self.help_menu)
        self.populate_help_menu()
        tk.Tk.configure(self, menu=self.menu_bar)

    def show_help_topic(self, topic='index'):
        try:
            open_help(self, topic)
        except (OSError, ValueError) as exc:
            self.show_info(tr('Ajuda'), tr('Documentação específica indisponível.'))

    def context_help(self, event=None):
        self.stop_click()
        topic = 'index'
        if self.selected and self.selected[0] == 'block':
            block = self.graph.blocks.get(self.selected[1])
            cls = REGISTRY.get(block.kind) if block else None
            if cls is not None: topic = module_topic(cls)
        self.show_help_topic(topic)
        return 'break'

    def populate_help_menu(self):
        menu = self.help_menu
        menu.delete(0, 'end')
        for label, topic in [('Primeiros passos','primeiros_passos'), ('Manual do usuário','index'),
                             ('Exemplos de processamento','exemplos'), ('Fundamentos teóricos','fundamentos'),
                             ('Atalhos de teclado e mouse','interface'), ('Como citar o Waitsowi','citacao')]:
            menu.add_command(label=tr(label), command=lambda t=topic: self.show_help_topic(t))
        menu.add_command(label=tr('Ajuda sobre este módulo'), accelerator='F1', command=self.context_help)
        menu.add_separator()
        menu.add_command(label=tr('Repositório GitHub'), command=lambda: webbrowser.open('https://github.com/tavares1955/waitsowi'))
        menu.add_command(label=tr('Relatar um problema'), command=lambda: webbrowser.open('https://github.com/tavares1955/waitsowi/issues'))
        menu.add_command(label=tr('Sobre o Waitsowi'), command=lambda: self.show_info(tr('Sobre o Waitsowi'), f'Waitsowi {__version__} — BSD-3-Clause'))

    def select_english(self) -> None:
        self.change_language('en')

    def select_portuguese(self) -> None:
        self.change_language('pt')

    def change_language(self, language: Language) -> None:
        set_language(language)
        self.language_var.set(language)
        self.update_program_title()
        self.menu_bar.entryconfigure(0, label=tr('Arquivo'))
        self.menu_bar.entryconfigure(1, label=tr('Configuração'))
        self.menu_bar.entryconfigure(2, label=tr('Módulos'))
        self.menu_bar.entryconfigure(3, label=tr('Ajuda'))
        self.populate_help_menu()
        self.rebuild_library()
        for index, key in ((0, 'Abrir programa'), (1, 'Salvar programa'),
                           (2, 'Salvar programa como'), (4, 'Sair')):
            self.file_menu.entryconfigure(index, label=tr(key))

        self.config_menu.entryconfigure(0, label=tr('Idioma'))
        
        for widget, key in self.translatable_widgets:
            widget.configure(text=tr(key))
        
        self.say(self.status_key, **self.status_values)
        
        self.draw()

    def show_info(self, title: str, message: str) -> None:
        self.show_dialog(title, message)

    def show_dialog(self, title: str, message: str, confirm: bool = False) -> bool:
        """Diálogo modal com botões no idioma selecionado, independente do SO."""
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.transient(self)
        dialog.resizable(False, False)
        result = False

        def close(accepted: bool = False) -> None:
            nonlocal result
            result = accepted
            dialog.destroy()

        def accept() -> None:
            close(True)

        def cancel_event(event: tk.Event) -> None:
            close()

        ctk.CTkLabel(dialog, text=message, wraplength=360).pack(padx=24, pady=24)
        buttons = ctk.CTkFrame(dialog, fg_color='transparent')
        buttons.pack(padx=16, pady=(0, 16))
        ctk.CTkButton(buttons, text=tr('Sim') if confirm else 'OK',
                      command=accept, width=100).pack(side='left', padx=5)
        if confirm:
            ctk.CTkButton(buttons, text=tr('Não'), command=close,
                          width=100).pack(side='left', padx=5)
        dialog.protocol('WM_DELETE_WINDOW', close)
        dialog.bind('<Escape>', cancel_event)
        dialog.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - dialog.winfo_reqwidth()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - dialog.winfo_reqheight()) // 2
        dialog.geometry(f'+{max(0, x)}+{max(0, y)}')
        dialog.wait_visibility()
        dialog.grab_set()
        dialog.focus_set()
        self.wait_window(dialog)
        return result

    def update_program_title(self) -> None:
        name = self.program_path.name if self.program_path else tr('Sem título')
        marker = ' *' if self.is_modified() else ''
        self.title(f"Waitsowi {__version__} — {tr('DSP Studio — Analisador de sinais 1D')} — {name}{marker}")

    def is_modified(self) -> bool:
        return graph_to_dict(self.graph) != self.saved_diagram

    def confirm_unsaved(self) -> bool:
        if not self.is_modified():
            return True
        choice = messagebox.askyesnocancel(
            tr('Alterações não salvas'),
            tr('Salvar as alterações antes de continuar?'), parent=self)
        if choice is None:
            return False
        if choice:
            return self.salvar_programa()
        return True

    def abrir_programa(self) -> None:
        self.stop_click()
        filename = filedialog.askopenfilename(parent=self, title=tr('Abrir programa'),
            filetypes=[(tr('Diagramas JSON'), '*.json'), (tr('Todos os arquivos'), '*')])
        if not filename:
            return
        if not self.confirm_unsaved():
            return
        try:
            candidate = load_graph(filename)
        except (OSError, ValueError, RecursionError) as exc:
            self.show_info(tr('Erro ao abrir programa'), str(exc))
            return
        PLAYBACK.stop()
        self.graph = candidate
        self.program_path = Path(filename).resolve()
        self.saved_diagram = graph_to_dict(candidate)
        self.pending = self.selected = self.drag = self.cursor = self.press_xy = None
        self.moved = False
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)
        self.draw()
        self.say('Programa aberto: {name}', name=self.program_path.name)

    def salvar_programa(self) -> bool:
        self.stop_click()
        if self.program_path is None:
            return self.salvar_programa_como()
        return self.write_program(self.program_path)

    def salvar_programa_como(self) -> bool:
        self.stop_click()
        filename = filedialog.asksaveasfilename(parent=self, title=tr('Salvar programa como'),
            defaultextension='.json', initialfile=self.program_path.name if self.program_path else 'programa.json',
            initialdir=str(self.program_path.parent) if self.program_path else None,
            filetypes=[(tr('Diagramas JSON'), '*.json'), (tr('Todos os arquivos'), '*')])
        if not filename:
            return False
        return self.write_program(Path(filename))

    def write_program(self, path: Path) -> bool:
        try:
            save_graph(self.graph, path)
        except (OSError, ValueError, TypeError) as exc:
            self.show_info(tr('Erro ao salvar programa'), str(exc))
            return False
        self.program_path = path.resolve()
        self.saved_diagram = graph_to_dict(self.graph)
        self.update_program_title()
        self.say('Programa salvo: {name}', name=self.program_path.name)
        return True

    def sair(self) -> None:
        self.stop_click()
        if self.confirm_unsaved() and messagebox.askyesno(
            tr('Sair'), tr('Deseja realmente encerrar o programa?'), parent=self):
            PLAYBACK.stop()
            self.destroy()

    def stop_audio(self):
        PLAYBACK.stop()
        self.say('Áudio interrompido.')

    def poll_audio(self):
        try:
            if PLAYBACK.poll():
                self.say('Áudio finalizado.')
        except LocalizedError as exc:
            self.show_info(tr('Erro de execução'), str(exc))
        finally:
            self.after(200, self.poll_audio)

    def say(self, key: str, **values: object) -> None:
        self.status_key = key
        self.status_values = values
        translated = {k: tr(v) if k == 'kind' and isinstance(v, str) else v
                      for k, v in values.items()}
        self.status.configure(text=tr(key, **translated))
    
    def xy(self, e: tk.Event) -> tuple[float, float]: return self.canvas.canvasx(e.x),self.canvas.canvasy(e.y)
    
    def add(self, kind: str, position: tuple[float, float] | None = None) -> None:
        x0,y0 = self.canvas.canvasx(0),self.canvas.canvasy(0)
        # Procura uma posição livre, começando na região visível.
        cols = max(1, (self.canvas.winfo_width()-30)//190)
        rows = max(1, (self.canvas.winfo_height()-30)//100)
        candidates = [(x0+30+190*i,y0+30+100*j) for j in range(rows) for i in range(cols)]
        candidates += [(30+190*i,30+100*j) for j in range(14) for i in range(12)]
        if position is not None:
            px, py = position
            candidates.insert(0, (max(0, min(px, self.W-170)), max(0, min(py, self.H-80))))
        for x,y in candidates:
            if x < 0 or y < 0 or x+170>self.W or y+80>self.H: continue
            if not any(abs(x-b.x)<175 and abs(y-b.y)<85 for b in self.graph.blocks.values()): break
        else:
            self.say('Sem espaço livre.'); return
        try: b=self.graph.add(kind,x,y)
        except ValueError as e: self.say(e.key if isinstance(e, LocalizedError) else str(e)); return
        self.pending=None; self.selected=('block',b.id); self.draw()
        self.say('{kind}: arraste o bloco ou conecte sua saída verde.', kind=kind)

    def item(self, item: int, value: tuple[Any, ...]) -> None: self.hit[item]=value
    
    def dot(self, x: float, y: float, r: float, **kw: Any) -> int: return self.canvas.create_oval(x-r,y-r,x+r,y+r,**kw)
    
    def draw(self) -> None:
        c=self.canvas; c.delete('all'); self.hit.clear()
        for x in range(0,self.W,25): c.create_line(x,0,x,self.H,fill='#182532')
        for y in range(0,self.H,25): c.create_line(0,y,self.W,y,fill='#182532')
        for e in self.graph.edges.values():
            selected=self.selected==('edge',e.id)
            points = bezier(e.points(self.graph.blocks))
            # O triângulo da seta permanece visível junto à porta.
            self.item(c.create_line(*points,fill='#f5bd65' if selected else '#71b5e8',width=3,arrow=tk.LAST,arrowshape=(12,15,5)),('edge',e.id))
        for b in self.graph.blocks.values():
            x,y=b.x,b.y; selected=self.selected==('block',b.id)
            self.item(c.create_rectangle(x,y,x+160,y+70,fill='#61462b' if b.is_stub else '#203b50',outline='#e57373' if self.graph.correlation_status(b.id)=='waiting' else '#f5bd65' if selected else '#4d7897',width=2),('block',b.id))
            self.item(c.create_text(x+80,y+35,text=tr(b.label),fill='#f1f5fa',font=('Sans',12,'bold'),width=140),('block',b.id))
            for i in range(b.inputs):
                px,py=b.port(i)
                self.item(self.dot(px,py,7,fill='#70b9f0',outline='#d2e8ff'),('in',b.id,i))
                self.item(c.create_text(px+13,py,text=str(i+1),anchor='w',fill='#a9c9df',font=('Sans',9)),('block',b.id))
            if not b.has_output: continue
            px,py=b.port()
            self.item(self.dot(px,py,8,fill='#f5bd65' if self.pending==b.id else '#60d6a0',outline='white'),('out',b.id))
        if self.selected and self.selected[0]=='edge' and self.selected[1] in self.graph.edges:
            e=self.graph.edges[self.selected[1]]; a,b,c1,d=e.points(self.graph.blocks)
            for i,(p,q) in enumerate(((a,b),(d,c1))):
                self.canvas.create_line(*p,*q,fill='#f5bd65',dash=(4,4))
                self.item(self.dot(*q,7,fill='#f5bd65',outline='white'),('handle',e.id,i))
        if self.pending and self.cursor:
            a=self.graph.blocks[self.pending].port(); d=self.cursor
            dist=max(55,abs(d[0]-a[0])*.45)
            self.canvas.create_line(*bezier((a,(a[0]+dist,a[1]),(d[0]-dist,d[1]),d)),fill='#60d6a0',dash=(5,4),width=2,tags='preview')
        self.count.configure(text=tr('{count} / 20 blocos', count=len(self.graph.blocks)))
        self.update_program_title()

    def pick(self, x: float, y: float) -> tuple[Any, ...] | None:
        hits = [self.hit[item] for item in reversed(self.canvas.find_overlapping(x-5,y-5,x+5,y+5)) if item in self.hit]
        for kind in ('handle', 'in', 'out'):
            for hit in hits:
                if hit[0] == kind: return hit
        return hits[0] if hits else None
    def press(self, e: tk.Event) -> None:
        x,y=self.xy(e); hit=self.pick(x,y); self.drag=None
        self.stop_click()
        self.press_xy=(x,y); self.moved=False
        if hit and hit[0]=='out':
            self.pending=hit[1]; self.cursor=(x,y); self.selected=None
            self.say('Clique em uma entrada azul. Esc cancela.')
        elif hit and hit[0]=='in':
            if self.pending:
                try: edge=self.graph.connect(self.pending,hit[1],hit[2])
                except ValueError as exc: self.say(exc.key if isinstance(exc, LocalizedError) else str(exc)); return
                self.pending=None; self.selected=('edge',edge.id); self.say('Conexão criada. Arraste os controles amarelos para editar a curva.')
            else: self.say('Selecione primeiro uma saída verde.')
        elif hit and hit[0]=='handle':
            self.drag=('handle',hit[1],hit[2]); self.pending=None
        elif hit and hit[0]=='block':
            b=self.graph.blocks[hit[1]]; self.selected=hit; self.pending=None
            self.drag=('block',b.id,x-b.x,y-b.y); self.say(b.label)
        elif hit and hit[0]=='edge':
            self.selected=hit; self.pending=None; self.say('Arraste os dois controles amarelos para ajustar a curva.')
        else:
            self.selected=None; self.pending=None
        self.draw()
    
    def motion(self, e: tk.Event) -> None:
        x,y=self.xy(e)
        if not self.drag:
            self.hover(e); return
        if self.press_xy and max(abs(x-self.press_xy[0]), abs(y-self.press_xy[1])) > 5:
            self.moved=True
        if not self.moved: return
        kind,bid,*rest=self.drag
        if kind=='block':
            b=self.graph.blocks[bid]; dx,dy=rest
            b.x=max(10,min(self.W-170,x-dx)); b.y=max(10,min(self.H-80,y-dy))
        else:
            edge=self.graph.edges[bid]; a,_,_,d=edge.points(self.graph.blocks)
            if rest[0]==0: edge.c1=(x-a[0],y-a[1])
            else: edge.c2=(x-d[0],y-d[1])
        self.draw()
    
    def release(self, e: tk.Event) -> None:
        drag=self.drag
        self.drag=None
        if drag and drag[0]=='block' and not self.moved:
            bid=drag[1]
            if not self.graph.blocks[bid].inputs:
                self.click_job=self.after(550, lambda: self.execute_source(bid))
        # Permite tanto clicar nas duas portas quanto arrastar saída → entrada.
        hit=self.pick(*self.xy(e))
        if self.pending and hit and hit[0]=='in': self.press(e)
    
    def stop_click(self) -> None:
        if self.click_job is not None:
            self.after_cancel(self.click_job)
            self.click_job = None

    def double_click(self, e: tk.Event) -> str:
        self.stop_click()
        self.drag = None
        hit = self.pick(*self.xy(e))
        if hit and hit[0] == 'block':
            self.pending = None
            self.selected = hit
            self.draw()
            if self.graph.blocks[hit[1]].config(self.module_dialog):
                self.graph.buffers.clear()
                self.update_program_title()
        return 'break'

    def execute_source(self, bid: str) -> None:
        self.click_job = None
        if bid not in self.graph.blocks:
            return
        try:
            self.graph.execute(bid, self.display_signal, metadata_editor=self.edit_signal1d_metadata)
            self.say('Reproduzindo áudio.' if PLAYBACK.active else 'Execução concluída.')
        except MemoryError:
            self.show_info(tr('Erro de execução'), tr('Não foi possível alocar memória. Reduza escalas ou duração, ou libere memória.'))
        except Exception as exc:
            self.show_info(tr('Erro de execução'), str(exc))
        finally:
            self.draw()

    def edit_signal1d_metadata(self, editable: dict[str, str],
                               readonly: dict[str, str]) -> dict[str, str] | None:
        from plugins._signal1d_editor_dialog import edit_metadata
        return edit_metadata(self, editable, readonly)

    def module_dialog(self, kind: str, params: Params) -> Params | None:
        if kind in ('Periodograma', 'PSD Welch'):
            from plugins._psd_dialog import configure_psd
            return configure_psd(self, kind, params)
        if kind == 'Janelamento':
            from plugins._janelamento_dialog import configura_janelamento
            return configura_janelamento(self, params)
        dialog = ctk.CTkToplevel(self)
        dialog.title(tr(kind))
        dialog.transient(self)
        entries: dict[str, ctk.CTkEntry | ctk.CTkOptionMenu] = {}
        choices = {
            'medida_temporal': dict(enumerate(METRICS)),
            'modo_eventos': {0: 'Picos', 1: 'Cruzamento ascendente', 2: 'Cruzamento descendente'},
            'polaridade_eventos': {-1: 'Negativa', 0: 'Absoluta', 1: 'Positiva'},
        }
        temporal_labels = {
            'duracao_janela': 'Duração da janela (s)', 'passo_janela': 'Passo da janela (s)',
            'medida_temporal': 'Medida estatística', 'modo_eventos': 'Método de detecção',
            'polaridade_eventos': 'Polaridade dos picos', 'limiar_relativo': 'Altura relativa (0–1]',
            'prominencia_relativa': 'Proeminência relativa (0–1]', 'refratario_ms': 'Separação mínima (ms)',
            'limiar_absoluto': 'Limiar de cruzamento (unidade do sinal)',
        }
        reverse = {}
        result: Params | None = None
        def browse(entry: ctk.CTkEntry) -> None:
            if kind == 'Salva HDF5':
                path = filedialog.asksaveasfilename(parent=dialog, defaultextension='.h5',
                    filetypes=[('HDF5', '*.h5 *.hdf5'), (tr('Todos os arquivos'), '*')])
            elif kind == 'Lê HDF5':
                path = filedialog.askopenfilename(parent=dialog,
                    filetypes=[('HDF5', '*.h5 *.hdf5'), (tr('Todos os arquivos'), '*')])
            elif kind == 'Lê WFDB':
                path = filedialog.askopenfilename(parent=dialog,
                    filetypes=[(tr('Cabeçalho WFDB (.hea)'), '*.hea'), (tr('Todos os arquivos'), '*')])
            else:
                path = filedialog.askopenfilename(parent=dialog)
            if path:
                entry.delete(0, 'end'); entry.insert(0, path)
        for row, (key, value) in enumerate(params.items()):
            label = temporal_labels.get(key, key)
            if kind == 'Lê WFDB':
                label = {'arquivo': 'Cabeçalho WFDB (.hea)',
                         'quadro_inicial': 'Quadro inicial (base 0)',
                         'quadro_final': 'Quadro final (exclusivo; 0 = fim)'}.get(key, key)
            ctk.CTkLabel(dialog, text=tr(label)).grid(row=row, column=0, padx=10, pady=5)
            if key in choices:
                reverse[key] = {tr(label): code for code, label in choices[key].items()}
                entry = ctk.CTkOptionMenu(dialog, values=list(reverse[key]), width=250)
                entry.set(tr(choices[key].get(value, str(value))))
            else:
                entry = ctk.CTkEntry(dialog, width=250)
                entry.insert(0, str(value))
            entry.grid(row=row, column=1, padx=10, pady=5)
            entries[key] = entry
            if key == 'arquivo':
                ctk.CTkButton(dialog, text=tr('Procurar'), command=lambda ent=entry: browse(ent)).grid(row=row,column=2,padx=8)
        if not params:
            ctk.CTkLabel(dialog,text=tr('Os metadados serão exibidos quando o módulo receber um Signal1D.' if kind == 'Editor Signal1D' else 'Sem parâmetros configuráveis.')).grid(row=0,column=0,columnspan=2,padx=15,pady=15)
        if kind == 'Detecção de eventos':
            ctk.CTkLabel(dialog, text=tr('Picos: altura/proeminência relativas e polaridade. Cruzamentos: limiar absoluto.'),
                         wraplength=480).grid(row=len(params), column=0, columnspan=2, pady=5)
        error = ctk.CTkLabel(dialog,text='',text_color='orange')
        error.grid(row=len(params)+1,column=0,columnspan=3)
        def save() -> None:
            nonlocal result
            try:
                values: Params = {key: reverse[key][entries[key].get()] if key in reverse else type(value)(entries[key].get()) for key,value in params.items()}
                if any(isinstance(v,float) and not np.isfinite(v) for v in values.values()):
                    raise ValueError()
                if 'modo' in values and values['modo'] not in ('grafico','texto'):
                    raise ValueError()
                if kind == 'Detecção de eventos' and (not 0 < values['limiar_relativo'] <= 1 or not 0 < values['prominencia_relativa'] <= 1 or values['refratario_ms'] < 0):
                    raise ValueError()
                if kind == 'Estatísticas por janelamento' and (values['duracao_janela'] <= 0 or values['passo_janela'] <= 0):
                    raise ValueError()
                if kind == 'Sonificar':
                    from plugins._audio import validate
                    validate(values)
                if kind in REGISTRY and REGISTRY[kind].category == 'Ruído':
                    from plugins._noise import NoiseSource, validate
                    plugin = REGISTRY[kind]
                    if issubclass(plugin, NoiseSource):
                        validate(values, plugin.mode)
                result = values
            except LocalizedError as exc:
                error.configure(text=str(exc), wraplength=480)
                return
            except (ValueError, KeyError):
                error.configure(text=tr('Parâmetro inválido. Use grafico ou texto para modo.' if 'modo' in params else 'Parâmetro inválido.'))
                return
            dialog.destroy()
        ctk.CTkButton(dialog,text=tr('Salvar'),command=save).grid(row=len(params)+2,column=0,padx=10,pady=10)
        ctk.CTkButton(dialog,text=tr('Cancelar'),command=dialog.destroy).grid(row=len(params)+2,column=1,padx=10,pady=10)
        dialog.wait_visibility(); dialog.grab_set(); self.wait_window(dialog)
        return result

    def display_signal(self, data: DisplayData, mode: str) -> None:
        if isinstance(data, TemporalReport):
            self.display_temporal_report(data)
            return
        if isinstance(data, PulseStats):
            self.display_pulse_stats(data)
            return
        if isinstance(data, Signal2D):
            self.display_scalogram(data)
            return
        window = ctk.CTkToplevel(self)
        window.title(tr('Visualizador'))
        if mode == 'texto':
            text = ctk.CTkTextbox(window,width=650,height=450)
            text.pack(fill='both',expand=True)
            values = data.valores_calibrados
            text.insert('end', f"{tr('Amostras')}: {values.size}\n" + '\n'.join(f'{i}: {v:.9g}' for i,v in enumerate(values[:10000])))
            if values.size > 10000: text.insert('end', '\n'+tr('Exibição limitada a 10000 amostras.'))
            text.configure(state='disabled')
        else:
            from matplotlib.backends.backend_tkagg import (
                FigureCanvasTkAgg,
                NavigationToolbar2Tk,
            )
            from matplotlib.figure import Figure
            fig = Figure(figsize=(8,4),dpi=100)
            ax = fig.add_subplot(111)
            # Limita a quantidade de pontos enviados à interface.
            step = max(1, (data.numero_amostras+99999)//100000)
            indices = np.arange(0,data.numero_amostras,step)
            values = data.valores_calibrados
            if (data.dominio == 'tempo' and data.unidade == '1'
                    and data.identificacao.endswith((' - Detecção de eventos', ' - Event detection'))
                    and np.all((values == 0) | (values == 1))):
                markers = np.flatnonzero(values)
                ax.vlines(data.inicio_eixo + markers[:100000]*data.intervalo, 0, 1)
                ax.set_ylim(-0.05, 1.1)
                ax.set_xlim(data.inicio_eixo-data.intervalo/2, data.inicio_eixo+(data.numero_amostras-.5)*data.intervalo)
                if markers.size > 100000:
                    ax.set_title(tr('Exibição limitada a 100000 marcadores.'))
            else:
                ax.plot(data.inicio_eixo + indices*data.intervalo, values[::step])
            ax.set_xlabel(tr('Frequência (Hz)' if data.dominio=='frequencia' else 'Deslocamento (s)' if data.dominio=='deslocamento' else 'Tempo (s)') if data.dominio in ('tempo', 'frequencia', 'deslocamento') else data.unidade_eixo)
            ax.set_ylabel(data.unidade); ax.grid(True)
            canvas = FigureCanvasTkAgg(fig,master=window)
            canvas.draw(); canvas.get_tk_widget().pack(fill='both',expand=True)
            NavigationToolbar2Tk(canvas,window).update()

    def display_temporal_report(self, data: TemporalReport) -> None:
        window = ctk.CTkToplevel(self)
        window.title(tr(data.title))
        window.geometry('690x640')
        window.transient(self)
        panel = ctk.CTkScrollableFrame(window)
        panel.pack(fill='both', expand=True, padx=12, pady=12)
        panel.grid_columnconfigure(0, weight=1)
        row = 0
        if data.unit:
            ctk.CTkLabel(panel, text=f"{tr('Unidade do sinal')}: {data.unit}").grid(row=row, column=0, columnspan=2, pady=5)
            row += 1
        for key, value in data.rows.items():
            label = tr(key)
            if data.unit and key in METRICS[:9]:
                label += f" ({data.unit})" if key != 'Variância populacional' else f" (({data.unit})²)"
            ctk.CTkLabel(panel, text=label, anchor='w').grid(row=row, column=0, sticky='ew', padx=8, pady=3)
            ctk.CTkLabel(panel, text=tr('Não disponível') if value is None else f'{value:.8g}').grid(row=row, column=1, sticky='e', padx=8, pady=3)
            row += 1
        if data.note:
            ctk.CTkLabel(panel, text=tr(data.note), wraplength=540).grid(row=row, column=0, columnspan=2, pady=10)
            row += 1
        if data.intervals is not None and data.intervals.size:
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.figure import Figure
            fig = Figure(figsize=(5.8, 3), dpi=100, constrained_layout=True)
            ax = fig.add_subplot(111)
            ax.hist(data.intervals, bins=min(50, max(1, int(np.sqrt(data.intervals.size)))))
            ax.set_title(tr('Histograma dos intervalos'))
            ax.set_xlabel(tr('Intervalo (ms)'))
            ax.set_ylabel(tr('Contagem'))
            canvas = FigureCanvasTkAgg(fig, master=panel)
            canvas.draw()
            canvas.get_tk_widget().grid(row=row, column=0, columnspan=2, sticky='ew')
            window.interval_canvas = canvas
        ctk.CTkButton(window, text=tr('Fechar'), command=window.destroy).pack(pady=(0, 12))

    def display_pulse_stats(self, data: PulseStats) -> None:
        window = ctk.CTkToplevel(self)
        window.title(tr('Estatísticas de pulsos'))
        window.geometry('660x630')
        window.transient(self)
        panel = ctk.CTkScrollableFrame(window)
        panel.pack(fill='both', expand=True, padx=12, pady=12)
        panel.grid_columnconfigure(0, weight=1)
        for row, (key, value) in enumerate(data.rows.items()):
            ctk.CTkLabel(panel, text=tr(key), anchor='w').grid(row=row, column=0, sticky='ew', padx=8, pady=3)
            formatted = tr('Não disponível') if value is None else f'{value:.8g}'
            ctk.CTkLabel(panel, text=formatted).grid(row=row, column=1, sticky='e', padx=8, pady=3)
        ctk.CTkLabel(panel, text=tr('Confira a detecção de pulsos antes de interpretar os resultados.'),
                     wraplength=540).grid(row=len(data.rows), column=0, columnspan=2, pady=10)
        ctk.CTkButton(window, text=tr('Fechar'), command=window.destroy).pack(pady=(0, 12))

    @allocation_guard
    def display_scalogram(self, data: Signal2D) -> None:
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
        from matplotlib.figure import Figure
        # Máximo por grupo temporal preserva eventos breves na visualização.
        step = max(1, (data.numero_amostras+3999)//4000)
        columns = (data.numero_amostras + step - 1)//step
        check_workspace(data.numero_amostras, data.escalas.size,
                        24*data.numero_amostras + 128*data.escalas.size*columns)
        starts = np.arange(0,data.numero_amostras,step)
        power = np.empty((data.frequencias.size,starts.size))
        for i,row in enumerate(data.valores):
            power[i] = np.maximum.reduceat(np.abs(row)**2,starts)
        peak = float(power.max()) or 1.0
        db = 10*np.log10(np.maximum(power/peak,1e-6))
        edges = np.r_[starts,data.numero_amostras]*data.intervalo-data.intervalo/2
        freq = data.frequencias
        fe = np.exp(np.r_[1.5*np.log(freq[0])-.5*np.log(freq[1]), (np.log(freq[:-1])+np.log(freq[1:]))/2, 1.5*np.log(freq[-1])-.5*np.log(freq[-2])])
        window = ctk.CTkToplevel(self)
        try:
            window.title(tr('Visualiza escalograma'))
            fig = Figure(figsize=(9,5), dpi=100, constrained_layout=True)
            ax = fig.add_subplot(111)
            image = ax.pcolormesh(edges,fe,db,shading='flat',vmin=-60,vmax=0)
            ax.set_yscale('log'); ax.set_xlabel(tr('Tempo (s)')); ax.set_ylabel(tr('Frequência (Hz)'))
            ax.set_title(tr('Escalograma de potência'))
            fig.colorbar(image,ax=ax,label=tr('Potência relativa (dB)'))
            canvas = FigureCanvasTkAgg(fig,master=window)
            canvas.draw(); canvas.get_tk_widget().pack(fill='both',expand=True)
            NavigationToolbar2Tk(canvas,window).update()
        except Exception:
            window.destroy()
            raise

    def hover(self, e: tk.Event) -> None:
        if self.pending:
            self.cursor=self.xy(e); self.draw()
    
    def cancel(self, e: tk.Event | None = None) -> None:
        self.stop_click()
        self.pending=None; self.selected=None; self.drag=None; self.draw(); self.say('Seleção cancelada.')
    
    def delete(self) -> None:
        if not self.selected: return
        kind,bid=self.selected
        if kind=='block': self.graph.remove_block(bid)
        else: self.graph.edges.pop(bid,None); self.graph.buffers.clear()
        self.cancel(); self.say('Elemento removido.')
    
    def reset_curve(self) -> None:
        if self.selected and self.selected[0]=='edge':
            edge=self.graph.edges[self.selected[1]]; edge.c1=edge.c2=None; self.draw()
    
    def clear(self) -> None:
        if self.show_dialog(tr('Limpar'), tr('Remover todos os blocos e conexões?'), confirm=True):
            PLAYBACK.stop()
            self.graph=Graph(); self.cancel()
    
    def pan_start(self, e: tk.Event) -> None: self.canvas.scan_mark(e.x,e.y)
    
    def pan_move(self, e: tk.Event) -> None: self.canvas.scan_dragto(e.x,e.y,gain=1)

if __name__=='__main__':
    ctk.set_appearance_mode('dark')
    Editor().mainloop()
