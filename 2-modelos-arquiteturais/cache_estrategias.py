"""
As 3 estratégias clássicas de cache: Cache-aside, Write-through, Write-behind.
Simulação em memória (dict) representando "cache" (ex: Redis) e "banco" (ex: Postgres).

Rode: python cache_estrategias.py
"""
import time


class BancoDeDados:
    """Simula um banco lento (cada leitura/escrita tem uma latência artificial)."""

    def __init__(self):
        self._dados: dict[str, str] = {"usuario:1": "Patrick"}

    def buscar(self, chave: str) -> str | None:
        time.sleep(0.05)  # simula latência de disco/rede
        print(f"  [Banco] SELECT lento para {chave}")
        return self._dados.get(chave)

    def salvar(self, chave: str, valor: str) -> None:
        time.sleep(0.05)
        print(f"  [Banco] INSERT/UPDATE lento para {chave} = {valor}")
        self._dados[chave] = valor


class Cache:
    """Simula um cache rápido (ex: Redis)."""

    def __init__(self):
        self._dados: dict[str, str] = {}

    def buscar(self, chave: str) -> str | None:
        valor = self._dados.get(chave)
        print(f"  [Cache] GET {chave} -> {'HIT' if valor else 'MISS'}")
        return valor

    def salvar(self, chave: str, valor: str) -> None:
        print(f"  [Cache] SET {chave} = {valor}")
        self._dados[chave] = valor


# ---------------------------------------------------------------------------
# CACHE-ASIDE (lazy loading)
# A aplicação verifica o cache primeiro; se não encontrar, busca no banco e
# grava no cache para a próxima vez. Estratégia mais comum e simples.
# ---------------------------------------------------------------------------

class RepositorioCacheAside:
    def __init__(self, cache: Cache, banco: BancoDeDados):
        self.cache = cache
        self.banco = banco

    def buscar_usuario(self, chave: str) -> str | None:
        valor = self.cache.buscar(chave)
        if valor is not None:
            return valor
        valor = self.banco.buscar(chave)
        if valor is not None:
            self.cache.salvar(chave, valor)
        return valor


# ---------------------------------------------------------------------------
# WRITE-THROUGH
# Toda escrita passa pelo cache E imediatamente pelo banco, de forma síncrona.
# Cache e banco ficam sempre consistentes, ao custo de escrita mais lenta.
# ---------------------------------------------------------------------------

class RepositorioWriteThrough:
    def __init__(self, cache: Cache, banco: BancoDeDados):
        self.cache = cache
        self.banco = banco

    def salvar_usuario(self, chave: str, valor: str) -> None:
        self.cache.salvar(chave, valor)
        self.banco.salvar(chave, valor)  # escreve no banco na hora, antes de considerar concluído


# ---------------------------------------------------------------------------
# WRITE-BEHIND (write-back)
# A escrita no cache é imediata; a persistência no banco é assíncrona/adiada
# (aqui simulada por uma fila que é "descarregada" depois). Escrita rápida,
# mas com risco de perda de dado se o cache cair antes da persistência.
# ---------------------------------------------------------------------------

class RepositorioWriteBehind:
    def __init__(self, cache: Cache, banco: BancoDeDados):
        self.cache = cache
        self.banco = banco
        self._fila_pendente: list[tuple[str, str]] = []

    def salvar_usuario(self, chave: str, valor: str) -> None:
        self.cache.salvar(chave, valor)
        self._fila_pendente.append((chave, valor))
        print(f"  [WriteBehind] escrita no banco adiada para {chave} (fila pendente: {len(self._fila_pendente)})")

    def descarregar_para_banco(self) -> None:
        """Processo assíncrono (ex: job em background) que persiste o que está pendente."""
        print("  [WriteBehind] iniciando descarga assíncrona da fila pendente...")
        while self._fila_pendente:
            chave, valor = self._fila_pendente.pop(0)
            self.banco.salvar(chave, valor)


if __name__ == "__main__":
    banco = BancoDeDados()

    print("=== Cache-aside ===")
    cache1 = Cache()
    repo1 = RepositorioCacheAside(cache1, banco)
    print("Primeira busca (esperado MISS -> vai ao banco):")
    repo1.buscar_usuario("usuario:1")
    print("Segunda busca (esperado HIT -> não vai ao banco):")
    repo1.buscar_usuario("usuario:1")

    print("\n=== Write-through ===")
    cache2 = Cache()
    repo2 = RepositorioWriteThrough(cache2, banco)
    repo2.salvar_usuario("usuario:2", "Ana")
    print("Consistente: cache e banco atualizados juntos, na mesma chamada.")

    print("\n=== Write-behind ===")
    cache3 = Cache()
    repo3 = RepositorioWriteBehind(cache3, banco)
    repo3.salvar_usuario("usuario:3", "Bruno")
    repo3.salvar_usuario("usuario:4", "Carla")
    print("Nesse momento o banco AINDA NÃO tem usuario:3/4 (risco se o processo cair aqui).")
    repo3.descarregar_para_banco()
