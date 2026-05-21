"""
Testes de segurança — atributos do cookie de sessão.

Foco: o cookie ``access_token`` emitido no login deve ser
endurecido contra roubo de sessão: ``HttpOnly`` (bloqueia leitura
por JavaScript/XSS), ``SameSite`` (mitiga CSRF) e ``Secure``
(impede envio em conexões não criptografadas). Cobre OWASP
A05:2021 — Security Misconfiguration.

Disciplina: Teste de Software (categoria Security)
Projeto: P0912_ECOMMERCE
"""

# 1) Imports de bibliotecas de terceiros
import pytest
from fastapi.testclient import TestClient


@pytest.mark.security
class TestSegurancaDoCookieDeSessao:
    """O cookie de autenticação deve ter os atributos de proteção."""

    @staticmethod
    def _set_cookie_do_login(
        client: TestClient, email: str, senha: str
    ) -> str:
        """
        Faz login e retorna o header ``set-cookie`` bruto.

        Parâmetros:
            client: cliente HTTP de teste.
            email: email do usuário demo.
            senha: senha do usuário demo.

        Retorno:
            Conteúdo do header ``set-cookie`` (string).
        """
        resposta = client.post(
            "/api/login", json={"email": email, "senha": senha}
        )
        assert resposta.status_code == 200, resposta.text
        set_cookie = resposta.headers.get("set-cookie", "")
        assert "access_token=" in set_cookie, set_cookie
        return set_cookie.lower()

    def test_cookie_e_httponly(
        self, client: TestClient, credenciais_user1: "tuple[str, str]"
    ) -> None:
        """O cookie deve ter o atributo HttpOnly."""
        email, senha = credenciais_user1
        set_cookie = self._set_cookie_do_login(client, email, senha)
        assert "httponly" in set_cookie, set_cookie

    def test_cookie_tem_samesite(
        self, client: TestClient, credenciais_user1: "tuple[str, str]"
    ) -> None:
        """O cookie deve declarar uma política SameSite."""
        email, senha = credenciais_user1
        set_cookie = self._set_cookie_do_login(client, email, senha)
        assert "samesite" in set_cookie, set_cookie

    def test_cookie_deve_ter_flag_secure(
        self, client: TestClient, credenciais_user1: "tuple[str, str]"
    ) -> None:
        """
        O cookie deveria ter a flag ``Secure``.

        No login, ``secure=False`` está fixo no código, então o
        token trafega em HTTP puro — sujeito a interceptação.
        Esperado seguro: presença de ``Secure`` — DEFEITO se ausente.
        """
        email, senha = credenciais_user1
        set_cookie = self._set_cookie_do_login(client, email, senha)
        assert "secure" in set_cookie, (
            "Cookie de sessão sem a flag Secure: " + set_cookie
        )
