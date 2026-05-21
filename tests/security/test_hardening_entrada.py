"""
Testes de segurança — hardening de entrada e de respostas.

Foco: resistência a injeção (SQL/XSS), ausência de enumeração de
usuários e presença de cabeçalhos de segurança. Cobre OWASP
A03:2021 (Injection) e A05:2021 (Security Misconfiguration).

Disciplina: Teste de Software (categoria Security)
Projeto: P0912_ECOMMERCE
"""

# 1) Imports de bibliotecas de terceiros
import pytest
from fastapi.testclient import TestClient

# 2) Imports locais
from ecommerce.config import settings


@pytest.mark.security
class TestResistenciaAInjecao:
    """A camada de entrada não deve ser vulnerável a injeção."""

    def test_login_resiste_a_sql_injection(
        self, client: TestClient
    ) -> None:
        """
        Payload clássico de SQL injection não deve autenticar.

        Como o acesso usa ORM parametrizado + bcrypt, a tentativa
        ``' OR '1'='1`` deve ser tratada como dado, jamais como SQL.
        """
        # Act
        resposta = client.post(
            "/api/login",
            json={"email": "admin' OR '1'='1", "senha": "x"},
        )
        # Assert — nunca pode resultar em login bem-sucedido
        assert resposta.status_code != 200, resposta.text

    def test_entrada_com_script_nao_e_refletida(
        self, client: TestClient
    ) -> None:
        """
        Entrada com ``<script>`` não pode ser refletida sem escape.

        Mitiga XSS refletido: o conteúdo malicioso não deve aparecer
        cru no corpo da resposta.
        """
        # Act
        resposta = client.post(
            "/api/login",
            json={"email": "<script>alert(1)</script>", "senha": "x"},
        )
        # Assert
        assert "<script>" not in resposta.text


@pytest.mark.security
class TestEnumeracaoEHeaders:
    """Não vazar existência de conta e expor cabeçalhos de proteção."""

    def test_login_nao_permite_enumeracao_de_usuario(
        self, client: TestClient
    ) -> None:
        """
        Usuário inexistente e senha errada devem dar a MESMA resposta.

        Respostas distintas permitiriam descobrir e-mails válidos
        (enumeração de usuários).
        """
        # Arrange / Act
        inexistente = client.post(
            "/api/login",
            json={"email": "naoexiste@uni7.edu.br", "senha": "x"},
        )
        senha_errada = client.post(
            "/api/login",
            json={
                "email": str(settings.DEMO_USER_EMAIL),
                "senha": "senha-errada",
            },
        )
        # Assert
        assert inexistente.status_code == senha_errada.status_code
        assert inexistente.json() == senha_errada.json()

    def test_resposta_deve_ter_cabecalho_x_content_type_options(
        self, client: TestClient
    ) -> None:
        """
        A resposta deveria trazer ``X-Content-Type-Options: nosniff``.

        Esperado seguro: cabeçalho presente. Sua ausência expõe a
        UI a MIME sniffing — DEFEITO de hardening (Security
        Misconfiguration).
        """
        # Act
        resposta = client.get("/")
        # Assert
        assert "x-content-type-options" in resposta.headers, (
            "Cabeçalhos de segurança ausentes: "
            f"{list(resposta.headers.keys())}"
        )
