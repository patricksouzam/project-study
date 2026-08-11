"""
Exemplos dos 5 princípios SOLID.
Cada princípio tem um bloco "RUIM" (viola o princípio) e um "BOM" (aplica o princípio).
Rode: python solid.py
"""
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# S - Single Responsibility Principle
# Cada classe deve ter um único motivo para mudar.
# ---------------------------------------------------------------------------

class RelatorioRuim:
    """RUIM: mistura regra de negócio (cálculo) com formatação e persistência."""

    def __init__(self, vendas: list[float]):
        self.vendas = vendas

    def calcular_total(self) -> float:
        return sum(self.vendas)

    def formatar_como_html(self) -> str:
        return f"<p>Total: R$ {self.calcular_total():.2f}</p>"

    def salvar_em_arquivo(self, caminho: str) -> None:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(self.formatar_como_html())


class CalculadoraDeVendas:
    """BOM: cada classe tem uma única responsabilidade."""

    def __init__(self, vendas: list[float]):
        self.vendas = vendas

    def total(self) -> float:
        return sum(self.vendas)


class FormatadorHtml:
    def formatar(self, total: float) -> str:
        return f"<p>Total: R$ {total:.2f}</p>"


class ArmazenadorDeArquivo:
    def salvar(self, conteudo: str, caminho: str) -> None:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(conteudo)


# ---------------------------------------------------------------------------
# O - Open/Closed Principle
# Aberto para extensão, fechado para modificação.
# ---------------------------------------------------------------------------

class CalculadoraDeDescontoRuim:
    """RUIM: para cada novo tipo de cliente, precisa editar este método (if/elif crescente)."""

    def calcular(self, tipo_cliente: str, valor: float) -> float:
        if tipo_cliente == "comum":
            return valor
        elif tipo_cliente == "prata":
            return valor * 0.95
        elif tipo_cliente == "ouro":
            return valor * 0.90
        # cada novo tipo de cliente exige alterar esta classe
        return valor


class PoliticaDeDesconto(ABC):
    """BOM: nova regra = nova classe, sem tocar nas existentes."""

    @abstractmethod
    def aplicar(self, valor: float) -> float:
        ...


class DescontoComum(PoliticaDeDesconto):
    def aplicar(self, valor: float) -> float:
        return valor


class DescontoPrata(PoliticaDeDesconto):
    def aplicar(self, valor: float) -> float:
        return valor * 0.95


class DescontoOuro(PoliticaDeDesconto):
    def aplicar(self, valor: float) -> float:
        return valor * 0.90


class DescontoDiamante(PoliticaDeDesconto):
    """Nova regra adicionada sem modificar nenhuma classe existente."""

    def aplicar(self, valor: float) -> float:
        return valor * 0.80


# ---------------------------------------------------------------------------
# L - Liskov Substitution Principle
# Subtipos devem poder substituir o tipo base sem quebrar o comportamento.
# ---------------------------------------------------------------------------

class RetanguloRuim:
    def __init__(self, largura: float, altura: float):
        self.largura = largura
        self.altura = altura

    def area(self) -> float:
        return self.largura * self.altura


class QuadradoRuim(RetanguloRuim):
    """RUIM: Quadrado 'é um' Retângulo? Matematicamente sim, mas ao forçar
    largura == altura, quebra a expectativa de quem usa Retangulo (violação de LSP).
    """

    def __init__(self, lado: float):
        super().__init__(lado, lado)

    def set_largura(self, largura: float):
        self.largura = largura
        self.altura = largura  # efeito colateral inesperado para quem espera um Retangulo


class Forma(ABC):
    @abstractmethod
    def area(self) -> float:
        ...


class Retangulo(Forma):
    """BOM: hierarquia separada. Nenhuma subclasse força comportamento estranho."""

    def __init__(self, largura: float, altura: float):
        self.largura = largura
        self.altura = altura

    def area(self) -> float:
        return self.largura * self.altura


