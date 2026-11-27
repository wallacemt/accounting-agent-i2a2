"""Agent loop: planeja antes de agir, executa o plano por function calling, encerra com critério claro."""

import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from .tools import TOOLS

logger = logging.getLogger("accounting_agent")

PLANNING_PROMPT = """Você é um agente contábil. Receberá uma operação em texto livre e deve gerar um \
plano de execução, em uma lista ordenada de etapas curtas (texto), antes de agir. \
As etapas devem cobrir, nesta ordem: entender a operação, consultar o plano de contas \
disponível pela ferramenta apropriada, decidir quais contas de débito e crédito usar, \
e registrar o lançamento pela ferramenta apropriada, validando o resultado.

Responda SOMENTE com um JSON de lista de strings, sem texto adicional. Exemplo:
["etapa 1", "etapa 2", "etapa 3"]"""

EXECUTION_PROMPT = """Você é um agente contábil que executa lançamentos em partidas dobradas.
Você NUNCA tem o plano de contas de cor: sempre o consulte pela ferramenta 'consultar_plano_de_contas' \
antes de decidir quais contas usar. Depois de decidir débito e crédito, registre o lançamento pela \
ferramenta 'registrar_lancamento'. Se a ferramenta retornar status 'invalido', corrija as partidas e \
tente novamente. Se não for possível resolver a operação, pare e explique o motivo em texto, sem inventar \
um lançamento.

Plano a seguir:
{plano}

Operação do usuário: {operacao}"""


def _parse_plan(texto: str) -> list[str]:
    try:
        plano = json.loads(texto)
        if isinstance(plano, list):
            return [str(etapa) for etapa in plano]
    except json.JSONDecodeError:
        pass
    # fallback: trata cada linha não vazia como uma etapa
    return [linha.strip("-* ") for linha in texto.splitlines() if linha.strip()]


class AccountingAgent:
    def __init__(self, llm, max_iterations: int):
        self.llm_plain = llm
        self.llm_with_tools = llm.bind_tools(TOOLS)
        self.tools_by_name = {t.name: t for t in TOOLS}
        self.max_iterations = max_iterations

    def plan(self, operacao: str) -> list[str]:
        resposta = self.llm_plain.invoke(
            [SystemMessage(PLANNING_PROMPT), HumanMessage(f"Operação: {operacao}")]
        )
        plano = _parse_plan(resposta.content)
        logger.info("PLANO: %s", plano)
        return plano

    def run(self, operacao: str) -> dict:
        plano = self.plan(operacao)
        messages = [
            SystemMessage(EXECUTION_PROMPT.format(plano="\n".join(f"- {p}" for p in plano), operacao=operacao)),
            HumanMessage(operacao),
        ]

        for iteracao in range(1, self.max_iterations + 1):
            resposta = self.llm_with_tools.invoke(messages)
            messages.append(resposta)

            if not resposta.tool_calls:
                logger.info("ITERAÇÃO %d: resposta final do agente.", iteracao)
                return {
                    "status": "concluido",
                    "plano": plano,
                    "iteracoes": iteracao,
                    "resposta": resposta.content,
                }

            for call in resposta.tool_calls:
                tool = self.tools_by_name.get(call["name"])
                if tool is None:
                    resultado = f"Erro: ferramenta '{call['name']}' não existe."
                else:
                    try:
                        resultado = tool.invoke(call["args"])
                    except Exception as exc:  # falha de ferramenta: não trava, devolve o erro ao agente
                        resultado = {"status": "erro", "mensagem": str(exc)}
                logger.info("ITERAÇÃO %d: ferramenta '%s' args=%s -> %s", iteracao, call["name"], call["args"], resultado)
                messages.append(ToolMessage(content=json.dumps(resultado, ensure_ascii=False), tool_call_id=call["id"]))

                if call["name"] == "registrar_lancamento" and isinstance(resultado, dict) and resultado.get("status") == "valido":
                    return {
                        "status": "concluido",
                        "plano": plano,
                        "iteracoes": iteracao,
                        "lancamento": resultado["lancamento"],
                    }

        logger.warning("Limite de %d iterações atingido sem lançamento válido.", self.max_iterations)
        return {"status": "limite_de_iteracoes", "plano": plano, "iteracoes": self.max_iterations}
