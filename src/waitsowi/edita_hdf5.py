"""Editor CLI e API de metadados Signal1D do Waitsowi."""
from __future__ import annotations

import argparse
import math
import os
import shutil
import tempfile
from datetime import date, datetime
from pathlib import Path
from typing import TypeAlias

import h5py

Caminho: TypeAlias = str | Path
Valor: TypeAlias = str | int | float | date

UNKNOWN_ACQUISITION_FIELDS = frozenset(('fc_pb', 'fc_pa', 'ganho_amplificador'))

CAMPOS: dict[str, tuple[type, str]] = {
    'dominio': (str, 'Domínio do sinal'),
    'resolucao': (int, 'Resolução do conversor A/D (bits)'),
    'intervalo': (float, 'Intervalo de amostragem (s)'),
    'fc_pb': (float, 'fc_pb (Hz)'),
    'fc_pa': (float, 'fc_pa (Hz)'),
    'inclinacao': (float, 'Inclinação da calibração'),
    'offset': (float, 'Offset da calibração'),
    'unidade': (str, 'Unidade física'),
    'ganho_amplificador': (float, 'Ganho do amplificador'),
    'data_aquisicao': (date, 'Data de aquisição'),
    'local_aquisicao': (str, 'Local de aquisição'),
    'identificacao': (str, 'Identificação'),
    'pesquisador': (str, 'Pesquisador'),
    'campo1': (str, 'Campo livre 1'),
    'campo2': (str, 'Campo livre 2'),
    'campo3': (str, 'Campo livre 3'),
}


def _texto(valor: object) -> str:
    if isinstance(valor, bytes):
        return valor.decode('utf-8')
    return str(valor)


def _converter(campo: str, valor: Valor) -> Valor:
    if campo not in CAMPOS:
        raise ValueError(f'Campo não editável ou desconhecido: {campo}')
    tipo = CAMPOS[campo][0]
    if tipo is str:
        if not isinstance(valor, str) or '\x00' in valor:
            raise ValueError('Informe uma string sem caracteres NUL.')
        return valor
    if tipo is date:
        if isinstance(valor, datetime):
            raise ValueError('Informe uma data, sem horário.')
        if isinstance(valor, date):
            return valor
        for formato in ('%Y-%m-%d', '%d/%m/%Y', '%d/%m/%y'):
            try:
                return datetime.strptime(str(valor), formato).date()
            except ValueError:
                pass
        raise ValueError('Data inválida. Use DD/MM/AAAA ou AAAA-MM-DD.')
    if isinstance(valor, bool):
        raise ValueError('Valor booleano não permitido.')
    if tipo is int:
        numero = int(str(valor))
        if numero <= 0:
            raise ValueError('A resolução deve ser positiva.')
        return numero
    numero_float = float(str(valor).replace(',', '.'))
    if campo in UNKNOWN_ACQUISITION_FIELDS and math.isnan(numero_float):
        return numero_float
    if not math.isfinite(numero_float):
        raise ValueError('O valor deve ser finito.')
    if campo == 'intervalo' and numero_float <= 0:
        raise ValueError('O intervalo deve ser positivo.')
    if campo in ('fc_pb', 'fc_pa') and numero_float < 0:
        raise ValueError('A frequência não pode ser negativa.')
    return numero_float


def _grupo(arquivo: h5py.File) -> h5py.Group:
    formato = _texto(arquivo.attrs.get('format', ''))
    if formato != 'waitsowi.signal1d':
        raise ValueError(f'Formato HDF5 não suportado: {formato!r}')
    grupo = arquivo.get('signal1d')
    if not isinstance(grupo, h5py.Group):
        raise ValueError('Grupo signal1d não encontrado.')
    dados = grupo.get('valores')
    if not isinstance(dados, h5py.Dataset) or dados.ndim != 1:
        raise ValueError('Dataset signal1d/valores inválido.')
    return grupo


def _assinatura(caminho: Path) -> tuple[int, int, int, int, int]:
    st = caminho.stat()
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


