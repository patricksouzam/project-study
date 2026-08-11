# Os 5 Passos para a Transição a Arquiteto de Software — Exemplos em Código

Requer Python 3.10+. Cada pasta é independente; rode qualquer arquivo com `python nome_do_arquivo.py`.

No Windows, se acentos aparecerem corrompidos no terminal, rode antes:
`$env:PYTHONIOENCODING="utf-8"` (PowerShell) ou `export PYTHONIOENCODING=utf-8` (bash).

## Estrutura

- **1-fundamentos/** — `solid.py` (5 princípios SOLID), `dry_kiss_yagni.py`, `design_patterns.py` (Factory Method, Adapter, Strategy)
- **2-modelos-arquiteturais/** — monolito vs. microsserviços, event-driven, RabbitMQ vs. Kafka (simulado), estratégias de cache, load balancing, WebSocket vs. Polling/Long Polling/SSE
- **3-cloud/** — escalabilidade vertical/horizontal + elasticidade, resiliência (Circuit Breaker, Retry com backoff, Bulkhead), tabela de equivalências AWS/Azure/Google Cloud
- **4-diagramas/** — `README.md` com Modelo C4 (4 níveis) em Mermaid
- **5-soft-skills/** — `traduzir_tecnico_para_negocio.py`, exercício de tradução de argumento técnico em argumento de negócio

Cada arquivo contrasta um bloco "RUIM" (viola o conceito) com um "BOM" (aplica o conceito), para deixar o porquê explícito.
