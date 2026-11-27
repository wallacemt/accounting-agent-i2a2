"""Plano de contas simplificado do desafio (fonte única de verdade, não copiado no prompt)."""

PLANO_DE_CONTAS = [
    {"codigo": "1.1.1", "conta": "Caixa", "grupo": "Ativo"},
    {"codigo": "1.1.2", "conta": "Bancos conta movimento", "grupo": "Ativo"},
    {"codigo": "1.1.3", "conta": "Clientes (duplicatas a receber)", "grupo": "Ativo"},
    {"codigo": "2.1.1", "conta": "Fornecedores", "grupo": "Passivo"},
    {"codigo": "3.1.1", "conta": "Receita de serviços", "grupo": "Receita"},
    {"codigo": "4.1.1", "conta": "Despesa com material de escritório", "grupo": "Despesa"},
    {"codigo": "4.1.2", "conta": "Despesa com aluguel", "grupo": "Despesa"},
]


def get_plano_de_contas() -> list[dict]:
    return PLANO_DE_CONTAS


def find_account(codigo: str) -> dict | None:
    return next((c for c in PLANO_DE_CONTAS if c["codigo"] == codigo), None)
