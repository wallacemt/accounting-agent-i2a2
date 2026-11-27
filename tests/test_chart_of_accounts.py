from accounting_agent.chart_of_accounts import find_account, get_plano_de_contas


def test_find_existing_account():
    conta = find_account("4.1.2")
    assert conta is not None
    assert conta["conta"] == "Despesa com aluguel"


def test_find_missing_account():
    assert find_account("9.9.9") is None


def test_plano_tem_sete_contas():
    assert len(get_plano_de_contas()) == 7
