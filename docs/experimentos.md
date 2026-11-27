# Experimentos de execução — AccountingAgent 0.4

Execução real via OpenRouter (`langchain-openai` apontado para
`https://openrouter.ai/api/v1`), modelo gratuito
`nvidia/nemotron-3-ultra-550b-a55b:free`, `MAX_ITERATIONS=6`. Nenhuma resposta
foi fixada no código — todo o plano e o lançamento abaixo vieram de chamadas
reais ao modelo e às ferramentas.

Comando usado em cada experimento:

```bash
PYTHONPATH=src python3 -m accounting_agent.main "<texto da operação>"
```

---

## Experimento A (obrigatório) — Pagamento de aluguel

**Entrada:**
> Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.

**Plano gerado pelo agente** (antes de qualquer execução):
1. Entender a operação: pagamento de aluguel do escritório (novembro/2026), R$ 2.500,00, via transferência bancária
2. Consultar o plano de contas disponível pela ferramenta apropriada para identificar contas de aluguel (despesa) e banco (caixa/bancos)
3. Definir contas de débito (ex.: Despesas com Aluguel / Aluguel a Pagar) e crédito (ex.: Banco / Caixa) conforme o plano de contas
4. Registrar o lançamento contábil pela ferramenta apropriada (débito na conta de aluguel, crédito na conta bancária, valor R$ 2.500,00, data novembro/2026, histórico adequado)
5. Validar o resultado do lançamento (confirmar saldo, contas corretas, valor e data)

**Execução (2 iterações):**
- Iteração 1 — `consultar_plano_de_contas()` → devolveu as 7 contas do plano.
- Iteração 2 — `registrar_lancamento(...)` com débito `4.1.2` (Despesa com aluguel) e crédito `1.1.2`
  (Bancos conta movimento), R$ 2.500,00 → validação determinística retornou `status: valido`.

**Resultado:**

| Conta | Tipo | Valor |
|---|---|---|
| 4.1.2 — Despesa com aluguel | débito | R$ 2.500,00 |
| 1.1.2 — Bancos conta movimento | crédito | R$ 2.500,00 |

Contabilmente correto: despesa aumenta (débito), ativo banco diminui (crédito), débitos = créditos.

---

## Experimento B (opcional) — Compra de material de escritório à vista

**Entrada:**
> Compra de material de escritório à vista, no valor de R$ 480,00, paga em dinheiro.

**Plano gerado:**
1. Entender a operação: compra de material de escritório à vista, R$ 480,00, paga em dinheiro
2. Consultar o plano de contas disponível via ferramenta apropriada
3. Definir conta de débito (ex.: Material de Escritório / Despesas) e conta de crédito (ex.: Caixa / Disponibilidades)
4. Registrar o lançamento contábil via ferramenta apropriada (débito em Material de Escritório, crédito em Caixa, valor R$ 480,00)
5. Validar o resultado: confirmar que o lançamento está equilibrado e salvo corretamente

**Execução (2 iterações):** mesmo padrão do experimento A — consulta ao plano de contas, depois
`registrar_lancamento` com débito `4.1.1` (Despesa com material de escritório) e crédito `1.1.1`
(Caixa), R$ 480,00 → `status: valido`.

**Resultado:**

| Conta | Tipo | Valor |
|---|---|---|
| 4.1.1 — Despesa com material de escritório | débito | R$ 480,00 |
| 1.1.1 — Caixa | crédito | R$ 480,00 |

Contabilmente correto.

---

## Experimento C (opcional) — Recebimento de duplicata

**Entrada:**
> Recebimento de R$ 1.200,00 de um cliente, referente a uma duplicata, depositado na conta bancária.

**Plano gerado:**
1. Entender a operação: recebimento de R$ 1.200,00 de cliente via duplicata depositado em conta bancária
2. Consultar o plano de contas disponível pela ferramenta apropriada para identificar contas de caixa/banco, duplicatas a receber e receitas
3. Definir contas de débito (ex.: Banco Conta Corrente) e crédito (ex.: Duplicatas a Receber ou Clientes) conforme o plano de contas
4. Registrar o lançamento contábil pela ferramenta apropriada com valor de R$ 1.200,00, data, histórico e contas definidas
5. Validar o resultado confirmando que o lançamento foi efetuado corretamente e que o saldo das contas bate

**Execução (2 iterações):** débito `1.1.2` (Bancos conta movimento) e crédito `1.1.3` (Clientes —
duplicatas a receber), R$ 1.200,00 → `status: valido`.

**Resultado:**

| Conta | Tipo | Valor |
|---|---|---|
| 1.1.2 — Bancos conta movimento | débito | R$ 1.200,00 |
| 1.1.3 — Clientes (duplicatas a receber) | crédito | R$ 1.200,00 |

Contabilmente correto: ativo banco aumenta (débito), ativo duplicatas a receber é baixado (crédito).

---

## Observações

- Nos três experimentos o agente convergiu em **2 iterações** (bem abaixo do limite de 6): uma
  chamada a `consultar_plano_de_contas` seguida de uma chamada válida a `registrar_lancamento`.
  Nenhuma retentativa por falha foi necessária nestas execuções — o tratamento de erro (ferramenta
  retornando `status: invalido` e o agente ajustando as partidas) não chegou a ser exercitado aqui,
  só testado unitariamente em `tests/test_validation.py`.
- Limitação observada: o campo `data` do lançamento, nos experimentos B e C, foi preenchido pelo
  modelo como "novembro de 2026" mesmo a operação não informando mês — o agente herdou a data do
  prompt/contexto em vez de deixar em aberto. Não compromete a validação determinística (que não
  depende da data), mas é um ponto a melhorar: o prompt poderia instruir o agente a deixar a data
  em branco ou pedir confirmação quando ela não é informada na operação.
- Causa raiz encontrada ao configurar o OpenRouter: havia uma variável de ambiente
  `OPENROUTER_API_KEY` pré-existente no shell, diferente da chave do projeto; como
  `python-dotenv` não sobrescreve variáveis já definidas por padrão, o agente usava a chave errada
  e o OpenRouter respondia `401 User not found`. Corrigido com `load_dotenv(override=True)` em
  `config.py`, para que o `.env` do projeto sempre prevaleça.
