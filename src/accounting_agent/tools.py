"""Ferramentas (function calling) que o agente usa para consultar o plano de contas e registrar o lançamento."""

from pydantic import BaseModel, Field
from langchain_core.tools import tool

from .chart_of_accounts import get_plano_de_contas
from .validation import validar_lancamento


@tool
def consultar_plano_de_contas() -> list[dict]:
    """Retorna o plano de contas disponível, com código, nome da conta e grupo (Ativo/Passivo/Receita/Despesa)."""
    return get_plano_de_contas()


class Partida(BaseModel):
    conta: str = Field(description="Código da conta no plano de contas, por exemplo '1.1.2'.")
    tipo: str = Field(description="'debito' ou 'credito'.")
    valor: float = Field(description="Valor monetário da partida, maior que zero.")


class RegistrarLancamentoInput(BaseModel):
    data: str = Field(description="Data da operação, formato livre, por exemplo 'novembro de 2026'.")
    historico: str = Field(description="Descrição curta da operação.")
    justificativa: str = Field(description="Por que essas contas foram movimentadas.")
    partidas: list[Partida] = Field(description="Lista de partidas em débito e crédito, em partidas dobradas.")


@tool(args_schema=RegistrarLancamentoInput)
def registrar_lancamento(
    data: str, historico: str, justificativa: str, partidas: list[Partida]
) -> dict:
    """Valida e registra um lançamento contábil em partidas dobradas. Retorna status 'valido' ou 'invalido'."""
    partidas_dict = [p.model_dump() for p in partidas]
    erros = validar_lancamento(partidas_dict)
    if erros:
        return {"status": "invalido", "erros": erros}
    return {
        "status": "valido",
        "lancamento": {
            "data": data,
            "historico": historico,
            "justificativa": justificativa,
            "partidas": partidas_dict,
        },
    }


TOOLS = [consultar_plano_de_contas, registrar_lancamento]
