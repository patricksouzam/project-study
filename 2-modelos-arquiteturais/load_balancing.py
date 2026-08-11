"""
Estratégias de balanceamento de carga: Round Robin, Least Connections, IP Hash.

Rode: python load_balancing.py
"""
from abc import ABC, abstractmethod


class ServidorBackend:
    def __init__(self, nome: str):
        self.nome = nome
        self.conexoes_ativas = 0

    def atender(self) -> None:
        self.conexoes_ativas += 1

    def finalizar_requisicao(self) -> None:
        self.conexoes_ativas = max(0, self.conexoes_ativas - 1)

    def __repr__(self) -> str:
        return f"{self.nome}(conexoes={self.conexoes_ativas})"


class EstrategiaBalanceamento(ABC):
    @abstractmethod
    def escolher(self, servidores: list[ServidorBackend], ip_cliente: str) -> ServidorBackend:
        ...


# ---------------------------------------------------------------------------
# ROUND ROBIN
# Distribui as requisições em sequência circular entre os servidores.
# Simples e eficaz quando os servidores têm capacidade equivalente.
# ---------------------------------------------------------------------------

class RoundRobin(EstrategiaBalanceamento):
    def __init__(self):
        self._indice = -1

    def escolher(self, servidores: list[ServidorBackend], ip_cliente: str) -> ServidorBackend:
        self._indice = (self._indice + 1) % len(servidores)
        return servidores[self._indice]


# ---------------------------------------------------------------------------
# LEAST CONNECTIONS
# Envia a requisição para o servidor com menos conexões ativas no momento.
# Melhor quando as requisições têm duração muito variável (algumas rápidas,
# outras lentas) — evita sobrecarregar um servidor que já está "lento".
# ---------------------------------------------------------------------------

class LeastConnections(EstrategiaBalanceamento):
    def escolher(self, servidores: list[ServidorBackend], ip_cliente: str) -> ServidorBackend:
        return min(servidores, key=lambda s: s.conexoes_ativas)


# ---------------------------------------------------------------------------
# IP HASH
# O mesmo cliente (IP) é sempre direcionado ao mesmo servidor, útil quando
# se precisa de "sticky sessions" (ex: sessão de usuário guardada em memória
# local do servidor, sem um cache compartilhado).
# ---------------------------------------------------------------------------

class IpHash(EstrategiaBalanceamento):
    def escolher(self, servidores: list[ServidorBackend], ip_cliente: str) -> ServidorBackend:
        indice = hash(ip_cliente) % len(servidores)
        return servidores[indice]


class LoadBalancer:
    def __init__(self, servidores: list[ServidorBackend], estrategia: EstrategiaBalanceamento):
        self.servidores = servidores
        self.estrategia = estrategia

    def rotear(self, ip_cliente: str) -> ServidorBackend:
        servidor = self.estrategia.escolher(self.servidores, ip_cliente)
        servidor.atender()
        return servidor


if __name__ == "__main__":
    print("=== Round Robin ===")
    servidores = [ServidorBackend("srv-1"), ServidorBackend("srv-2"), ServidorBackend("srv-3")]
    lb = LoadBalancer(servidores, RoundRobin())
    for i in range(6):
        alvo = lb.rotear(f"cliente-{i}")
        print(f"Requisição {i} -> {alvo.nome}")

    print("\n=== Least Connections ===")
    servidores2 = [ServidorBackend("srv-1"), ServidorBackend("srv-2"), ServidorBackend("srv-3")]
    servidores2[0].atender()
    servidores2[0].atender()  # srv-1 já está com 2 conexões ativas (ex: requisições lentas em andamento)
    lb2 = LoadBalancer(servidores2, LeastConnections())
    for i in range(3):
        alvo = lb2.rotear(f"cliente-{i}")
        print(f"Requisição {i} -> {alvo.nome} (estado: {servidores2})")

    print("\n=== IP Hash (sticky session) ===")
    servidores3 = [ServidorBackend("srv-1"), ServidorBackend("srv-2"), ServidorBackend("srv-3")]
    lb3 = LoadBalancer(servidores3, IpHash())
    for ip in ("192.168.0.10", "192.168.0.20", "192.168.0.10", "192.168.0.10"):
        alvo = lb3.rotear(ip)
        print(f"Cliente {ip} -> sempre {alvo.nome}")
