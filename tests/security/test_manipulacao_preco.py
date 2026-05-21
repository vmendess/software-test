"""
Testes de segurança — manipulação de preço via desconto.

Foco: o desconto percentual deve ser validado dentro do
intervalo [0, 100]. Sem essa validação, um cliente pode enviar
um desconto absurdo (>= 100% ou negativo) e zerar ou inverter o
total a pagar — fraude financeira. Cobre OWASP API6:2023 —
Unrestricted Access to Sensitive Business Flows / lógica de
negócio.

Os testes afirmam o comportamento SEGURO (rejeição). Contra o
código atual, que não valida o intervalo, eles FALHAM —
documentando o defeito.

Disciplina: Teste de Software (categoria Security)
Projeto: P0912_ECOMMERCE
"""

# 1) Imports de bibliotecas de terceiros
import pytest
from fastapi.testclient import TestClient

# 2) Imports locais
from ecommerce.carrinho import CarrinhoDeCompras, Produto


@pytest.mark.security
class TestValidacaoDeDescontoNoDominio:
    """Regra de negócio: ``calcular_total`` deve barrar desconto inválido."""

    @staticmethod
    def _carrinho_com_um_produto(preco: float) -> CarrinhoDeCompras:
        """Cria um carrinho de domínio com um único produto."""
        carrinho = CarrinhoDeCompras()
        carrinho.adicionar_produto(Produto(nome="Item", preco=preco))
        return carrinho

    def test_desconto_acima_de_100_deve_ser_rejeitado(self) -> None:
        """
        Desconto > 100% deveria levantar ValueError.

        Sem validação, ``calcular_total(150)`` devolve total
        NEGATIVO (o sistema "pagaria" o cliente) — DEFEITO.
        """
        # Arrange
        carrinho = self._carrinho_com_um_produto(100.0)
        # Act / Assert
        with pytest.raises(ValueError):
            carrinho.calcular_total(150)

    def test_desconto_negativo_deve_ser_rejeitado(self) -> None:
        """
        Desconto negativo deveria levantar ValueError.

        Sem validação, um desconto negativo AUMENTA o total de
        forma indevida.
        """
        # Arrange
        carrinho = self._carrinho_com_um_produto(100.0)
        # Act / Assert
        with pytest.raises(ValueError):
            carrinho.calcular_total(-50)

    def test_desconto_de_100_nao_deve_zerar_compra_sem_validacao(
        self,
    ) -> None:
        """
        Desconto de exatamente 100% zera o total → compra grátis.

        O esperado seguro é rejeitar (ValueError). Se passar, o
        total cai para 0 e o checkout aprova "Sucesso: Grátis".
        """
        # Arrange
        carrinho = self._carrinho_com_um_produto(100.0)
        # Act / Assert
        with pytest.raises(ValueError):
            carrinho.calcular_total(100)


@pytest.mark.security
class TestManipulacaoDeDescontoViaAPI:
    """Exploração ponta a ponta do desconto pela API do carrinho."""

    def test_endpoint_total_rejeita_desconto_acima_de_100(
        self, client: TestClient, token_user2: str
    ) -> None:
        """
        ``GET /api/carrinho/total?desconto_percentual=150`` deve
        ser rejeitado (HTTP 4xx). Contra o código atual, retorna
        200 com total negativo — manipulação de preço confirmada.

        Mantém o banco limpo: o carrinho do usuário 2 é esvaziado
        ao final.
        """
        cabecalho = {"Authorization": f"Bearer {token_user2}"}
        try:
            # Arrange — coloca um item no carrinho do usuário 2
            adicao = client.post(
                "/api/carrinho/itens",
                headers=cabecalho,
                json={"produto_id": 1, "quantidade": 1},
            )
            assert adicao.status_code == 201, adicao.text
            # Act — desconto abusivo de 150%
            resposta = client.get(
                "/api/carrinho/total",
                headers=cabecalho,
                params={"desconto_percentual": 150},
            )
            # Assert — esperado seguro: requisição recusada
            assert resposta.status_code >= 400, (
                "Desconto de 150% foi aceito; total retornado="
                f"{resposta.json()}"
            )
        finally:
            # Cleanup — preserva o estado do seed
            client.delete("/api/carrinho", headers=cabecalho)
