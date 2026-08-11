"""
Exemplos de DRY, KISS e YAGNI.
Rode: python dry_kiss_yagni.py
"""


# ---------------------------------------------------------------------------
# DRY - Don't Repeat Yourself
# ---------------------------------------------------------------------------

def validar_pedido_ruim(pedido: dict) -> bool:
    """RUIM: a regra de validação de e-mail está duplicada em várias funções.
    Se a regra mudar (ex: exigir domínio corporativo), é preciso lembrar de
    atualizar TODOS os lugares — e é fácil esquecer um.
    """
    if "@" not in pedido.get("email_cliente", ""):
        return False
    return True


def validar_cadastro_ruim(cadastro: dict) -> bool:
    """RUIM: mesma lógica de validação de e-mail, copiada e colada."""
    if "@" not in cadastro.get("email", ""):
        return False
    return True


def validar_email(email: str) -> bool:
    """BOM: uma única fonte de verdade para a regra de validação."""
    return "@" in email and "." in email.split("@")[-1]


def validar_pedido(pedido: dict) -> bool:
    return validar_email(pedido.get("email_cliente", ""))


def validar_cadastro(cadastro: dict) -> bool:
    return validar_email(cadastro.get("email", ""))


# ---------------------------------------------------------------------------
# KISS - Keep It Simple, Stupid
# ---------------------------------------------------------------------------

def classificar_idade_ruim(idade: int) -> str:
    """RUIM: complexidade desnecessária para um problema simples."""
    categorias = {
        "criança": lambda i: i < 12,
        "adolescente": lambda i: 12 <= i < 18,
        "adulto": lambda i: 18 <= i < 60,
        "idoso": lambda i: i >= 60,
    }
    resultado = None
    for nome_categoria, regra in categorias.items():
        aplica = regra(idade)
        if aplica and resultado is None:
            resultado = nome_categoria
    return resultado or "desconhecido"


def classificar_idade(idade: int) -> str:
    """BOM: direto ao ponto, fácil de ler e manter."""
    if idade < 12:
        return "criança"
    if idade < 18:
        return "adolescente"
    if idade < 60:
        return "adulto"
    return "idoso"


# ---------------------------------------------------------------------------
# YAGNI - You Aren't Gonna Need It
# ---------------------------------------------------------------------------

class ExportadorDeRelatorioRuim:
    """RUIM: só existe a necessidade de exportar em CSV hoje, mas o código já
    prevê PDF, XML, Excel, "plugins" de exportação futuros... tudo especulativo,
    sem requisito real. Isso é over-engineering.
    """

    def __init__(self, formato: str = "csv", plugins: list | None = None):
        self.formato = formato
        self.plugins = plugins or []

    def exportar(self, dados: list[dict]) -> str:
        if self.formato == "csv":
            return self._exportar_csv(dados)
        elif self.formato == "pdf":
            raise NotImplementedError("PDF ainda não solicitado por ninguém")
        elif self.formato == "xml":
            raise NotImplementedError("XML ainda não solicitado por ninguém")
        elif self.formato == "excel":
            raise NotImplementedError("Excel ainda não solicitado por ninguém")
        raise ValueError("Formato desconhecido")

    def _exportar_csv(self, dados: list[dict]) -> str:
        if not dados:
            return ""
        colunas = list(dados[0].keys())
        linhas = [",".join(colunas)]
        for linha in dados:
            linhas.append(",".join(str(linha[c]) for c in colunas))
        return "\n".join(linhas)


def exportar_para_csv(dados: list[dict]) -> str:
    """BOM: resolve só o que foi pedido agora. Quando surgir a necessidade real
    de exportar em outro formato, aí sim se generaliza (refatoração orientada
    a requisito real, não a suposição).
    """
    if not dados:
        return ""
    colunas = list(dados[0].keys())
    linhas = [",".join(colunas)]
    for linha in dados:
        linhas.append(",".join(str(linha[c]) for c in colunas))
    return "\n".join(linhas)


if __name__ == "__main__":
    print("=== DRY ===")
    print(validar_pedido({"email_cliente": "patrick@empresa.com"}))
    print(validar_cadastro({"email": "sem-email"}))

    print("\n=== KISS ===")
    for idade in (5, 15, 30, 70):
        print(f"{idade} anos -> {classificar_idade(idade)}")

    print("\n=== YAGNI ===")
    dados = [{"nome": "Patrick", "cargo": "Arquiteto"}, {"nome": "Ana", "cargo": "Dev"}]
    print(exportar_para_csv(dados))
