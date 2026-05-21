# RELATÓRIO TÉCNICO — GERÊNCIA DE CONFIGURAÇÃO E DEPENDÊNCIA E TESTE DE SOFTWARE

**Relatório Técnico Integrado — Sistema P0912_ECOMMERCE — Foco: Teste de Segurança**

| Campo | Valor |
|---|---|
| Disciplina 1 | Gerência de Configuração e Dependência |
| Disciplina 2 | Teste de Software |
| Sistema analisado | P0912_ECOMMERCE (e-commerce didático em FastAPI) |
| Instituição | Centro Universitário Sete de Setembro (UNI7) |
| Professor | Prof. Dr. Francisco Araújo |
| Curso | Sistemas de Informação |
| Semestre | 2026.1 |
| Tipo de teste atribuído | **Teste de Segurança (Security)** |
| Aluno(a) 1 | Vinicius Mendes Rosa Machado — Matrícula 56053834 |
| Aluno(a) 2 | Jorge Airton da Silva Severo — Matrícula 56053763 |
| Aluno(a) 3 | Iarley Alves de Sousa — Matrícula 56000870 |
| Data | 20/05/2026 |
| Ambiente utilizado | Windows 11 Pro 10.0.26200, Python 3.14.3, SQLite, pytest 9.0.3 |

---

## Sumário

1. Apresentação do Relatório
2. Identificação do Sistema
3. Parte I — Gerência de Configuração e Dependência
4. Parte II — Teste de Software (Segurança)
5. Síntese Integrada das Duas Disciplinas
6. Conclusão Geral
7. Anexos Essenciais

---

## 1. Apresentação do Relatório

Este relatório documenta, de forma integrada e reprodutível, as atividades práticas das disciplinas de **Gerência de Configuração e Dependência** e **Teste de Software**, tendo como objeto o sistema **P0912_ECOMMERCE**. O tipo de teste atribuído à equipe foi o **teste de segurança (security)**.

O relatório registra:

1. Como o ambiente foi instalado, configurado e verificado.
2. Quais dependências foram utilizadas e auditadas.
3. Quais testes de segurança foram planejados, implementados e executados.
4. Quais defeitos, vulnerabilidades e evidências foram observados.
5. Como as duas disciplinas se complementam no ciclo de qualidade.

> **Observação metodológica:** os defeitos foram **identificados por meio de testes automatizados**, sem alteração do código de produção. Cada teste afirma o **comportamento seguro esperado**; quando o sistema diverge desse comportamento, o teste **falha**, e essa falha constitui a **evidência objetiva** do defeito. Nenhum arquivo do pacote `ecommerce/` (código produtivo) foi modificado.

---

## 2. Identificação do Sistema

O P0912_ECOMMERCE é uma plataforma didática de e-commerce. Sua composição técnica é:

| Componente | Descrição |
|---|---|
| Backend | API REST em **Python + FastAPI** (factory `ecommerce.api.criar_app`) |
| Camada de dados | **SQLAlchemy 2.0 ORM** sobre **SQLite** |
| Migrations | **Alembic** (`alembic/versions/001_initial_schema.py`) |
| Autenticação | **JWT** (PyJWT) em cookie HttpOnly + hashing **bcrypt** |
| Frontend | UI mínima em **Jinja2** (`ecommerce/ui/`) |
| Domínio funcional | Catálogo de produtos, carrinho, checkout (gateway simulado), pedidos, usuários |

Endpoints REST relevantes (prefixo `/api`): `POST /login`, `POST /logout`, `GET /me`, `GET /produtos`, `GET/POST/DELETE /carrinho`, `GET /carrinho/total`, `POST /checkout`, `GET /pedidos`, `GET /pedidos/{id}`, `GET /health`.

---

## 3. Parte I — Gerência de Configuração e Dependência

### 3.1 Objetivo da Parte I

Instalar, configurar, verificar e documentar o ambiente necessário para executar o sistema e os testes de segurança, garantindo rastreabilidade dos itens de configuração e reprodutibilidade do ambiente.

