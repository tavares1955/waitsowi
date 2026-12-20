# Waitsowi 0.5.3 – Sonificar por até 10 minutos (atualização local)

Pacote incremental preparado sobre a versão 0.5.2 fornecida. Contém somente
arquivos novos e modificados, com caminhos relativos à raiz do projeto.
Não é um instalador nem um repositório completo. Nenhuma alteração no GitHub.

## Alterações

- Sonificar / Sonify aceita até 600 s de áudio após aplicar a velocidade
  (anteriormente 120 s). Registros maiores são rejeitados, não truncados.
- Frequência de 44.100 Hz, PCM mono de 16 bits, normalização, volume e velocidade
  permanecem inalterados. A reprodução é assíncrona e Parar áudio continua disponível.
- A preparação ainda é síncrona: em registros longos pode haver uma pausa da
  interface antes do início da reprodução.
- A duração máxima corresponde a 26.460.000 amostras e um WAV temporário de
  52.920.044 bytes (aproximadamente 50,47 MiB). Um vetor float64 reamostrado
  ocupa cerca de 202 MiB; os vetores auxiliares e o sinal original aumentam
  o consumo real de RAM. O arquivo temporário é excluído pelo gerenciador
  de reprodução conforme o ciclo normal.
- Não há mudanças de dependências, parâmetros de diagramas ou esquemas HDF5/JSON.

## Instalação no computador local (Ubuntu / Linux Mint)

1. Faça backup da versão 0.5.2 e preserve alterações locais.
2. Na raiz do projeto 0.5.2, confirme a versão:

       uv run --locked python scripts/nova_versao.py --check

3. Descompacte o pacote sobre o projeto:

       tar -xzf /caminho/para/waitsowi_0_5_3.tar.gz

4. Sincronize e valide:

       uv sync --locked
       uv run --locked python scripts/nova_versao.py --check
       uv run --locked python scripts/verifica_documentacao.py
       PYTHONPATH=src/waitsowi uv run --locked python -m unittest -v test_sonificar
       uv run --locked python scripts/testes_cientificos.py
       uv run --locked python src/waitsowi/main.py --release-self-test

5. Inicie o software:

       uv run --locked python src/waitsowi/main.py

## Teste manual do áudio

- Confirme que paplay e o dispositivo de áudio padrão estão funcionando
  (caso necessário, sudo apt install pulseaudio-utils).
- Abra exemplos/sonificar.json, comece com volume baixo e confirme o tom de 440 Hz.
- Configure o gerador: frequência 440 Hz, amostragem 4.000 Hz, duração 599 s;
  mantenha a velocidade 1. Execute e use Parar áudio.
- Repita com duração de 600 s (deve iniciar) e 601 s (deve exibir a mensagem de
  limite). Use Parar áudio entre as execuções aceitas.
- Configure duração de 1200 s e velocidade 2 (deve aceitar e reproduzir por até
  600 s, com frequência aproximada de 880 Hz). Interrompa a reprodução para não
  precisar esperar os dez minutos.
- Observe o tempo de preparação e o consumo de RAM, sobretudo em computadores
  com 8 GB ou menos. Opcionalmente, deixe uma reprodução de 600 s terminar para
  confirmar a limpeza do arquivo temporário e a mensagem de conclusão.

## Validação realizada

- Python 3.12.16, ambiente sem todas as dependências do uv.lock.
- 10/10 testes de Sonificar passaram, inclusive a conversão não constante de
  1200 s à velocidade 2, conferência de frequência, PCM16 e cabeçalho WAV
  com 26.460.000 amostras.
- Suíte científica: 86 entradas, 80 sem erros, seis erros de dependências ausentes
  (h5py e wfdb), exatamente os mesmos da versão 0.5.2 no ambiente utilizado.
- 56 tópicos de Help PT/EN: zero erros. Compilação de sintaxe, consistência de
  versão e uv lock --check --offline passaram.
- A reprodução audível, a interface gráfica interativa e o desempenho em
  hardware com menos memória não foram validados aqui; realize os testes locais
  antes de qualquer publicação. Não foram gerados binários nem tags.
