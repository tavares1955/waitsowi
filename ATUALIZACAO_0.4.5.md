# Waitsowi 0.4.5 — atualização local incremental

Este pacote contém exclusivamente arquivos novos ou modificados em relação à árvore completa 0.4.2. Faça backup e feche o Waitsowi antes de extrair. Nenhuma dependência externa foi acrescentada. Nenhum envio ao GitHub, tag, release ou binário foi gerado.

## Instalação

```bash
cd ~/meus_projetos_dev/waitsowi
uv run --locked python src/waitsowi/main.py --version
tar -tzf ~/Downloads/waitsowi_0_4_5.tar.gz
tar -xzf ~/Downloads/waitsowi_0_4_5.tar.gz
uv sync --locked
uv run --locked python src/waitsowi/main.py --version
```

A primeira versão deve ser 0.4.2 e a última 0.4.5. Ajuste o caminho do pacote baixado caso necessário. Não é preciso aplicar versões intermediárias.

## Categoria Ruído / Noise

Os sete módulos são fontes sem entrada e produzem um Signal1D temporal; podem ser usados isoladamente ou somados a sinais experimentais com Somador. Cada fonte pode ser configurada por duplo clique e executada por clique simples. Todos permitem configurar a amostragem (inicial 1000 Hz), duração (10 s) e unidade física (V). Para somar a outro sinal, iguale comprimento, intervalo de amostragem e unidade; os eixos devem estar alinhados.

| Módulo | PSD ou modelo | Configuração complementar inicial |
|---|---|---|
| Ruído branco | f⁰ | RMS 1, semente -1 |
| Ruído rosa | f⁻¹ | RMS 1, semente -1 |
| Ruído marrom | f⁻² | RMS 1, semente -1 |
| Ruído azul | f¹ | RMS 1, semente -1 |
| Ruído violeta | f² | RMS 1, semente -1 |
| Ruído impulsivo | espículas ±A de uma amostra | magnitude 5, probabilidade 0,01 por amostra, semente -1 |
| Deriva de linha de base | A sen(2πft) + bt | pico 0,5, frequência 0,2 Hz, taxa linear 0 unidade/s |

A semente -1 gera nova realização a cada execução; de 0 a 4294967295 repete o registro no mesmo ambiente e configuração. Os ruídos coloridos são registros finitos com média próxima de zero e RMS configurável. O marrom é uma síntese espectral de f⁻²; não é uma caminhada aleatória ilimitada. A deriva não usa semente. O gerador de ruído antigo fica oculto no menu de inserção, mas permanece registrado sem alteração de seu comportamento, mantendo diagramas existentes.

## Experimento inicial

Abra exemplos/ruido.json e execute as duas fontes (uma senoide e ruído rosa de RMS 0,3 V, semente 42). Observe a forma de onda contaminada e a PSD Welch. Para comparar as cores, conecte-as individualmente à PSD Welch e use registros longos. Consulte a ajuda F1 de cada módulo em português ou inglês.

## Validação na máquina local

```bash
uv run --locked python scripts/testes_cientificos.py
uv run --locked python scripts/verifica_documentacao.py
uv run --locked python scripts/nova_versao.py --check
uv lock --check
uv run --locked python src/waitsowi/main.py --release-self-test
uv run --locked python src/waitsowi/main.py
```

Teste a biblioteca, os menus, a configuração e a execução interativa. Os diagramas JSON schema 2 e HDF5 schema 1 não foram alterados.

### Resultado da verificação deste pacote

11 testes específicos de ruído passaram (incluindo inclinação de PSD, RMS, semente, deriva e integração do diagrama). A documentação bilíngue tem 55 tópicos sem erros. Verificações da versão e do lock offline passaram. A suíte geral executou 76 entradas: 70 aprovadas, seis erros por ausência de h5py e wfdb, exatamente os mesmos erros encontrados na base 0.4.2 neste ambiente. Não foi possível instalar as dependências fixadas pelo lock offline; o self-test completo e a interface gráfica ficam para a máquina local.