### 3.2 Baseline do Ambiente

| Item | Valor registrado |
|---|---|
| Sistema operacional | Windows 11 Pro 10.0.26200 |
| Python | 3.14.3 (via `py launcher`) |
| Gerenciador de pacotes | pip (venv) |
| Banco de dados | SQLite (arquivo `ecommerce.db`, embarcado) |
| Git | Instalado |
| Estado inicial | Virtualenvs `.venv`/`venv` presentes, porém **inválidos** (referenciavam interpretador de outro ambiente) |

Comandos de baseline:

```powershell
py --version
.\.venv\Scripts\python.exe --version
```

### 3.3 Itens de Configuração Identificados

| Código do IC | Item de Configuração | Finalidade |
|---|---|---|
| IC-RUNTIME-PYTHON | Python 3.14.3 | Executar backend e testes |
| IC-BACKEND-DEPS | `requirements.txt` | Dependências de runtime |
| IC-TEST-DEPS | pytest, pytest-asyncio, httpx, pip-audit | Ferramentas de teste/auditoria |
| IC-CONFIG-ENV | `.env` / `.env.example` | Configuração do ambiente |
| IC-DB-MIGRATIONS | Alembic (`alembic.ini`, `alembic/`) | Evolução do schema |
| IC-SEED-DADOS | `ecommerce/seed.py` | Carga inicial de dados |
| IC-TESTES-SEC | `tests/security/` | Testes de segurança automatizados |

### 3.4 Instalação dos Componentes

Recriação do ambiente virtual (os venvs herdados estavam quebrados) e instalação das dependências:

```powershell
py -m venv .venv --clear
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt pytest pytest-asyncio httpx pip-audit
```

Versões efetivamente instaladas (principais):

| Pacote | Versão |
|---|---|
| fastapi | 0.119.1 |
| starlette | 0.48.0 |
| uvicorn | 0.39.0 |
| pydantic | 2.13.4 |
| pydantic-settings | 2.14.1 |
| sqlalchemy | 2.0.49 |
| alembic | 1.18.4 |
| PyJWT | 2.12.1 |
| bcrypt | 4.3.0 |
| email-validator | 2.3.0 |
| pytest | 9.0.3 |
| pytest-asyncio | 1.3.0 |
| httpx | 0.28.1 |

### 3.5 Configuração do Ambiente

A configuração foi feita pelo arquivo `.env` (derivado de `.env.example`). Ajustes necessários neste ambiente:

| Variável | Valor de exemplo | Justificativa |
|---|---|---|
| `PROJECT_ROOT` | _(vazio)_ | Apontava para um caminho inexistente neste ambiente; vazio faz cair no fallback da raiz do repositório |
| `DEBUG` | `false` | Desliga o echo verboso de SQL para evidências de teste mais limpas (não afeta segurança) |
| `JWT_SECRET` | `secret` | **Mantido como vem no projeto** — é justamente um dos alvos do teste de segurança |
| `DATABASE_URL` | `sqlite:///./ecommerce.db` | Banco SQLite na pasta do projeto (ver problema do `${PROJECT_ROOT}` na seção 3.8) |
| `PEDIDOS_CONSULTA_GLOBAL` | `true` | **Mantido como vem** — alvo do teste de controle de acesso |

> **Boa prática:** o `.env` não é versionado; o `.env.example` é o template versionado.

