# Waitsowi 0.5.2 – Sonificar / Sonify (atualização local)

Este pacote incremental foi preparado sobre os arquivos fornecidos da versão 0.5.1.
Ele contém somente arquivos novos e modificados, com caminhos relativos à raiz
do projeto. Não é um instalador nem uma cópia completa do repositório.

## Atualização no Ubuntu / Linux Mint

1. Preserve as alterações locais e faça um backup da versão atual.
2. Na raiz do Waitsowi 0.5.1, extraia o pacote:

       tar -xzf /caminho/para/waitsowi_0_5_2.tar.gz

3. Garanta a presença do reprodutor de áudio do sistema:

       sudo apt install pulseaudio-utils
       command -v paplay

4. Sincronize e teste:

       uv sync --locked
       uv run --locked python scripts/nova_versao.py --check
       uv run --locked python scripts/verifica_documentacao.py
       uv run --locked python scripts/testes_cientificos.py
       uv run --locked python src/waitsowi/main.py --release-self-test
       uv run --locked python src/waitsowi/main.py

5. Abra exemplos/sonificar.json e clique no gerador. Deve ser reproduzido um
   tom de 440 Hz durante aproximadamente dois segundos. Comece com volume
   baixo. Configure velocidade 2 para obter 880 Hz por aproximadamente um
   segundo. Use Parar áudio durante a reprodução para testar a interrupção.

No Windows, a implementação usa Windows PowerShell/SoundPlayer. No Linux,
usa paplay e depende de uma sessão de som PulseAudio/PipeWire compatível.
No macOS utiliza afplay. Os reprodutores são executados sem abrir um aplicativo
de mídia e sem bloquear a interface durante a reprodução; a conversão é
síncrona. Não foram adicionadas dependências Python nem alterados os esquemas
de diagramas e HDF5.

## Validação realizada

- Oito testes novos do plugin passaram (conversão, frequência, duração,
  calibração, ganho, silêncio, rejeição de entradas inválidas, arquivo WAV,
  registro/traduções, ida e volta JSON, comandos de plataforma e ciclo de
  reprodução simulado).
- Suíte original: 76 entradas, 70 sem erros e seis erros de dependências.
- Suíte atualizada: 84 entradas, 78 sem erros e os mesmos seis erros por
  ausência de h5py e wfdb no ambiente de teste.
- Verificação da ajuda: 56 tópicos bilíngues, zero erros.
- Versões e lockfile consistentes (uv lock --check --offline).
- O ambiente de teste não tem um dispositivo de áudio acessível.
  A reprodução audível, a interface interativa e os binários Linux/Windows
  precisam ser validados localmente. Nenhuma publicação foi realizada.
