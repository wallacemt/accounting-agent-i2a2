"""Validação determinística do lançamento (requisito 7 do desafio): nenhum LLM envolvido aqui."""

from .chart_of_accounts import get_plano_de_contas


def validar_lancamento(partidas: list[dict]) -> list[str]:
    """Retorna a lista de erros encontrados; lista vazia significa lançamento válido."""
    erros = []
    codigos_validos = {c["codigo"] for c in get_plano_de_contas()}

    debitos = [p for p in partidas if p.get("tipo") == "debito"]
    creditos = [p for p in partidas if p.get("tipo") == "credito"]

    if not debitos or not creditos:
        erros.append("O lançamento precisa de ao menos uma conta de débito e uma de crédito.")

    for p in partidas:
        if p.get("tipo") not in ("debito", "credito"):
            erros.append(f"Tipo de partida inválido para a conta '{p.get('conta')}': '{p.get('tipo')}'.")
        if p.get("conta") not in codigos_validos:
            erros.append(f"Conta '{p.get('conta')}' não existe no plano de contas.")

    total_debito = round(sum(p["valor"] for p in debitos), 2)
    total_credito = round(sum(p["valor"] for p in creditos), 2)
    if total_debito != total_credito:
        erros.append(
            f"Total de débitos ({total_debito}) é diferente do total de créditos ({total_credito})."
        )

    return erros


def demo() -> None:
    valido = [
        {"conta": "4.1.2", "tipo": "debito", "valor": 2500.0},
        {"conta": "1.1.2", "tipo": "credito", "valor": 2500.0},
    ]
    assert validar_lancamento(valido) == []

    conta_inexistente = [
        {"conta": "9.9.9", "tipo": "debito", "valor": 100.0},
        {"conta": "1.1.1", "tipo": "credito", "valor": 100.0},
    ]
    assert validar_lancamento(conta_inexistente) != []

    descasado = [
        {"conta": "4.1.2", "tipo": "debito", "valor": 2500.0},
        {"conta": "1.1.2", "tipo": "credito", "valor": 100.0},
    ]
    assert validar_lancamento(descasado) != []

    print("validation.demo: ok")


if __name__ == "__main__":
    demo()