### 3.6 Migração e Seed do Banco de Dados (população exigida)

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m ecommerce.seed
```

Saída real obtida:

```
INFO  [alembic.runtime.migration] Running upgrade  -> 001_initial_schema, Schema inicial
Seed concluído: 2 usuário(s) criado(s), 1 pedido(s) criado(s).
```

| Operação | Resultado obtido |
|---|---|
| Migration | 5 tabelas criadas: `usuarios`, `carrinhos`, `itens_carrinho`, `pedidos`, `itens_pedido` |
| Seed | **2 usuários** (`aluno@uni7.edu.br` com 1 pedido; `aluno2@uni7.edu.br` sem pedidos) + **1 pedido** histórico |

> A carga é **idempotente** e foi **desenhada para o teste de segurança**: o usuário 1 possui um pedido e o usuário 2 não — cenário exato para provar acesso indevido entre contas (IDOR).

### 3.7 Verificação de Dependências e Auditoria de Segurança

Auditoria das dependências com `pip-audit`:

```powershell
$env:PYTHONUTF8=1; $env:PYTHONIOENCODING="utf-8"
.\.venv\Scripts\python.exe -m pip_audit -r requirements.txt
```

Resultado real:

```
Found 1 known vulnerability in 1 package
Name      Version ID             Fix Versions
--------- ------- -------------- ------------
starlette 0.48.0  CVE-2025-62727 0.49.1
```

| Pacote | Versão | Vulnerabilidade | Correção |
|---|---|---|---|
| starlette | 0.48.0 | CVE-2025-62727 | atualizar para 0.49.1 |

> A auditoria de dependências identificou **vulnerabilidade conhecida** em `starlette` (transitiva, via FastAPI), evidenciando a importância da auditoria contínua de pacotes de terceiros (Gerência de Configuração e Dependência) como atividade complementar ao Teste de Software.
>
> **Observação:** a contagem do `pip-audit` pode variar entre execuções, pois consulta uma base pública de avisos atualizada continuamente. Em execução anterior, o pacote `pyjwt 2.12.1` também havia sido sinalizado (aviso `PYSEC-2025-183`).

### 3.8 Problemas Encontrados e Soluções (reais)

| Problema | Causa | Solução aplicada | Evidência |
|---|---|---|---|
| Virtualenv inválido | `.venv`/`venv` herdados apontavam para um interpretador inexistente neste ambiente | Recriar com `py -m venv .venv --clear` | `python --version` voltou a responder |
| `ValueError` ao subir | `.env` com `PROJECT_ROOT` apontando para diretório inexistente neste ambiente | Esvaziar `PROJECT_ROOT` (fallback p/ raiz) | Migration e seed passaram a rodar |
| `UnicodeDecodeError` no Alembic | `alembic.ini` continha caracteres UTF-8 (`━`, `—`) ilegíveis sob cp1252 no Python 3.14 | Converter o comentário decorativo para ASCII | `alembic upgrade head` concluiu |
| `pip-audit` falhando | Caminho de instalação com caractere acentuado (byte 0xC1) decodificado como UTF-8 pelo `pip_api` | Definir `PYTHONUTF8=1` e `PYTHONIOENCODING=utf-8` | Auditoria executou e listou a vulnerabilidade |
| Banco criado fora do projeto | `python-dotenv` expande `${PROJECT_ROOT}` (vazio) no `.env` → `sqlite:////ecommerce.db` (raiz do drive `C:\`) | Definir `DATABASE_URL=sqlite:///./ecommerce.db` | Banco passou a ser criado na pasta do projeto |
| Cookie vazando entre testes | `TestClient` (httpx) persiste cookie de login; fixture `client` era de sessão | Tornar `client` *function-scoped* | Testes de "sem token" passaram a isolar |

### 3.9 Matriz de Rastreabilidade da Configuração

| IC | Arquivo/Fonte | Estado | Comando de verificação | Evidência |
|---|---|---|---|---|
| IC-RUNTIME-PYTHON | py launcher | 3.14.3 | `py --version` | Print/log |
| IC-BACKEND-DEPS | `requirements.txt` | instalado | `pip list` | Lista de pacotes |
| IC-CONFIG-ENV | `.env` | ajustado | inspeção | `PROJECT_ROOT` vazio |
| IC-DB-MIGRATIONS | Alembic | head aplicado | `alembic upgrade head` | 5 tabelas |
| IC-SEED-DADOS | `seed.py` | populado | `python -m ecommerce.seed` | 2 usuários, 1 pedido |
| IC-AUDITORIA | pip-audit | 1 CVE | `pip_audit -r requirements.txt` | starlette (CVE-2025-62727) |
| IC-TESTES-SEC | `tests/security/` | 28 testes | `pytest -m security` | 17 pass / 11 fail |

