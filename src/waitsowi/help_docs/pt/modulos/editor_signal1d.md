# Editor Signal1D

## Descrição

Exibe e permite editar os metadados de um Signal1D durante a execução do diagrama. Está na categoria Pré-processamento. As amostras propriamente ditas não aparecem no diálogo.

## Entradas e saídas

- Entrada: um Signal1D (inclusive vazio).
- Saída: Signal1D com as mesmas amostras brutas, quantidade e intervalo de amostragem.
- Somente leitura: quantidade de valores, intervalo, taxa de amostragem, Nyquist e duração nominal; as três últimas grandezas só se aplicam ao eixo temporal em segundos.
- Editáveis: versão dos metadados, domínio, resolução, frequências de corte de aquisição, origem e unidade do eixo, inclinação e offset de calibração, unidade física, ganho do amplificador, data e local de aquisição, identificação, pesquisador e três campos livres.

## Configuração

Não há parâmetros de configuração persistentes. Conecte uma fonte ou processamento e execute a fonte para abrir a janela modal. Use a barra de rolagem para acessar todos os campos.

- Atualizar: valida e fecha a janela; envia a jusante um novo Signal1D com os metadados editados. Campos inválidos precisam ser corrigidos antes de confirmar.
- Cancelar, Esc ou fechar a janela: descarta as alterações, fecha e envia o sinal de entrada sem alterações.
- Datas: AAAA-MM-DD ou DD/MM/AAAA. Inteiros positivos; números finitos, exceto nan para cortes de aquisição e ganho desconhecidos. Cortes não podem ser negativos.
- Domínio é um código (tempo, frequencia, deslocamento ou personalizado). Alterá-lo, ou alterar a unidade do eixo, não converte a coordenada nem a taxa de amostragem. Unidade do eixo vazia é inferida pelo Signal1D.
- Alterar inclinação ou offset não muda as amostras brutas, mas muda os valores calibrados utilizados por outros módulos. A versão dos metadados não altera o formato HDF5.

## Exemplo

Abra exemplos/editor_signal1d.json e clique na fonte senoidal. Altere a identificação e confirme. Para guardar as alterações permanentemente, conecte Salva HDF5 à saída do editor e escolha um novo arquivo. O arquivo de origem não é reescrito e os metadados editados não ficam armazenados no JSON do diagrama.
