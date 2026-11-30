# Achadinhos JR

Painel de ofertas, bot de WhatsApp e extensões de Chrome para leitura de anúncios da Shopee e criação de artes de Story.

## Filiauto

O Filiauto tem aplicação e Docker Compose próprios. A versão atual está na [branch codex/filiauto](https://github.com/arthurmendessp23-ctrl/achadinhos-jr-bot/tree/codex/filiauto). Consulte o [README do Filiauto](filiauto/README.md) para instalar e acessar o sandbox na porta 8769.

## Executar com Docker

**Pré-requisitos:** Docker com Compose, um projeto Firebase com Cloud Firestore Standard criado em modo nativo e credenciais para o processo do bot.

1. No Console do Firebase, anote o ID do projeto e crie o banco padrão. Para o Docker Desktop, use credenciais ADC de uma conta de serviço dedicada, com o papel **Cloud Datastore User** (`roles/datastore.user`). Guarde o JSON em `credenciais/firebase.json`. A pasta é montada somente para leitura. [Configuração do Firestore no servidor](https://firebase.google.com/docs/firestore/quickstart-server)
2. No PowerShell, prepare os arquivos. O comando mantém seu `.env` caso ele já exista.

   ```powershell
   if (!(Test-Path .env)) { Copy-Item .env.example .env }
   New-Item -ItemType Directory -Force config, credenciais | Out-Null
   if (!(Test-Path config/grupos.json)) {
       if (Test-Path grupos.json) { Copy-Item grupos.json config/grupos.json }
       else { Copy-Item grupos.example.json config/grupos.json }
   }
   ```

3. Configure `FIREBASE_PROJECT_ID` e `FIRESTORE_NAMESPACE` no `.env`. Use `ACHADINHOS_MODO=previa` para começar. Se já usava o SQLite, faça a [migração](docs/operacao.md#migrar-o-sqlite) **antes** de iniciar esse namespace.
4. Encerre o bot local anterior caso ele esteja usando as portas 8768 e 8772. Suba o serviço.

   ```powershell
   docker compose up -d --build bot
   docker compose ps
   ```

5. Abra o [painel local](http://127.0.0.1:8768/) e [ative o administrador mestre](docs/operacao.md#administrador-mestre-e-whatsapp). No Chrome, carregue `extensao-chrome` e `artes-jr` em `chrome://extensions` com **Carregar sem compactação**. As extensões usam o perfil do Chrome do computador para acessar a Shopee.

## Conectar WhatsApp e extensões

Confira os nomes em `config/grupos.json`. No painel, vá em **Administração → Conectar WhatsApp** e escaneie o QR com a conta do bot. A conexão iniciada pelo painel pausa a publicação automática. Confira os destinos e ligue a publicação em **Visão geral** quando for a hora de começar.

Depois do pareamento, copie as chaves de **Story** e de **descrição** em **Administração → Integrações com o Chrome**. Na extensão **Achadinhos JR — Artes de produto**, abra **Receber comandos do WhatsApp** e conecte cada chave no campo correspondente. Deixe o Chrome aberto no perfil que usa a Shopee.

Abra **Grupos** para adicionar ou remover um destino pelo convite `https://chat.whatsapp.com/…`. Para adicionar, a conta do bot precisa já participar do grupo. A edição salva os destinos pelo ID do WhatsApp.

A chave abaixo é só para a extensão **Fila do bot**, que lê ofertas para a publicação nos grupos.

```powershell
docker compose exec bot cat /var/lib/achadinhos/.fila-chave
```

Na **Whitelist**, autorize o telefone completo de quem vai escrever para o chip. No privado, um link da Shopee abre as opções **1 · Arte para Story** e **2 · Modelo de oferta para o grupo**. O modelo chega na própria conversa. Para publicar ofertas da fila, ative **Publicação automática** no painel.

## Documentação

- [Arquitetura e coleções do Firestore](docs/arquitetura.md)
- [Operação, migração, testes e recuperação](docs/operacao.md)
- [Fluxo de contribuições e padrão de commits](CONTRIBUTING.md)
- [Fluxos opcionais e instruções anteriores](LEIA-ME.md)
