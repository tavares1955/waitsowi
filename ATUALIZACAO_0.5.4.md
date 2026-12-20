# Waitsowi 0.5.4 — CWT de até 2 GiB

Atualização incremental sobre a versão 0.5.3. O pacote contém apenas arquivos
novos ou modificados, com caminhos relativos à raiz. Não é instalador nem
repositório completo. Nenhuma alteração foi realizada no GitHub.

## Mudanças e política de memória

- A matriz de coeficientes complex128 usa 16 bytes por coeficiente. Seu limite
  absoluto passou de 512 MiB para 2 GiB (2.147.483.648 bytes), inclusive.
- Cálculo CWT, leitura e escrita de Signal2D HDF5 usam a mesma constante.
- Antes de alocar grandes vetores, estima-se a memória adicional necessária
  para CWT, inversa, potência, escalograma e operações HDF5 Signal2D.
  A estimativa inclui margem de 25% mais 64 MiB, além do espaço de trabalho
  estimado para o algoritmo. Não se conta novamente a matriz existente nas
  operações que não precisam criar uma segunda matriz.
- A consulta de RAM utiliza recursos nativos, sem nova dependência Python:
  Linux: MemAvailable e limites finitos de cgroup v2 em montagem padrão;
  Windows: GlobalMemoryStatusEx; macOS: estimativa por vm_stat.
- Se a consulta não estiver disponível, permanecem o limite absoluto e o
  tratamento de MemoryError. Uma verificação positiva não reserva RAM:
  outros processos podem utilizar memória entre a consulta e a alocação.
  O sistema operacional pode encerrar o processo em falta extrema de memória.
- Alertas em PT/EN informam dimensões e memória quando a estimativa é
  insuficiente; MemoryError recebe mensagem amigável. Reduza escalas ou
  duração ou libere RAM.
- Algoritmo matemático, complex128, execução síncrona, formatos JSON/HDF5 e
  funcionalidade de sonificação da versão 0.5.3 preservados. Arquivos HDF5
  válidos antigos permanecem aceitos, sujeitos à RAM disponível. Versões
  anteriores podem rejeitar arquivos com matriz descomprimida acima de 512 MiB.

## Instalação local (Ubuntu/Linux Mint)

Faça backup e preserve edições locais. Execute na raiz do Waitsowi 0.5.3:

    cd ~/meus_projetos_dev/waitsowi
    uv run --locked python scripts/nova_versao.py --check
    tar -xzf ~/Downloads/waitsowi_0_5_4.tar.gz
    uv sync --locked
    uv run --locked python scripts/nova_versao.py --check
    uv run --locked python scripts/verifica_documentacao.py
    PYTHONPATH=src/waitsowi uv run --locked python -m unittest -v test_wavelet_memory
    uv run --locked python scripts/testes_cientificos.py
    uv run --locked python src/waitsowi/main.py --release-self-test
    uv run --locked python src/waitsowi/main.py

Se o arquivo foi baixado em outro local, ajuste o caminho do tar.gz.
O resultado esperado da segunda verificação de versão é Version consistent: 0.5.4.
Não execute comandos de release, push ou tag para esta etapa local.

## Validação manual

1. Abra um diagrama de CWT e execute um sinal pequeno. Conecte também a
   reconstrução, potência, visualizador de escalograma e Salva HDF5.
2. Feche visualizadores desnecessários; leia o HDF5 salvo e compare os
   resultados com os do diagrama original.
3. Com RAM disponível suficiente, use 1.000 Hz, 65.536 amostras (65,536 s),
   2.048 escalas, 30–200 Hz, B=1,5 e C=1. A matriz tem exatamente 2 GiB.
   Recomenda-se pelo menos 5 GiB disponíveis antes desse teste manual;
   a visualização e a leitura simultânea demandam memória adicional.
4. Aumente para 65.537 amostras (65,537 s a 1.000 Hz) mantendo 2.048 escalas:
   o módulo deve recusar a matriz antes da alocação. Teste sem tentar
   esgotar a memória do computador; os testes automáticos simulam falta de RAM.
5. Reduza o número de escalas e confirme que o diagrama volta a executar.
6. Volte ao teste de sonificação de 600 s para confirmar a versão anterior.

## Validação realizada

- Python 3.12.16. Teste real em Linux: CWT de 2.147.483.648 bytes, 2.048
  escalas e 65.536 amostras; reconstrução com erro máximo aproximado de
  3,55e-15. Não é um benchmark de outros computadores.
- 9 testes novos executados com sucesso, 1 ignorado por ausência de h5py.
  Foram simuladas condições de pouca memória e falhas de alocação, inclusive
  consulta Windows/macOS e recuperação do grafo.
- Suíte científica: 96 entradas; 89 aprovadas, 1 ignorada e 6 erros por
  dependências h5py/wfdb ausentes. As mesmas seis entradas já falhavam na
  versão 0.5.3 neste ambiente.
- Verificação de versão, uv lock --check --offline, 56 tópicos de Help
  bilíngue e sintaxe dos fontes: aprovados.
- Testes HDF5 reais, renderização GUI, execução nativa Windows/macOS e
  empacotamento de binários devem ser realizados localmente. Nenhum teste
  tentou provocar esgotamento de RAM real.