class EditorHDF5:
    """Acumula alterações em memória; salvar() efetiva, cancelar() descarta."""

    def __init__(self, arquivo: Caminho) -> None:
        self.arquivo = Path(arquivo).expanduser().resolve(strict=True)
        self._original: dict[str, Valor | None] = {}
        self._pendentes: dict[str, Valor] = {}
        self._ler()

    def _ler(self) -> None:
        assinatura = _assinatura(self.arquivo)
        with h5py.File(self.arquivo, 'r') as h5:
            attrs = _grupo(h5).attrs
            original: dict[str, Valor | None] = {}
            for campo in CAMPOS:
                original[campo] = (_converter(campo, _texto(attrs[campo]))
                                   if campo in attrs else None)
        if assinatura != _assinatura(self.arquivo):
            raise RuntimeError('Arquivo alterado durante a leitura.')
        self._original = original
        self._assinatura = assinatura

    def consultar(self, campo: str) -> Valor | None:
        if campo not in CAMPOS:
            raise ValueError(f'Campo desconhecido: {campo}')
        return self._pendentes.get(campo, self._original[campo])

    def listar(self) -> dict[str, Valor | None]:
        return {campo: self.consultar(campo) for campo in CAMPOS}

    def atualizar(self, campo: str, valor: Valor) -> None:
        convertido = _converter(campo, valor)
        original = self._original[campo]
        if convertido == original or (isinstance(convertido, float) and math.isnan(convertido)
                                      and isinstance(original, float) and math.isnan(original)):
            self._pendentes.pop(campo, None)
        else:
            self._pendentes[campo] = convertido

    @property
    def alterados(self) -> tuple[str, ...]:
        return tuple(self._pendentes)

    def cancelar(self) -> None:
        self._pendentes.clear()

    def salvar(self) -> None:
        if not self._pendentes:
            return
        if _assinatura(self.arquivo) != self._assinatura:
            raise RuntimeError('Arquivo alterado externamente; reabra o editor.')
        fd, nome = tempfile.mkstemp(prefix='.edita_hdf5_', suffix='.tmp',
                                    dir=self.arquivo.parent)
        os.close(fd)
        temporario = Path(nome)
        try:
            shutil.copy2(self.arquivo, temporario)
            with h5py.File(temporario, 'r+') as h5:
                attrs = _grupo(h5).attrs
                for campo, valor in self._pendentes.items():
                    attrs[campo] = valor.isoformat() if isinstance(valor, date) else valor
                h5.flush()
            # Use a writable descriptor for cross-platform fsync.
            with temporario.open('r+b') as f:
                os.fsync(f.fileno())
            if _assinatura(self.arquivo) != self._assinatura:
                raise RuntimeError('Arquivo alterado externamente durante a gravação.')
            os.replace(temporario, self.arquivo)
        finally:
            temporario.unlink(missing_ok=True)
        self._pendentes.clear()
        self._ler()


def atualizar_campo(arquivo: Caminho, campo: str, valor: Valor) -> None:
    """Atualiza e grava imediatamente um único campo."""
    editor = EditorHDF5(arquivo)
    editor.atualizar(campo, valor)
    editor.salvar()


def consultar_campo(arquivo: Caminho, campo: str) -> Valor | None:
    return EditorHDF5(arquivo).consultar(campo)


def _mostrar(valor: Valor | None) -> str:
    if valor is None:
        return '(ausente)'
    if isinstance(valor, float) and math.isnan(valor):
        return '(desconhecido)'
    if isinstance(valor, date):
        return valor.strftime('%d/%m/%Y')
    return repr(valor) if isinstance(valor, str) else str(valor)


def editar_interativamente(arquivo: Caminho) -> None:
    editor = EditorHDF5(arquivo)
    campos = tuple(CAMPOS)
    while True:
        print(f'\nArquivo: {editor.arquivo}')
        for i, campo in enumerate(campos, 1):
            marca = '*' if campo in editor.alterados else ' '
            print(f'{i:2d}. {marca} {campo:20s} {_mostrar(editor.consultar(campo))}')
        print('\nS - Salvar e sair | X - Sair sem salvar | * - Alterado')
        opcao = input('Opção: ').strip().lower()
        if opcao == 'x':
            editor.cancelar()
            print('Nenhuma alteração gravada.')
            return
        if opcao == 's':
            editor.salvar()
            print('Edição concluída.')
            return
        try:
            indice = int(opcao)
            if not 1 <= indice <= len(campos):
                raise ValueError('Opção inválida.')
            campo = campos[indice - 1]
            print(CAMPOS[campo][1])
            entrada = input('Novo valor (Enter mantém; /vazio limpa texto; nan = aquisição desconhecida): ')
            if entrada == '':
                continue
            if entrada == '/vazio' and CAMPOS[campo][0] is str:
                entrada = ''
            editor.atualizar(campo, entrada)
        except (ValueError, OverflowError) as erro:
            print(f'Erro: {erro}')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arquivo', type=Path, help='Arquivo HDF5 Signal1D')
    args = parser.parse_args()
    try:
        editar_interativamente(args.arquivo)
    except (KeyboardInterrupt, EOFError):
        print('\nEdição interrompida.')
        return 130
    except (OSError, ValueError, RuntimeError, OverflowError) as erro:
        print(f'Erro: {erro}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
