# Arquitetura

O Docker Compose executa o servidor Python, o painel HTTP, o cliente Node.js do WhatsApp e seu Chromium na mesma imagem. O volume `estado` mantém apenas as sessões de navegador e as chaves das extensões. As duas extensões são executadas no Chrome do operador, no qual a Shopee já pode estar autenticada.

```mermaid
flowchart LR
    Painel["Painel e extensões Chrome"] -->|"HTTP em loopback"| Bot["Bot Python e Node.js no Docker"]
    Bot -->|"ADC e IAM"| Banco["Cloud Firestore"]
    Bot --> WhatsApp["WhatsApp Web"]
    Painel --> Shopee["Shopee no Chrome"]
```

## Persistência

Cada instância usa o caminho `instancias/{FIRESTORE_NAMESPACE}`. O ID do projeto Firebase e o nome do banco escolhem o destino.

| Coleção | Dados |
| --- | --- |
| `configuracao` | Publicação automática, limite, contador da fila e registro de migração |
| `ofertas` | Link, leitura, estado, lease temporário e histórico por grupo |
| `links_ativos`, `duplicatas`, `importacoes` | Chaves de idempotência de links, envios e importações |
| `acessos` | Contatos autorizados a usar o bot no privado |
| `cache` | Resultados reaproveitáveis e chamadas de ofertas |
| `envios_cloud`, `duplicatas_cloud` | Histórico e reservas da opção WhatsApp Cloud API |
| `publicacoes` | Mural e histórico do Telegram |

A fila usa transações para entregar uma leitura por vez, reservar o envio e descontar o limite de forma atômica. O envio para o WhatsApp ocorre fora da transação. Uma confirmação ausente fica em **Verificar envio** e as chaves de idempotência permanecem ativas. Isso permite conferir o grupo antes de decidir sobre uma nova publicação.

O backend é o único cliente do Firestore. As regras em `firestore.rules` bloqueiam acesso direto pelo navegador. O serviço é autorizado por IAM com ADC. As APIs locais usam porta em loopback e chaves próprias para extensões. Essas chaves e as sessões permanecem fora do Git e da imagem. [Regras e acesso de servidores](https://firebase.google.com/docs/firestore/security/get-started)
