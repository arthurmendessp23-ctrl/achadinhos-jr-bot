# Achadinhos JR · fluxos opcionais

> Para instalar e operar a versão atual, use o [README](README.md) e o [guia de operação](docs/operacao.md).
> Os comandos Python deste guia usam as dependências de `requirements.txt`. Configure o Firestore para os modos que persistem dados.

A fila envia para o celular individual configurado em `WHATSAPP_TO`. A Meta oferece uma API separada para criar grupos novos por convite, com até oito participantes. O acesso exige uma conta comercial oficial (OBA), com as restrições para números em coexistência descritas na documentação. O grupo comum existente fica no aplicativo. A integração antiga por QR foi retirada desta edição.

- [WhatsApp Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/overview)
- [API de Grupos](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups)
- [Mensagens individuais e janela de 24 horas](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages)

## Bot de fila com envio automático para grupos existentes

Este modo usa uma integração **não oficial com WhatsApp Web** a partir do código do bot original. O modo de teste da API oficial fica disponível nos comandos documentados mais abaixo. Use a conta do chip dedicado e grupos que autorizaram as ofertas.

### 1. Teste a entrada do link e a leitura

1. Use Node.js 18+ e Python 3.10+. Atualize a pasta `extensao-chrome` no Chrome e clique em **Recarregar** em `chrome://extensions`. Se extraiu para outra pasta, carregue a extensão a partir dessa pasta.
2. No PowerShell do VS Code, dentro da pasta extraída, rode:

   ```powershell
   py -X utf8 fila_grupos.py rodar
   ```

3. No menu da extensão, clique em **Conectar fila do bot**, cole a chave local que apareceu no terminal e clique em **Conectar**. Deixe essa aba e o terminal abertos. Entre na Shopee no mesmo perfil do Chrome.
4. Em um segundo terminal, alimente o banco e consulte os resultados:

   ```powershell
   py -X utf8 fila_grupos.py adicionar "https://s.shopee.com.br/9zzHhKuMTU"
   py -X utf8 fila_grupos.py lista
   py -X utf8 fila_grupos.py previa 1
   ```

Use em `previa` o ID exibido em `lista`. A extensão lê os links automaticamente em segundo plano. O bot mantém o link original. Se o anúncio exigir verificação ou ficar sem preço legível, a oferta vai para `revisao`. Para tentar a leitura de novo após resolver o problema na Shopee, rode `py -X utf8 fila_grupos.py tentar ID`. A chamada usa uma frase pronta ou a IA se você já configurou `OPENAI_API_KEY` no `.env`.

### 2. Ative o envio automático

1. Rode `npm.cmd ci` uma vez na pasta do projeto. Copie `grupos.example.json` para `grupos.json` e preencha `grupos` com os nomes exatos. No primeiro teste, use um grupo de teste. Se algum destino estiver ausente ou tiver nome duplicado, a publicação aguarda a correção em `grupos.json` e um reinício do bot.
2. Pare o terminal que executa a prévia com Ctrl+C. Execute:

   ```powershell
   py -X utf8 fila_grupos.py rodar --enviar
   ```

3. Se surgir um QR Code, escaneie em **Aparelhos conectados** no WhatsApp do chip. Depois da conexão, o bot publica as ofertas prontas nos grupos configurados, inclusive as que foram lidas no teste de prévia. O intervalo entre envios vem de `intervalo_segundos`. Deixe Chrome, aba da fila e terminal abertos.

