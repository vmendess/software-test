"""
Testes de segurança — proteção contra força bruta no login.

Foco: tentativas repetidas de login com credenciais erradas
devem ser limitadas por taxa (rate limiting), respondendo
HTTP 429 após um número razoável de falhas. Cobre OWASP
API4:2023 — Unrestricted Resource Consumption.

O teste afirma o comportamento SEGURO (limitação). Com
``RATE_LIMIT_ENABLED=false`` (default) não há limite, então o
teste FALHA — documentando a ausência do controle.

Disciplina: Teste de Software (categoria Security)
Projeto: P0912_ECOMMERCE
"""

# 1) Imports de bibliotecas de terceiros
import pytest
from fastapi.testclient import TestClient

# 2) Imports locais
from ecommerce.config import settings

TENTATIVAS = 12


@pytest.mark.security
class TestProtecaoContraForcaBruta:
    """O endpoint de login deve frear tentativas abusivas."""

    def test_login_deve_limitar_tentativas_repetidas(
        self, client: TestClient
    ) -> None:
        """
        Após várias falhas seguidas, ao menos uma resposta deve
        ser HTTP 429 (Too Many Requests).

        Sem rate limit, todas as tentativas voltam 401 e um
        atacante pode testar senhas sem freio — DEFEITO.
        """
        # Arrange
        email = str(settings.DEMO_USER_EMAIL)
        codigos = []
        # Act — bombardeia o login com senha errada
        for _ in range(TENTATIVAS):
            resposta = client.post(
                "/api/login",
                json={"email": email, "senha": "senha-errada"},
            )
            codigos.append(resposta.status_code)
        # Assert — esperado seguro: aparece pelo menos um 429
        assert 429 in codigos, (
            "Login não aplica rate limit; "
            f"{TENTATIVAS} tentativas retornaram {set(codigos)}"
        )
