"""
WebSocket vs. Polling vs. Long Polling vs. Server-Sent Events (SSE).

Isso NÃO é uma implementação real de rede — é uma simulação em memória para
deixar claro o modelo mental de cada abordagem: quem inicia a comunicação,
quantas conexões/requisições são gastas, e se é uni ou bidirecional.

Em um projeto real, use bibliotecas como `websockets`/`socket.io` (WebSocket)
ou `EventSource` no browser (SSE).

Rode: python websocket_vs_alternativas.py
"""
import time


# ---------------------------------------------------------------------------
# POLLING (RUIM para tempo real)
# Cliente pergunta "tem novidade?" em intervalos fixos, mesmo quando não há
# nada de novo. Desperdiça requisições e tem latência = intervalo de polling.
# ---------------------------------------------------------------------------

class ServidorComPolling:
    def __init__(self):
        self._novidades: list[str] = []

    def publicar_novidade(self, mensagem: str) -> None:
        self._novidades.append(mensagem)

    def cliente_pergunta(self) -> str | None:
        if self._novidades:
            return self._novidades.pop(0)
        return None


# ---------------------------------------------------------------------------
# LONG POLLING (melhor que polling, ainda é HTTP request/response)
# Cliente pergunta e o servidor SEGURA a resposta até ter uma novidade (ou
# até um timeout). Reduz requisições vazias, mas ainda é uma nova conexão
# HTTP a cada rodada.
# ---------------------------------------------------------------------------

class ServidorComLongPolling:
    def __init__(self):
        self._novidades: list[str] = []

    def publicar_novidade(self, mensagem: str) -> None:
        self._novidades.append(mensagem)

    def cliente_pergunta_e_espera(self, timeout_s: float = 2.0) -> str | None:
        espera_decorrida = 0.0
        intervalo_checagem = 0.1
        while espera_decorrida < timeout_s:
            if self._novidades:
                return self._novidades.pop(0)
            time.sleep(intervalo_checagem)
            espera_decorrida += intervalo_checagem
        return None  # timeout: cliente precisa abrir nova requisição


# ---------------------------------------------------------------------------
# SERVER-SENT EVENTS (SSE)
# Stream UNIDIRECIONAL servidor -> cliente sobre uma única conexão HTTP.
# Ótimo para notificações e feeds, mas o cliente não consegue enviar dados
# de volta pelo mesmo canal (precisaria de uma requisição HTTP separada).
# ---------------------------------------------------------------------------

class ServidorComSSE:
    def __init__(self):
        self._assinantes: list[list[str]] = []

    def cliente_conecta(self) -> list[str]:
        """Cliente abre UMA conexão e fica recebendo eventos nela."""
        buffer_do_cliente: list[str] = []
        self._assinantes.append(buffer_do_cliente)
        return buffer_do_cliente

    def enviar_evento(self, mensagem: str) -> None:
        for buffer in self._assinantes:
            buffer.append(mensagem)  # simula o "push" do servidor pro cliente


# ---------------------------------------------------------------------------
# WEBSOCKET (BOM para tempo real bidirecional)
# UMA conexão persistente, full-duplex: cliente e servidor podem enviar
# mensagens um pro outro a qualquer momento, sem reabrir conexão.
# Ideal para chat, jogos multiplayer, colaboração em tempo real.
# ---------------------------------------------------------------------------

class ConexaoWebSocket:
    def __init__(self, id_cliente: str):
        self.id_cliente = id_cliente
        self.aberta = True
        self.mensagens_recebidas: list[str] = []

    def receber_do_servidor(self, mensagem: str) -> None:
        if self.aberta:
            self.mensagens_recebidas.append(mensagem)

    def enviar_ao_servidor(self, servidor: "ServidorWebSocket", mensagem: str) -> None:
        if self.aberta:
            servidor.processar_mensagem_do_cliente(self.id_cliente, mensagem)


class ServidorWebSocket:
    """Um único servidor. Note que conexões são STATEFUL — cada cliente fica
    amarrado à instância onde fez o handshake (ver observação sobre escala)."""

    def __init__(self):
        self._conexoes: dict[str, ConexaoWebSocket] = {}

    def handshake(self, id_cliente: str) -> ConexaoWebSocket:
        conexao = ConexaoWebSocket(id_cliente)
        self._conexoes[id_cliente] = conexao
        print(f"[WebSocket] handshake concluído (HTTP Upgrade -> 101) para {id_cliente}")
        return conexao

    def processar_mensagem_do_cliente(self, id_cliente: str, mensagem: str) -> None:
        print(f"[WebSocket] servidor recebeu de {id_cliente}: {mensagem}")
        # broadcast simples: reenvia para todos os outros clientes conectados
        for outro_id, conexao in self._conexoes.items():
            if outro_id != id_cliente:
                conexao.receber_do_servidor(f"{id_cliente} disse: {mensagem}")


if __name__ == "__main__":
    print("=== Polling ===")
    servidor_polling = ServidorComPolling()
    print("Cliente pergunta:", servidor_polling.cliente_pergunta())  # nada ainda
    servidor_polling.publicar_novidade("nova mensagem!")
    print("Cliente pergunta de novo:", servidor_polling.cliente_pergunta())
    print("Custo: 1 requisição vazia + 1 requisição com resultado.")

    print("\n=== Long Polling ===")
    servidor_lp = ServidorComLongPolling()
    servidor_lp.publicar_novidade("evento imediato")
    print("Cliente pergunta e espera:", servidor_lp.cliente_pergunta_e_espera())
    print("Custo: conexão fica aberta até ter novidade (ou timeout) — menos requisições vazias.")

    print("\n=== Server-Sent Events (SSE) ===")
    servidor_sse = ServidorComSSE()
    buffer_cliente_a = servidor_sse.cliente_conecta()
    servidor_sse.enviar_evento("cotacao atualizada: R$ 5,42")
    servidor_sse.enviar_evento("cotacao atualizada: R$ 5,45")
    print("Cliente A recebeu (stream unidirecional):", buffer_cliente_a)
    print("Limitação: cliente não pode responder pelo mesmo canal.")

    print("\n=== WebSocket (bidirecional, tempo real) ===")
    servidor_ws = ServidorWebSocket()
    conexao_a = servidor_ws.handshake("usuario-A")
    conexao_b = servidor_ws.handshake("usuario-B")
    conexao_a.enviar_ao_servidor(servidor_ws, "oi, tudo bem?")
    print("Usuário B recebeu:", conexao_b.mensagens_recebidas)
    conexao_b.enviar_ao_servidor(servidor_ws, "tudo certo!")
    print("Usuário A recebeu:", conexao_a.mensagens_recebidas)

    print(
        "\nObservação de escala: conexões WebSocket são stateful — um cliente fica "
        "amarrado à instância do servidor onde fez o handshake. Para escalar "
        "horizontalmente, servidores diferentes precisam trocar mensagens entre si "
        "via um Pub/Sub externo (ex: Redis Pub/Sub, Kafka), senão uma mensagem do "
        "usuário A (na instância 1) nunca chegaria ao usuário B (na instância 2)."
    )
