"""
Padrões de resiliência para sistemas distribuídos:
- Circuit Breaker
- Retry com backoff exponencial
- Bulkhead

Rode: python resiliencia.py
"""
import random
import time


# ---------------------------------------------------------------------------
# CIRCUIT BREAKER
# Interrompe chamadas a um serviço que está falhando repetidamente, evitando
# que o chamador fique "preso" esperando timeouts e propagando a falha em
# cascata para o resto do sistema. Estados: FECHADO (normal) -> ABERTO
# (bloqueia chamadas) -> MEIO-ABERTO (testa se já recuperou).
# ---------------------------------------------------------------------------

class CircuitoAbertoError(Exception):
    pass


class CircuitBreaker:
    def __init__(self, limite_falhas: int = 3, tempo_recuperacao_s: float = 5.0):
        self.limite_falhas = limite_falhas
        self.tempo_recuperacao_s = tempo_recuperacao_s
        self.falhas_consecutivas = 0
        self.estado = "FECHADO"
        self._momento_abertura: float | None = None

    def _tentar_meio_abrir(self) -> None:
        if self.estado == "ABERTO" and self._momento_abertura is not None:
            if time.monotonic() - self._momento_abertura >= self.tempo_recuperacao_s:
                self.estado = "MEIO-ABERTO"
                print("  [CircuitBreaker] tempo de recuperação passou -> MEIO-ABERTO (testando)")

    def chamar(self, funcao, *args, **kwargs):
        self._tentar_meio_abrir()

        if self.estado == "ABERTO":
            raise CircuitoAbertoError("Circuito ABERTO: chamada bloqueada para proteger o sistema")

        try:
            resultado = funcao(*args, **kwargs)
        except Exception:
            self.falhas_consecutivas += 1
            print(f"  [CircuitBreaker] falha registrada ({self.falhas_consecutivas}/{self.limite_falhas})")
            if self.falhas_consecutivas >= self.limite_falhas:
                self.estado = "ABERTO"
                self._momento_abertura = time.monotonic()
                print("  [CircuitBreaker] limite de falhas atingido -> circuito ABERTO")
            raise
        else:
            if self.estado == "MEIO-ABERTO":
                print("  [CircuitBreaker] chamada de teste teve sucesso -> circuito FECHADO novamente")
            self.falhas_consecutivas = 0
            self.estado = "FECHADO"
            return resultado


# ---------------------------------------------------------------------------
# RETRY com backoff exponencial
# Tenta novamente uma operação que falhou, aumentando o intervalo entre
# tentativas (evita "martelar" um serviço já sobrecarregado).
# ---------------------------------------------------------------------------

def retry_com_backoff_exponencial(funcao, tentativas_max: int = 4, espera_inicial_s: float = 0.2):
    ultima_excecao = None
    for tentativa in range(1, tentativas_max + 1):
        try:
            return funcao()
        except Exception as e:
            ultima_excecao = e
            if tentativa == tentativas_max:
                break
            espera = espera_inicial_s * (2 ** (tentativa - 1))
            print(f"  [Retry] tentativa {tentativa} falhou ({e}). Aguardando {espera:.2f}s antes de tentar de novo...")
            time.sleep(espera)
    raise ultima_excecao


# ---------------------------------------------------------------------------
# BULKHEAD
# Isola recursos (ex: pool de conexões/threads) por funcionalidade, para que
# a sobrecarga de uma parte do sistema não afunde as demais — analogia com
# compartimentos estanques de um navio.
# ---------------------------------------------------------------------------

class RecursoEsgotadoError(Exception):
    pass


class Bulkhead:
    def __init__(self, nome: str, capacidade_maxima: int):
        self.nome = nome
        self.capacidade_maxima = capacidade_maxima
        self.em_uso = 0

    def executar(self, funcao, *args, **kwargs):
        if self.em_uso >= self.capacidade_maxima:
            raise RecursoEsgotadoError(
                f"Bulkhead '{self.nome}' sem capacidade "
                f"({self.em_uso}/{self.capacidade_maxima} em uso) — requisição rejeitada"
            )
        self.em_uso += 1
        try:
            return funcao(*args, **kwargs)
        finally:
            self.em_uso -= 1


# ---------------------------------------------------------------------------
# Simulações de serviços instáveis, para demonstrar os padrões acima.
# ---------------------------------------------------------------------------

def servico_instavel_sempre_falha():
    raise ConnectionError("Serviço externo indisponível")


def servico_instavel_falha_2_vezes():
    servico_instavel_falha_2_vezes.tentativas += 1
    if servico_instavel_falha_2_vezes.tentativas <= 2:
        raise TimeoutError("Timeout na chamada")
    return "sucesso na 3a tentativa"


servico_instavel_falha_2_vezes.tentativas = 0


def servico_lento_de_relatorio():
    time.sleep(0.01)
    return "relatório gerado"


if __name__ == "__main__":
    print("=== Circuit Breaker ===")
    cb = CircuitBreaker(limite_falhas=2, tempo_recuperacao_s=0.5)
    for i in range(4):
        try:
            cb.chamar(servico_instavel_sempre_falha)
        except CircuitoAbertoError as e:
            print(f"  Chamada {i}: bloqueada -> {e}")
        except ConnectionError as e:
            print(f"  Chamada {i}: erro real do serviço -> {e}")
    print("Aguardando tempo de recuperação do circuito...")
    time.sleep(0.6)
    try:
        cb.chamar(servico_instavel_sempre_falha)
    except (CircuitoAbertoError, ConnectionError) as e:
        print(f"  Nova tentativa após recuperação: ainda falha -> circuito abre de novo ({e})")

    print("\n=== Retry com backoff exponencial ===")
    resultado = retry_com_backoff_exponencial(servico_instavel_falha_2_vezes)
    print(f"Resultado final: {resultado}")

    print("\n=== Bulkhead ===")
    bulkhead_relatorios = Bulkhead("relatorios", capacidade_maxima=2)
    bulkhead_relatorios.em_uso = 2  # simula 2 chamadas de relatório já em andamento
    try:
        bulkhead_relatorios.executar(servico_lento_de_relatorio)
    except RecursoEsgotadoError as e:
        print(f"  {e}")
    print("  Mesmo com 'relatorios' esgotado, outro bulkhead (ex: 'pagamentos') continuaria livre.")
