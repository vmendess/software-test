"""
Fixtures compartilhadas dos testes de segurança.

Objetivo: prover a infraestrutura mínima para exercitar a API
populada pelo seed do próprio projeto — instância da aplicação,
cliente HTTP de teste, sessão de banco para consultas diretas e
tokens de autenticação dos dois usuários demo.

Estratégia de dados: os testes rodam contra o MESMO banco
``ecommerce.db`` que o projeto usa (configurado em
``ecommerce.config``), populado pelo seed oficial
(``ecommerce.seed.seed``). A fixture ``garantir_dados_seed``
garante de forma idempotente que o schema e os dados demo
existem, espelhando a sequência ``alembic upgrade head`` +
``python -m ecommerce.seed`` exigida pelo professor.

Observação sobre boas práticas: ``@pytest.fixture`` é o
mecanismo oficial de injeção de dependência do pytest — por
isso são as únicas funções fora de classe neste pacote de
testes; toda a lógica de teste vive em classes ``Test*``.

Disciplina: Teste de Software (categoria Security)
Projeto: P0912_ECOMMERCE
"""

# 1) Imports da biblioteca padrão
from typing import Tuple

# 2) Imports de bibliotecas de terceiros
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

# 3) Imports locais
from ecommerce.api import criar_app
from ecommerce.config import settings
from ecommerce.database import Base, SessionLocal, engine
from ecommerce.seed import seed


@pytest.fixture(scope="session", autouse=True)
def garantir_dados_seed() -> None:
    """
    Garante schema e dados demo no banco antes da suíte rodar.

    Cria as tabelas (idempotente) e executa o seed oficial do
    projeto, que insere os usuários demo e o pedido histórico do
    usuário 1. Replica a carga exigida pelo professor de forma
    reprodutível, sem depender de passos manuais prévios.

    Retorno:
        None.
    """
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


@pytest.fixture()
def client() -> TestClient:
    """
    Cliente HTTP de teste apontando para a aplicação real.

    Usa ``criar_app()`` (a mesma factory consumida pelo uvicorn),
    de modo que as requisições atravessam routers, dependências e
    o banco populado de produção/desenvolvimento.

    Escopo de função (um cliente novo por teste) para evitar
    vazamento de cookies de sessão entre testes — o ``TestClient``
    persiste o cookie ``access_token`` definido no login, o que
    contaminaria os testes que verificam acesso sem autenticação.

    Retorno:
        Instância de ``TestClient`` pronta para requisições.
    """
    return TestClient(criar_app())


@pytest.fixture()
def db_session() -> Session:
    """
    Sessão SQLAlchemy para consultas diretas ao banco nos testes.

    Útil para verificações que inspecionam o estado persistido
    (ex.: formato do hash de senha) sem passar pela API.

    Retorno:
        ``Session`` aberta; fechada automaticamente ao final.
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def credenciais_user1() -> Tuple[str, str]:
    """Retorna (email, senha) do usuário demo 1 (dono do pedido)."""
    return (str(settings.DEMO_USER_EMAIL), settings.DEMO_USER_PASSWORD)


@pytest.fixture()
def credenciais_user2() -> Tuple[str, str]:
    """Retorna (email, senha) do usuário demo 2 (sem pedidos)."""
    return (str(settings.DEMO_USER_2_EMAIL), settings.DEMO_USER_2_PASSWORD)


@pytest.fixture()
def token_user1(
    client: TestClient, credenciais_user1: Tuple[str, str]
) -> str:
    """
    Autentica o usuário demo 1 e devolve o JWT de acesso.

    Parâmetros:
        client: cliente HTTP de teste.
        credenciais_user1: par (email, senha) do usuário 1.

    Retorno:
        Token JWT como string.
    """
    email, senha = credenciais_user1
    resposta = client.post(
        "/api/login", json={"email": email, "senha": senha}
    )
    assert resposta.status_code == 200, resposta.text
    return resposta.json()["access_token"]


@pytest.fixture()
def token_user2(
    client: TestClient, credenciais_user2: Tuple[str, str]
) -> str:
    """
    Autentica o usuário demo 2 e devolve o JWT de acesso.

    Parâmetros:
        client: cliente HTTP de teste.
        credenciais_user2: par (email, senha) do usuário 2.

    Retorno:
        Token JWT como string.
    """
    email, senha = credenciais_user2
    resposta = client.post(
        "/api/login", json={"email": email, "senha": senha}
    )
    assert resposta.status_code == 200, resposta.text
    return resposta.json()["access_token"]


@pytest.fixture()
def gateway_rapido(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Zera a latência simulada do gateway de pagamento.

    O gateway dorme ``GATEWAY_DELAY_SECONDS`` (default 5s) em cada
    cobrança; nos testes de checkout isso é zerado para não travar
    a suíte. Não altera comportamento de segurança — apenas tempo.

    Parâmetros:
        monkeypatch: utilitário do pytest para sobrescrever valor.

    Retorno:
        None.
    """
    monkeypatch.setattr(settings, "GATEWAY_DELAY_SECONDS", 0.0)
