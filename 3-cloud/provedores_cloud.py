"""
AWS vs. Azure vs. Google Cloud: mesmo problema, serviços equivalentes.

Isso NÃO chama nenhuma API real de nuvem — é uma tabela de tradução mental
em código, para praticar reconhecer o serviço equivalente entre provedores
e escolher entre eles com um critério explícito (custo, ecossistema, dado/ML).

Rode: python provedores_cloud.py
"""
from dataclasses import dataclass


@dataclass
class ServicoEquivalente:
    categoria: str
    aws: str
    azure: str
    google_cloud: str


CATALOGO_EQUIVALENCIAS = [
    ServicoEquivalente("Computação (VM)", "EC2", "Virtual Machines", "Compute Engine"),
    ServicoEquivalente("Serverless (função)", "Lambda", "Functions", "Cloud Functions"),
    ServicoEquivalente("Containers gerenciados", "ECS / EKS", "AKS", "GKE"),
    ServicoEquivalente("Armazenamento de objeto", "S3", "Blob Storage", "Cloud Storage"),
    ServicoEquivalente("Banco relacional gerenciado", "RDS", "Azure SQL Database", "Cloud SQL"),
    ServicoEquivalente("Banco NoSQL", "DynamoDB", "Cosmos DB", "Firestore / Bigtable"),
    ServicoEquivalente("CDN", "CloudFront", "Azure CDN", "Cloud CDN"),
    ServicoEquivalente("Load Balancer", "ELB / ALB", "Azure Load Balancer", "Cloud Load Balancing"),
    ServicoEquivalente("Fila / Mensageria", "SQS / SNS", "Service Bus", "Pub/Sub"),
    ServicoEquivalente("IAM (permissões)", "IAM", "Azure AD / Entra ID", "Cloud IAM"),
    ServicoEquivalente("Infra como código", "CloudFormation", "ARM Templates / Bicep", "Deployment Manager"),
]


# ---------------------------------------------------------------------------
# Decisão de arquitetura: escolher entre servidor sempre ativo (EC2-like) ou
# serverless (Lambda-like) depende do PADRÃO DE TRÁFEGO, não de preferência.
# Servidor ocioso 24/7 cobra por tempo ligado; serverless cobra por execução,
# mas cada provedor tem sua régua de preço/cold start.
# ---------------------------------------------------------------------------

@dataclass
class PerfilDeTrafego:
    nome: str
    picos_por_dia: int
    horas_ativas_por_dia: float  # quantas horas realmente recebe tráfego


def recomendar_modelo_de_computo(perfil: PerfilDeTrafego) -> str:
    proporcao_ociosa = 1 - (perfil.horas_ativas_por_dia / 24)
    if proporcao_ociosa >= 0.7:
        return (
            f"'{perfil.nome}': {proporcao_ociosa:.0%} do dia ocioso -> "
            f"SERVERLESS (Lambda / Cloud Functions / Azure Functions) — "
            f"paga só quando executa, sem custo de VM ociosa."
        )
    return (
        f"'{perfil.nome}': tráfego quase constante ({perfil.horas_ativas_por_dia:.0f}h/dia ativo) -> "
        f"VM COM AUTO SCALING (EC2 / Compute Engine / Azure VM) — "
        f"mais previsível e barato no longo prazo que serverless em alto volume."
    )


if __name__ == "__main__":
    print("=== Tabela de equivalências entre provedores ===")
    largura_categoria = max(len(s.categoria) for s in CATALOGO_EQUIVALENCIAS)
    for s in CATALOGO_EQUIVALENCIAS:
        print(f"{s.categoria:<{largura_categoria}}  |  AWS: {s.aws:<20} |  Azure: {s.azure:<22} |  GCP: {s.google_cloud}")

    print("\n=== Decisão de modelo de cômputo por padrão de tráfego ===")
    perfis = [
        PerfilDeTrafego("Sistema de matrícula escolar (2 semanas/ano)", picos_por_dia=1, horas_ativas_por_dia=2),
        PerfilDeTrafego("API de e-commerce (tráfego o dia todo)", picos_por_dia=5, horas_ativas_por_dia=20),
        PerfilDeTrafego("Processamento noturno de relatórios", picos_por_dia=1, horas_ativas_por_dia=1),
    ]
    for perfil in perfis:
        print("-", recomendar_modelo_de_computo(perfil))

    print(
        "\nFilosofia de cada provedor:\n"
        "  AWS: pioneira, maior catálogo de serviços, mais vagas/material de estudo.\n"
        "  Azure: forte em empresas já dentro do ecossistema Microsoft (AD, .NET, 365).\n"
        "  Google Cloud: forte em dados/ML (BigQuery, Vertex AI) e Kubernetes nativo (GKE).\n"
        "\nCertificações de entrada: AWS Certified Solutions Architect – Associate | "
        "Azure AZ-104/AZ-305 | Google Professional Cloud Architect."
    )