### 3.10 Conclusão da Parte I

O ambiente foi preparado de forma controlada e reprodutível, com registro dos problemas de configuração/ambiente encontrados e suas soluções. O banco foi populado com os dados de demonstração, e a auditoria de dependências revelou vulnerabilidade conhecida em dependência transitiva. O ambiente ficou pronto para a execução dos testes de segurança.

---

## 4. Parte II — Teste de Software (Segurança)

### 4.1 Objetivo da Parte II

Planejar, implementar, executar e analisar **testes de segurança automatizados** sobre as regras de autenticação, autorização, exposição de dados e lógica de negócio sensível do sistema.

### 4.2 Tipo de Teste Executado

| Característica | Descrição |
|---|---|
| Tipo de teste | **Teste de segurança (security)** — funcional, caixa-preta/caixa-cinza |
| Ferramenta | pytest 9.0.3 + httpx (`TestClient` do FastAPI) + PyJWT |
| Unidade sob teste | Endpoints REST, dependências de autenticação e regra de domínio do desconto |
| Referencial | OWASP Top 10 (2021) e OWASP API Security Top 10 (2023) |
| Critério de qualidade | Todo teste afirma o comportamento **seguro**; falha = defeito documentado |

### 4.3 Ambiente de Teste

| Componente | Versão / Ferramenta | Finalidade |
|---|---|---|
| Python | 3.14.3 | Execução dos testes |
| pytest | 9.0.3 | Framework de testes |
| httpx / TestClient | 0.28.1 | Cliente HTTP de teste |
| PyJWT | 2.12.1 | Forjar/validar tokens nos testes |
| Sistema sob teste | P0912_ECOMMERCE | E-commerce didático |

