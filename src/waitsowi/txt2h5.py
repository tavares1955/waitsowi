#!/usr/bin/env python3
"""Converte arquivos Time(s)/Signal para o formato HDF5 do Waitsowi."""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from signal1d import Signal1D
from plugins._hdf5 import save_signal


def ler_txt(arquivo: Path) -> tuple[NDArray[np.float64], float]:
    with arquivo.open('r', encoding='utf-8-sig') as entrada:
        cabecalho = entrada.readline().split()
        if cabecalho != ['Time(s)', 'Signal']:
            raise ValueError('Cabeçalho esperado: Time(s) Signal')
        dados = np.loadtxt(entrada, dtype=np.float64, ndmin=2)
    if dados.shape[1] != 2 or dados.shape[0] < 2:
        raise ValueError('São necessárias duas colunas e pelo menos duas amostras.')
    if not np.isfinite(dados).all():
        raise ValueError('O arquivo contém NaN ou infinito.')
    tempo = dados[:, 0]
    diferencas = np.diff(tempo)
    if np.any(diferencas <= 0):
        raise ValueError('Os tempos devem ser estritamente crescentes.')
    intervalo = float((tempo[-1] - tempo[0]) / (len(tempo) - 1))
    if not np.allclose(diferencas, intervalo, rtol=1e-4, atol=0.0):
        raise ValueError('A amostragem não é uniforme.')
    if not np.isclose(tempo[0], 0.0, rtol=0.0, atol=intervalo * 1e-4):
        print(f'Aviso: tempo inicial {tempo[0]:g} s será normalizado para zero.', file=sys.stderr)
    return np.ascontiguousarray(dados[:, 1]), intervalo


def argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('entrada', type=Path, help='Arquivo TXT ou diretório de entrada')
    parser.add_argument('-o', '--saida', type=Path, help='Arquivo H5 de saída ou diretório de saída para conversão em lote')
    parser.add_argument('--resolucao', type=int, default=12)
    parser.add_argument('--inclinacao', type=float, default=1.0)
    parser.add_argument('--offset', type=float, default=0.0)
    parser.add_argument('--unidade', default='V')
    parser.add_argument('--data', type=date.fromisoformat, help='Data de aquisição AAAA-MM-DD; padrão da classe se omitida')
    parser.add_argument('--local', default='')
    parser.add_argument('--identificacao')
    parser.add_argument('--pesquisador', default='')
    for n in range(1, 4):
        parser.add_argument(f'--campo{n}', default='')
    parser.add_argument('--sobrescrever', action='store_true')
    return parser.parse_args()


def converter(origem: Path, destino: Path, args: argparse.Namespace) -> int:
    try:
        if destino == origem:
            raise ValueError('A saída não pode ser o arquivo de entrada.')
        if destino.suffix.lower() not in ('.h5', '.hdf5'):
            raise ValueError('A saída deve possuir extensão .h5 ou .hdf5.')
        if destino.exists() and not args.sobrescrever:
            raise FileExistsError(f'{destino} já existe. Use --sobrescrever.')
        valores, intervalo = ler_txt(origem)
        sinal = Signal1D(
            valores=valores, dominio='tempo', intervalo=intervalo,
            resolucao=args.resolucao, inclinacao=args.inclinacao,
            offset=args.offset, unidade=args.unidade,
            local_aquisicao=args.local,
            identificacao=args.identificacao or origem.stem,
            pesquisador=args.pesquisador, campo1=args.campo1,
            campo2=args.campo2, campo3=args.campo3,
            **({'data_aquisicao': args.data} if args.data is not None else {}),
        )
        save_signal(destino, sinal)
        print(f'Arquivo gerado: {destino}')
        print(f'Amostras: {valores.size}')
        print(f'Intervalo: {intervalo:.10g} s')
        print(f'Frequência: {1 / intervalo:.10g} Hz')
        return 0
    except (OSError, ValueError, TypeError, RuntimeError) as erro:
        print(f'Erro em {origem}: {erro}', file=sys.stderr)
        return 1


def main() -> int:
    args = argumentos()
    try:
        origem = args.entrada.expanduser().resolve(strict=True)
        if origem.is_file():
            if origem.suffix.lower() != '.txt':
                raise ValueError('O arquivo de entrada deve possuir extensão .txt.')
            destino = (args.saida or origem.with_suffix('.h5')).expanduser().resolve()
            return converter(origem, destino, args)
        if not origem.is_dir():
            raise ValueError('A entrada deve ser um arquivo ou diretório.')
        arquivos = sorted(p for p in origem.iterdir()
                          if p.is_file() and p.suffix.lower() == '.txt')
        if not arquivos:
            print(f'Nenhum arquivo TXT encontrado em {origem}', file=sys.stderr)
            return 1
        pasta = (args.saida or origem).expanduser().resolve()
        pasta.mkdir(parents=True, exist_ok=True)
        sucesso = 0
        falhas = 0
        destinos: set[Path] = set()
        for arquivo in arquivos:
            destino = (pasta / arquivo.with_suffix('.h5').name).resolve()
            print(f'\nConvertendo: {arquivo}')
            if destino in destinos:
                print(f'Erro: nomes de saída duplicados: {destino}', file=sys.stderr)
                falhas += 1
                continue
            destinos.add(destino)
            if converter(arquivo.resolve(), destino, args) == 0:
                sucesso += 1
            else:
                falhas += 1
        print(f'\nTotal: {len(arquivos)} | Convertidos: {sucesso} | Falhas: {falhas}')
        return 1 if falhas else 0
    except (OSError, ValueError, RuntimeError) as erro:
        print(f'Erro: {erro}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
