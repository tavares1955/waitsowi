"""Offline Markdown help; no additional runtime dependencies."""
from pathlib import Path
import re
from i18n import get_language, tr

ROOT = Path(__file__).resolve().parent / 'help_docs'
PAGES = ('index', 'primeiros_passos', 'interface', 'exemplos', 'fundamentos', 'citacao')


def module_topic(plugin: type) -> str:
    return getattr(plugin, 'HELP_ID', None) or 'modulos/' + plugin.__module__.rsplit('.', 1)[-1]


def read_topic(topic: str, language: str | None = None) -> str:
    language = language or get_language()
    if language not in ('pt', 'en') or not re.fullmatch(r'(?:modulos/)?[a-z0-9_]+', topic):
        raise ValueError('Invalid help topic or language')
    return (ROOT / language / (topic + '.md')).read_text(encoding='utf-8')


def available_topics(language: str) -> list[tuple[str, str]]:
    topics = list(PAGES) + [f'modulos/{p.stem}' for p in sorted((ROOT / language / 'modulos').glob('*.md'))]
    return [(topic, read_topic(topic, language).splitlines()[0].removeprefix('# ')) for topic in topics]


def open_help(parent, topic: str = 'index') -> None:
    """Render the supported Markdown subset (headings, lists, paragraphs) in Tk."""
    import tkinter as tk
    from tkinter import ttk
    lang = get_language()
    win = tk.Toplevel(parent)
    win.title(tr('Ajuda do Waitsowi'))
    win.geometry('1000x680')
    win.minsize(600, 350)
    win.transient(parent)
    win.columnconfigure(1, weight=1)
    win.rowconfigure(0, weight=1)
    nav = ttk.Frame(win); nav.grid(row=0, column=0, sticky='ns')
    listing = tk.Listbox(nav, width=30, exportselection=False)
    scroll = ttk.Scrollbar(nav, command=listing.yview)
    listing.configure(yscrollcommand=scroll.set)
    listing.pack(side='left', fill='both', expand=True); scroll.pack(side='right', fill='y')
    frame = ttk.Frame(win); frame.grid(row=0, column=1, sticky='nsew')
    text = tk.Text(frame, wrap='word', padx=20, pady=16, font=('TkDefaultFont', 12))
    bar = ttk.Scrollbar(frame, command=text.yview); text.configure(yscrollcommand=bar.set)
    bar.pack(side='right', fill='y'); text.pack(fill='both', expand=True)
    text.tag_configure('h1', font=('TkDefaultFont', 21, 'bold'), spacing3=12)
    text.tag_configure('h2', font=('TkDefaultFont', 15, 'bold'), spacing1=10, spacing3=5)
    topics = available_topics(lang)
    for key, title in topics: listing.insert('end', title)
    def render(key):
        text.configure(state='normal'); text.delete('1.0', 'end')
        try: body = read_topic(key, lang)
        except (OSError, ValueError):
            text.insert('end', tr('Documentação específica indisponível.') + '\n\n')
            body = read_topic('index', lang)
        for line in body.splitlines():
            line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
            if line.startswith('# '): text.insert('end', line[2:]+'\n', 'h1')
            elif line.startswith('## '): text.insert('end', line[3:]+'\n', 'h2')
            else: text.insert('end', ('• '+line[2:] if line.startswith('- ') else line)+'\n')
        text.configure(state='disabled'); text.yview_moveto(0)
    def choose(event=None):
        if listing.curselection(): render(topics[listing.curselection()[0]][0])
    listing.bind('<<ListboxSelect>>', choose)
    for i, (key, _) in enumerate(topics):
        if key == topic: listing.selection_set(i); listing.see(i); break
    render(topic)
    ttk.Button(win, text=tr('Fechar'), command=win.destroy).grid(row=1,column=1,sticky='e',padx=12,pady=8)
    win.bind('<Escape>', lambda event: win.destroy())