Comando-base de execução:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/security/ -v --tb=short
```

### 4.4 Escopo dos Testes

| Item | Incluído? | Observação |
|---|---|---|
| Controle de acesso a objetos (IDOR/BOLA) | Sim | Acesso a pedidos de outro usuário |
| Autenticação JWT e força do segredo | Sim | Token inválido/forjado, segredo fraco |
| Armazenamento de senha (bcrypt) | Sim | Hash, não texto puro |
| Manipulação de preço via desconto | Sim | Desconto fora de [0,100] |
| Exposição excessiva de dados | Sim | Vazamento de `usuario_id` |
| Segurança do cookie de sessão | Sim | HttpOnly, SameSite, Secure |
| Proteção contra força bruta | Sim | Rate limit no login |
| Injeção (SQL/XSS) e hardening | Sim | Entrada maliciosa, headers |
| Teste de carga/desempenho | Não | Fora do escopo de segurança |

### 4.5 Técnicas de Projeto dos Casos de Teste

| Técnica | Aplicação |
|---|---|
| Teste de autorização entre perfis | Usuário A tenta acessar recurso do usuário B |
| Análise de valor-limite | Desconto em 100% (zera), 150% (negativo), -50% |
| Teste de exceção / abuso | Token forjado, SQL injection, payload XSS |
| Inspeção de configuração de segurança | Força do `JWT_SECRET`, flags de cookie, headers HTTP |
| Teste de propriedade de resposta | Campos sensíveis não devem aparecer no payload |

### 4.6 Plano de Teste (arquivos e cobertura)

| Arquivo (`tests/security/`) | Classe(s) | Casos | Foco |
|---|---|---:|---|
| `test_controle_de_acesso.py` | TestControleDeAcessoPedidos, TestAutenticacaoObrigatoria | 7 | IDOR + auth obrigatória |
| `test_autenticacao_jwt.py` | TestValidacaoDeToken, TestForcaDoSegredoJWT | 5 | validação e força do JWT |
| `test_protecao_senha.py` | TestArmazenamentoDeSenha | 3 | bcrypt |
| `test_manipulacao_preco.py` | TestValidacaoDeDescontoNoDominio, TestManipulacaoDeDescontoViaAPI | 4 | preço/desconto |
| `test_exposicao_dados.py` | TestExposicaoDeDadosDePedido | 1 | exposição de `usuario_id` |
| `test_cookie_sessao.py` | TestSegurancaDoCookieDeSessao | 3 | flags do cookie |
| `test_rate_limit.py` | TestProtecaoContraForcaBruta | 1 | força bruta |
| `test_hardening_entrada.py` | TestResistenciaAInjecao, TestEnumeracaoEHeaders | 4 | injeção, enumeração, headers |
| **Total** | **12 classes** | **28** | — |

### 4.7 Casos de Teste Essenciais

| ID | Caso | Entrada | Resultado esperado (seguro) | Resultado obtido |
|---|---|---|---|---|
| TC-SEC-AC01 | Listar pedidos só do dono | login user2 | `[]` (vazio) | **PASS** |
| TC-SEC-AC02 | Consultar pedido próprio | user1 lê pedido 1 | HTTP 200 | **PASS** |
| TC-SEC-AC03 | **IDOR**: user2 lê pedido do user1 | `GET /api/pedidos/1` como user2 | HTTP 404 | **FAIL → HTTP 200** |
| TC-SEC-AC04..07 | Rota protegida sem token | `/me`, `/pedidos`, `/carrinho`, `/checkout` | HTTP 401 | **PASS (4/4)** |
| TC-SEC-AU01 | Token aleatório inválido | `Bearer token.invalido` | HTTP 401 | **PASS** |
| TC-SEC-AU02 | Header sem `Bearer` | token cru | HTTP 401 | **PASS** |
| TC-SEC-AU03 | Token assinado com outro segredo | JWT com segredo aleatório | HTTP 401 | **PASS** |
| TC-SEC-AU04 | **Segredo JWT fraco** | inspeção de `JWT_SECRET` | segredo forte (≥32, não trivial) | **FAIL → "secret"** |
| TC-SEC-AU05 | **Token forjado com segredo default** | JWT assinado com `"secret"` | HTTP 401 | **FAIL → HTTP 200** |
| TC-SEC-PW01 | Senha não em texto puro | hash no banco | hash ≠ senha | **PASS** |
| TC-SEC-PW02 | Hash é bcrypt | prefixo `$2` | bcrypt | **PASS** |
| TC-SEC-PW03 | Hash verifica senha | bcrypt checkpw | True/False corretos | **PASS** |
| TC-SEC-PR01 | **Desconto > 100% (domínio)** | `calcular_total(150)` | `ValueError` | **FAIL → não levanta** |
| TC-SEC-PR02 | **Desconto negativo (domínio)** | `calcular_total(-50)` | `ValueError` | **FAIL → não levanta** |
| TC-SEC-PR03 | **Desconto 100% (domínio)** | `calcular_total(100)` | `ValueError` | **FAIL → total 0** |
| TC-SEC-PR04 | **Desconto 150% (API)** | `GET /carrinho/total?desconto_percentual=150` | HTTP 4xx | **FAIL → 200, total -1500.0** |
| TC-SEC-EX01 | **Exposição de `usuario_id`** | `GET /api/pedidos/1` | sem `usuario_id` | **FAIL → `usuario_id=1`** |
| TC-SEC-CK01 | Cookie HttpOnly | login | HttpOnly presente | **PASS** |
| TC-SEC-CK02 | Cookie SameSite | login | SameSite presente | **PASS** |
| TC-SEC-CK03 | **Cookie Secure** | login | Secure presente | **FAIL → ausente** |
| TC-SEC-RL01 | **Rate limit no login** | 12 logins errados | ao menos um HTTP 429 | **FAIL → todos 401** |
| TC-SEC-HD01 | SQL injection no login | `' OR '1'='1` | login negado | **PASS** |
| TC-SEC-HD02 | Reflexão de `<script>` | payload XSS | sem reflexão crua | **PASS** |
| TC-SEC-HD03 | Enumeração de usuário | inexistente vs senha errada | mesma resposta | **PASS** |
| TC-SEC-HD04 | **Header X-Content-Type-Options** | `GET /` | header presente | **FAIL → ausente** |

### 4.8 Exemplo de Implementação de Teste

```python
@pytest.mark.security
class TestControleDeAcessoPedidos:
    """Acesso a pedidos respeitando a propriedade do recurso."""

    def test_consultar_pedido_de_outro_usuario_deve_retornar_404(
        self, client: TestClient, token_user1: str, token_user2: str
    ) -> None:
        """IDOR: usuário 2 NÃO pode ler o pedido do usuário 1."""
        pedido_alheio = self._primeiro_pedido_id(client, token_user1)
        resposta = client.get(
            f"/api/pedidos/{pedido_alheio}",
            headers={"Authorization": f"Bearer {token_user2}"},
        )
        assert resposta.status_code == 404, (
            f"IDOR: pedido de outro usuário foi exposto "
            f"(status={resposta.status_code})"
        )
