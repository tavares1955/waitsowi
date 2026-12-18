# Estatísticas de eventos

## Descrição

Conta os eventos, calcula taxa = contagem/duração nominal do registro (N·Δt em segundos) e resume os valores calibrados, com sinal, nos instantes marcados: média, mediana, desvio padrão populacional, mínimo, máximo e IQR. Não estima largura, início/fim ou amplitude pico a pico de cada evento.

## Entradas e saídas

Duas entradas: porta 1 (superior) sinal original; porta 2 (inferior) máscara 0/1 de Detecção de eventos, com unidade 1. Os eixos devem coincidir. Sem saída; exibe tabela. Sem eventos, amplitudes são Não disponível.

## Configuração

Sem parâmetros próprios. Ajuste Detecção de eventos conforme o fenômeno e verifique a máscara antes de interpretar.

## Exemplo

Conecte Gerador senoidal à porta 1 e também a Detecção de eventos; conecte a saída do detector à porta 2. Execute o gerador.

