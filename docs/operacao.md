# Operação

## Configuração

| Variável | Finalidade |
| --- | --- |
| `FIREBASE_PROJECT_ID` | ID do projeto Firebase |
| `FIRESTORE_DATABASE` | ID do banco, por padrão `(default)` |
| `FIRESTORE_NAMESPACE` | Instância de dados do bot. Use namespaces distintos para teste e operação |
| `ACHADINHOS_ADC_CONTAINER` | Caminho da credencial dentro do container |
| `ACHADINHOS_MODO` | `previa` para ler e revisar a fila, `envio` para conectar o WhatsApp |

Os nomes dos grupos em `config/grupos.json` devem coincidir com os títulos do WhatsApp. Uma alteração requer recriar ou reiniciar o serviço. O processo do Docker executa com UID 10001. Em Linux, conceda a esse UID acesso de leitura à credencial montada. Em ambiente Google Cloud com identidade vinculada, remova `GOOGLE_APPLICATION_CREDENTIALS` da configuração do serviço para usar a identidade do ambiente.

Mantenha uma única instância de publicação por conta de WhatsApp e namespace. Use o [painel local](http://127.0.0.1:8768/) e mantenha as portas restritas ao computador do operador. Para as rotinas opcionais, copie `ofertas.json`, `links.txt`, `envios.json` e arquivos referenciados para `config/`.

```powershell
docker compose run --rm bot python fila_grupos.py lista
docker compose run --rm bot python automatico.py --fila --previa
docker compose --profile mural up -d mural
```

O mural, quando ativo, responde em [127.0.0.1:8000](http://127.0.0.1:8000/). O utilitário `--login-shopee` precisa de um navegador com janela. No fluxo Docker, faça a autenticação da Shopee no Chrome das extensões. As sessões de WhatsApp antigas do Windows e do Chromium do container são vinculadas separadamente.

## Migrar o SQLite

1. Pare a versão anterior e copie os arquivos disponíveis para `backup-migracao/`. Se houver arquivos `-wal` e `-shm`, preserve-os junto do banco. Guarde uma cópia antes da migração.
2. Configure o Firebase no `.env` e selecione um namespace novo antes de iniciar o bot.
3. Execute primeiro a prévia. Use também `--cloud /migracao/envios.sqlite3` e `--mural /migracao/ofertas.sqlite3` na mesma execução quando esses bancos existirem.

   ```powershell
   docker compose build bot
   $backup = "$($PWD.Path)/backup-migracao:/migracao:ro"
   docker compose run --rm -v $backup bot python migrar_firestore.py --grupos /migracao/fila_grupos.sqlite3
   docker compose run --rm -v $backup bot python migrar_firestore.py --grupos /migracao/fila_grupos.sqlite3 --aplicar
   ```

4. Suba o serviço em `previa`. Confira a whitelist, os estados e o limite. O importador conserva a configuração de publicação da origem. Revise esse controle no painel antes de trocar para `envio`.

Uma migração interrompida pode ser retomada com os mesmos arquivos e argumentos. A migração mantém os IDs de oferta e as reservas de envio. Leituras em andamento voltam à fila. Os bancos originais são abertos em modo somente leitura. Se precisar voltar à versão SQLite, interrompa o container primeiro e confira no WhatsApp os envios posteriores à migração para evitar duplicatas.

## Diagnóstico e testes

- Sem acesso ao banco, confira o ID do projeto e a permissão IAM da credencial. O endpoint `/saude` confirma que o servidor HTTP iniciou.
- Se as extensões não conectarem, confira a chave de cada uma e se o container publicou as portas 8768 e 8772. Use `docker compose ps` e `docker compose logs bot`.
- Antes de repetir uma oferta marcada **Verificar envio**, confira a conversa correspondente.
- Para parar os serviços e manter sessões, use `docker compose down`. Uma parada normal mantém os dados no Firestore.

Para testar com dados descartáveis, instale Python 3.12+, Node 24 e Java 21+. O comando usa o projeto de demonstração do emulador.

```powershell
py -m pip install -r requirements.txt
$env:FIREBASE_PROJECT_ID = "demo-achadinhos-jr"
npx firebase-tools@15.36.0 emulators:exec --only firestore --project demo-achadinhos-jr "py -m unittest discover -s tests -v"
docker compose config --quiet
```

Use o [emulador do Firestore](https://firebase.google.com/docs/emulator-suite/connect_firestore) para desenvolvimento e valide as permissões com seu projeto real antes da operação.
