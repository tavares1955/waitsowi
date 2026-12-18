# Waitsowi 0.4.1 — atualização local incremental

Este pacote é destinado à instalação sobre a árvore **completa da versão 0.4.0**. Não é uma distribuição completa nem foi publicado no GitHub. Nenhum arquivo de configuração pessoal, ambiente virtual, banco de dados experimental ou metadado Git precisa ser substituído.

## Instalação

Faça backup do projeto antes de atualizar. Feche o Waitsowi e execute no diretório raiz (ajuste o caminho do arquivo compactado):

```bash
cd ~/meus_projetos_dev/waitsowi
uv run --locked python src/waitsowi/main.py --version
tar -tzf ~/Downloads/waitsowi_0_4_1.tar.gz
tar -xzf ~/Downloads/waitsowi_0_4_1.tar.gz
uv sync --locked
uv run --locked python src/waitsowi/main.py --version
```

A primeira versão exibida deve ser 0.4.0 e a última, 0.4.1. Nenhuma nova dependência foi acrescentada.

## Nova organização

No grupo **Análise temporal** (biblioteca lateral, menu Módulos e menu contextual de inserção):

1. Estatísticas temporais — tabela do registro inteiro.
2. Estatísticas por janelamento — uma série uniforme da medida escolhida.
3. Detecção de eventos — máscara temporal 0/1 de picos ou cruzamentos.
4. Estatísticas de eventos — contagem, taxa e estatísticas das amplitudes calibradas nos instantes marcados.
5. Análise de intervalos entre eventos — tabela e histograma de intervalos completos em ms.
6. Energia Acumulada — módulo existente.
7. Potência móvel — módulo existente.
8. Correlação cruzada — módulo Correlação existente, com novo rótulo.
9. Autocorrelação — módulo existente.

O módulo Estatísticas de pulsos não é oferecido para nova inserção, mas permanece operacional em diagramas antigos, sem migração de parâmetros ou identificadores. O identificador interno Correlação também foi preservado. Os esquemas JSON e HDF5 não mudaram.

## Teste inicial

Abra o arquivo `exemplos/analise_temporal.json` no aplicativo; clique uma vez no gerador senoidal de 10 Hz. Observe a forma de onda, os marcadores de picos positivos, o RMS por janelas, a tabela global, a tabela de amplitudes nos eventos e o histograma de intervalos de aproximadamente 100 ms.

Para montar manualmente o fluxo de eventos, conecte o sinal original à porta 1 de Estatísticas de eventos e, em paralelo, ao detector. A saída do detector vai para a porta 2 e para Análise de intervalos entre eventos. O detector também pode alimentar Visualizador ou Salva HDF5.

Os marcadores representam instantes, não durações de eventos. Não há estimativa de largura dos eventos, nem um detector QRS especializado ou validado clinicamente. Ajuste os parâmetros de detecção e verifique os marcadores em cada experimento. As janelas incompletas são descartadas; medidas indefinidas ficam como NaN na saída por janelamento ou Não disponível nas tabelas.

## Validação automatizada

```bash
uv run --locked python scripts/testes_cientificos.py
uv run --locked python scripts/verifica_documentacao.py
uv run --locked python scripts/nova_versao.py --check
uv lock --check
uv run --locked python src/waitsowi/main.py --release-self-test
uv run --locked python src/waitsowi/main.py
```

O teste interativo de menus, diálogos e janelas gráficas deve ser feito no seu Ubuntu com ambiente gráfico, alternando entre português e inglês. Não foi criada tag, executável, release ou alteração no GitHub.
