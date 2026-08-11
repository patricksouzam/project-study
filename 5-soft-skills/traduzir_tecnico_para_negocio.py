"""
Soft skills não se resolvem com código, mas o EXERCÍCIO central de um arquiteto
sênior pode ser praticado como um: traduzir uma decisão técnica em argumento
de negócio, quantificando risco e custo em vez de usar jargão.

Este script simula um "tradutor" de argumentos técnicos, comparando a versão
que um desenvolvedor júnior tende a usar com a versão que um arquiteto usaria
em uma reunião com a diretoria — a mesma técnica citada no material: "se não
investirmos em observabilidade agora, o custo de um incidente em produção
pode ser 10x maior".

Rode: python traduzir_tecnico_para_negocio.py
"""
from dataclasses import dataclass


@dataclass
class ArgumentoTecnico:
    jargao: str
    explicacao_tecnica: str


@dataclass
class ArgumentoDeNegocio:
    risco_em_termos_de_negocio: str
    custo_estimado: str
    recomendacao: str


class TradutorTecnicoParaNegocio:
    """Não existe "fórmula mágica" universal — isso é modelado aqui apenas para
    tornar explícito o RACIOCÍNIO que um arquiteto faz: técnico -> impacto ->
    número -> recomendação. Na vida real, isso vem de experiência e contexto
    do negócio, não de uma tabela de lookup.
    """

    _casos: dict[str, ArgumentoDeNegocio] = {
        "observabilidade": ArgumentoDeNegocio(
            risco_em_termos_de_negocio=(
                "Sem monitoramento adequado, quando o sistema falhar em produção "
                "não saberemos O QUE quebrou nem ONDE — o time vai investigar às "
                "cegas, aumentando o tempo que os clientes ficam impactados."
            ),
            custo_estimado=(
                "Investir agora custa ~2 semanas de um engenheiro. Um incidente "
                "sem observabilidade pode levar 10x mais tempo para ser resolvido, "
                "multiplicando o tempo de indisponibilidade e a perda de vendas "
                "durante o problema."
            ),
            recomendacao="Priorizar 2 semanas de investimento em observabilidade neste trimestre.",
        ),
        "monolito_para_microsservicos": ArgumentoDeNegocio(
            risco_em_termos_de_negocio=(
                "Hoje, um bug em qualquer parte do sistema (ex: emissão de nota "
                "fiscal) pode derrubar o site inteiro, incluindo o checkout — "
                "ou seja, um problema pequeno pode parar toda a receita."
            ),
            custo_estimado=(
                "Migrar para módulos independentes é um investimento de médio prazo "
                "(meses), mas reduz o raio de impacto de falhas: um problema pontual "
                "deixa de derrubar o faturamento inteiro."
            ),
            recomendacao=(
                "Não migrar tudo de uma vez. Começar isolando o módulo de maior "
                "risco de instabilidade (ex: integrações externas) como piloto."
            ),
        ),
        "debito_tecnico": ArgumentoDeNegocio(
            risco_em_termos_de_negocio=(
                "Cada nova funcionalidade nessa área do sistema está demorando mais "
                "para ser entregue, porque o time precisa 'tomar cuidado' com um "
                "código frágil — isso significa recursos da empresa entregando "
                "menos valor por sprint."
            ),
            custo_estimado=(
                "Sem ação, o tempo de entrega nessa área tende a piorar "
                "progressivamente. O custo de resolver agora é menor do que "
                "resolver daqui a 6 meses, quando mais código vai depender disso."
            ),
            recomendacao="Reservar 20% da capacidade do time nos próximos 2 sprints para reduzir esse débito.",
        ),
    }

    def traduzir(self, chave: str) -> ArgumentoDeNegocio:
        if chave not in self._casos:
            raise ValueError(f"Caso não modelado: {chave}")
        return self._casos[chave]


def apresentar_para_desenvolvedores(arg: ArgumentoTecnico) -> str:
    return f"[Reunião técnica]\n{arg.jargao}\n-> {arg.explicacao_tecnica}"


def apresentar_para_diretoria(arg_negocio: ArgumentoDeNegocio) -> str:
    return (
        "[Reunião com diretoria]\n"
        f"Risco para o negócio: {arg_negocio.risco_em_termos_de_negocio}\n"
        f"Custo de agir agora vs. depois: {arg_negocio.custo_estimado}\n"
        f"Recomendação: {arg_negocio.recomendacao}"
    )


if __name__ == "__main__":
    casos_tecnicos = {
        "observabilidade": ArgumentoTecnico(
            jargao="Precisamos implementar logging estruturado, tracing distribuído e métricas (APM).",
            explicacao_tecnica="Hoje não temos como correlacionar logs entre serviços nem medir latência por etapa.",
        ),
        "monolito_para_microsservicos": ArgumentoTecnico(
            jargao="O acoplamento do monolito está gerando um único ponto de falha (SPOF).",
            explicacao_tecnica="Uma exceção não tratada em qualquer módulo pode derrubar o processo inteiro.",
        ),
        "debito_tecnico": ArgumentoTecnico(
            jargao="Esse módulo tem alta complexidade ciclomática e cobertura de testes baixa.",
            explicacao_tecnica="Qualquer mudança tem alto risco de efeito colateral não detectado pelos testes.",
        ),
    }

    tradutor = TradutorTecnicoParaNegocio()

    for chave, arg_tecnico in casos_tecnicos.items():
        print("=" * 70)
        print(apresentar_para_desenvolvedores(arg_tecnico))
        print()
        print(apresentar_para_diretoria(tradutor.traduzir(chave)))
        print()

    print("=" * 70)
    print(
        "\nO ponto central (passo 5 do material): o conteúdo técnico é o mesmo, "
        "mas a LINGUAGEM muda conforme a audiência. Isso não é 'dourar a pílula' "
        "— é traduzir risco técnico em risco de negócio, que é o que decisores "
        "não-técnicos usam para priorizar investimento."
    )
