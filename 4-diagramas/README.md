# Modelo C4 — 4 níveis de zoom

O Modelo C4 (Context, Container, Component, Code) resolve um problema recorrente:
um único diagrama tentando servir diretoria E equipe técnica ao mesmo tempo vira
poluição visual para os dois públicos. A solução é ter **4 diagramas com zoom
progressivo**, cada um para uma audiência e um propósito diferentes.

Os diagramas abaixo usam Mermaid (renderiza nativamente em GitHub, GitLab, Notion,
VS Code com extensão, e em artifacts). Sistema de exemplo: uma loja virtual.

## Nível 1 — Contexto (System Context)

Público: diretoria, stakeholders não-técnicos.
Pergunta que responde: "o que o sistema faz e quem interage com ele?"

```mermaid
graph TB
    Cliente["Cliente<br/>(pessoa)"]
    Entregador["Entregador<br/>(pessoa)"]

    Loja["Sistema de Loja Virtual<br/>[permite comprar produtos online]"]

    Gateway["Gateway de Pagamento<br/>[sistema externo]"]
    Correios["Serviço de Frete<br/>[sistema externo]"]

    Cliente -->|"navega, compra"| Loja
    Loja -->|"solicita cobrança"| Gateway
    Loja -->|"calcula/rastreia frete"| Correios
    Loja -->|"notifica entrega"| Entregador
```

## Nível 2 — Containers

Público: equipe técnica, arquitetos.
Pergunta que responde: "quais as grandes peças de tecnologia e como se comunicam?"

```mermaid
graph TB
    Cliente["Cliente (pessoa)"]

    subgraph Loja["Sistema de Loja Virtual"]
        SPA["Web App<br/>[React]"]
        API["API de Pedidos<br/>[Node.js/Express]"]
        Estoque["Serviço de Estoque<br/>[Python]"]
        DB[("Banco de Dados<br/>[PostgreSQL]")]
        Fila[["Fila de Eventos<br/>[Kafka]"]]
    end

    Gateway["Gateway de Pagamento<br/>[externo]"]

    Cliente -->|"HTTPS"| SPA
    SPA -->|"chamadas JSON/HTTPS"| API
    API -->|"lê/escreve"| DB
    API -->|"publica PedidoCriado"| Fila
    Fila -->|"consome evento"| Estoque
    Estoque -->|"atualiza"| DB
    API -->|"solicita cobrança HTTPS"| Gateway
```

## Nível 3 — Componentes

Público: desenvolvedores que vão mexer especificamente na API de Pedidos.
Pergunta que responde: "dentro deste container, quais os módulos internos?"

```mermaid
graph TB
    subgraph API["API de Pedidos"]
        Controller["PedidoController<br/>[recebe requisições HTTP]"]
        Servico["ServicoDePedido<br/>[regra de negócio]"]
        Validador["ValidadorDePedido<br/>[valida dados de entrada]"]
        Repositorio["RepositorioDePedido<br/>[acesso a dados]"]
        Publicador["PublicadorDeEventos<br/>[publica no Kafka]"]
    end

    DB[("PostgreSQL")]
    Fila[["Kafka"]]

    Controller --> Validador
    Controller --> Servico
    Servico --> Repositorio
    Servico --> Publicador
    Repositorio --> DB
    Publicador --> Fila
```

## Nível 4 — Código

Público: desenvolvedor implementando/revisando a classe específica.
Pergunta que responde: "como essa classe é estruturada por dentro?" (geralmente um
diagrama de classes UML — aqui, o de `ServicoDePedido`, ver `1-fundamentos/solid.py`
para o código real equivalente).

```mermaid
classDiagram
    class ServicoDePedido {
        -RepositorioDePedido repositorio
        -PublicadorDeEventos publicador
        +criarPedido(dados) Pedido
        +cancelarPedido(id) void
    }
    class RepositorioDePedido {
        <<interface>>
        +salvar(pedido) void
        +buscarPorId(id) Pedido
    }
    class PublicadorDeEventos {
        <<interface>>
        +publicar(evento) void
    }
    ServicoDePedido --> RepositorioDePedido : usa
    ServicoDePedido --> PublicadorDeEventos : usa
```

## Boas práticas aplicadas nestes diagramas

- **Consistência visual**: pessoas em retângulo simples, sistemas externos sempre
  identificados como "[externo]", bancos de dados com o símbolo cilíndrico.
- **Setas com rótulo**: nunca uma seta sem dizer o que ela representa (`HTTPS`,
  `publica`, `consome evento`).
- **Público-alvo definido por nível**: Nível 1 não tem uma linha sequer sobre
  tecnologia (Kafka, Postgres) — isso não interessa à diretoria. Nível 2 já expõe
  as tecnologias, pois o público é técnico.
- **Menos é mais**: nenhum diagrama tenta mostrar tudo — cada um conta a história
  do seu próprio nível de zoom.
