# Waitsowi 0.6.0 — Editor Signal1D

Pacote incremental sobre a versão 0.5.4, contendo somente arquivos novos ou
modificados, com caminhos relativos à raiz. Não é instalador nem projeto
completo. Nenhuma alteração foi realizada no GitHub.

## Novo módulo

Editor Signal1D (Signal1D Editor), em Pré-processamento, recebe um Signal1D
e envia um Signal1D. O formulário é modal e possui rolagem. Abre quando a
fonte do diagrama é executada e os dados chegam ao editor, não ao inserir
o bloco. Atualizar valida os campos, fecha e envia o sinal editado.
Cancelar, Esc e fechar a janela descartam as alterações, fecham a janela
e deixam passar o sinal sem alterações.

Todos os 18 metadados armazenados editáveis são mostrados. Somente leitura:
quantidade de valores, intervalo, taxa de amostragem, Nyquist e duração
nominal (as três últimas apenas para eixo temporal em segundos). O vetor
de amostras não é mostrado e não pode ser editado. Alterar domínio, origem,
unidades ou calibração corrige a interpretação dos dados, não reamostra nem
converte as amostras brutas. Os valores calibrados posteriores podem mudar.
A edição de versão dos metadados não modifica a versão do esquema HDF5.

Datas aceitam AAAA-MM-DD ou DD/MM/AAAA. Campos inteiros devem ser positivos.
Números devem ser finitos, exceto nan para cortes de aquisição e ganho
desconhecidos. Cortes negativos são inválidos; os valores são preservados
individualmente sem inversão automática. Unidade do eixo vazia é inferida
pelo construtor. Dados inválidos mantêm o formulário aberto para correção.

Não há alteração automática no arquivo original, nem persistência das
edições no JSON do diagrama. Para guardar os metadados, conecte Salva HDF5
e escolha outro arquivo. Não foram alterados formatos de dados ou
dependências Python.

## Instalação local (Ubuntu/Linux Mint)

Preserve as alterações locais e faça um backup da versão 0.5.4 antes de
extrair o pacote. Ajuste o caminho do download se necessário:

    cd ~/meus_projetos_dev/waitsowi
    uv run --locked python scripts/nova_versao.py --check
    tar -xzvf ~/Downloads/waitsowi_0_6_0.tar.gz
    uv sync --locked
    uv run --locked python scripts/nova_versao.py --check
    uv run --locked python scripts/verifica_documentacao.py
    PYTHONPATH=src/waitsowi uv run --locked python -m unittest -v test_editor_signal1d
    uv run --locked python scripts/testes_cientificos.py
    uv run --locked python src/waitsowi/main.py --release-self-test
    uv run --locked python src/waitsowi/main.py

A segunda verificação de versão deve indicar Version consistent: 0.6.0.

## Validação manual

1. Abra exemplos/editor_signal1d.json e execute o gerador senoidal.
2. Confira quantidade 1.000, intervalo 0,001 s, taxa 1.000 Hz,
   Nyquist 500 Hz e duração 1 s. Os campos somente leitura não podem
   ser editados. Percorra todos os metadados por rolagem.
3. Altere identificação, data, unidade e inclinação. Clique Atualizar:
   a janela fecha e o visualizador recebe o sinal com a nova calibração.
4. Execute novamente, faça uma edição e clique Cancelar: a janela fecha
   e o visualizador recebe o sinal original.
5. Experimente resolução zero ou data inválida. Atualizar deve informar
   erro sem fechar a janela; corrija o valor ou cancele.
6. Conecte Salva HDF5, escolha um arquivo novo, confirme edições e confira
   leitura posterior com Lê HDF5. Verifique também a interface em inglês.

## Validação realizada

- Python 3.12.16. Seis testes novos passaram; um teste HDF5 foi ignorado
  por falta de h5py. Os botões e a validação foram testados com componentes
  simulados (sem interface gráfica real).
- Suíte científica: 103 entradas, 95 aprovadas, 2 ignoradas, 6 erros por
  dependências h5py/wfdb ausentes. As mesmas seis entradas já apresentavam
  erros na base 0.5.4 neste ambiente.
- 57 tópicos de Help bilíngue, consistência da versão, lockfile offline e
  sintaxe dos fontes aprovados.
- Interface gráfica real, HDF5 e empacotamento de binários deverão ser
  testados localmente. Nenhuma publicação, commit ou tag foi realizada.
