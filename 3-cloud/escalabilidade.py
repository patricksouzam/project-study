"""
Escalabilidade vertical vs. horizontal, e elasticidade (auto scaling).

Rode: python escalabilidade.py
"""


# ---------------------------------------------------------------------------
# ESCALABILIDADE VERTICAL (scale up)
# Aumentar recursos de UMA única máquina. Simples, mas tem teto físico e
# custo cresce rápido (dobrar CPU não é 2x o preço, geralmente é mais).
# ---------------------------------------------------------------------------

class ServidorVertical:
    NIVEIS_DISPONIVEIS = [2, 4, 8, 16, 32]  # vCPUs disponíveis para upgrade

    def __init__(self, vcpus: int = 2):
        self.vcpus = vcpus
        self.capacidade_req_por_segundo = vcpus * 50

    def escalar_verticalmente(self) -> None:
        indice_atual = self.NIVEIS_DISPONIVEIS.index(self.vcpus)
        if indice_atual == len(self.NIVEIS_DISPONIVEIS) - 1:
            print("Atingido o limite físico da máquina — não é possível escalar mais.")
            return
        self.vcpus = self.NIVEIS_DISPONIVEIS[indice_atual + 1]
        self.capacidade_req_por_segundo = self.vcpus * 50
        print(f"Servidor único agora com {self.vcpus} vCPUs (capacidade: {self.capacidade_req_por_segundo} req/s)")


# ---------------------------------------------------------------------------
# ESCALABILIDADE HORIZONTAL (scale out)
# Adicionar mais instâncias. Exige que a aplicação seja "stateless" (sem
# estado local que dependa de estar sempre na mesma máquina) e um load
# balancer na frente. Praticamente ilimitado.
# ---------------------------------------------------------------------------

class ClusterHorizontal:
    CAPACIDADE_POR_INSTANCIA = 100  # req/s por instância padrão

    def __init__(self, instancias: int = 1):
        self.instancias = instancias

    @property
    def capacidade_total(self) -> int:
        return self.instancias * self.CAPACIDADE_POR_INSTANCIA

    def adicionar_instancia(self) -> None:
        self.instancias += 1
        print(f"Nova instância adicionada. Total: {self.instancias} instâncias "
              f"(capacidade: {self.capacidade_total} req/s)")

    def remover_instancia(self) -> None:
        if self.instancias <= 1:
            print("Não é possível remover — precisa de ao menos 1 instância.")
            return
        self.instancias -= 1
        print(f"Instância removida. Total: {self.instancias} instâncias "
              f"(capacidade: {self.capacidade_total} req/s)")


# ---------------------------------------------------------------------------
# ELASTICIDADE (auto scaling)
# Diferente de "escalar manualmente": o sistema observa uma métrica (ex: uso
# de CPU, requisições/s) e decide sozinho quando adicionar/remover instâncias.
# Isso é o que permite suportar um pico (Black Friday) sem pagar a capacidade
# máxima o ano inteiro.
# ---------------------------------------------------------------------------

class AutoScaler:
    def __init__(self, cluster: ClusterHorizontal, limite_superior: float = 0.8, limite_inferior: float = 0.3):
        self.cluster = cluster
        self.limite_superior = limite_superior  # acima disso, escala para cima
        self.limite_inferior = limite_inferior   # abaixo disso, escala para baixo

    def avaliar(self, requisicoes_por_segundo: int) -> None:
        uso = requisicoes_por_segundo / self.cluster.capacidade_total
        print(f"Carga atual: {requisicoes_por_segundo} req/s "
              f"({uso:.0%} da capacidade de {self.cluster.capacidade_total} req/s)")

        if uso >= self.limite_superior:
            print("  -> Uso acima do limite superior: escalando para CIMA automaticamente")
            self.cluster.adicionar_instancia()
        elif uso <= self.limite_inferior:
            print("  -> Uso abaixo do limite inferior: escalando para BAIXO automaticamente (economia de custo)")
            self.cluster.remover_instancia()
        else:
            print("  -> Uso dentro da faixa saudável: nenhuma ação necessária")


if __name__ == "__main__":
    print("=== Escalabilidade Vertical ===")
    servidor = ServidorVertical(vcpus=2)
    print(f"Início: {servidor.vcpus} vCPUs, capacidade {servidor.capacidade_req_por_segundo} req/s")
    servidor.escalar_verticalmente()
    servidor.escalar_verticalmente()

    print("\n=== Escalabilidade Horizontal ===")
    cluster = ClusterHorizontal(instancias=2)
    print(f"Início: {cluster.instancias} instâncias, capacidade {cluster.capacidade_total} req/s")
    cluster.adicionar_instancia()
    cluster.adicionar_instancia()

    print("\n=== Elasticidade (Auto Scaling) simulando um dia com pico de tráfego ===")
    cluster2 = ClusterHorizontal(instancias=2)
    autoscaler = AutoScaler(cluster2)
    trafego_ao_longo_do_dia = [150, 180, 350, 400, 120, 60]  # req/s em diferentes horários
    for req_s in trafego_ao_longo_do_dia:
        autoscaler.avaliar(req_s)
        print()
