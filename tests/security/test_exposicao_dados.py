"""
Testes de segurança — exposição excessiva de dados.

Foco: a resposta de um pedido não deve revelar o identificador
do usuário dono (``usuario_id``), que é um dado interno. Cobre
OWASP API3:2023 — Broken Object Property Level Authorization
(Excessive Data Exposure).

Disciplina: Teste de Software (categoria Security)
Projeto: P0912_ECOMMERCE
"""

# 1) Imports de bibliotecas de terceiros
import pytest
from fastapi.testclient import TestClient


@pytest.mark.security
class TestExposicaoDeDadosDePedido:
    """A serialização de pedido não deve vazar campos internos."""

    def test_resposta_de_pedido_nao_expoe_usuario_id(
        self, client: TestClient, token_user1: str
    ) -> None:
        """
        O payload do pedido não deveria conter ``usuario_id``.

        Com ``PEDIDOS_RESPOSTA_DETALHADA=true`` (default), o id do
        dono é serializado na resposta. Combinado com o IDOR, isso
        permite correlacionar pedidos a contas — DEFEITO.
        """
        cabecalho = {"Authorization": f"Bearer {token_user1}"}
        # Arrange — descobre um pedido do usuário 1
        listagem = client.get("/api/pedidos", headers=cabecalho)
        assert listagem.status_code == 200, listagem.text
        pedidos = listagem.json()
        assert pedidos, "seed deveria criar 1 pedido para o user1"
        # Act
        resposta = client.get(
            f"/api/pedidos/{pedidos[0]['id']}", headers=cabecalho
        )
        # Assert — esperado seguro: campo interno ausente/nulo
        assert resposta.status_code == 200, resposta.text
        corpo = resposta.json()
        assert corpo.get("usuario_id") is None, (
            "Pedido expõe usuario_id interno: "
            f"{corpo.get('usuario_id')}"
        )
