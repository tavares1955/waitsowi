"""Persistência JSON versionada, independente da interface gráfica."""
from __future__ import annotations

import json
import math
import os
import tempfile
from pathlib import Path
from typing import Any

from model import Block, CATALOG, Graph
from modules import DEFAULTS, REGISTRY
from i18n import LocalizedError

FORMAT = 'waitsowi.diagram'
VERSION = 2
# Apenas migração de arquivos v1: não participa da descoberta de módulos.
LEGACY_PORTS = {**dict.fromkeys(('Gerador senoidal','Gerador quadrado','Gerador de ruído','Entrada WAV','Entrada CSV'), (0, True)),
                **dict.fromkeys(('Somador','Subtrator','Multiplicador'), (2, True)),
                **dict.fromkeys(('Ganho','Offset','Passa-baixas','Passa-altas','Passa-faixa','Rejeita-faixa','Média móvel','Atraso','Retificador','FFT','Decimador'), (1, True)),
                'Visualizador': (1, False)}


def graph_to_dict(graph: Graph) -> dict[str, Any]:
    return {
        'format': FORMAT, 'version': VERSION,
        'blocks': [{'id': b.id, 'kind': b.kind, 'x': b.x, 'y': b.y,
                    'params': b.params.copy(), 'inputs': b.inputs, 'has_output': b.has_output} for b in graph.blocks.values()],
        'connections': [{'id': e.id, 'source': e.source, 'target': e.target,
                         'input_index': e.input_index,
                         'c1': list(e.c1) if e.c1 is not None else None,
                         'c2': list(e.c2) if e.c2 is not None else None}
                        for e in graph.edges.values()],
    }


def invalid() -> LocalizedError:
    return LocalizedError('Estrutura de diagrama inválida.')


def number(value: Any) -> float:
    if type(value) not in (int, float) or not math.isfinite(value):
        raise invalid()
    return float(value)


def identifier(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise invalid()
    return value


def control(value: Any) -> tuple[float, float] | None:
    if value is None:
        return None
    if not isinstance(value, list) or len(value) != 2:
        raise invalid()
    return number(value[0]), number(value[1])


def graph_from_dict(data: Any) -> Graph:
    """Reconstrói um grafo novo; não executa módulos nem altera o grafo atual."""
    if not isinstance(data, dict) or data.get('format') != FORMAT:
        raise invalid()
    if type(data.get('version')) is not int or data['version'] not in (1, VERSION):
        raise LocalizedError('Versão de diagrama não suportada.')
    blocks, edges = data.get('blocks'), data.get('connections')
    if not isinstance(blocks, list) or not isinstance(edges, list):
        raise invalid()
    if len(blocks) > 20:
        raise LocalizedError('Limite de 20 blocos atingido.')
    graph = Graph()
    try:
        for row in blocks:
            bid, kind = identifier(row['id']), identifier(row['kind'])
            if bid in graph.blocks:
                raise invalid()
            params = row['params']
            if not isinstance(params, dict) or any(not isinstance(k, str) or type(v) not in (int, float, str) for k,v in params.items()):
                raise invalid()
            for v in params.values():
                if type(v) in (int, float): number(v)
            if data['version'] == 2:
                inputs, output = row['inputs'], row['has_output']
            elif kind in LEGACY_PORTS:
                inputs, output = LEGACY_PORTS[kind]
            elif kind in REGISTRY:
                inputs, output = REGISTRY[kind].inputs, REGISTRY[kind].has_output
            else:
                indices = [e['input_index'] for e in edges if e['target'] == bid]
                inputs = max(indices, default=0) + 1
                output = True
            if type(inputs) is not int or not 0 <= inputs <= 20 or type(output) is not bool:
                raise invalid()
            if kind in REGISTRY and (inputs, output) == (REGISTRY[kind].inputs, REGISTRY[kind].has_output):
                if params.keys() != DEFAULTS[kind].keys():
                    raise invalid()
                for key, default in DEFAULTS[kind].items():
                    value = params[key]
                    if type(default) is float: number(value)
                    elif type(value) is not type(default): raise invalid()
                if kind == 'Visualizador' and params['modo'] not in ('grafico', 'texto'):
                    raise invalid()
            graph.blocks[bid] = Block(kind, number(row['x']), number(row['y']), id=bid, params=params.copy(), saved_inputs=inputs, saved_output=output)
        for row in edges:
            eid = identifier(row['id'])
            index = row['input_index']
            if eid in graph.edges or type(index) is not int:
                raise invalid()
            edge = graph.connect(identifier(row['source']), identifier(row['target']), index)
            del graph.edges[edge.id]
            edge.id = eid
            edge.c1, edge.c2 = control(row['c1']), control(row['c2'])
            graph.edges[eid] = edge
    except (KeyError, TypeError, OverflowError) as exc:
        raise invalid() from exc
    return graph


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise invalid()
        result[key] = value
    return result


def load_graph(path: str | Path) -> Graph:
    with Path(path).open('r', encoding='utf-8') as file:
        return graph_from_dict(json.load(file, object_pairs_hook=unique_object))


def save_graph(graph: Graph, path: str | Path) -> None:
    """Grava em arquivo temporário no mesmo diretório e substitui atomicamente."""
    path = Path(path)
    data = graph_to_dict(graph)
    graph_from_dict(data)
    temp: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                         prefix='.waitsowi-', suffix='.tmp', delete=False) as file:
            temp = Path(file.name)
            json.dump(data, file, ensure_ascii=False, indent=2, allow_nan=False)
            file.write('\n')
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
