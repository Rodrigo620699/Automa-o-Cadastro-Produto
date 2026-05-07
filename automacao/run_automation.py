import argparse
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from automacao.data_loader import load_data
from automacao.playwright_runner import PlaywrightRunner


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Automação de cadastro de produtos no formulário web")
    parser.add_argument("--input", required=True, help="Caminho para o arquivo de dados (.xlsx, .xls, .xml)")
    parser.add_argument("--url", default="http://127.0.0.1:5500/pagina.html", help="URL da página de cadastro")
    parser.add_argument("--headless", action="store_true", help="Executar navegador em modo headless")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        records = load_data(args.input)
    except Exception as exc:
        print(f"Erro ao ler dados: {exc}")
        return 1

    if not records:
        print("Nenhum registro encontrado no arquivo de entrada.")
        return 1

    runner = PlaywrightRunner(url=args.url, headless=args.headless)
    try:
        runner.run(records)
    except Exception as exc:
        print(f"Erro ao executar automação: {exc}")
        return 1

    print(f"Automação concluída com sucesso. {len(records)} registro(s) processado(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
