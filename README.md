Projeto para análise de medições de sinal celular (RSRP) na rodovia BR101 em Florianópolis-SC. O código agrega dados de múltiplos arquivos XLSX, calcula médias logarítmicas de RSRP, determina o Best Server por ponto (considerando RAN Sharing), gera mapas interativos de cobertura e histogramas, e exporta CSVs organizados com os resultados.

Descrição longa (opcional, para README ou seção mais detalhada):
Este projeto tem como objetivo analisar a cobertura de serviço móvel pessoal em trechos da BR101/SC.
Principais funcionalidades:

Leitura de arquivos XLSX de medições de sinal celular.

Agregação de RSRP médio por ponto físico, considerando Latitude, Longitude, MNC, EARFCN e PCI.

Cálculo do Best Server por MNC e Best Server geral, incluindo aplicação de RAN Sharing (MNC 99).

Geração de mapas interativos em HTML para cada operadora, Best Server e diferentes limiares de RSRP.

Criação de histogramas da distribuição de RSRP para cada operadora e para o Best Server geral.

Exportação de CSVs com RSRP médio agregado e Best Server por ponto, facilitando análises posteriores.

Tecnologias e bibliotecas utilizadas:

Python 3.x

pandas, numpy, matplotlib, folium, openpyxl

Uso:
Basta clonar o repositório, instalar as dependências com pip install -r requirements.txt e executar python src/processamento.py.
