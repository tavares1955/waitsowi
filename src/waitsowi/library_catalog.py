"""Agrupamento e pesquisa independentes da interface gráfica."""
from collections.abc import Mapping
import unicodedata
from i18n import EN, PT_LABELS, tr
from module_api import ModuleBase


def normalize(value: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFKD', value.casefold())
                   if not unicodedata.combining(c))


def grouped_plugins(registry: Mapping[str, type[ModuleBase]], query: str = '') -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {}
    terms = normalize(query).split()
    for kind, cls in registry.items():
        if getattr(cls, 'hidden_from_catalog', False):
            continue
        category = getattr(cls, 'category', 'Não classificados')
        if not isinstance(category, str) or not category.strip():
            category = 'Não classificados'
        keywords = getattr(cls, 'keywords', ())
        if not isinstance(keywords, (tuple, list)):
            keywords = ()
        text = normalize(' '.join((kind, PT_LABELS.get(kind, kind), EN.get(kind, kind), category,
                   EN.get(category, category), cls.__module__.split('.')[-1],
                   *(word for word in keywords if isinstance(word, str)))))
        if all(term in text for term in terms):
            groups.setdefault(category, []).append(kind)
    temporal_order = (
        'Estatísticas temporais', 'Estatísticas por janelamento', 'Detecção de eventos',
        'Estatísticas de eventos', 'Análise de intervalos entre eventos', 'Energia Acumulada',
        'Potência móvel', 'Correlação', 'Autocorrelação',
    )
    noise_order = (
        'Ruído branco', 'Ruído rosa', 'Ruído marrom', 'Ruído azul',
        'Ruído violeta', 'Ruído impulsivo', 'Deriva de linha de base',
    )
    def key(cat, kind):
        order = {'Análise temporal': temporal_order, 'Ruído': noise_order}.get(cat, ())
        rank = order.index(kind) if kind in order else len(order)
        return rank, normalize(tr(kind))
    return {cat: sorted(groups[cat], key=lambda k: key(cat, k))
            for cat in sorted(groups, key=lambda k: normalize(tr(k)))}
