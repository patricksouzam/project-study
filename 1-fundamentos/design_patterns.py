"""
Um exemplo de cada categoria de Design Pattern (GoF):
- Criacional: Factory Method
- Estrutural: Adapter
- Comportamental: Strategy

Rode: python design_patterns.py
"""
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# CRIACIONAL: Factory Method
# Problema recorrente: o código cliente não deveria precisar saber QUAL classe
# concreta instanciar — isso é decidido por uma fábrica.
# ---------------------------------------------------------------------------

class Notificacao(ABC):
    @abstractmethod
    def enviar(self, mensagem: str) -> None:
        ...


class NotificacaoEmail(Notificacao):
    def enviar(self, mensagem: str) -> None:
        print(f"[Email] {mensagem}")


class NotificacaoSms(Notificacao):
    def enviar(self, mensagem: str) -> None:
        print(f"[SMS] {mensagem}")


class NotificacaoPush(Notificacao):
    def enviar(self, mensagem: str) -> None:
        print(f"[Push] {mensagem}")


class FabricaDeNotificacao:
    """O cliente pede 'email', 'sms' ou 'push' sem conhecer as classes concretas."""

    _tipos = {
        "email": NotificacaoEmail,
        "sms": NotificacaoSms,
        "push": NotificacaoPush,
    }

    @classmethod
    def criar(cls, tipo: str) -> Notificacao:
        classe = cls._tipos.get(tipo)
        if classe is None:
            raise ValueError(f"Tipo de notificação desconhecido: {tipo}")
        return classe()


# ---------------------------------------------------------------------------
# ESTRUTURAL: Adapter
# Problema recorrente: preciso usar uma classe/API existente, mas a interface
# dela não é compatível com a que meu sistema espera.
# ---------------------------------------------------------------------------

class GatewayPagamentoLegado:
    """API antiga de um fornecedor, com assinatura que não bate com a nossa."""

    def realizar_cobranca(self, valor_em_centavos: int, moeda_iso: str) -> str:
        return f"Cobrança legada de {valor_em_centavos} centavos ({moeda_iso}) realizada"


class ProcessadorDePagamento(ABC):
    """Interface que o restante do sistema espera usar."""

    @abstractmethod
    def cobrar(self, valor_reais: float) -> str:
        ...


class AdapterGatewayLegado(ProcessadorDePagamento):
    """Adapta a API antiga (centavos, moeda ISO) para a interface nova (reais)."""

    def __init__(self, gateway_legado: GatewayPagamentoLegado):
        self._gateway = gateway_legado

    def cobrar(self, valor_reais: float) -> str:
        centavos = round(valor_reais * 100)
        return self._gateway.realizar_cobranca(centavos, "BRL")


# ---------------------------------------------------------------------------
# COMPORTAMENTAL: Strategy
# Problema recorrente: o mesmo "tipo" de operação tem várias formas de ser
# executado, e a escolha do algoritmo deve poder variar em tempo de execução.
# ---------------------------------------------------------------------------

class EstrategiaDeFrete(ABC):
    @abstractmethod
    def calcular(self, peso_kg: float) -> float:
        ...


class FreteSedex(EstrategiaDeFrete):
    def calcular(self, peso_kg: float) -> float:
        return 15.0 + peso_kg * 3.5


class FretePac(EstrategiaDeFrete):
    def calcular(self, peso_kg: float) -> float:
        return 8.0 + peso_kg * 1.8


class FreteRetiradaLoja(EstrategiaDeFrete):
    def calcular(self, peso_kg: float) -> float:
        return 0.0


class Carrinho:
    """Delega o cálculo para a estratégia escolhida, sem precisar de if/elif."""

    def __init__(self, estrategia_frete: EstrategiaDeFrete):
        self._estrategia = estrategia_frete

    def definir_estrategia(self, estrategia_frete: EstrategiaDeFrete) -> None:
        self._estrategia = estrategia_frete

    def calcular_frete(self, peso_kg: float) -> float:
        return self._estrategia.calcular(peso_kg)


if __name__ == "__main__":
    print("=== Criacional: Factory Method ===")
    for tipo in ("email", "sms", "push"):
        FabricaDeNotificacao.criar(tipo).enviar("Pedido confirmado!")

    print("\n=== Estrutural: Adapter ===")
    adapter = AdapterGatewayLegado(GatewayPagamentoLegado())
    print(adapter.cobrar(149.90))

    print("\n=== Comportamental: Strategy ===")
    carrinho = Carrinho(FreteSedex())
    print(f"Sedex: R$ {carrinho.calcular_frete(2):.2f}")
    carrinho.definir_estrategia(FretePac())
    print(f"PAC: R$ {carrinho.calcular_frete(2):.2f}")
    carrinho.definir_estrategia(FreteRetiradaLoja())
    print(f"Retirada: R$ {carrinho.calcular_frete(2):.2f}")
