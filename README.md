# AccountingAgent 0.4

Agente contábil que recebe uma operação em texto livre, **planeja** as etapas antes de agir,
**executa** o plano chamando ferramentas (function calling) e entrega um **lançamento contábil
em partidas dobradas**, validado por código determinístico.

Projeto do Ciclo 1 (Fundamentos de Agentes) do curso *Engenharia de Agentes em Produção* — I2A2 Brasil.

## Como funciona

1. O usuário descreve a operação em linguagem natural (ex.: "Pagamento do aluguel... R$ 2.500,00...").
2. O agente gera um **plano explícito** (lista de etapas) antes de executar qualquer ação.
3. O agente executa o plano em um **loop com limite de iterações**, chamando duas ferramentas:
   - `consultar_plano_de_contas`: devolve o plano de contas disponível (o agente nunca tem o plano
     de contas copiado no prompt).
   - `registrar_lancamento`: recebe débito(s), crédito(s), valor, histórico e justificativa.
4. Antes de aceitar o lançamento, código determinístico (`validation.py`, sem LLM) verifica que o
   total de débitos é igual ao de créditos e que todas as contas existem no plano. Se a ferramenta
   retornar "inválido", o agente ajusta as partidas e tenta de novo; se o limite de iterações é
   atingido, o agente encerra com uma mensagem clara em vez de travar ou inventar um resultado.

## Estrutura do projeto

```
accounting-agent/
├── pyproject.toml
├── README.md
├── LICENSE
├── .env.example
├── src/accounting_agent/
│   ├── config.py              # variáveis de ambiente (chave de API, modelo, limite de iterações)
│   ├── chart_of_accounts.py   # plano de contas do desafio (fonte única de verdade)
│   ├── validation.py          # validação determinística das partidas dobradas
│   ├── tools.py               # ferramentas (function calling) expostas ao agente
│   ├── agent.py                # planning + agent loop + tratamento de falhas
│   └── main.py                 # CLI de entrada
├── tests/                       # testes determinísticos (sem chamadas a LLM)
└── docs/                        # enunciado do desafio
```

## Como executar

Requer Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

cp .env.example .env
# edite .env e preencha OPENAI_API_KEY
```

Rodar a operação obrigatória (padrão, se nenhum argumento for passado):

```bash
python -m accounting_agent.main
```

Rodar uma operação customizada:

```bash
python -m accounting_agent.main "Compra de material de escritório à vista, no valor de R$ 480,00, paga em dinheiro."
```

A saída mostra, em ordem: o log de planejamento, cada chamada de ferramenta com entrada e saída, e o
lançamento final (ou o motivo do encerramento, se o agente não conseguir concluir).

## Testes

```bash
pytest
```

Os testes cobrem apenas a camada determinística (validação e plano de contas) — não fazem chamadas
a LLM.

## Configuração

| Variável | Descrição | Padrão |
|---|---|---|
| `OPENAI_API_KEY` | Chave de API da OpenAI (obrigatória, nunca commitada) | — |
| `MODEL_NAME` | Modelo usado pelo agente | `gpt-4o-mini` |
| `MAX_ITERATIONS` | Limite de iterações do agent loop | `6` |

## Licença

MIT — ver [LICENSE](LICENSE).
