from module_api import DisplayData
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

from i18n import LocalizedError
from modules import REGISTRY, CATALOG, DEFAULTS, Dialog, Viewer
from module_api import Stub, ModuleBase, MetadataEditor
from signal1d import Signal1D
from signal2d import Signal2D
from module_api import Signal
from collections import deque
from collections.abc import Callable
from dataclasses import replace

def uid() -> str:
    return uuid4().hex

@dataclass
class Block:
    kind: str
    x: float
    y: float
    id: str = field(default_factory=uid)
    params: dict[str, Any] = field(default_factory=dict)

    saved_inputs: int | None = None
    saved_output: bool | None = None
    _plugin: ModuleBase = field(init=False, repr=False)

    def __post_init__(self) -> None:
        cls = REGISTRY.get(self.kind)
        if self.saved_inputs is None:
            self.saved_inputs = cls.inputs if cls else 1
        if self.saved_output is None:
            self.saved_output = cls.has_output if cls else True
        if cls:
            self.params = {**cls.defaults, **self.params}
        self.refresh_plugin()

    def refresh_plugin(self) -> None:
        cls = REGISTRY.get(self.kind)
        if cls and (cls.inputs, cls.has_output) == (self.saved_inputs, self.saved_output) and self.params.keys() == cls.defaults.keys() and all(type(self.params[k]) is type(v) or (type(v) is float and type(self.params[k]) is int) for k,v in cls.defaults.items()):
            self._plugin = cls(self.params)
        else:
            self._plugin = Stub(self.params)

    @property
    def is_stub(self) -> bool:
        return isinstance(self._plugin, Stub)

    @property
    def label(self) -> str:
        return Stub.kind if self.is_stub else self.kind

    @property
    def has_output(self) -> bool:
        return bool(self.saved_output)

    def config(self, dialog: Dialog) -> bool:
        return self._plugin.config(dialog)

    def funcao_executiva(self, entrada: Signal | None = None,
                         *outras: Signal, viewer: Viewer | None = None,
                         metadata_editor: MetadataEditor | None = None) -> Signal | None:
        return self._plugin.execute_with_context(entrada, *outras, viewer=viewer,
                                                 metadata_editor=metadata_editor)

    @property
    def inputs(self) -> int:
        return int(self.saved_inputs)

    def port(self, index: int | None = None) -> tuple[float, float]:
        if index is None:
            return self.x + 160, self.y + 35
        return self.x, self.y + 70 * (index + 1) / (self.inputs + 1)

@dataclass
class Connection:
    source: str
    target: str
    input_index: int
    id: str = field(default_factory=uid)
    # Deslocamentos dos controles de Bézier em relação às respectivas portas.
    c1: tuple[float, float] | None = None
    c2: tuple[float, float] | None = None

    def points(self, blocks: dict[str, Block]) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]]:
        a = blocks[self.source].port()
        b = blocks[self.target].port(self.input_index)
        d = max(55, abs(b[0] - a[0]) * .45)
        u, v = self.c1 or (d, 0), self.c2 or (-d, 0)
        return a, (a[0]+u[0], a[1]+u[1]), (b[0]+v[0], b[1]+v[1]), b

class Graph:
    def __init__(self) -> None:
        self.blocks: dict[str, Block] = {}
        self.edges: dict[str, Connection] = {}
        self.buffers: dict[str, dict[int, Signal]] = {}

    def add(self, kind: str, x: float, y: float) -> Block:
        if kind not in CATALOG:
            raise LocalizedError('Tipo desconhecido.')
        if len(self.blocks) >= 20:
            raise LocalizedError('Limite de 20 blocos atingido.')
        b = Block(kind, x, y)
        self.blocks[b.id] = b
        return b

    def connect(self, source: str, target: str, index: int) -> Connection:
        if source == target:
            raise LocalizedError('Não é permitido conectar um bloco a si mesmo.')
        if source not in self.blocks or target not in self.blocks:
            raise LocalizedError('Bloco inexistente.')
        if not 0 <= index < self.blocks[target].inputs:
            raise LocalizedError('Entrada inválida.')
        if any(e.target == target and e.input_index == index for e in self.edges.values()):
            raise LocalizedError('Esta entrada já está conectada.')
        if not self.blocks[source].has_output:
            raise LocalizedError('Módulo sem saída.')
        pending = [target]
        visited: set[str] = set()
        while pending:
            node = pending.pop()
            if node == source:
                raise LocalizedError('Conexão criaria um ciclo.')
            if node not in visited:
                visited.add(node)
                pending.extend(e.target for e in self.edges.values() if e.source == node)
        self.buffers.clear()
        e = Connection(source, target, index)
        self.edges[e.id] = e
        return e

    def execute(self, bid: str, viewer: Callable[[DisplayData, str], None],
                *, metadata_editor: MetadataEditor | None = None) -> None:
        if self.blocks[bid].inputs:
            raise LocalizedError('Somente fontes podem ser executadas manualmente.')
        queue: deque[tuple[str, Signal]] = deque()
        def run(node: str, args: list[Signal]) -> None:
            block = self.blocks[node]
            result = block.funcao_executiva(
                *args, viewer=lambda data: viewer(data, str(block.params.get("modo", "grafico"))),
                metadata_editor=metadata_editor)
            if result is not None and block.has_output:
                queue.append((node, result))
        try:
            run(bid, [])
            while queue:
                source, result = queue.popleft()
                for edge in self.edges.values():
                    if edge.source != source:
                        continue
                    target = self.blocks[edge.target]
                    if target.is_stub:
                        # Bypass pela primeira porta, sem aguardar as demais.
                        if edge.input_index == 0:
                            run(target.id, [clone_signal(result)])
                        continue
                    buffer = self.buffers.setdefault(target.id, {})
                    buffer[edge.input_index] = clone_signal(result)
                    if len(buffer) == target.inputs:
                        args = [buffer[i] for i in range(target.inputs)]
                        buffer.clear()
                        run(target.id, args)
        except Exception:
            self.buffers.clear()
            raise

    def correlation_status(self, bid: str) -> str:
        block = self.blocks[bid]
        if block.inputs < 2 or block.is_stub:
            return 'normal'
        connected = {e.input_index for e in self.edges.values() if e.target == bid}
        return 'waiting' if len(connected) < block.inputs or self.buffers.get(bid) else 'normal'

    def remove_block(self, bid: str) -> None:
        self.buffers.clear()
        self.edges = {k:e for k,e in self.edges.items() if bid not in (e.source,e.target)}
        del self.blocks[bid]

def bezier(points: tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]], steps: int = 50) -> list[float]:
    a,b,c,d = points
    result = []
    for i in range(steps+1):
        t = i/steps
        s = 1-t
        for axis in (0,1):
            result.append(s**3*a[axis]+3*s*s*t*b[axis]+3*s*t*t*c[axis]+t**3*d[axis])
    return result


def clone_signal(s: Signal) -> Signal:
    if isinstance(s, Signal2D):
        # Compartilhamento somente leitura evita cópias gigantes por ramificação.
        for a in (s.valores,s.frequencias,s.escalas,s.residual): a.setflags(write=False)
        return replace(s, origem=replace(s.origem))
    return replace(s,valores=s.valores.copy())
