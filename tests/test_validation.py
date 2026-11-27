from accounting_agent.validation import validar_lancamento


def test_lancamento_valido():
    partidas = [
        {"conta": "4.1.2", "tipo": "debito", "valor": 2500.0},
        {"conta": "1.1.2", "tipo": "credito", "valor": 2500.0},
    ]
    assert validar_lancamento(partidas) == []


def test_conta_inexistente():
    partidas = [
        {"conta": "9.9.9", "tipo": "debito", "valor": 100.0},
        {"conta": "1.1.1", "tipo": "credito", "valor": 100.0},
    ]
    erros = validar_lancamento(partidas)
    assert any("não existe" in e for e in erros)


def test_debito_diferente_de_credito():
    partidas = [
        {"conta": "4.1.2", "tipo": "debito", "valor": 2500.0},
        {"conta": "1.1.2", "tipo": "credito", "valor": 100.0},
    ]
    erros = validar_lancamento(partidas)
    assert any("diferente" in e for e in erros)


def test_falta_debito_ou_credito():
    partidas = [{"conta": "1.1.1", "tipo": "debito", "valor": 50.0}]
    erros = validar_lancamento(partidas)
    assert any("débito" in e and "crédito" in e for e in erros)
