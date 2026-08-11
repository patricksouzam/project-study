"""
Simulação conceitual (sem dependências externas) da DIFERENÇA de propósito
entre RabbitMQ (fila ponto-a-ponto, mensagem é consumida e some) e Kafka
(log distribuído, múltiplos consumidores leem o mesmo stream, com retenção
de histórico).

Isso NÃO é uma implementação real de RabbitMQ/Kafka — é uma simulação em
memória para deixar clara a diferença de modelo mental. Em um projeto real,
use bibliotecas como `pika` (RabbitMQ) ou `confluent-kafka`/`kafka-python`.

Rode: python filas_rabbitmq_vs_kafka.py
"""
from collections import deque


# ---------------------------------------------------------------------------
# Estilo RabbitMQ: fila. Cada mensagem é entregue a UM consumidor e removida.
# Ótimo para: distribuir tarefas de trabalho (work queue), garantir que cada
# tarefa seja processada uma única vez por um dos workers disponíveis.
# ---------------------------------------------------------------------------

class FilaEstiloRabbitMQ:
    def __init__(self, nome: str):
        self.nome = nome
        self._mensagens = deque()

    def publicar(self, mensagem: str) -> None:
        self._mensagens.append(mensagem)
        print(f"[RabbitMQ:{self.nome}] mensagem publicada: {mensagem}")

    def consumir(self, worker: str) -> None:
        if not self._mensagens:
            print(f"[RabbitMQ:{self.nome}] fila vazia, {worker} não recebeu nada")
            return
        mensagem = self._mensagens.popleft()  # removida da fila ao ser consumida
        print(f"[RabbitMQ:{self.nome}] {worker} consumiu e REMOVEU: {mensagem}")


# ---------------------------------------------------------------------------
# Estilo Kafka: log/stream. A mensagem permanece no tópico (por um período de
# retenção); múltiplos consumidores (grupos diferentes) podem ler o MESMO
# conjunto de mensagens, cada um controlando seu próprio "offset" (posição de leitura).
# Ótimo para: streaming de eventos, múltiplos times consumindo o mesmo dado
# para propósitos diferentes (ex: BI, auditoria, notificação).
# ---------------------------------------------------------------------------

class TopicoEstiloKafka:
    def __init__(self, nome: str):
        self.nome = nome
        self._log: list[str] = []  # histórico completo, nada é removido
        self._offsets: dict[str, int] = {}  # posição de leitura por grupo de consumidor

    def publicar(self, mensagem: str) -> None:
        self._log.append(mensagem)
        print(f"[Kafka:{self.nome}] evento adicionado ao log (offset {len(self._log) - 1}): {mensagem}")

    def consumir(self, grupo_consumidor: str) -> None:
        offset_atual = self._offsets.get(grupo_consumidor, 0)
        if offset_atual >= len(self._log):
            print(f"[Kafka:{self.nome}] grupo '{grupo_consumidor}' já leu tudo (offset {offset_atual})")
            return
        mensagem = self._log[offset_atual]  # NÃO remove — outros grupos ainda podem lê-la
        self._offsets[grupo_consumidor] = offset_atual + 1
        print(f"[Kafka:{self.nome}] grupo '{grupo_consumidor}' leu (offset {offset_atual}): {mensagem}")


if __name__ == "__main__":
    print("=== Estilo RabbitMQ (work queue) ===")
    fila = FilaEstiloRabbitMQ("processar-boleto")
    fila.publicar("boleto-123")
    fila.consumir("worker-A")
    fila.consumir("worker-B")  # fila já está vazia, boleto foi consumido só uma vez

    print("\n=== Estilo Kafka (log de eventos) ===")
    topico = TopicoEstiloKafka("pedidos-criados")
    topico.publicar("pedido-001")
    topico.publicar("pedido-002")

    # Dois grupos DIFERENTES (ex: time de BI e time de Notificações) leem o MESMO stream
    topico.consumir("time-bi")
    topico.consumir("time-bi")
    topico.consumir("time-notificacoes")  # começa do zero, independente do time-bi

    print(
        "\nConclusão: no RabbitMQ a mensagem 'some' após ser consumida (ideal para "
        "tarefas). No Kafka, o evento fica retido e cada consumidor tem seu próprio "
        "ponteiro de leitura (ideal para múltiplos consumidores do mesmo stream)."
    )
