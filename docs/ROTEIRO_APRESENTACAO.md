# Roteiro de Apresentação — Teste de Segurança (P0912_ECOMMERCE)

Guia passo a passo para executar e apresentar TODO o processo ao vivo, no
**PowerShell** (Windows). Cada passo tem o **comando** e o **que dizer/mostrar**.

> Abra o PowerShell **dentro da pasta do projeto**:
> `C:\Users\Vini\OneDrive - SempreUniNassau\Área de Trabalho\P0912_ECOMMERCE Araujo\P0912_ECOMMERCE`
> (no VS Code: Terminal → New Terminal; ele já abre na pasta certa).

---

## Passo 0 — Fixar UTF-8 na sessão (evita erros de encoding)

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
```

**Dizer:** "O Python 3.14 no Windows lê arquivos com o codepage cp1252; fixar
UTF-8 evita erros de acentuação no Alembic, no seed e no pip-audit."

---

## Passo 1 — Baseline do ambiente

```powershell
py --version
```

**Mostrar:** `Python 3.14.3` (o projeto suporta 3.11 a 3.14).

---

## Passo 2 — Criar o ambiente virtual (venv)

```powershell
py -m venv .venv
```

**Dizer:** "Crio um ambiente isolado para as dependências do projeto."
(Se já existir e quiser recriar do zero: `py -m venv .venv --clear`.)

---

## Passo 3 — Ativar o venv

```powershell
.\.venv\Scripts\Activate.ps1
```

Se aparecer erro de *execution policy*, libere só para esta sessão e ative de novo:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**Mostrar:** o prompt passa a exibir `(.venv)` no início.
A partir daqui, basta digitar `python` (não precisa do caminho completo).

---

## Passo 4 — Instalar as dependências

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pytest pytest-asyncio httpx pip-audit
```

**Dizer:** "Instalo o runtime do projeto (FastAPI, SQLAlchemy, Alembic, PyJWT,
bcrypt) mais as ferramentas de teste e auditoria."

---

## Passo 5 — Mostrar a configuração (.env)

Abra o `.env` e mostre as variáveis. Pontos a destacar:

- `PROJECT_ROOT=` (vazio) → usa a raiz do projeto. **Tinha** o caminho de outra
  máquina e travava tudo; corrigir isso é um item de Gerência de Configuração.
- `JWT_SECRET=secret` → **propositalmente fraco** — é um dos alvos do teste.
- `PEDIDOS_CONSULTA_GLOBAL=true` → toggle que **liga** a falha de controle de acesso.

**Dizer:** "Mantive a config como o projeto entrega; só corrigi o caminho da
máquina anterior. As configurações inseguras ficam expostas de propósito para os
testes encontrarem."

---

## Passo 6 — Aplicar as migrations (criar o schema)

```powershell
python -m alembic upgrade head
```

**Mostrar:** `Running upgrade -> 001_initial_schema` (cria 5 tabelas).

---

## Passo 7 — Popular o banco (seed) — exigido pelo professor

```powershell
python -m ecommerce.seed
```

**Mostrar:** `Seed concluído: 2 usuário(s) criado(s), 1 pedido(s) criado(s).`

**Dizer:** "O seed cria o usuário 1 COM um pedido e o usuário 2 SEM pedidos —
o cenário exato para provar acesso indevido entre contas."

---

## Passo 8 (opcional) — Subir a aplicação e mostrar funcionando

```powershell
python menu.py
```

Escolha **1) Subir API**, abra `http://127.0.0.1:8000/` no navegador, mostre a
tela de login (usuário `aluno@uni7.edu.br` / senha `teste123`) e o Swagger em
`http://127.0.0.1:8000/docs`. Depois **Ctrl+C** para parar.

---

## Passo 9 — Auditoria de dependências (Gerência de Configuração)

```powershell
python -m pip_audit -r requirements.txt
```

**Mostrar:** vulnerabilidade em `starlette` (CVE-2025-62727, corrige em 0.49.1).

**Dizer:** "A auditoria automatizada encontrou um CVE em dependência transitiva —
por isso controlar e auditar dependências faz parte da qualidade. A contagem pode
variar porque a base pública de avisos é atualizada continuamente."

---

## Passo 10 — Executar os testes de segurança (o ponto principal)

```powershell
python -m pytest tests/security/ -v --tb=short
```

**Mostrar o resumo final:** `11 failed, 17 passed`.

**Dizer:** "São 28 testes. Os 17 que passam confirmam controles que funcionam.
As 11 falhas são o objetivo do exercício: cada falha prova uma vulnerabilidade,
porque o teste afirma o comportamento seguro e o sistema não o cumpre. Não
alteramos o código de produção — apenas o expusemos via teste."

> Alternativa equivalente por marcador: `python -m pytest -m security -v`.

---

## Passo 11 — Mostrar uma falha em detalhe (exemplo: IDOR)

```powershell
python -m pytest "tests/security/test_controle_de_acesso.py::TestControleDeAcessoPedidos::test_consultar_pedido_de_outro_usuario_deve_retornar_404" -v
```

**Mostrar:** `assert 200 == 404` → "O usuário 2 leu o pedido do usuário 1; a API
devolveu 200 em vez de 404. Isso é um IDOR (OWASP API1)."

Outro impactante (manipulação de preço):

```powershell
python -m pytest "tests/security/test_manipulacao_preco.py::TestManipulacaoDeDescontoViaAPI::test_endpoint_total_rejeita_desconto_acima_de_100" -v
```

**Mostrar:** `total_com_desconto: -1500.0` → "Um desconto de 150% deixa o total
negativo — a loja 'pagaria' o cliente."

---

## Passo 12 — Fechar com o relatório

Abra `docs/RELATORIO_TECNICO_SEGURANCA.md` e mostre:
- as 7 vulnerabilidades (DEF-SEC-001 a 007),
- a tabela de execução (17 pass / 11 fail),
- a matriz de rastreabilidade e a síntese das duas disciplinas.

---

## "Cola" — sequência mínima (copiar e colar tudo)

```powershell
$env:PYTHONUTF8 = "1"; $env:PYTHONIOENCODING = "utf-8"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt pytest pytest-asyncio httpx pip-audit
python -m alembic upgrade head
python -m ecommerce.seed
python -m pip_audit -r requirements.txt
python -m pytest tests/security/ -v --tb=short
```
