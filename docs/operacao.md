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

## Administrador mestre e WhatsApp

Na primeira execução, copie o código de ativação de uso único no próprio computador:

```powershell
docker compose exec bot cat /var/lib/achadinhos/.admin-ativacao
```

Abra o [painel local](http://127.0.0.1:8768/) e informe o código e uma senha de pelo menos 14 caracteres. Depois da ativação, você volta a entrar com a senha. A credencial do administrador fica no volume persistente do Docker. As sessões são locais, expiram após quatro horas e são encerradas ao reiniciar o serviço.

Em **Administração**, clique em **Conectar WhatsApp**. Abra **Aparelhos conectados** no celular e escaneie o QR se solicitado. Confira os grupos e use o controle de publicação em **Visão geral** para ativar o envio. **Parar conexão** encerra o navegador do bot e preserva o pareamento para a próxima vez.

Em **Grupos**, marque os destinos que devem receber as ofertas. Em **Horário de envio**, informe o início e o fim no horário de Brasília. Fora desse período, as ofertas prontas permanecem na fila.

Com `SHOPEE_APP_ID` e `SHOPEE_APP_SECRET` configurados no `.env` privado, o backend consulta o produto pela API de Afiliados, gera o link com Sub ID `mendes` e prepara a fila, o modelo de oferta e a arte de Story. A arte usa o Chromium do container. Se a API não confirmar uma oferta da fila, ela fica em revisão.

Em **Garimpo Shopee**, escolha um nicho pronto, **Tudo** para pesquisar o catálogo geral ou **Aleatório** para sortear no catálogo geral. Em **Busca personalizada**, você pode cadastrar até cinco termos. Os filtros avançados controlam nota, vendas, comissão mínima, limite de sugestões e frequência da atualização. O padrão combina vendas e comissão estimada, com nota mínima de 4,3 e atualização a cada seis horas.

Na primeira visita ao Garimpo, o quiz salva o público, o nicho e suas preferências. **Variedades** reúne buscas de temas diferentes. **Recarregar** mantém os filtros salvos e continua de onde parou nas páginas e nos feeds completos disponibilizados pela Shopee para a conta de afiliado. O bot confirma preço, avaliações, vendas e comissão antes de sugerir um item do feed e exclui permanentemente produtos já exibidos.

Quando parte da busca falha na Shopee, o garimpo preserva as ofertas recebidas dos outros termos. A área de sugestões informa se a Shopee respondeu sem produtos, se os filtros eliminaram todos os candidatos ou se houve erro na consulta.

Selecione as ofertas e clique em **Aprovar selecionadas** para colocá-las na fila. O sistema evita sugerir novamente um produto aprovado nos últimos sete dias e verifica o preço antes da publicação. Se o preço subir, a oferta aguarda revisão na fila.

Em **Fila de ofertas**, os controles de envio automático e quantidade ficam ao lado do formulário de links.

Em **Fila automática**, escolha o nicho e a prioridade e ative o Garimpo automático. O bot mantém até seis ofertas ativas nessa fila, aplica o histórico compartilhado de produtos e publica conforme os grupos marcados, as regras por grupo, o horário geral e o intervalo de envio. A **Fila manual** tem seus próprios controles de envio e recebe somente links adicionados ou ofertas aprovadas no Garimpo.

**Enviar agora** prioriza a oferta pronta nos grupos marcados que a podem receber. O envio manual pode ocorrer fora do horário automático, respeita as regras por grupo e reinicia o intervalo geral após a confirmação do WhatsApp.

Em **Grupos**, use **Usar grupo** para escolher o destino ativo. O painel mostra somente as filas e o Garimpo desse grupo. Cada oferta fica vinculada ao grupo em que entrou. Ofertas antigas sem destino registrado ficam arquivadas e fora do envio.

Em **Regras do grupo ativo**, configure os nichos, o limite diário e o intervalo mínimo. Uma lista vazia aceita todos os nichos. Se houver um único nicho, ele aparece preenchido na Fila manual e no Garimpo Automático. A janela geral de envio continua valendo.

Em **Desempenho**, consulte pedidos, vendas, comissão estimada, ticket médio, evolução diária e participação percentual por grupo, nicho e situação do pedido. Os períodos são de 7, 14 ou 30 dias no horário de Brasília. Novos envios para grupos usam o Sub ID `mendes` mais um identificador de grupo e outro de nicho. Os links anteriores que carregavam apenas `mendes` podem aparecer sem grupo ou nicho identificado. O relatório soma pedidos pendentes e concluídos.

Para usar a extensão como alternativa nos pedidos privados, abra **Artes pelo Chrome** no painel e copie a chave do canal desejado. O Chrome 120 ou mais recente consulta a fila em segundo plano com a aba da extensão fechada. Se a Shopee exigir login ou verificação, conclua na aba do anúncio e reenvie o pedido pelo WhatsApp.

**Logs da aplicação** mostra até 100 eventos recentes por consulta, com filtros de nível e origem e exportação em JSON. Os eventos gravados no volume são mantidos em três arquivos rotativos. O registro contém nomes de eventos e mensagens operacionais, sem armazenar QR, senha, códigos de ativação ou conteúdo das conversas. O endereço do painel deve permanecer restrito ao computador do operador.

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
