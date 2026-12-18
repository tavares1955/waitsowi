# Lê WFDB

## Descrição
Importa uma série temporal de um registro WFDB local, como os disponibilizados no PhysioNet, usando a biblioteca oficial wfdb (Waveform Database). Selecione o cabeçalho .hea e mantenha os arquivos de amostras referenciados (normalmente .dat) juntos na pasta do registro ou em seus subdiretórios.

## Entradas e saídas
- Entradas: nenhuma (módulo fonte).
- Saída: um Signal1D temporal, com os valores físicos na unidade do canal (por exemplo, mV), sem aplicar novamente a calibração.
- Um bloco por canal; para comparar duas derivações use dois blocos configurados com o mesmo arquivo.

## Configuração
- Cabeçalho WFDB (.hea): selecione o arquivo com Procurar. Também é possível digitar o caminho do registro sem a extensão .hea.
- canal: índice começando em 0; 0 é o primeiro canal descrito no cabeçalho, 1 o segundo.
- Quadro inicial (base 0): primeiro quadro incluído. Padrão 0.
- Quadro final (exclusivo; 0 = fim): primeiro quadro não incluído; 0 lê até o final. Use intervalos menores para registros longos.

Em registros comuns existe uma amostra por canal e por quadro. Se houver várias amostras por quadro, todas são preservadas; a taxa efetiva é a frequência dos quadros multiplicada pelo número de amostras por quadro do canal. O eixo de tempo começa na posição do trecho em relação ao início do registro. A biblioteca WFDB converte valores digitais usando ganho ADC e baseline (p = (d − baseline)/ganho). Para metadados de ganho ou unidade omitidos, aplica as convenções WFDB (200 unidades ADC por unidade física e mV); tais valores não comprovam calibração experimental. Frequências de corte e ganho do amplificador não informados ficam desconhecidos (NaN). Se não houver data, usa-se o marcador 0001-01-01, não a data da importação.

Neste estágio, o módulo lê registros locais de segmento único, inclusive multiplexados e formatos binários suportados pela biblioteca WFDB. Não importa anotações (.atr, .qrs etc.), registros multissegmento, nem baixa arquivos da internet. Trechos com amostras ausentes ou não finitas são rejeitados, sem imputação nem remoção silenciosa.

## Exemplo
Para um ECG a 360 Hz, selecione 100.hea e mantenha 100.dat na mesma pasta. Configure canal 0, quadro inicial 0, quadro final 3600. Conecte Lê WFDB ao Visualizador e clique no corpo do módulo Lê WFDB para visualizar dez segundos (3600 amostras). Para converter o canal ao formato nativo, conecte também a Salva HDF5 e configure um arquivo .h5 distinto do original.

Consulte [PhysioNet](https://physionet.org/) para datasets e [documentação WFDB](https://wfdb.readthedocs.io/en/v4.1.2/wfdb.html) para o formato e a API.