class Quadrado(Forma):
    def __init__(self, lado: float):
        self.lado = lado

    def area(self) -> float:
        return self.lado ** 2


# ---------------------------------------------------------------------------
# I - Interface Segregation Principle
# Interfaces pequenas e específicas em vez de uma "gigante".
# ---------------------------------------------------------------------------

class TrabalhadorRuim(ABC):
    """RUIM: obriga toda implementação a suportar métodos que talvez não façam sentido."""

    @abstractmethod
    def trabalhar(self): ...

    @abstractmethod
    def comer(self): ...


class RoboRuim(TrabalhadorRuim):
    def trabalhar(self):
        print("Robô trabalhando...")

    def comer(self):
        # Robô não come; é forçado a implementar um método sem sentido
        raise NotImplementedError("Robôs não comem")


class Trabalhavel(ABC):
    @abstractmethod
    def trabalhar(self): ...


class Alimentavel(ABC):
    @abstractmethod
    def comer(self): ...


class Humano(Trabalhavel, Alimentavel):
    def trabalhar(self):
        print("Humano trabalhando...")

    def comer(self):
        print("Humano almoçando...")


class Robo(Trabalhavel):
    """BOM: só implementa a interface que realmente se aplica a ele."""

    def trabalhar(self):
        print("Robô trabalhando...")


# ---------------------------------------------------------------------------
# D - Dependency Inversion Principle
# Módulos de alto nível não devem depender de detalhes de baixo nível,
# ambos devem depender de abstrações.
# ---------------------------------------------------------------------------

class MySQLRuim:
    def salvar(self, dado: str):
        print(f"[MySQL] salvando: {dado}")


class ServicoDeUsuarioRuim:
    """RUIM: depende diretamente de uma implementação concreta (MySQL).
    Trocar de banco exige alterar esta classe.
    """

    def __init__(self):
        self.banco = MySQLRuim()

    def criar_usuario(self, nome: str):
        self.banco.salvar(nome)


class RepositorioDeUsuario(ABC):
    @abstractmethod
    def salvar(self, dado: str): ...


class RepositorioMySQL(RepositorioDeUsuario):
    def salvar(self, dado: str):
        print(f"[MySQL] salvando: {dado}")


class RepositorioMongo(RepositorioDeUsuario):
    def salvar(self, dado: str):
        print(f"[MongoDB] salvando: {dado}")


class ServicoDeUsuario:
    """BOM: depende da abstração (RepositorioDeUsuario), injetada via construtor.
    Trocar de banco não exige alterar esta classe (Dependency Injection).
    """

    def __init__(self, repositorio: RepositorioDeUsuario):
        self.repositorio = repositorio

    def criar_usuario(self, nome: str):
        self.repositorio.salvar(nome)


if __name__ == "__main__":
    print("=== S - Single Responsibility ===")
    calc = CalculadoraDeVendas([100.0, 250.5, 30.0])
    html = FormatadorHtml().formatar(calc.total())
    print(html)

    print("\n=== O - Open/Closed ===")
    for politica in (DescontoComum(), DescontoPrata(), DescontoOuro(), DescontoDiamante()):
        print(f"{politica.__class__.__name__}: R$ {politica.aplicar(100):.2f}")

    print("\n=== L - Liskov Substitution ===")
    formas: list[Forma] = [Retangulo(4, 5), Quadrado(4)]
    for forma in formas:
        print(f"{forma.__class__.__name__} área = {forma.area()}")

    print("\n=== I - Interface Segregation ===")
    Humano().trabalhar()
    Humano().comer()
    Robo().trabalhar()

    print("\n=== D - Dependency Inversion ===")
    servico_mysql = ServicoDeUsuario(RepositorioMySQL())
    servico_mysql.criar_usuario("Patrick")
    servico_mongo = ServicoDeUsuario(RepositorioMongo())
    servico_mongo.criar_usuario("Patrick")