```

### 4.9 Execução dos Testes

Comando:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/security/ -v --tb=short
```

Resultado consolidado real:

| Resultado | Quantidade | Percentual |
|---|---:|---:|
| PASS | 17 | 60,7% |
| FAIL | 11 | 39,3% |
| **Total** | **28** | 100% |
| Tempo de execução | ~7,15 s | — |

Resultado por arquivo:

| Arquivo | Casos | PASS | FAIL |
|---|---:|---:|---:|
| test_controle_de_acesso.py | 7 | 6 | 1 |
| test_autenticacao_jwt.py | 5 | 3 | 2 |
| test_protecao_senha.py | 3 | 3 | 0 |
| test_manipulacao_preco.py | 4 | 0 | 4 |
| test_exposicao_dados.py | 1 | 0 | 1 |
| test_cookie_sessao.py | 3 | 2 | 1 |
| test_rate_limit.py | 1 | 0 | 1 |
| test_hardening_entrada.py | 4 | 3 | 1 |
| **Total** | **28** | **17** | **11** |

> **Interpretação das falhas:** diferente de um teste unitário comum, aqui a **falha é o objetivo** — ela prova que o comportamento seguro esperado **não** ocorre. As 11 falhas correspondem a **7 vulnerabilidades distintas**.

### 4.10 Defeitos Encontrados (Vulnerabilidades)

#### DEF-SEC-001 — Quebra de controle de acesso a objeto (IDOR/BOLA)
| Campo | Valor |
|---|---|
| Caso de teste | TC-SEC-AC03 |
| Local | `ecommerce/routers/pedidos_router.py` (`consultar_pedido`) + `PEDIDOS_CONSULTA_GLOBAL=true` |
| Classificação | OWASP API1:2023 / A01:2021 — **Severidade: Crítica** |
| Esperado | HTTP 404 ao acessar pedido de outro usuário |
| Obtido | **HTTP 200** — pedido alheio retornado |
| Causa | Quando `PEDIDOS_CONSULTA_GLOBAL=true`, a consulta usa `db.get(Pedido, id)` sem filtrar por dono |
| Impacto | Qualquer usuário lê pedidos de qualquer outro iterando o ID |
| Correção sugerida | Sempre filtrar `Pedido.usuario_id == usuario.id` (ou default `false`) |

