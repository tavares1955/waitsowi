# Waitsowi 0.4.2 — atualização local incremental

Este pacote contém exclusivamente arquivos novos ou modificados em relação à árvore completa 0.4.1. Faça backup e feche o Waitsowi antes de extrair. Nenhuma dependência externa nova foi acrescentada e não há modificação no GitHub.

## Instalação

No terminal, ajuste o caminho do arquivo baixado se necessário:

```bash
cd ~/meus_projetos_dev/waitsowi
uv run --locked python src/waitsowi/main.py --version
tar -tzf ~/Downloads/waitsowi_0_4_2.tar.gz
tar -xzf ~/Downloads/waitsowi_0_4_2.tar.gz
uv sync --locked
uv run --locked python src/waitsowi/main.py --version
```

A primeira versão deve ser 0.4.1 e a última, 0.4.2. Não é necessário clonar, atualizar ou publicar nenhum repositório. Os diagramas JSON e arquivos HDF5 existentes permanecem compatíveis.

## Juntar / Join

O módulo é disponibilizado na categoria Pré-processamento da biblioteca lateral e dos menus de inserção. Ele recebe dois Signal1D, de comprimentos que podem ser diferentes, e produz um terceiro com N1 + N2 amostras. Conecte o primeiro sinal à porta 1 (superior) e o segundo à porta 2 (inferior); execute as fontes em qualquer ordem. Não há parâmetros configuráveis.

Os sinais devem ser não vazios e possuir o mesmo domínio, unidade física, unidade do eixo e intervalo de amostragem (tolerância relativa de 10⁻⁹). As amostras são calibradas separadamente; a saída armazena os valores físicos com inclinação 1 e offset 0. O primeiro sinal fornece a origem, intervalo e demais metadados. A origem da segunda entrada é ignorada: sua primeira amostra passa a ocupar a coordenada origem + N1 × intervalo. Não há sobreposição, lacunas, interpolação, reamostragem ou suavização. Descontinuidades podem afetar análises posteriores; os dados originais devem ser mantidos para rastreabilidade de ambas as aquisições.

## Teste inicial

Abra exemplos/juntar.json e execute os dois geradores: uma senoide de 1 s e uma onda quadrada de 0,5 s. O Visualizador mostrará ambas em sequência, totalizando 1500 amostras a 1000 Hz. A ajuda contextual (F1) está disponível em português e inglês.

## Validação local

```bash
uv run --locked python scripts/testes_cientificos.py
uv run --locked python scripts/verifica_documentacao.py
uv run --locked python scripts/nova_versao.py --check
uv lock --check
uv run --locked python src/waitsowi/main.py --release-self-test
uv run --locked python src/waitsowi/main.py
```

O teste interativo da interface gráfica deve ser realizado no seu Ubuntu. Não foram gerados executáveis nem tags ou releases.
