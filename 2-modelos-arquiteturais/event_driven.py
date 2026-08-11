"""
Arquitetura orientada a eventos (Event-Driven Architecture).

Compara acoplamento SÍNCRONO (serviço chama o outro diretamente e espera
resposta) com acoplamento por EVENTOS (serviço publica um evento; quem
quiser reage, sem que o publicador saiba quem são os consumidores).

Rode: python event_driven.py
"""
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# ACOPLAMENTO SÍNCRONO (RUIM para este cenário)
# O serviço de Pedido PRECISA conhecer e chamar diretamente Estoque, Email
# e Fidelidade. Se amanhã surgir um novo interessado (ex: Fiscal, BI), o
# código de Pedido precisa ser alterado — viola Open/Closed.
# ---------------------------------------------------------------------------

class ServicoEstoqueSincrono:
    def reservar(self, pedido_id: str) -> None:
        print(f"[Estoque] Reservando itens do pedido {pedido_id}")


class ServicoEmailSincrono:
    def notificar(self, pedido_id: str) -> None:
        print(f"[Email] Notificando cliente sobre o pedido {pedido_id}")


class ServicoFidelidadeSincrono:
    def creditar_pontos(self, pedido_id: str) -> None:
        print(f"[Fidelidade] Creditando pontos do pedido {pedido_id}")


class ServicoPedidoSincrono:
    def __init__(self):
        self.estoque = ServicoEstoqueSincrono()
        self.email = ServicoEmailSincrono()
        self.fidelidade = ServicoFidelidadeSincrono()

    def criar_pedido(self, pedido_id: str) -> None:
        print(f"[Pedido] Pedido {pedido_id} criado")
        # acoplamento direto: Pedido conhece e depende de todos os outros
        self.estoque.reservar(pedido_id)
        self.email.notificar(pedido_id)
        self.fidelidade.creditar_pontos(pedido_id)


# ---------------------------------------------------------------------------
# EVENT-DRIVEN (BOM)
# O serviço de Pedido só publica o evento "PedidoCriado". Ele não sabe (nem
# precisa saber) quem vai reagir. Novos consumidores podem se inscrever sem
# tocar no código do Pedido.
# ---------------------------------------------------------------------------

@dataclass
class Evento:
    nome: str
    dados: dict = field(default_factory=dict)


class BarramentoDeEventos:
    """Simula um message broker simples (na vida real: Kafka, RabbitMQ, SNS...)."""

    def __init__(self):
        self._assinantes: dict[str, list] = {}

    def inscrever(self, nome_evento: str, callback) -> None:
        self._assinantes.setdefault(nome_evento, []).append(callback)

    def publicar(self, evento: Evento) -> None:
        print(f"[Barramento] Evento publicado: {evento.nome}")
        for callback in self._assinantes.get(evento.nome, []):
            callback(evento)


class ServicoPedidoEventDriven:
    def __init__(self, barramento: BarramentoDeEventos):
        self.barramento = barramento

    def criar_pedido(self, pedido_id: str) -> None:
        print(f"[Pedido] Pedido {pedido_id} criado")
        # Pedido não conhece Estoque, Email, Fidelidade — apenas publica o fato.
        self.barramento.publicar(Evento("PedidoCriado", {"pedido_id": pedido_id}))


def consumidor_estoque(evento: Evento) -> None:
    print(f"[Estoque] Reservando itens do pedido {evento.dados['pedido_id']}")


def consumidor_email(evento: Evento) -> None:
    print(f"[Email] Notificando cliente sobre o pedido {evento.dados['pedido_id']}")


def consumidor_fidelidade(evento: Evento) -> None:
    print(f"[Fidelidade] Creditando pontos do pedido {evento.dados['pedido_id']}")


def consumidor_fiscal_novo(evento: Evento) -> None:
    """Consumidor adicionado depois, sem alterar ServicoPedidoEventDriven."""
    print(f"[Fiscal] Emitindo nota fiscal do pedido {evento.dados['pedido_id']}")


if __name__ == "__main__":
    print("=== SÍNCRONO (acoplado) ===")
    ServicoPedidoSincrono().criar_pedido("PED-001")

    print("\n=== EVENT-DRIVEN (desacoplado) ===")
    barramento = BarramentoDeEventos()
    barramento.inscrever("PedidoCriado", consumidor_estoque)
    barramento.inscrever("PedidoCriado", consumidor_email)
    barramento.inscrever("PedidoCriado", consumidor_fidelidade)

    pedido_service = ServicoPedidoEventDriven(barramento)
    pedido_service.criar_pedido("PED-002")

    print("\n--- Requisito novo: setor Fiscal também precisa saber do pedido ---")
    barramento.inscrever("PedidoCriado", consumidor_fiscal_novo)
    pedido_service.criar_pedido("PED-003")
    print("\nObserve: ServicoPedidoEventDriven não mudou nada para suportar o novo consumidor.")
