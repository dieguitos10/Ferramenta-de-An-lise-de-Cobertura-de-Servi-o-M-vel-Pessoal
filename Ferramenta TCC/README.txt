# Análise de Cobertura de RSRP na BR101 - TCC

Este projeto processa medições de sinal celular (RSRP) na BR101/SC, gera mapas de cobertura e histogramas, e determina o Best Server por ponto considerando RAN Sharing (MNC99).

## Estrutura de pastas

- `dados/` → arquivos XLSX de entrada (pode conter exemplos)
- `resultados/` → saída gerada (mapas, histogramas, CSVs)
- `src/` → código principal (`processamento.py`)

## Instalação

1. Clone o repositório:
```bash
git clone https://github.com/seu-usuario/TCC_Cobertura_BR101.git
cd TCC_Cobertura_BR101