O Cloud Firestore guarda os links, o estado da leitura e o histórico por grupo e produto/preço. Se vier da versão SQLite, importe `fila_grupos.sqlite3` pelo [guia de migração](docs/operacao.md#migrar-o-sqlite). Se tiver `envios.json` do bot antigo, copie para a pasta para preservar as deduplicações anteriores. Links com envio sem confirmação ficam protegidos contra repetição. Veja o erro no terminal e confira o grupo antes de reenviar.

### 3. Use o painel local e o menu privado

Abra [o painel local](http://127.0.0.1:8768/) com o bot ligado. A seção **Grupos** mostra os grupos da conta conectada e identifica os destinos de publicação configurados. Na seção **Whitelist**, adicione o número **de quem vai mandar a mensagem**, com `55`, DDD e número completo. A lista começa vazia. O bot só responde no privado a telefones autorizados, e a remoção de um contato vale sem reiniciar.

Recarregue **Achadinhos JR — Artes de produto** em `chrome://extensions`, ou carregue a pasta `artes-jr` com **Carregar sem compactação**. Abra **Receber comandos do WhatsApp**, conecte usando a chave de artes exibida no terminal e deixe essa aba aberta com a Shopee logada no mesmo Chrome. Use `py -X utf8 fila_grupos.py rodar --enviar --painel` para vincular a conta e abrir o painel.

De um telefone autorizado, envie um link da Shopee ao bot e responda **1** para receber a arte de Story ou **2** para receber, na conversa privada, a mensagem no formato usado nos grupos. Se começar com uma saudação, o bot oferece as opções e pede o link depois da escolha. O comando `/arte link` continua disponível para pedir um Story diretamente.

## Copiar uma oferta da aba normal do Chrome

Use este modo quando o anúncio abre no Chrome que você usa no dia a dia.

1. Extraia o ZIP e abra `chrome://extensions` no Chrome.
2. Ative **Modo do desenvolvedor**, clique em **Carregar sem compactação** e selecione a pasta `extensao-chrome` extraída, que contém o `manifest.json`.
3. Abra o link da Joyce numa aba normal e espere a página do produto mostrar o preço.
4. No menu de extensões do Chrome, abra **Achadinhos JR — Copiar oferta**. Cole o link de afiliado original e clique em **Ler anúncio**.
5. Confira o preço e o link na prévia. Clique em **Copiar oferta** e cole no grupo do WhatsApp.

A extensão usa uma chamada pronta e funciona localmente, sem chaves. Ela lê só a aba ativa da Shopee quando você pede. Quando o link for curto, confira se é o mesmo usado para abrir o produto. O post inclui o preço antigo apenas se estiver riscado no anúncio. O preço sem cupom aparece em outra linha. Se a Shopee mostrar uma tela de erro ou o preço ficar ambíguo, a extensão mantém a oferta pendente.

## Montar a oferta só colando o link no Chrome

Atualize a extensão em `chrome://extensions`. Se você substituiu a pasta inteira, carregue a pasta `extensao-chrome` da versão nova. Se atualizou os arquivos dentro da pasta já carregada, basta clicar em **Recarregar** no cartão da extensão.

1. No menu da extensão, clique em **Abrir modo automático**.
2. Cole o link de afiliado. A extensão abre esse endereço em uma nova aba e lê o anúncio assim que o preço aparece. Ela usa a sessão do seu Chrome.
3. Confira a mensagem e clique em **Copiar oferta**. Cole no grupo existente pelo WhatsApp.

No modo automático, o Chrome autoriza a leitura dos três domínios de produto da Shopee Brasil para a extensão capturar a oferta na nova aba. Se aparecer uma tela de verificação, a leitura para e você pode ver a aba aberta. Se o anúncio estiver legível no Chrome, o modo manual continua disponível. A extensão funciona localmente e usa uma chamada pronta. A API oficial da Meta não publica no grupo comum existente.

## Prévia só com o link de afiliado

Use Python 3.10+ no terminal PowerShell do VS Code. O bot abre um Chromium com uma sessão separada em `.sessao-shopee`. Entre na Shopee pessoalmente nessa janela. A sessão fica no computador e o programa lê o texto do anúncio. Mantenha essa pasta privada.

### 1. Prepare o navegador e entre na Shopee

```powershell
py -m pip install playwright
py -m playwright install chromium
py -X utf8 automatico.py --login-shopee
```

Quando tiver entrado na Shopee, volte ao terminal e pressione Enter. Isso fecha o navegador e mantém a sessão para a próxima vez.

### 2. Gere a mensagem a partir do link da Joyce

```powershell
py -X utf8 automatico.py --previa --link "https://s.shopee.com.br/9zzHhKuMTU"
```

O post aparece no terminal, pronto para copiar. O comando usa o anúncio no navegador quando o App ID e o Secret da Shopee estão vazios. Funciona sem configurar a Meta ou a OpenAI. Com a chave da OpenAI, somente o nome do produto é usado para gerar a chamada curta. Sem a chave, sai uma chamada padrão.

O preço riscado do produto entra como **De** quando a página o identifica. O valor acompanhado de **com cupom** entra como **Por**. Quando o anúncio exibe o valor alternativo, ele vem na linha **Sem cupom**. O bot marca faixas explícitas como **a partir de** e deixa a oferta pendente se a leitura do preço for ambígua. Confira na primeira prévia se os valores batem com o que aparece na janela. Se o link terminar em `/buyer/login`, confira a sessão pelo comando `--login-shopee`. Se terminar em `/verify`, a Shopee reteve o acesso ao anúncio e a oferta fica pendente, mesmo quando o cabeçalho mostra sua conta.

Para processar vários links, copie `ofertas.example.json` para `ofertas.json` se ainda não tiver esse arquivo. Cole um link original por linha em `links.txt` e rode `py -X utf8 automatico.py --links --previa`. Para o grupo existente, copie a mensagem para o WhatsApp. As seções seguintes configuram o teste individual pela API oficial.

## 1. Envie hello_world pelo Windows

1. Extraia o ZIP e abra a pasta no VS Code. Abra o terminal PowerShell e rode `py --version`. Use Python 3.10 ou mais recente.
2. Abra seu app em [Meta for Developers](https://developers.facebook.com/apps/). Entre em **WhatsApp → Configuração da API (API Setup)**. Na interface com casos de uso, entre em **Conectar com clientes pelo WhatsApp → Configuração da API**.
3. Em **De (From)**, selecione o número de teste da Meta. Copie o **Phone Number ID** exibido para esse remetente. Em **Para (To)**, adicione seu celular pessoal e confirme o código recebido. Clique em **Gerar token de acesso (Generate access token)** na mesma tela.
4. No terminal, copie o arquivo de configuração uma vez.

   ```powershell
   Copy-Item .env.example .env
   ```

5. Abra `.env` no VS Code. Preencha `WHATSAPP_TOKEN` com o token, `WHATSAPP_PHONE_NUMBER_ID` com o ID do remetente e `WHATSAPP_TO` com seu celular (55, DDD e número). O painel também exibe o WABA ID e o telefone remetente como campos separados. Se precisar, use a versão Graph exibida no comando de exemplo do painel em `WHATSAPP_GRAPH_VERSION`. Salve o arquivo. Mantenha o token local.
6. Rode e confira o celular.

   ```powershell
   py -X utf8 automatico.py --teste-whatsapp
   ```

O teste usa o modelo `hello_world` em inglês. O terminal confirma o aceite da API. Confira o recebimento no celular e responda com “oi” ao remetente para abrir a janela de 24 horas para texto e foto. Use o mesmo remetente nos testes seguintes. O teste com número de demonstração valida sua configuração de teste. Para usar o chip dedicado, o número precisa aparecer como remetente registrado na Cloud API, com o ID e um token com acesso àquele número.

## 2. Confira a primeira oferta

Em uma cópia nova, rode `Copy-Item ofertas.example.json ofertas.json`. Para migrar, copie seu `ofertas.json`, `links.txt`, `envios.json` e as fotos ou prints para a pasta nova. Para o destino individual, deixe `"grupo": ""`. Escolha um destes modos:

- **Manual.** Na lista `fila` de `ofertas.json`, preencha `nome`, `link` e `por`. Use números com ponto decimal. Deixe `de` como `null` se o anúncio não mostrar um preço anterior confirmado. Use `"a_partir": true` para o menor valor de uma faixa. Preencha `condicao` somente quando expressa para aquele preço. Valores aceitos: `com cupom`, `no Pix` e `no app`.
- **Link e print.** Coloque um PNG, JPEG ou WebP na pasta do bot e adicione `{"link":"LINK_COMPLETO_DA_JOYCE","print":"prints/oferta.png"}` à lista `links`. Preencha `OPENAI_API_KEY` no `.env` para que a API da OpenAI leia o print. Recorte dados pessoais. Revise os valores extraídos no terminal. Para corrigir, edite os campos na própria entrada. A leitura é reutilizada enquanto o arquivo e o modelo forem os mesmos.
- **Consulta opcional pela API.** Após a liberação da API da Shopee Brasil, preencha `SHOPEE_APP_ID` e `SHOPEE_APP_SECRET` no `.env`. Cole cada link da Joyce em uma linha de `links.txt` ou na lista `links`. O bot resolve o endereço para consultar o produto e conserva o endereço original na mensagem. Se a consulta ficar pendente, insira o print ou preencha nome e preços na entrada. A API informa faixa e foto quando disponíveis. Na consulta via API da Shopee, use os dados manuais para informar preço antigo ou condição confirmados.

Com `OPENAI_API_KEY`, a IA também escreve a chamada curta. Você pode editar o campo `chamada`. O bot usa a chamada padrão quando a chave está ausente ou a geração falha. Preços sem confirmação ficam na fila e aparecem como pendentes no terminal.

```powershell
py -X utf8 automatico.py --fila --previa
```

Para a lista de links e prints, use `--links` no lugar de `--fila`. A prévia exibe todas as ofertas válidas e indica as pendências.

## 3. Envie uma oferta de teste

Responda ao número remetente no WhatsApp do celular de teste e, com a janela de 24 horas aberta, rode:

```powershell
py -X utf8 automatico.py --fila --enviar
```

O comando envia uma oferta inédita ao celular configurado. Use `--links` se estiver nessa fila. Em `"formato": "cartao"`, o bot pede ao WhatsApp uma prévia clicável. O cartão depende dos metadados disponíveis no link. Em `"formato": "foto"`, use `foto` para apontar para um PNG ou JPEG local de até 5 MB, ou use a imagem retornada pela API da Shopee. A oferta vai na legenda. Quando a foto local não pode ser preparada, o bot pede a prévia do link.

## 4. Ative a fila automática no destino individual

Depois de conferir a entrega, rode `py -X utf8 automatico.py --fila --continuo` ou a variante com `--links`. O programa lê a fila a cada `intervalo_minutos` e aceita até `limite` ofertas por rodada enquanto o terminal estiver aberto. Use Ctrl+C para encerrar. Se a Meta rejeitar o envio, consulte o erro, corrija e execute novamente. Para envios promocionais individuais fora da janela de 24 horas, a Meta exige um modelo de marketing aprovado e destinatários com consentimento. Este pacote envia as ofertas como texto ou foto dentro da janela. O `hello_world` serve para o teste de conexão.

### Histórico

`envios.json` do bot Web é preservado. O bot consulta suas chaves da mesma conversa individual identificada por telefone ou `@c.us`. Se a conversa antiga aparecer como `@lid`, você pode indicar o ID exato da mesma conversa em `"destino_historico": "123456@lid"` no JSON. O histórico dos grupos permanece no arquivo original. As novas tentativas ficam no Firestore, usando destino, produto (quando identificado) ou link e preço atual. Se vier da versão SQLite, importe `envios.sqlite3` para preservar essas tentativas.

```powershell
py -X utf8 automatico.py --historico
```

O registro `aceito` significa que a Meta retornou um ID, e o celular confirma a entrega no teste. Se a resposta se perder ou se o terminal for fechado durante o envio, o registro fica `em_verificacao` e a oferta fica bloqueada para aquele destino para evitar duplicata. Confira a conversa antes de qualquer reenvio.