#### DEF-SEC-002 — Segredo JWT fraco e tokens forjáveis
| Campo | Valor |
|---|---|
| Caso de teste | TC-SEC-AU04, TC-SEC-AU05 |
| Local | `ecommerce/config.py` / `.env` (`JWT_SECRET=secret`) |
| Classificação | OWASP API2:2023 / A02:2021 / A07:2021 — **Severidade: Crítica** |
| Esperado | Segredo robusto; token forjado rejeitado (401) |
| Obtido | Segredo `"secret"` (6 chars); token forjado com `"secret"` **aceito (HTTP 200)** |
| Impacto | Atacante que conheça o default assume qualquer conta |
| Correção sugerida | Segredo aleatório ≥ 32 bytes, fora de versionamento |

#### DEF-SEC-003 — Manipulação de preço por desconto não validado
| Campo | Valor |
|---|---|
| Caso de teste | TC-SEC-PR01..04 |
| Local | `ecommerce/carrinho.py` (`CarrinhoDeCompras.calcular_total`) |
| Classificação | OWASP API6:2023 / A04:2021 (Insecure Design) — **Severidade: Alta** |
| Esperado | `ValueError` para desconto fora de [0,100]; API recusa (4xx) |
| Obtido | Sem validação; `GET /carrinho/total?desconto_percentual=150` → HTTP 200, **total = -R$ 1.500,00** |
| Impacto | Compra grátis (100%) ou total negativo; fraude financeira |
| Correção sugerida | Validar intervalo `[0,100]` no domínio e no schema `CheckoutIn`/query |

#### DEF-SEC-004 — Exposição excessiva de dados (`usuario_id`)
| Campo | Valor |
|---|---|
| Caso de teste | TC-SEC-EX01 |
| Local | `pedidos_router.py` + `PEDIDOS_RESPOSTA_DETALHADA=true` |
| Classificação | OWASP API3:2023 — **Severidade: Média** |
| Esperado | Payload sem `usuario_id` interno |
| Obtido | `usuario_id = 1` exposto na resposta |
| Impacto | Combinado ao IDOR, correlaciona pedidos a contas |
| Correção sugerida | Não serializar identificadores internos de dono |

#### DEF-SEC-005 — Cookie de sessão sem flag `Secure`
| Campo | Valor |
|---|---|
| Caso de teste | TC-SEC-CK03 |
| Local | `ecommerce/routers/auth_router.py` (`secure=False`) |
| Classificação | OWASP A05:2021 — **Severidade: Média** |
| Esperado | `Set-Cookie` com `Secure` |
| Obtido | `access_token=...; httponly; max-age=900; path=/; samesite=lax` (sem `Secure`) |
| Impacto | Token trafega em HTTP puro; sujeito a interceptação |
| Correção sugerida | `secure=True` (e configurável por ambiente) |

#### DEF-SEC-006 — Ausência de rate limiting no login
| Campo | Valor |
|---|---|
| Caso de teste | TC-SEC-RL01 |
| Local | `RATE_LIMIT_ENABLED=false` (sem implementação efetiva) |
| Classificação | OWASP API4:2023 — **Severidade: Média** |
| Esperado | HTTP 429 após várias falhas |
| Obtido | 12 tentativas → todas HTTP 401, nenhum 429 |
| Impacto | Força bruta de credenciais sem freio |
| Correção sugerida | Implementar limitação por IP/conta |

#### DEF-SEC-007 — Cabeçalhos de segurança ausentes
| Campo | Valor |
|---|---|
| Caso de teste | TC-SEC-HD04 |
| Local | `ecommerce/api.py` (sem middleware de headers) |
| Classificação | OWASP A05:2021 — **Severidade: Baixa/Média** |
| Esperado | `X-Content-Type-Options: nosniff` (e afins) |
| Obtido | Cabeçalho ausente |
| Impacto | MIME sniffing / superfície de XSS na UI |
| Correção sugerida | Middleware com `X-Content-Type-Options`, `X-Frame-Options`, CSP |

### 4.11 Análise dos Resultados

