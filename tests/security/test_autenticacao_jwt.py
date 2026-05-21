"""
Testes de segurança — autenticação e robustez do JWT.

Foco: validação de tokens (rejeição de tokens inválidos,
forjados e mal-formados) e a força do segredo de assinatura.
Cobre OWASP API2:2023 — Broken Authentication.

Disciplina: Teste de Software (categoria Security)
Projeto: P0912_ECOMMERCE
"""

# 1) Imports da biblioteca padrão
from datetime import datetime, timezone

# 2) Imports de bibliotecas de terceiros
import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

# 3) Imports locais
from ecommerce.config import settings
from ecommerce.models import Usuario

# Conjunto de segredos notoriamente fracos (não devem ser usados
# para assinar JWT em nenhum ambiente exposto).
SEGREDOS_FRACOS = {"secret", "changeme", "password", "123456", "jwt"}
TAMANHO_MINIMO_SEGREDO = 32


@pytest.mark.security
class TestValidacaoDeToken:
    """Tokens inválidos ou forjados devem ser rejeitados."""

    def test_token_aleatorio_invalido_e_rejeitado(
        self, client: TestClient
    ) -> None:
        """Um token sem assinatura válida deve resultar em 401."""
        # Act
        resposta = client.get(
            "/api/me",
            headers={"Authorization": "Bearer token.invalido.aqui"},
        )
        # Assert
        assert resposta.status_code == 401, resposta.text

    def test_header_sem_esquema_bearer_e_rejeitado(
        self, client: TestClient, token_user1: str
    ) -> None:
        """Authorization sem o esquema ``Bearer`` deve dar 401."""
        # Act
        resposta = client.get(
            "/api/me", headers={"Authorization": token_user1}
        )
        # Assert
        assert resposta.status_code == 401, resposta.text

    def test_token_forjado_com_outro_segredo_e_rejeitado(
        self, client: TestClient, db_session: Session
    ) -> None:
        """
        Token assinado com segredo DIFERENTE não pode ser aceito.

        Confirma que a verificação de assinatura está ativa: um
        atacante sem o segredo correto não consegue forjar acesso.
        """
        # Arrange — um usuário real e um token assinado com lixo
        usuario = db_session.execute(
            select(Usuario).limit(1)
        ).scalar_one()
        agora = int(datetime.now(timezone.utc).timestamp())
        token_forjado = jwt.encode(
            {"sub": str(usuario.id), "iat": agora, "exp": agora + 3600},
            "segredo-totalmente-diferente",
            algorithm="HS256",
        )
        # Act
        resposta = client.get(
            "/api/me",
            headers={"Authorization": f"Bearer {token_forjado}"},
        )
        # Assert
        assert resposta.status_code == 401, resposta.text


@pytest.mark.security
class TestForcaDoSegredoJWT:
    """O segredo de assinatura do JWT deve ser robusto."""

    def test_segredo_jwt_nao_deve_ser_valor_fraco(self) -> None:
        """
        O ``JWT_SECRET`` não pode ser um valor trivial/curto.

        Esperado seguro: segredo fora da lista de fracos e com ao
        menos 32 caracteres. Se falhar, o segredo é adivinhável e
        tokens são forjáveis — DEFEITO de configuração de segurança.
        """
        # Arrange
        segredo = settings.JWT_SECRET.get_secret_value()
        # Assert
        assert segredo not in SEGREDOS_FRACOS, (
            f"JWT_SECRET é um valor fraco conhecido: {segredo!r}"
        )
        assert len(segredo) >= TAMANHO_MINIMO_SEGREDO, (
            f"JWT_SECRET tem só {len(segredo)} caracteres "
            f"(mínimo seguro: {TAMANHO_MINIMO_SEGREDO})"
        )

    def test_token_forjado_com_segredo_default_nao_e_aceito(
        self, client: TestClient, db_session: Session
    ) -> None:
        """
        Exploração: forja-se um token com o segredo default 'secret'.

        Se o sistema estiver com o segredo trivial, este token é
        aceito e o teste FALHA — provando que a conta de qualquer
        usuário é assumível por um atacante que conheça o default.
        """
        # Arrange
        usuario = db_session.execute(
            select(Usuario).limit(1)
        ).scalar_one()
        agora = int(datetime.now(timezone.utc).timestamp())
        token_forjado = jwt.encode(
            {"sub": str(usuario.id), "iat": agora, "exp": agora + 3600},
            "secret",
            algorithm="HS256",
        )
        # Act
        resposta = client.get(
            "/api/me",
            headers={"Authorization": f"Bearer {token_forjado}"},
        )
        # Assert — esperado seguro: rejeitado
        assert resposta.status_code == 401, (
            "Token forjado com o segredo default 'secret' foi ACEITO "
            "— qualquer conta é assumível."
        )
