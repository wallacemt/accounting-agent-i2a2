"""Ponto de entrada CLI: recebe a operação contábil em texto livre e roda o agente de ponta a ponta."""

import argparse
import json
import logging
import sys

from langchain_openai import ChatOpenAI

from . import config
from .agent import AccountingAgent

OPERACAO_A = (
    "Pagamento do aluguel do escritório referente a novembro de 2026, "
    "no valor de R$ 2.500,00, por transferência bancária."
)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    parser = argparse.ArgumentParser(description="AccountingAgent — agente contábil com planning e execução.")
    parser.add_argument("operacao", nargs="?", default=OPERACAO_A, help="Operação contábil em texto livre.")
    args = parser.parse_args()

    if not config.OPENROUTER_API_KEY:
        print("Erro: defina OPENROUTER_API_KEY no .env antes de rodar o agente.", file=sys.stderr)
        sys.exit(1)

    llm = ChatOpenAI(
        model=config.MODEL_NAME,
        api_key=config.OPENROUTER_API_KEY,
        base_url=config.OPENROUTER_BASE_URL,
        temperature=0,
    )
    agent = AccountingAgent(llm, max_iterations=config.MAX_ITERATIONS)

    resultado = agent.run(args.operacao)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
