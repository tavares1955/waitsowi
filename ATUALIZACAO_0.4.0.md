# Waitsowi 0.4.0 — atualização incremental para testes locais

Esta atualização parte do pacote waitsowi0_3_0_released.tar.gz fornecido pelo
mantenedor. Não é uma publicação no GitHub. Não contém .git, .venv,
executáveis, caches ou arquivos não alterados. Nenhum arquivo antigo precisa
ser removido.

## 1. Aplicação (Ubuntu / Linux)

Feche o Waitsowi. Confira se está na raiz do projeto original 0.3.0,
onde estão pyproject.toml, uv.lock e src/waitsowi. Preserve suas alterações
locais: copie o projeto ou faça backup dos arquivos que serão sobrescritos.

    cd ~/meus_projetos_dev/waitsowi
    uv run --locked python src/waitsowi/main.py --version

A saída esperada antes da atualização é Waitsowi 0.3.0. Ajuste o caminho
abaixo para a localização do arquivo baixado.

    PACOTE="$HOME/Downloads/waitsowi_0_4_0.tar.gz"
    tar -tzf "$PACOTE"
    tar -xzf "$PACOTE" -C "$PWD"
    uv sync --locked

Os dois comandos tar primeiro listam e depois extraem os arquivos novos ou
alterados diretamente sobre a raiz existente. Não execute na pasta src.
A sincronização instala o wfdb (4.3.1 no lockfile) e suas dependências
no ambiente Python 3.12, sem modificar uv.lock.

## 2. Verificação antes da interface gráfica

    uv run --locked python src/waitsowi/main.py --version
    uv run --locked python scripts/nova_versao.py --check
    uv lock --check
    uv run --locked python scripts/verifica_documentacao.py
    uv run --locked python scripts/testes_cientificos.py
    uv run --locked python src/waitsowi/main.py --release-self-test

A versão deve ser 0.4.0; a ajuda deve informar 42 tópicos sem erros e
a suíte, 81 testes aprovados. O self-test não abre janela; sucesso
é indicado por código de saída zero.

    uv run --locked python src/waitsowi/main.py

## 3. Teste visual imediato sem internet

Foram incluídos arquivos sintéticos, não fisiológicos:

- exemplos/wfdb_demo.hea: cabeçalho de dois canais a 360 Hz;
- exemplos/wfdb_demo.dat: amostras digitais intercaladas em formato 16;
- exemplos/wfdb_demo.json: diagrama com dois leitores e visualizadores.

Inicie o Waitsowi na raiz como no passo 2. Abra o diagrama pelo menu
Arquivo. Clique no corpo de cada Lê WFDB. O primeiro canal deve exibir
uma senoide de 5 Hz e amplitude de 1 mV; o segundo, uma senoide de 20 Hz
e amplitude de 0,5 mV. Cada canal contém 3600 amostras (10 s). Em caso
de diretório de trabalho diferente, corrija o caminho do cabeçalho na
configuração dos blocos. Conecte um FFT ou PSD Welch ao canal para
conferir a frequência dominante.

## 4. Teste com dados reais

Uma opção é o registro 100 do MIT-BIH Arrhythmia Database, no PhysioNet:
https://physionet.org/content/mitdb/1.0.0/

Baixe 100.hea e 100.dat para a mesma pasta. Busque Lê WFDB na biblioteca
(Entrada e saída). Configure:

- arquivo: caminho de 100.hea;
- canal: 0;
- quadro inicial: 0;
- quadro final: 3600.

Conecte o leitor ao Visualizador e clique no leitor. O trecho deve ter
3600 amostras, frequência de amostragem de 360 Hz, eixo em segundos e
amplitude em mV. A configuração canal 1 importa a outra derivação.
Quadro final 0 indica o final do registro. Para arquivos longos, inicie
com um trecho. Para converter para HDF5, conecte Salva HDF5 e escolha
outro arquivo .h5.

O cabeçalho, não o .dat, é a entrada deste plugin. Canais e índices
começam em zero; o quadro final é exclusivo. A conversão usa os valores
físicos retornados pela biblioteca WFDB e não duplica a calibração.

## 5. Escopo e validação

A versão inicial lê registros locais de segmento único, incluindo os
multiplexados. As anotações WFDB (.atr e outras), os registros
multissegmento e o download direto de dados ainda não são suportados.
Amostras ausentes/não finitas não são substituídas; escolha um trecho
válido. Os metadados de calibração são documentados em DATA_FORMAT.md.
O eixo, a unidade e a calibração são preservados na exportação HDF5
sem alteração dos esquemas atuais.

Validação realizada em Linux com Python 3.12.16 e wfdb 4.3.1:
- 81 testes científicos aprovados, incluindo 9 específicos do WFDB;
- 42 tópicos de ajuda conferidos em português e inglês;
- consistência de versão, lockfile, dependências e self-test aprovados;
- teste do diagrama sintético: frequências dominantes corretas (5 e 20 Hz);
- leitura do registro real MIT-BIH 100, canal 0, 3600 amostras a 360 Hz.

Não foram testados nesta etapa a interface gráfica interativa, a
compilação Nuitka, os instaladores, Windows ou macOS. As opções de
compilação foram preparadas para incluir WFDB em futuras distribuições,
mas a revisão de licenças e das bibliotecas nativas ainda será necessária
antes da publicação de binários.

Nenhum commit, push, pull, tag ou release do GitHub é necessário para
usar esta atualização. Os documentos históricos da versão 0.3.0
permanecem intactos.
