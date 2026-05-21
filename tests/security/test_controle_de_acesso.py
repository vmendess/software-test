"""
Testes de segurança — controle de acesso a objetos (IDOR/BOLA).

Foco: verificar se um usuário autenticado consegue acessar
recursos (pedidos) que não lhe pertencem. Cobre a categoria
OWASP API1:2023 — Broken Object Level Authorization.

Os testes afirmam o comportamento SEGURO esperado. Quando o
código vulnerável diverge, o teste FALHA — e essa falha é a
evidência do defeito registrada no relatório técnico.

Disciplina: Teste de Software (categoria Security)
Projeto: P0912_ECOMMERCE
"""

# 1) Imports da biblioteca padrão
from typing import Optional

# 2) Imports de bibliotecas de terceiros
import pytest
from fastapi.testclient import TestClient


@pytest.mark.security
class TestControleDeAcessoPedidos:
    """Acesso a pedidos respeitando a propriedade do recurso."""

    @staticmethod
    def _primeiro_pedido_id(client: TestClient, token: str) -> Optional[int]:
        """
        Retorna o id do primeiro pedido do usuário dono do token.

        Parâmetros:
            client: cliente HTTP de teste.
            token: JWT do usuário cuja lista será consultada.

        Retorno:
            Id do primeiro pedido, ou ``None`` se a lista vazia.
        """
        resposta = client.get(
            "/api/pedidos",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resposta.status_code == 200, resposta.text
        pedidos = resposta.json()
        return pedidos[0]["id"] if pedidos else None

    def test_listar_pedidos_retorna_apenas_do_proprio_usuario(
        self, client: TestClient, token_user2: str
    ) -> None:
        """
        A listagem de pedidos não pode conter pedidos de terceiros.

        O usuário 2 não possui pedidos no seed; sua listagem deve
        vir vazia, sem vazar pedidos do usuário 1.
        """
        # Arrange / Act
        resposta = client.get(
            "/api/pedidos",
            headers={"Authorization": f"Bearer {token_user2}"},
        )
        # Assert
        assert resposta.status_code == 200, resposta.text
        assert resposta.json() == []

    def test_consultar_pedido_proprio_funciona(
        self, client: TestClient, token_user1: str
    ) -> None:
        """O dono do pedido consegue consultá-lo por id (HTTP 200)."""
        # Arrange
        pedido_id = self._primeiro_pedido_id(client, token_user1)
        assert pedido_id is not None, "seed deveria criar 1 pedido p/ user1"
        # Act
        resposta = client.get(
            f"/api/pedidos/{pedido_id}",
            headers={"Authorization": f"Bearer {token_user1}"},
        )
        # Assert
        assert resposta.status_code == 200, resposta.text

    def test_consultar_pedido_de_outro_usuario_deve_retornar_404(
        self,
        client: TestClient,
        token_user1: str,
        token_user2: str,
    ) -> None:
        """
        IDOR: usuário 2 NÃO pode ler o pedido do usuário 1.

        O esperado seguro é HTTP 404 (recurso inexistente sob a
        ótica do solicitante). Se a API devolver 200, há quebra de
        controle de acesso a objeto (OWASP API1) — DEFEITO.
        """
        # Arrange — descobre um pedido que pertence ao usuário 1
        pedido_alheio = self._primeiro_pedido_id(client, token_user1)
        assert pedido_alheio is not None
        # Act — usuário 2 tenta acessar o pedido do usuário 1
        resposta = client.get(
            f"/api/pedidos/{pedido_alheio}",
            headers={"Authorization": f"Bearer {token_user2}"},
        )
        # Assert — deve ser bloqueado
        assert resposta.status_code == 404, (
            "IDOR: pedido de outro usuário foi exposto "
            f"(status={resposta.status_code})"
        )


@pytest.mark.security
class TestAutenticacaoObrigatoria:
    """Rotas protegidas devem exigir autenticação válida."""

    @pytest.mark.parametrize(
        "metodo, caminho",
        [
            ("get", "/api/me"),
            ("get", "/api/pedidos"),
            ("get", "/api/carrinho"),
            ("post", "/api/checkout"),
        ],
    )
    def test_rota_protegida_sem_token_retorna_401(
        self, client: TestClient, metodo: str, caminho: str
    ) -> None:
        """Sem token, a rota protegida deve responder HTTP 401."""
        # Act
        resposta = client.request(metodo, caminho)
        # Assert
        assert resposta.status_code == 401, (
            f"{metodo.upper()} {caminho} deveria exigir auth "
            f"(status={resposta.status_code})"
        )
