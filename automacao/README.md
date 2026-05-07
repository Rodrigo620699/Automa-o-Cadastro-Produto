# Automação de Cadastro de Produtos

Este projeto automatiza o preenchimento do formulário em `pagina.html` usando Playwright e dados de planilhas.

## Requisitos

- Python 3.10+
- `playwright`, `pandas`, `openpyxl`, `xlrd`, `xmltodict`

## Instalação

No terminal, dentro da pasta do projeto:

```bash
python -m pip install -r automacao/requirements.txt
python -m playwright install
```

## Uso

```bash
python automacao/run_automation.py --input planilha_registro_produtos.xlsx --url http://127.0.0.1:5500/pagina.html
```

### Opções

- `--input`: caminho para o arquivo `.xlsx`, `.xls` ou `.xml`
- `--url`: URL da página de cadastro
- `--headless`: executa em modo headless (padrão: `False`)

## Como funciona

1. O script detecta o tipo de arquivo e carrega os dados.
2. Normaliza os nomes de coluna para os campos do formulário.
3. Navega até a página no Playwright.
4. Preenche e submete o formulário para cada registro.

## Estrutura esperada de colunas

Nomes de colunas comuns são:

- `produto`
- `fornecedor`
- `categoria`
- `valorUnitario`
- `observacao`
- `notificar`

Colunas equivalentes também são aceitas, desde que permaneçam consistentes.
