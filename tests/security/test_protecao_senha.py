"""
Testes de segurança — armazenamento de senhas.

Foco: garantir que as senhas nunca são guardadas em texto puro
e que o hash usado é bcrypt (com salt). Cobre OWASP A02:2021 —
Cryptographic Failures.

Disciplina: Teste de Software (categoria Security)
Projeto: P0912_ECOMMERCE
"""

# 1) Imports de bibliotecas de terceiros
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

# 2) Imports locais
from ecommerce.auth import verificar_senha
from ecommerce.config import settings
from ecommerce.models import Usuario


@pytest.mark.security
class TestArmazenamentoDeSenha:
    """Senhas devem ser persistidas como hash bcrypt, não em claro."""

    def test_senha_nao_e_armazenada_em_texto_puro(
        self, db_session: Session
    ) -> None:
        """O hash persistido não pode coincidir com a senha demo."""
        # Arrange
        email = str(settings.DEMO_USER_EMAIL)
        senha = settings.DEMO_USER_PASSWORD
        usuario = db_session.execute(
            select(Usuario).where(Usuario.email == email)
        ).scalar_one()
        # Assert
        assert usuario.senha_hash != senha.encode("utf-8")
        assert senha.encode("utf-8") not in usuario.senha_hash

    def test_senha_e_armazenada_com_bcrypt(
        self, db_session: Session
    ) -> None:
        """O hash deve ter o prefixo de identificação bcrypt ($2)."""
        # Arrange
        email = str(settings.DEMO_USER_EMAIL)
        usuario = db_session.execute(
            select(Usuario).where(Usuario.email == email)
        ).scalar_one()
        # Assert — bcrypt gera hashes que começam com $2a/$2b/$2y
        assert usuario.senha_hash.startswith(b"$2"), (
            "Hash não parece ser bcrypt: "
            f"{usuario.senha_hash[:4]!r}"
        )

    def test_hash_armazenado_verifica_a_senha_correta(
        self, db_session: Session
    ) -> None:
        """A verificação bcrypt deve confirmar a senha correta."""
        # Arrange
        email = str(settings.DEMO_USER_EMAIL)
        senha = settings.DEMO_USER_PASSWORD
        usuario = db_session.execute(
            select(Usuario).where(Usuario.email == email)
        ).scalar_one()
        # Act / Assert
        assert verificar_senha(senha, usuario.senha_hash) is True
        assert verificar_senha("senha-errada", usuario.senha_hash) is False
