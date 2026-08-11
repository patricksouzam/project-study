"""
Simulação didática: mesma funcionalidade (finalizar pedido) implementada como
Monolito (tudo em processo, chamadas de método diretas) e como Microsserviços
(processos "separados" simulados por classes independentes se comunicando
por chamadas explícitas, como se fossem HTTP).

Rode: python monolito_vs_microsservicos.py
"""


# ---------------------------------------------------------------------------
# MONOLITO
# Uma única aplicação, um único processo, um único deploy.
# Vantagem: simples de rodar e depurar. Desvantagem: acoplamento forte —
# um bug no módulo de estoque pode derrubar o processo inteiro, e não dá
# para escalar só o módulo de pagamento sem escalar tudo.
# ---------------------------------------------------------------------------

class MonolitoLoja:
    def __init__(self):
        self.estoque = {"tenis": 10, "camisa": 5}

    def verificar_estoque(self, produto: str, quantidade: int) -> bool:
        return self.estoque.get(produto, 0) >= quantidade

    def processar_pagamento(self, valor: float) -> bool:
        print(f"[Monolito] Processando pagamento de R$ {valor:.2f}")
        return True

    def enviar_email_confirmacao(self, email: str) -> None:
        print(f"[Monolito] E-mail de confirmação enviado para {email}")

    def finalizar_pedido(self, produto: str, quantidade: int, valor: float, email: str) -> str:
        # Tudo roda dentro do mesmo processo, chamadas de método diretas.
        if not self.verificar_estoque(produto, quantidade):
            return "Estoque insuficiente"
        if not self.processar_pagamento(valor):
            return "Pagamento recusado"
        self.estoque[produto] -= quantidade
        self.enviar_email_confirmacao(email)
        return "Pedido finalizado com sucesso"


# ---------------------------------------------------------------------------
# MICROSSERVIÇOS
# Cada responsabilidade vira um "serviço" independente, com sua própria
# fronteira. Aqui simulamos a comunicação de rede com chamadas Python, mas
# na vida real cada classe seria um processo/deploy separado, se comunicando
# via HTTP, gRPC ou mensageria.
# Vantagem: escalar e implantar cada serviço de forma independente.
# Desvantagem: complexidade operacional (rede pode falhar, latência, etc).
# ---------------------------------------------------------------------------

class ServicoEstoque:
    def __init__(self):
        self._estoque = {"tenis": 10, "camisa": 5}

    def verificar(self, produto: str, quantidade: int) -> bool:
        print(f"[ServicoEstoque] Verificando estoque de {produto}")
        return self._estoque.get(produto, 0) >= quantidade

    def debitar(self, produto: str, quantidade: int) -> None:
        self._estoque[produto] -= quantidade


class ServicoPagamento:
    def processar(self, valor: float) -> bool:
        print(f"[ServicoPagamento] Processando pagamento de R$ {valor:.2f} (chamada de rede simulada)")
        return True


class ServicoNotificacao:
    def enviar_confirmacao(self, email: str) -> None:
        print(f"[ServicoNotificacao] E-mail enviado para {email} (chamada de rede simulada)")


class OrquestradorDePedido:
    """Coordena os microsserviços. Se um serviço estiver fora do ar, só aquela
    parte falha — o restante do sistema continua funcionando (isolamento de falha).
    """

    def __init__(self):
        self.estoque = ServicoEstoque()
        self.pagamento = ServicoPagamento()
        self.notificacao = ServicoNotificacao()

    def finalizar_pedido(self, produto: str, quantidade: int, valor: float, email: str) -> str:
        if not self.estoque.verificar(produto, quantidade):
            return "Estoque insuficiente"
        if not self.pagamento.processar(valor):
            return "Pagamento recusado"
        self.estoque.debitar(produto, quantidade)
        self.notificacao.enviar_confirmacao(email)
        return "Pedido finalizado com sucesso"


if __name__ == "__main__":
    print("=== MONOLITO ===")
    monolito = MonolitoLoja()
    print(monolito.finalizar_pedido("tenis", 1, 299.90, "patrick@empresa.com"))

    print("\n=== MICROSSERVIÇOS ===")
    orquestrador = OrquestradorDePedido()
    print(orquestrador.finalizar_pedido("tenis", 1, 299.90, "patrick@empresa.com"))

    print(
        "\nObservação: no monolito, se ServicoNotificacao 'caísse', o processo "
        "inteiro poderia falhar. Nos microsserviços, dá para isolar essa falha "
        "(ex: enviar notificação de forma assíncrona e tentar de novo depois)."
    )
