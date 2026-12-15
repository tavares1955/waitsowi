# Lê HDF5

## Descrição

Lê um arquivo HDF5 compatível com o formato Waitsowi.

## Entradas e saídas

Entradas: 0. Saídas: 1. Inicie a execução clicando no bloco fonte.

## Configuração

Abra a configuração com duplo clique. Confira os parâmetros e unidades antes de executar.

Valores iniciais (ajuste conforme o experimento):

- arquivo: (vazio)

## Exemplo

Use este módulo como fonte e conecte um visualizador.

Arquivos nativos antigos (esquema 1) podem omitir frequências de corte e ganho do amplificador. Esses campos são lidos como NaN (desconhecido), sem alterar o arquivo original. A origem ausente do eixo é zero e a unidade ausente é inferida pelo domínio.