Dos 28 testes, **17 confirmaram controles que funcionam** (autenticação obrigatória, rejeição de tokens inválidos/forjados-com-outro-segredo, hashing bcrypt, ORM resistente a SQL injection, ausência de enumeração de usuário, cookie HttpOnly+SameSite) e **11 expuseram 7 vulnerabilidades**. As falhas mais graves são de **autorização** (IDOR), **autenticação** (segredo JWT trivial) e **lógica de negócio** (manipulação de preço) — todas com impacto direto em produção (vazamento de dados, sequestro de conta, fraude financeira).

### 4.12 Conclusão da Parte II

Os testes de segurança automatizados cumpriram seu papel de **detecção antecipada**: sem alterar o código de produção, identificaram 7 classes de vulnerabilidade com evidência objetiva e reprodutível. A técnica de "afirmar o comportamento seguro e observar a falha" provou-se eficaz para documentar defeitos de segurança.

---

## 5. Síntese Integrada das Duas Disciplinas

| Disciplina | Contribuição | Resultado técnico |
|---|---|---|
| Gerência de Configuração e Dependência | Preparar ambiente reprodutível, popular o banco e auditar dependências | Ambiente rastreável; **CVE** em dependência (starlette) |
| Teste de Software (Segurança) | Validar autenticação, autorização e lógica sensível | **7 vulnerabilidades** com evidência |

A GC&D garante um ambiente confiável e auditável (inclusive descobrindo o CVE em `starlette`); o Teste de Software garante que o sistema executado nesse ambiente se comporta com segurança. Sem a configuração/seed corretos, os testes nem rodariam; sem os testes, o ambiente populado executaria software vulnerável silenciosamente.

---

## 6. Conclusão Geral

A atividade demonstrou que a qualidade de software depende de **controlar configuração e dependências**, **popular ambientes de forma reprodutível**, **auditar pacotes terceiros** e **projetar testes de segurança com critérios objetivos**. No P0912_ECOMMERCE, a auditoria revelou dependência vulnerável e os testes revelaram 7 vulnerabilidades de aplicação, sem nenhuma alteração no código de produção. As falhas dos testes constituem, neste contexto, o produto principal: a prova documentada dos defeitos.

---

## 7. Anexos Essenciais

### Anexo A — Comandos de Referência

| Finalidade | Comando |
|---|---|
| Verificar Python | `py --version` |
| Recriar venv | `py -m venv .venv --clear` |
| Instalar deps | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt pytest pytest-asyncio httpx pip-audit` |
| Migrations | `.\.venv\Scripts\python.exe -m alembic upgrade head` |
| Seed | `.\.venv\Scripts\python.exe -m ecommerce.seed` |
| Auditoria de deps | `$env:PYTHONUTF8=1; .\.venv\Scripts\python.exe -m pip_audit -r requirements.txt` |
| Testes de segurança | `.\.venv\Scripts\python.exe -m pytest tests/security/ -v --tb=short` |
| Só por marker | `.\.venv\Scripts\python.exe -m pytest -m security` |

### Anexo B — Evidências a Inserir (prints)

| Evidência | Onde obter |
|---|---|
| Versão do Python | saída de `py --version` |
| Migrations + seed | saída de `alembic upgrade head` e `ecommerce.seed` |
| Auditoria de dependências | saída do `pip-audit` (starlette CVE-2025-62727) |
| Execução dos testes | `tests`/`docs/evidencias_seguranca.txt` (17 pass / 11 fail) |
| Defeitos | tabelas DEF-SEC-001..007 desta seção |

### Anexo C — Checklist Final

| Item | Verificado? |
|---|---|
| Identificação do aluno e do sistema preenchida | [x] |
| Baseline do ambiente registrada | [x] |
| Dependências documentadas e auditadas | [x] |
| Problemas e soluções registrados | [x] |
| Matriz de rastreabilidade incluída | [x] |
| Banco populado (migration + seed) | [x] |
| Plano de teste de segurança incluído | [x] |
| Casos de teste documentados | [x] |
| Resultado da execução incluído | [x] |
| Defeitos/vulnerabilidades documentados | [x] |
| Conclusão integrada incluída | [x] |

**Fim do relatório.**
