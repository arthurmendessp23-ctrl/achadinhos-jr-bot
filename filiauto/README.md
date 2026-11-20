## Uso local — WhatsApp Web, ofertas e envios autorizados

Abra http://127.0.0.1:8769 após `docker compose -f filiauto/compose.yaml up -d --wait` (na raiz). Alterações Python/frontend são montadas; após atualizar gateway/worker execute `docker compose -f filiauto/compose.yaml restart worker`. Não é necessário reconstruir containers para este incremento. Os quatro serviços existentes permanecem separados; nenhuma sessão do Achadinhos é reutilizada.

1. Integrações → Shopee: salvar App ID/App Secret próprios de afiliado e testar conexão. Acesso à API precisa estar habilitado pela Shopee. Não inserir a senha pessoal.
2. Integrações → WhatsApp → Conectar WhatsApp: aceitar avaliação local não oficial e escanear QR em Aparelhos conectados. Acompanhar conexão reabre o QR vigente. Reconectar retoma a sessão; Esquecer vínculo solicita sua remoção local. Nunca registrar ou capturar QR/sessões.
3. Meus grupos: selecionar a conexão e um grupo do inventário real. Definir regras. A vinculação sozinha não autoriza mensagens.
4. Ofertas: colar links, Processar links, revisar produto/foto/preço/mensagem. Enviar próxima/quantidade/prontas prepara as ofertas prontas da página e libera a fila do grupo escolhido. Bloqueios são informados. Para novas páginas, usar Mais produtos.
5. Para envio real local, habilitar **Permitir envios reais neste grupo** e confirmar consentimento no grupo. Para automação, habilitar a rotina de ofertas preparadas ou garimpo, conforme permissões, e remover pausa geral quando desejado. Só fazer isso para grupos/destinatários autorizados. Horários, cotas, intervalo e revisão continuam valendo; não há bypass do fornecedor.
6. Criar arte: colar link, Buscar produto, conferir foto/nome/preço, escolher formato e Gerar arte. PNG é produzido no worker. Resultados mostra somente valores importados e contagens separadas de simulação.

O transporte texto/PNG e as guardas passaram em testes isolados. Nenhuma mensagem real foi enviada para homologação neste incremento. Estado **Enviada pelo aparelho** não comprova entrega/leitura. Falha ambígua bloqueia reenvio. Cloud/Meta deixou de ser oferecida na interface. whatsapp-web.js é não oficial; o consentimento do dono não representa homologação comercial e não impede bloqueio/incompatibilidade. Produção permanece bloqueada.

# Integrações — WhatsApp Web local disponível

Abra **http://127.0.0.1:8769/app?area=integrations** → **WhatsApp → Conectar WhatsApp**. Aceite o ensaio local da biblioteca não oficial e clique **Exibir QR Code**. No celular: **WhatsApp → Aparelhos conectados → Conectar aparelho**. Após sincronizar, o painel mostra número/status e **Meus grupos** permite selecionar um grupo do inventário real. Não exige token/App ID da Meta. Reconectar preserva o perfil; Desconectar fecha o navegador sem apagar o vínculo; Esquecer vínculo solicita logout e remove somente o perfil daquele número no volume privado. Revogação pelo celular também pode exigir novo QR.

**Integrações** agora é área própria da sidebar, com WhatsApp, Shopee e IA. Marca/mensagens/segurança ficam em Configurações. O pedido posterior de Integrações substitui a restrição anterior de sete áreas. Cloud API continua alternativa no link **Conectar pela API oficial**, não é exigida para QR.

Sessões novas são exclusivas do Filiauto em volume Docker `whatsapp-state`, montado somente no worker. Não lê/copiar/reutilizar sessão Achadinhos. LocalAuth conserva um perfil Chromium sensível (pode incluir histórico sincronizado), protegido por diretórios 0700/umask077 e acesso do usuário do container; isso NÃO é cifragem integral do volume. QR/número/lista de grupos persistidos no Firestore são cifrados; QR só sai por PNG autenticado owner, expira e não é registrado. Não exporte/compartilhe o volume. Chromium roda não-root com sandbox desabilitado no container, sem portas de depuração publicadas; isso reduz isolamento de processo e é limitação local, não homologação SaaS. Biblioteca não oficial pode quebrar ou causar bloqueio; consentimento do dono não é autorização comercial do WhatsApp.

Quatro serviços preservados: apenas a imagem worker recebeu Node 24, whatsapp-web.js 1.34.8 e Chromium. Node usa stdio privado, sem serviço HTTP/porta extra e sem comandos de envio. Piloto local limita duas conexões ativas simultâneas (limite técnico, não comercial) e inventário de até 500 grupos com aviso de truncamento. Staging não ativa o runtime; produção bloqueada. O novo volume é independente por projeto Compose. Não executar down -v/prune. Backup normal dos dados Filiauto não inclui o volume WhatsApp: após recuperação pode ser necessário vincular novamente; não criar backup de sessão automaticamente.

Código de identificação do número, inventário, reconexão e encerramento está implementado. O ensaio automatizado observou QR real sem parear aparelho; número/grupos/restauração de sessão de um aparelho real somente poderão ser comprovados após seu escaneamento. Seleção de grupo real não habilita transporte: envios, bot externo e publicação automática continuam desativados até autorização específica e validação. Shopee/IA podem ser configuradas/testadas nas respectivas abas, sem segredos pelo chat; descrição/preço anterior ausentes não são fabricados. Consulta Shopee agora rejeita produto que não corresponda a shopId/itemId solicitados.

Para iniciar tudo: `docker compose -f filiauto/compose.yaml up -d --build --wait`. Para carregar alterações apenas no worker já construído: `docker compose -f filiauto/compose.yaml restart worker`. A imagem com Chromium já foi construída nesta execução; não é preciso reconstruir para acessar a aba. Não repita bootstrap administrativo.

# Continuidade operacional — uso atual

A prioridade vigente está em [PEDIDO_RECONSTRUCAO_OPERACIONAL.md](../docs/PEDIDO_RECONSTRUCAO_OPERACIONAL.md). Ambiente local: **http://127.0.0.1:8769/**; demonstração funcional **/demo**; operação própria **/app**. Se os serviços já estão ativos, fontes usam reload; não faça rebuild geral. Para iniciar tudo do zero com Docker Desktop: `docker compose -f filiauto/compose.yaml up -d --build --wait`. Nenhum Python/Node/Java manual é necessário para executar o produto. Não repetir bootstrap.

1. Sem credenciais: abra /demo → Ofertas → Usar links de exemplo → Processar links. Atualize a página: o worker continua. Adicione um produto à fila do grupo e use Enviar próxima/quantidade/elegíveis. Tudo é fictício e persistido por oito horas; nunca entra em relatórios de clientes. Criar arte gera PNG verdadeiro nos três formatos (até cinco gerações por sessão). Configurações contém checkout somente simulado.
2. Para Shopee própria: /app → Configurações → Shopee. Cadastre App ID e App Secret de teste próprios. Em Experimentar uma consulta, informe um link opcional, marque a autorização e clique Consultar Shopee agora. Sem link, consulta catálogo. Não envie segredos por chat. Após a API responder, use Ofertas e Garimpo. Descrição/preço anterior ausentes não são presumidos. Sem API, processe o link e complete os dados na lista.
3. Para Meta: Configurações → WhatsApp → Configurar conexão de teste. Crie ou selecione Atualizar conexão existente (não consome outra vaga); escolha Cloud API e informe token de teste, App Secret e ID do número obtidos no Meta Developers → WhatsApp → API Setup. Autorize o GET em Conferir acesso oficial e teste número/grupos oficiais. Não há envio ou recebimento ativado; api_verified só comprova consulta. A Meta exige OBA para Groups API e limita a oito participantes; seus grupos convencionais não são importados. QR/autorização oficial ainda dependem de aplicativo/Embedded Signup e callback HTTPS, não da sessão Achadinhos. Não cadastre credenciais de produção.
4. Para fila local própria: configure Simulador em WhatsApp e selecione seu grupo fictício em Meus grupos. Escolha o grupo em Ofertas antes de processar para herdar o nicho. Corrija/edite/copie mensagens na lista e prepare para a fila. Comandos manuais não ativam rotinas. Em Meus grupos, Pro pode autorizar separadamente garimpo, publicação de resultados do garimpo e publicação de ofertas preparadas. Pausa geral é separada; tudo continua simulado.

Verificações dirigidas (na raiz):
```powershell
docker compose -f filiauto/compose.yaml stop worker
docker compose -f filiauto/compose.yaml exec -T backend python -m unittest tests.test_link_ingestion tests.test_operating_integrations tests.test_group_modes -v
docker compose -f filiauto/compose.yaml start worker
docker compose -f filiauto/compose.yaml exec -T frontend npm run build
```
Sempre retome o worker, mesmo se testes falharem. Após alterar Python do worker: `docker compose -f filiauto/compose.yaml restart worker`. A aceitação DOM opcional é `python filiauto/tools/check_operating.py` no ambiente de ferramentas Playwright já instalado; não é requisito para iniciar o produto. Não gera capturas, não usa credenciais reais e desativa sua conta sintética. Procedimentos Docker/backup abaixo permanecem, mas fluxos antigos de UI incompatíveis são históricos.

Documentação oficial consultada: [Groups API](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups), [listagem de grupos](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups/reference#get-active-groups), [onboarding Business app](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users). Não há prova de entrega, elegibilidade da sua conta ou custo definitivo sem ensaio autorizado.

# Produto vigente — especificação definitiva

A referência atual é [ESPECIFICACAO_DEFINITIVA_FILIAUTO.md](../docs/ESPECIFICACAO_DEFINITIVA_FILIAUTO.md); o estado confirmado fica no topo do [checkpoint](../docs/CHECKPOINT_FILIAUTO.md). Trechos abaixo sobre três planos, tema claro, dez passos e biblioteca de cinco modelos são histórico superado.

## Iniciar e experimentar

Na raiz do repositório, com Docker Desktop ativo:

```powershell
docker compose -f filiauto/compose.yaml up -d --build --wait
```

Abra http://127.0.0.1:8769/ (site), `/demo` (dados fictícios), `/app` (cliente) e `/admin` (administrador com MFA). O proprietário global já está ativado; não execute bootstrap novamente. O runtime continua exclusivamente nos quatro serviços Docker. Front/backend usam reload; reinicie somente worker quando alterar seu Python. Staging 8770 fica desligado; operação Achadinhos JR 8768/8772 não é modificada.

O cliente vê sete áreas: Início, Meus grupos, Garimpo, Ofertas, Criar arte, Resultados e Configurações, somente tema escuro. Configurações centraliza WhatsApp, Shopee, IA opcional, marca, mensagens e segurança. Suporte pelo WhatsApp depende do número informado pelo administrador em Configurações comerciais; nenhum contato foi inventado. Históricos de equipe/chamados/avisos/modelos/calendário são preservados no backend e na administração quando necessários à compatibilidade; essas centrais saíram da operação básica.

## Gratuito e Pro no sandbox

- Gratuito: permanente, sem checkout/pagamento, um grupo e uma conexão. Cotas de arte/ofertas/consultas restantes são **demonstrativas**, não decisão comercial final.
- Filiauto Pro: R$ 29,90/mês provisórios; teste de três dias; preço anual ainda não definido. O período anual só poderá ser contratado no sandbox quando o administrador cadastrar seu valor. Cotas Pro também demonstrativas.
- Planos anteriores foram arquivados para novas contratações, conservando dados, direitos, snapshots e renovação pelo plano já adquirido. Seeds são idempotentes e não reescrevem edições administrativas posteriores.
- Contas da nova aquisição e adesões ao novo Pro têm fallback Gratuito ao encerrar trial/assinatura; o backend retira coleta e automações Pro, preservando registros. Excesso de grupos/arquivos após downgrade não é apagado; novas criações respeitam a cota e automações não continuam sem acesso válido.
- Bot privado não teve divisão comercial presumida: está desligado nos dois seeds até decisão; o administrador pode conceder acesso de teste individual. MFA/owner e billing sandbox permanecem protegidos.

## Grupos e operação

Configure uma conexão em Configurações → WhatsApp. Apenas o **Simulador local** retorna o grupo fictício explicitamente identificado para experimentar Meus grupos. Não existe listagem de grupos reais/QR Code homologados. Cada conexão/credencial e mídia pertence ao seu cliente.

A configuração do grupo grava nicho, destino, perfil e automação numa transação, com CAS, cotas e deduplicação. Não é preciso cadastrar essas entidades separadamente. Pro pode autorizar automação simulada, sem imagem e sem revisão individual por padrão; imagem/revisão são opções. Repetição do produto no mesmo grupo só passa com os dois preços verificados e critério de alteração preenchido pelo operador. Sem limiar configurado, ou resultado incerto/em execução, a repetição fica bloqueada. Não há repetição apenas por dias decorridos.

Garimpo pesquisa por nicho/termo sem perfil visível, usando credencial Shopee própria autorizada; feed dedicado de promoções aguarda validação do contrato. Salvar credencial não indica conexão. Testar conexão exige consentimento explícito, faz uma consulta autorizada e tem limite técnico de dez testes diários. Nenhuma chamada externa é feita automaticamente ao abrir Configurações.

Ofertas permite links individuais/lote, preenchimento manual e links pendentes sem produto/preço fictício. Uma falha não bloqueia os demais links. Complete pendências, edite o texto e escolha grupos na revisão. Texto com o link original é o padrão, sem imagem; a fila não substitui a mensagem revisada por modelo automático.

Em Ofertas → Fila, prepare tarefas para revisão e use os comandos de próxima/quantidade/lote (até 500 examinadas por comando). São **simulações iniciadas manualmente**, não envios reais. O worker processa sequencialmente com horários, intervalos, deduplicação e limites; liberar ofertas manuais não reativa automações pausadas. É possível editar mensagem/prioridade/horário sob CAS e excluir da fila sem apagar o histórico. Resultado incerto nunca repete automaticamente.

Criar arte usa apenas Vitrine Moderna, nos formatos 1080×1920, 1080×1080 e 1080×1350, através do compositor/worker existentes. Há foto, nome, preço, recorte branco opcional e identidade da marca. Modelos/PNGs antigos continuam preservados; novas apresentações não têm editor avançado. Baixe o PNG e copie o link separadamente — PNG não é clicável.

Resultados reúne vendas, situações de comissão e produtos. Dados são parciais/importados; confirmado na origem não prova recebimento por API. Gratuito tem resumo; Pro tem mais detalhes nessas mesmas áreas. CSV cifrado/deduplicado foi mantido como recurso secundário, carregado sob demanda.

## Verificar alterações

Use testes dirigidos e pause o worker apenas quando precisar de filas determinísticas; retome-o em finally:

```powershell
docker compose -f filiauto/compose.yaml stop worker
try {
  docker compose -f filiauto/compose.yaml exec -T backend python -m unittest tests.test_definitive tests.test_queue_definitive -v
  if ($LASTEXITCODE -ne 0) { throw 'Falha nos testes dirigidos.' }
} finally {
  docker compose -f filiauto/compose.yaml start worker
}
docker compose -f filiauto/compose.yaml exec -T frontend npm run build
docker compose -f filiauto/compose.yaml ps
```

Para mudança geral de segurança/billing/worker, substitua o comando de testes por `python -m unittest discover -s tests -v` dentro do backend. O novo `python filiauto/tools/check_definitive.py` é ensaio DOM opcional na estação já preparada com Chrome/Playwright: conta sintética desativada no fim, sem screenshots, APIs externas ou galeria; produz somente um PNG necessário à jornada. Python/Chrome do host não são requisitos para iniciar o sistema Docker. Harnesses visuais/2.0 anteriores registram contratos históricos e não são aceitação automática desta direção.

Persistência, backup e recuperação continuam pelos procedimentos abaixo, sem `down -v`/prune. Não execute ensaios repetidos nem restaure contas reais como fixtures.

## Bloqueios e decisões

Google OAuth real ainda exige a configuração/integração oficial; a UI informa a pendência e não tem login Google fictício. Grupos convencionais WhatsApp são requisito comercial central: faltam capacidade oficial, elegibilidade, custos e homologação específica. Nenhuma simulação/compartilhamento humano equivale a automação real. Também faltam contas/credenciais autorizadas, PSP, jurídico, infraestrutura/recuperação cloud e piloto com dois clientes.

Preço anual, cotas comerciais finais, disponibilidade do bot por plano e limiar de alteração relevante continuam pendentes/configuráveis. Nenhuma cobrança, contratação, migração real, publicação ou ativação de produção foi autorizada.

---

## Histórico técnico e procedimentos preservados

# Filiauto — desenvolvimento com Docker

## Filiauto 2.0 e referência oficial vigente

O produto é automação comercial para afiliados Shopee: grupos/nichos, garimpo, mensagens e divulgação dos links próprios do cliente são centrais. Estúdio e relatórios complementam. Leia [visão de produto](../docs/VISAO_PRODUTO_FILIAUTO.md), [referência oficial](../docs/REFERENCIA_VISUAL_FILIAUTO.md) e [checkpoint atual](../docs/CHECKPOINT_FILIAUTO.md). Essas referências substituem a identidade verde e as antigas divisões de navegação descritas no histórico abaixo.

O site tem landing/demonstração reconstruídos, e o painel possui sidebar roxa/preta 270/76 px conforme a referência, com **Grupos e automações** no mesmo contexto. Integrações reúne Shopee, IA e WhatsApp/bot/whitelist. Ofertas, favoritos, importação, modelos, resultados, equipe e segurança foram preservados nas abas. A identidade comercial dos clientes e o compositor PNG anterior não foram alterados pelo tema do aplicativo. Fotografias do garimpo usam a rota privada do cliente com cache limitado/SSRF guard e fallback; o catálogo real depende da conta autorizada. A demo pública usa somente cinco fixtures locais e composições HTML identificadas.

Starter/Pro/Business são criados uma vez em sandbox, com preços ilustrativos de 29,90/59,90/99,90 por mês e 299/599/999 por ciclo anual e sete dias de teste editáveis. Cotas de solicitações de artes por mês UTC: 100/500/1500, além das cotas diárias. Cancelamento/falha não devolve reserva. Seeds não sobrescrevem planos ou escolhas comerciais existentes. Só publicam automaticamente quando não existe configuração comercial; depois, a seleção é feita no painel administrativo. Nada constitui preço comercial definitivo ou autorização de cobrança.

### Ativar a administração local

O destinatário autorizado do sandbox é **arthurmendes.contatoo@gmail.com**, conforme pedido explícito. E-mail sozinho não dá privilégios. Crie a conta, confirme o e-mail no emulador pelo procedimento local e entre. Com acesso privado ao terminal, gere o código de uso único:

```powershell
docker compose -f filiauto/compose.yaml exec backend python -m server.manage bootstrap
```

O comando usa o destinatário preparado por padrão, recusa substituição de proprietário e mostra um código sensível apenas no seu terminal local. Não compartilhe logs/código/segredo TOTP. Abra `/app?area=security`, cadastre o autenticador e conclua com código TOTP; depois acesse `/admin`. A associação é ao UID verificado e há apenas um proprietário global. Isso não cria membership nas operações de outros clientes e não comprova identidade de produção. Se houver owner existente, não tente substituí-lo silenciosamente. Para verificar apenas booleans sem emitir segredo: `docker compose -f filiauto/compose.yaml exec -T backend python -m server.manage status`.

### Recursos da retomada integral 2.0

- **Configurações → Operação e segurança:** editar dados pessoais, redefinir senha pelo emulador e manter nome da operação separado. Perfil continua acessível sob restrição financeira; não muda e-mail ou privilégios.
- **Integrações → WhatsApp/bot:** saudação, pausa própria, modelos privados e formato dos novos pedidos. Silêncio fora da whitelist; todos os retornos continuam simulados. Pausar o bot impede novos eventos e interrompe pendentes, sem pausar coleta/fila.
- **Estúdio → Minha marca:** composição padrão persistente (família, fundo, produto e preço), reutilizada no editor de nova oferta e em cadastros sem composição explícita. Ofertas antigas, modelos escolhidos, cores/logo e condições comerciais são preservados.
- **Minhas ofertas:** Todas/Rascunhos/Aguardando revisão/Arquivadas e favoritos; revisão é filtrada no índice do servidor. Após atualização do índice pode aparecer preparação temporária, sem perda das ofertas.
- **Administração → Clientes:** detalhes/consumo/histórico com MFA e metadados somente. E-mail de cadastros anteriores é preenchido pelo Auth no próximo login; não é presumido. Planos têm prévia local da edição, sem publicação automática.
- **Vendas e comissões:** comparação equivalente, gráfico com sinal e base zero/ausentes explícitos. Resultados importados não comprovam recebimento nem cobertura de todas as vendas.

O status local observado em 19/11/2026 já indica proprietário global ativado. Nesse caso **não execute bootstrap novamente**: valide o TOTP em Segurança e abra `/admin`. Não redefina owner para contornar MFA.

Testes desta continuidade, dentro do Docker, usando a pausa/retomada em `try/finally` documentada abaixo:

```powershell
docker compose -f filiauto/compose.yaml exec -T backend python -m unittest tests.test_v2_continuity -v
docker compose -f filiauto/compose.yaml exec -T frontend npm run build
```

Aceitação DOM opcional na estação já preparada: `python filiauto/tools/check_v2_continuity.py`. Usa conta sintética desativada ao terminar, perfil/bot/composição reais no backend local e HTTP simulado somente para extremos do gráfico; não gera screenshots, usa APIs externas ou comprova Shopee/envio real. Python/Chrome/Playwright no host são ferramentas opcionais desse ensaio, não dependências para iniciar os quatro serviços Docker.
### Validação proporcional

Testes dirigidos novos: `docker compose -f filiauto/compose.yaml exec -T backend python -m unittest tests.test_v2 -v`. Pause o worker e use finally para retomá-lo, conforme o exemplo abaixo. Build: `docker compose -f filiauto/compose.yaml exec -T frontend npm run build`. `tools/check_v2.py` é aceitação DOM opcional na estação já preparada com Playwright/Chrome: sem screenshots/galerias, sem APIs externas, contas sintéticas desativadas ao terminar. O catálogo de imagens desse ensaio é HTTP simulado; não comprova Shopee real. Harnesses anteriores F7/visuais têm contrato anterior de cadastro e devem ser adaptados antes de uso; não executá-los automaticamente.

Busca/ordenação do garimpo e filtros adicionais de fila são da página carregada; a seleção e as regras continuam no backend. Busca/páginas administrativas atuais cobrem o lote explicitamente limitado a 200. O badge de notificações mostra as 20 mais recentes e informa esse alcance. Contagens administrativas de recorrência são estimativas de sandbox, sem equivalência a receita recebida. Grupos convencionais seguem pendência comercial central; nenhuma simulação ou ação humana é envio automático real.

## F7 técnica — site, aquisição e áreas de trabalho

- `/` é a landing pública; `/planos` mostra o catálogo selecionado no painel, `/demo` é demonstração interativa **local e fictícia**, `/cadastro` e `/entrar` iniciam a aquisição. Nenhuma integração real é anunciada como homologada. A prévia HTML da demonstração não é o compositor PNG do cliente.
- Em `/admin`, com MFA, abra **Configurações comerciais** para abrir/fechar cadastros, selecionar planos ativos para a landing, definir aviso/contato e manutenção. Os preços, benefícios, limites e teste vêm de **Planos e benefícios**. O catálogo público começa sem planos publicados: não presume que os planos/fixtures internos sejam produtos comerciais. O cache público dura até 15 s e é invalidado pelo painel; cadastro/checkout usam sempre o servidor canônico.
- Novo cadastro guarda a escolha, exige confirmação de e-mail e começa restrito. `/conta/assinatura` contém plano, checkout sandbox, limites, faturas e históricos; a confirmação do backend permite continuar ao onboarding. `/conta/cancelar` e `/conta/recuperar` atendem cancelamento/regularização. Contas existentes mantêm direitos sem cobrança automática. Operadores convidados acessam a operação autorizada, independentemente da assinatura da operação pessoal.
- `/app` possui nove áreas: Visão geral, Ofertas, Garimpo, Grupos, Automações, Estúdio, Resultados, Configurações e Ajuda. Abas/contextos preservam todos os módulos. Minha conta reúne finanças e dados pessoais; administração global tem shell próprio em `/admin`. Primeiros passos sai da navegação após configuração completa.
- `/privacidade` e `/termos` são minutas preliminares, sujeitas à revisão jurídica. `/manutencao` e página de erro estão preparados. Indexação permanece bloqueada por metadados e robots. Domínio/canonical/sitemap definitivos só após homologação/autorização; proxy de produção prepara 404 com status apropriado, sem ativação de HTTPS real.

O startup continua sendo `docker compose -f filiauto/compose.yaml up -d --build --wait`. Neste incremento foram usados reload e retomada do worker, sem reconstrução dos quatro serviços. Staging fica desligado. Teste dirigido novo: `docker compose -f filiauto/compose.yaml exec -T backend python -m unittest tests.test_commercial -v` com worker pausado e retomado em finally, conforme exemplo abaixo. `tools/check_f7.py` é aceitação DOM opcional em estação com Playwright/Chrome já preparada; não instala dependências, gera imagens ou é requisito do runtime Docker. Primeiro execute os testes F7 para disponibilizar seus planos sintéticos; a aceitação cria/desativa somente contas fictícias. Os antigos harnesses visuais não comprovam a navegação F7 e não devem ser executados automaticamente.

Para lançamento faltam PSP/credenciais autorizadas, valores e oferta comerciais aprovados, validação efetiva de APIs/canais, revisão jurídica, identidade/recuperação, infraestrutura/TLS/IAM/índices/backup cloud, capacidade/custo e piloto real com dois clientes. F7 técnica não autoriza vendas, produção, migração ou publicação externa.

## Incremento F5/F6 e modo de desenvolvimento vigente

Sem screenshots/galerias/artes demonstrativas automáticas. Testes dirigidos por alteração; regressão completa para impacto geral/release. Não repetir backup/restore ou testes do legado sem motivo. PROGRESSO é o registro de continuidade; seções antigas abaixo preservam procedimentos, não exigem executá-los a cada incremento.

**Minha assinatura** permite escolher plano mensal/anual, revisar preço/desconto do backend, simular Pix/cartão/boleto (sem cartão real), continuar checkout, renovar/trocar plano, cancelar ao fim do ciclo e consultar faturas/histórico paginados. A confirmação é conferida no provedor local pelo backend; a tela não concede benefícios. Contas antigas não entram em cobrança automaticamente. Primeiro checkout opta pelo controle financeiro; plano sem teste só libera benefícios após confirmação simulada. A assinatura continua acessível ao owner com benefícios expirados; suspensão administrativa da conta exige reativação pelo administrador.

Em **Administração → Planos e benefícios**, cadastrar valores explicitamente de teste, preços por período, benefícios, limites e dias de teste. Nenhum preço comercial definitivo foi criado. **Assinaturas** gerencia cupons percentuais/fixos, carência, validade de checkout, concessões/suspensões financeiras com vigência e reembolsos acumulados. Requer MFA recente. Planos pagos usam snapshot versionado; mudança de preço/benefício não altera silenciosamente período já comprado. Troca imediata inicia ciclo integral simulado, sem proporcional automático; próximo período preserva o atual. Renovação exige novo checkout/confirmacão do provedor, sem débito automático real. Fatura HTML é documento de teste, sem natureza fiscal. PSP externo aguarda escolha/aprovação e credenciais de sandbox; o endpoint HMAC do simulador aceita só referências, nunca preço/estado de pagamento do navegador.

**Primeiros passos** acompanha dez etapas retomáveis. **Migração de teste** recebe o pacote público [migration-v1.json](tests/fixtures/migration-v1.json), mostra validação/prévia, importa pelo worker e permite reversão preservando alterações/referências posteriores. Não enviar dump ou dados reais do legado. **Administração → Visão da plataforma** mostra contas, configurações de integração, armazenamento/limites, amostra de erros, chamados, atividade, indicadores simulados e saúde sem acesso ao vault. Integração cadastrada não significa conexão validada.

Testes críticos deste incremento, com retomada garantida do worker em PowerShell:

```powershell
docker compose -f filiauto/compose.yaml stop worker
try {
  docker compose -f filiauto/compose.yaml exec -T backend python -m unittest tests.test_billing tests.test_launch -v
  if ($LASTEXITCODE -ne 0) { throw 'Os testes falharam.' }
} finally {
  docker compose -f filiauto/compose.yaml start worker
}
docker compose -f filiauto/compose.yaml exec -T frontend npm run build
```

Produção é somente preparação bloqueada: configuração estática/HTTPS/Firebase, variáveis, comandos, recuperação, limites e roteiro de dois clientes estão em [PRODUCTION.md](PRODUCTION.md). Não iniciar produção nem remover o guard sem homologação/autorização. Nenhuma migração real, entrega WhatsApp, cobrança, contratação ou abertura pública foi autorizada. A preparação F7 posterior está autorizada, sem ativação comercial.

Execute na raiz do repositório, na branch codex/filiauto. Instale somente Git e Docker Desktop com containers Linux e Docker Compose v2 (ou Docker Engine + plugin Compose no Linux). Python, Node e Java executam dentro das imagens. O primeiro build precisa de internet para baixar dependências públicas.

```powershell
docker compose -f filiauto/compose.yaml up -d --build --wait
```

Abra [Filiauto](http://127.0.0.1:8769/) e [demonstração identificada](http://127.0.0.1:8769/demo). A porta **8768 pertence ao Achadinhos JR**. Este Compose não substitui nem reinicia o legado.

## Serviços e dados

| Serviço | Função | Acesso no host development |
|---|---|---|
| frontend | React/Vite, proxy de mesma origem e HMR | 127.0.0.1:8769 |
| backend | API FastAPI, autorização, configuração e ofertas | Sem porta publicada |
| worker | Fila persistente de composição PNG, sem publicador | Sem porta publicada |
| emulators | Auth e Firestore de teste no mesmo container | Auth 19099, Firestore 18089, console 14000; todos em 127.0.0.1 |

Quatro serviços sobem por padrão, sem Redis, serviço de IA ou banco adicional. Backend/worker reutilizam a mesma imagem. Redes, imagens e volumes têm nomes próprios por ambiente. A rede private é interna; ingress permite as publicações loopback do frontend/emuladores; egress permite consultas autorizadas pelo backend/worker. Não há conexão à rede do Achadinhos JR. Publicações no host precisam da rede ingress: apenas internal impedia o acesso no Docker Desktop, apesar do healthcheck interno passar.

sandbox-state preserva Auth/Firestore, com exportação a cada 30 segundos e no encerramento normal. app-state preserva imagens, heartbeat e chave AES-GCM. Não execute down -v ou volume prune para atualizar. Snapshots de emulador não substituem um banco de produção: queda abrupta pode perder alterações após o último export concluído. Não prometemos RPO zero. Backups consistentes exigem parar os gravadores conforme abaixo.

Frontend observa os fontes por polling de 1 segundo, necessário para bind mounts no Windows. Backend usa reload. Reinicie worker após alterar Python. Dependências/Dockerfile exigem novo build. Todos têm healthcheck, usuário sem privilégios, cap_drop ALL, no-new-privileges e restart unless-stopped.

## Primeiros acessos

1. Crie uma conta com e-mail e senha exclusivos de teste.
2. Abra o link de confirmação exibido em logs locais: `docker compose -f filiauto/compose.yaml logs emulators`. Os logs contêm links de acesso: não os publique.
3. Entre no painel. Segurança permite renomear sua operação e encerrar suas sessões.
4. Crie uma segunda conta para experimentar uma operação independente. Equipe permite convidar operadores/leitores por link vinculado ao e-mail, válido por três dias. O envio do convite por e-mail ainda não existe: o proprietário compartilha o link.

O console dos emuladores está em [127.0.0.1:14000](http://127.0.0.1:14000/). Confirmação e recuperação não enviam e-mail real.

Os links mostrados nos logs já usam a porta pública de cada ambiente. A API administrativa bruta do emulador mantém URLs internas; prefira os links do console para o acesso manual.

## Ativação exclusiva de Mendes

Cadastre e confirme primeiro o e-mail de teste escolhido por Mendes. No comando, substitua MENDES_EMAIL_DE_TESTE pelo endereço dessa conta; não use credenciais de produção.

```powershell
docker compose -f filiauto/compose.yaml exec -T backend python -m server.manage bootstrap --email MENDES_EMAIL_DE_TESTE
```

O terminal mostra um código de uso único, válido por 15 minutos e vinculado ao e-mail. Logado nessa conta, abra Segurança, informe o código, adicione a chave mostrada a um aplicativo autenticador TOTP de teste e confirme os seis dígitos. Não fotografe nem publique a chave. A ativação consome o bootstrap e registra um único UID como proprietário da plataforma. Não existe cadastro público de superadministrador.

A Administração aparece somente para esse proprietário. A autorização administrativa exige MFA recente (15 minutos); após novo login ou vencimento, valide outro código em Segurança. Tolerância de um intervalo de relógio, com bloqueio de replay. Chaves TOTP são cifradas. Recuperação administrativa por perda do autenticador exige procedimento controlado futuro: mantenha backup do sandbox.

Não ativamos uma conta pessoal por suposição. A prova visual usou proprietário temporário apenas em staging, removido ao terminar. Os testes unitários usam registros de controle próprios e nunca tomam o proprietário real do ambiente.

## Experimentar administração

Na Administração:

- Clientes: criar operação por convite de proprietário; suspender/reativar; atribuir plano; definir teste; habilitar/desabilitar recursos ou cotas exclusivas, com motivo e vigência; encerrar sessões dos membros.
- Planos e benefícios: criar/editar nome, valores opcionais, benefícios, recursos, limites e sugestão de teste. Sem valores pré-inventados e sem cobrança. Cada gravação gera versão.
- Auditoria: consultar alterações. Papéis da equipe são proprietário, operador e leitor. Proprietários não podem ser rebaixados por operadores nem por convite.
- Campos de prazo vazios mantêm o vencimento atual. Zero remove o prazo; número positivo define novo vencimento a partir de hoje. A tela mostra os vencimentos atuais.
- Mudanças de recursos/limites do plano têm efeito imediato nos clientes vinculados, preservando exceções vigentes. A tela informa a quantidade de operações afetadas. Não há assinatura ou cobrança em vigor.
- Limites configuráveis: rascunhos, membros ativos e artes/dia UTC. Padrões técnicos de sandbox, quando nenhum plano/override define limite: 1000, 100 e 1000. São proteções iniciais, não condições comerciais aprovadas.
- Exceção de cliente não supera suspensão, papel, prazo de teste nem capacidade/autorização de integração.

A revogação pessoal encerra todas as sessões daquela identidade. A revogação de membro limita o acesso à operação correspondente. Mendes pode encerrar globalmente sessões dos membros de um cliente; isso também encerra seus acessos a outras operações, informado no nome da ação.

## Experimentar ofertas e Estúdio

Nova oferta reúne link, dados, foto, mensagem editável, prévia e geração de arte no mesmo contexto.

1. Sem API configurada: preencha nome e preço conferidos, adicione JPG/PNG/WebP até 5 MB/16 MP e escolha marca/cor.
2. Gere o texto, revise/edite e salve o rascunho.
3. Escolha quadrado, vertical ou story; gere a arte. O worker produz PNG real, com download autenticado.
4. Abra Minhas ofertas, favorite e reabra para editar. O dashboard e o histórico usam dados persistidos.
5. Para consulta automática, o proprietário cadastra App ID/Secret próprios de teste na central de integrações. Somente o servidor acessa a chave cifrada. É necessário acesso autorizado pela Shopee.
6. Cole o link completo ou um link curto oficial da Shopee. A resolução usa somente redirecionamentos HTTPS, hosts permitidos e prazo limitado; o link original do afiliado é preservado.
7. Links em lote aceita até 30 links distintos por execução, com resultado individual; retry do mesmo link reutiliza o rascunho existente sem sobrescrever edições. Ainda precisa de validação externa com a conta autorizada.

A consulta utiliza um adaptador para Affiliate Open API. O contrato foi testado com transporte simulado; **não foi validado ao vivo**, pois não usamos credenciais reais. Produto não confirmado não recebe selo de consulta real. Alterar campos de um produto verificado exige nova verificação para manter essa origem. Falta de credencial resulta em mensagem clara, sem produto fictício.

IA é opcional e desativada por padrão: em Integrações, configure uma chave individual de teste, provedor/modelo, consentimento e limites. Testar acesso consulta metadados do modelo; Sugerir chamada e nicho com IA gera sugestões com reserva por tentativa e fallback. Geração pode consumir créditos do provedor: não habilite chave paga sem autorização específica. Nenhuma chamada paga foi executada na validação; os contratos são simulados. Gerar texto continua determinístico, sem chave. Preço e link são compostos fora da IA.

Vitrine Moderna v3 usa imagem inteira proporcional, degradê/iluminação, sombra para transparência e cenário adaptável. O preço domina um bloco posicionado conforme proporção e orientação da foto. Edite Título na arte sem substituir o nome completo do produto. Em Minha marca, salve nome, cores e logo da operação (somente proprietário); novas ofertas herdam esses dados e existentes preservam sua identidade. O recorte opcional remove branco conectado às bordas e pode deixar halo: revise produtos brancos/translúcidos e gere sem recorte quando necessário. O original não é sobrescrito. Fotos complexas recebem transição de cenário fora da imagem original. Não inventamos preço anterior, percentual, cupom, frete ou prazo. Alterar dados/formato invalida preview/download até gerar novamente.

Calendário, destinos, bot privado/whitelist, envios, CSV, relatórios, notificações e suporte continuam nas próximas fases. Não há botões de envio disponíveis.

## Homologação isolada

```powershell
docker compose -p filiauto-staging --env-file filiauto/docker/staging.env -f filiauto/compose.yaml up -d --build --wait
```

Painel [127.0.0.1:8770](http://127.0.0.1:8770/), Auth 29099, Firestore 28089 e console 24000. Projeto demo-filiauto-staging, tags staging, redes/volumes filiauto-staging. Nunca use as credenciais de desenvolvimento como se fossem dados reais de homologação. Para economizar recursos, só mantenha staging ligado durante testes:

```powershell
docker compose -p filiauto-staging --env-file filiauto/docker/staging.env -f filiauto/compose.yaml stop
```

O sandbox staging nativo anterior foi exportado antes da migração para seu volume Docker.

## Atualizar, testar e reiniciar

```powershell
docker compose -f filiauto/compose.yaml up -d --build --wait
docker compose -f filiauto/compose.yaml exec -T backend python -m unittest discover -s tests -v
docker compose -f filiauto/compose.yaml exec -T emulators node --test test-console-links.cjs test-state-health.cjs
docker compose -f filiauto/compose.yaml exec -T backend pip check
docker compose -f filiauto/compose.yaml exec -T frontend npm run build
docker compose -f filiauto/compose.yaml restart worker
docker compose -f filiauto/compose.yaml ps
docker compose -f filiauto/compose.yaml stop
docker compose -f filiauto/compose.yaml up -d --wait
```

Execute cada comando separadamente e confira o resultado. A suíte cria somente fixtures no projeto development. Testes de contratos Shopee são simulados, explicitamente identificados. O CI usa esses mesmos serviços e ainda não foi executado remotamente.

A automação visual complementar em tools/check_journey.py usa o Python/Playwright de teste já disponível nesta estação; não é requisito para iniciar o aplicativo. Com staging ligado, `.venv/Scripts/python.exe filiauto/tools/check_journey.py --environment staging --admin` refaz a jornada, o isolamento A/B e as capturas. Recusa substituir um administrador existente. Confira [testes](../docs/TESTES_FILIAUTO.md) e [evidências](../docs/EVIDENCIAS_FILIAUTO.md).

## Backup e recuperação

O profile tools não fica executando. maintenance usa as mesmas imagens e volumes; os arquivos ficam em filiauto/backups/development ou staging. O arquivo inclui chave de cifragem e dados de Auth: guarde-o em armazenamento privado e protegido, nunca no Git.

No Linux, antes do primeiro backup, crie a pasta e ajuste seu proprietário pelo próprio Docker (no Windows o backup já foi validado sem esse ajuste):

```sh
docker compose -f filiauto/compose.yaml --profile tools run --rm --no-deps --user 0 --cap-add CHOWN --entrypoint chown maintenance 10001:10001 /backups
```

Backup consistente: pare os gravadores, mantenha emuladores ligados, escolha um nome novo sem espaços e execute:

```powershell
docker compose -f filiauto/compose.yaml stop frontend backend worker
docker compose -f filiauto/compose.yaml --profile tools run --rm --no-deps maintenance backup MEU_BACKUP
docker compose -f filiauto/compose.yaml up -d --wait
```

Se o backup falhar, mantenha o arquivo anterior e volte a subir os serviços; não remova volumes. O comando recusa sobrescrever um arquivo existente.

Para restaurar, copie primeiro MEU_BACKUP.tar.gz para a pasta de backups do ambiente correto, pare todo o Filiauto e execute:

```powershell
docker compose -f filiauto/compose.yaml stop
docker compose -f filiauto/compose.yaml --profile tools run --rm --no-deps maintenance restore MEU_BACKUP
docker compose -f filiauto/compose.yaml up -d --wait
```

O manifesto impede usar backup development em staging. O restore valida estrutura, rejeita links e caminhos de travessia, exige Auth/Firestore/chave e preserva o estado anterior nos volumes com sufixo before-restore. Reserve espaço para backup + extração + estado anterior. Não apague esses diretórios automaticamente. A restauração foi ensaiada com conta sintética, registro Firestore, arquivo e segredo cifrado: dados mutados voltaram ao estado anterior e a cifra voltou a abrir.

### Importação antiga com arquivos pertencentes a root

O emulador recusa iniciar se não puder gravar no volume/snapshot ou se o snapshot estiver incompleto. Uma falha de exportação periódica também torna seu healthcheck unhealthy. Não continue criando dados nesse estado.

Se uma importação manual anterior copiou os arquivos como root, pare o ambiente afetado e corrija somente seu volume. Exemplo de homologação, que não toca development nem o legado:

```powershell
docker compose -p filiauto-staging --env-file filiauto/docker/staging.env -f filiauto/compose.yaml stop
docker compose -p filiauto-staging --env-file filiauto/docker/staging.env -f filiauto/compose.yaml run --rm --no-deps --user 0 --cap-add CHOWN --entrypoint chown emulators -R 10001:10001 /state
docker compose -p filiauto-staging --env-file filiauto/docker/staging.env -f filiauto/compose.yaml up -d --wait
```

O capability CHOWN é indispensável nessa manutenção porque o serviço normalmente remove todos os capabilities. Não é necessário para volumes novos inicializados pelo próprio Compose. Não altere permissões de volumes do Achadinhos JR. Se o snapshot estiver incompleto, restaure um backup válido em vez de remover dados para forçar a partida.

Para executar os mesmos comandos em staging, acrescente `-p filiauto-staging --env-file filiauto/docker/staging.env` antes de `-f`. Backups incluem apenas aquele ambiente.

## VPS Linux e produção

As imagens são Linux, usam caminhos/volumes portáveis e não dependem de executáveis Windows. Isso prepara o empacotamento para VPS; não é autorização de hospedagem pública. Ainda faltam provedor/projeto real de identidade e banco, MFA homologado nesse provedor, HTTPS/domínio, segredos/KMS, observabilidade, retenção externa e ensaio de carga. docker/production.env.example ativa a guarda de recusa de produção. Não exponha os emuladores à internet nem reutilize este Compose como produção. Nenhuma infraestrutura foi contratada.

## Experimentar o redesign e a biblioteca

- No dashboard, cole link completo em Link da Shopee e escolha Preparar oferta. Sem credencial de teste autorizada, use cadastro manual com foto e preço conferido.
- Use o controle junto à marca Filiauto para recolher/expandir a lateral. No celular, Mais abre as demais áreas e pode ser fechado com o botão ou Escape.
- Minha marca salva a identidade por cliente, inclusive logomarca PNG/JPG/WebP. Após salvar, crie uma oferta e confira a herança; editar oferta antiga não troca silenciosamente sua marca.
- Minhas ofertas permite pesquisa, filtros expandidos por nicho/origem/status/preço/data, Só favoritos, cinco ordenações e lista/cards. Paginação de 12. A data é de salvamento, não de preço confirmado.
- Abra uma oferta para editar título comercial/nicho/mensagem. Gere nos três formatos e baixe o PNG privado. Enquanto gera, pode cancelar; cancelamento não devolve cota já reservada.
- Vendas, grupos e calendário permanecem indisponíveis. Não há botão de envio real.

A biblioteca usa projeção SQLite FTS5 reconstruível no volume app-state, alimentada por outbox transacional e migração inicial em lotes de 100. Firestore permanece canônico; a API revalida o acesso e lê apenas os documentos da página. Durante migração/projeção pendente, a tela informa a atualização. Esta configuração é para um host Docker com volume local, não SQLite compartilhado entre máquinas. Backup para os gravadores e inclui o índice.

### Regenerar as quinze artes pelo Docker

Após subir os serviços, execute na raiz:

```powershell
docker cp filiauto/tools/render_examples.py filiauto-development-backend-1:/tmp/render_examples.py
docker compose -f filiauto/compose.yaml exec -T -e FILIAUTO_SAMPLE_ROOT=/app -e FILIAUTO_SAMPLE_OUTPUT=/tmp/filiauto-art backend python /tmp/render_examples.py
docker cp filiauto-development-backend-1:/tmp/filiauto-art/. filiauto/test-output/art
```

São cinco produtos públicos × três proporções, com preço ilustrativo identificado, sem consulta Shopee. Os exemplos usam a fonte Linux do aplicativo. Créditos nas fixtures e links em docs/EVIDENCIAS_FILIAUTO.md.

### Aceitação visual e persistência da marca

A automação opcional usa o ambiente de testes Python/Playwright/Chrome já disponível nesta estação, não é dependência para iniciar/usar o Filiauto:

```powershell
.venv/Scripts/python.exe filiauto/tools/check_journey.py --environment development
Get-Content filiauto/test-output/visual-state.json -Raw | docker compose -f filiauto/compose.yaml exec -T backend python -m tests.brand_recovery
docker compose -f filiauto/compose.yaml stop
docker compose -f filiauto/compose.yaml up -d --wait
Get-Content filiauto/test-output/visual-state.json -Raw | docker compose -f filiauto/compose.yaml exec -T backend python -m tests.brand_recovery
```

O JSON contém somente tenant ID e identidade demonstrativa, sem cookies/senhas. O probe é somente leitura, recusa outros perfis e verifica marca, PNG da logomarca e 26 ofertas sintéticas. Não exige nem substitui a conta administrativa de Mendes.

## Garimpo de teste

Abra Garimpo, crie um perfil e configure nicho/palavras-chave e filtros. Sem termos, o nicho serve como busca; ambos vazios fazem busca geral. Buscar produtos exige credencial Shopee de teste autorizada, sem criar dados fictícios. A ordem é aplicada à página consultada, até 20 produtos; não promete ordenar o catálogo inteiro. Comissão estimada não é ganho confirmado.

Aprovar reconsulta o produto, verifica os filtros e salva um rascunho. Repetições reutilizam o rascunho sem sobrescrever edições. Coleta automática é opcional, desativada por padrão e somente encontra candidatos: não aprova, publica ou envia. O proprietário pode pausá-la desmarcando a autorização no perfil. Limites técnicos iniciais: 20 perfis (máximo técnico 100), 100 consultas por cliente/dia, 20 por perfil/dia; não são planos comerciais aprovados. Ajuste as cotas no painel administrativo.

Armazenamento fica em Arquivos e limites: mostra bytes utilizados/reservados e arquivos antigos elegíveis. Limpeza exige seleção explícita e preserva referências de ofertas/versões/marca/tarefas. Revalidação comercial da oferta nunca troca preço sem revisão; produto não retornado não comprova falta de estoque. Arquivamento não elimina versões nem libera espaço automaticamente.

## Destinos, rotinas e atendimento no simulador

Em Destinos e nichos, crie nichos e um destino com canal Simulador local, ativo nas regras. Ajuste filtros, janelas, fuso, intervalo e limite diário. Conferir oferta consulta a biblioteca salva e explica conteúdo, horário e capacidade separadamente. Destinos manuais e WhatsApp continuam sem automação real; SubID é referência e não altera o link. As cinco famílias e os modelos personalizados estão disponíveis em Meus modelos.

Fila de teste começa pausada. Busque uma oferta salva, selecione simulador e adicione com revisão; aprove, retome e acompanhe Simulação concluída. Esse estado nunca significa entrega real. Pode cancelar tarefas pendentes. Resultado incerto permanece bloqueado para evitar repetição; cancelar não o transforma em tarefa reenviável. Revisão comercial ou mudança de oferta/destino exige nova conferência. Agendamento usa horário do dispositivo, enviado com timezone; limites do destino usam o fuso configurado.

Automações prepara rascunhos/tarefas da biblioteca ou garimpo mediante consentimento explícito e ativação. O destino deve ser um simulador ativo para habilitar. Revisão final é manual por padrão. Interromper automações de distribuição pausa a fila e preparadores; garimpo independente e atendimento privado têm seus controles próprios. As cotas são reservas por tentativa, inclusive erros/duplicidades, não preços comerciais nem gastos em reais. Solicitar uma rodada grava a intenção; o worker executa e registra o histórico.

Atendimento privado é acessível apenas ao proprietário. Crie Simulador local, autorize um número com país, e experimente 1/2 antes ou depois do link. Remetente não autorizado não cria conversa nem recebe resposta. Sem credencial Shopee de teste, a solicitação falha com diagnóstico, sem produto inventado. Fotos/PNG continuam privados; não há mensagem real para o número informado. Cloud aceita configuração cifrada declarada de teste e permanece bloqueada, sem teste de conexão externa ou envio. Não use credenciais reais.

Para ensaios determinísticos de concorrência, pause apenas o worker do Filiauto, rode a suíte e retome-o:

```powershell
docker compose -f filiauto/compose.yaml stop worker
docker compose -f filiauto/compose.yaml exec -T backend python -m unittest discover -s tests -v
docker compose -f filiauto/compose.yaml start worker
```

Os emuladores e o painel continuam ativos. Não execute esses comandos contra outro projeto Compose. O worker precisa ser retomado mesmo se um teste falhar. Nunca use down -v ou prune.

## Estúdio de modelos (F)

Meus modelos oferece cinco famílias e três proporções, modelos de texto, identidade opcional, prévia real, arquivo, duplicação e histórico/restauração. Abra uma oferta salva, escolha a prévia e gere PNG; baixar usa o mesmo arquivo apresentado. Padrões por nicho/destino se aplicam na preparação da distribuição. Preço anterior e cupom exigem conferência explícita; campos ausentes são omitidos no texto. A remoção de branco é conservadora e opcional, sem alterar o produto.

Ensaio opcional da interface na estação já preparada: `.venv/Scripts/python.exe filiauto/tools/check_templates.py`. Evidências locais: test-output/template-preview-*.png e test-output/families/*.png (75 artes e folhas de contato). Fotos públicas creditadas nas fixtures, preços ilustrativos.

## Resultados e CSV (G validado em sandbox)

Somente o proprietário acessa dados financeiros/arquivos de importação. Em Resultados e CSV escolha produtos ou conversões, envie CSV (até 5 MiB), mapeie colunas, escolha formato decimal, valide a prévia e inicie. Conversões exigem atualização da origem e datas ISO 8601 com fuso; situações financeira/pedido são separadas. Arquivo fica cifrado e não é disponibilizado no painel. Nunca envie credenciais. Cancelar preserva linhas já confirmadas. Repita um arquivo para abrir o mesmo histórico; transformar produto em rascunho não substitui edições existentes. Arquivos e versões ficam retidos para auditoria e ocupam quota.

Relatórios mostram apenas a origem importada e distinguem ausência, parcela conhecida e situações de comissão. Exportação não inclui colunas pessoais não mapeadas, usa centavos nos campos *_cents e neutraliza fórmulas. Contrato Shopee para reconciliação por API está pendente; não há consulta real de conversões. Testes específicos: `docker compose -f filiauto/compose.yaml exec -T backend python -m unittest tests.test_imports -v`. Aceitação Chrome, suíte de 100 testes e persistência após stop/up passaram; os ensaios integrados atualizados estão em PROGRESSO e TESTES.


## Notificações e ajuda (H)

Notificações reúne avisos internos, com tipos, páginas e leitura individual. Histórico é projetado em lotes de 50 a partir de auditoria; após a primeira visita pode levar alguns turnos para alcançar os eventos recentes. Atualizar notificações consulta o estado atual. Sem polling contínuo da página. Não lidas filtra cada página, preservando navegação para anteriores. Limites de armazenamento/artes/fila são conferidos ao abrir/atualizar a central. Mensagens de simulação são identificadas e não equivalem a entrega real.

Ajuda e suporte contém primeiros passos, modelos, explicação dos canais, CSV, segurança e diagnóstico de configuração salva. O diagnóstico não realiza consulta externa nem expõe chaves. Proprietário abre, acompanha e responde chamados; equipe consulta os guias. Status e respostas são persistidos, com controle de revisão para impedir sobrescrita concorrente. Não inclua credenciais ou dados de compradores no texto. O superadministrador com MFA recente usa Administração → Atendimento para responder e registrar aviso interno por cliente. Não há envio de e-mail/WhatsApp nem acesso às credenciais privadas por essa área.

O ensaio administrativo usa SOMENTE staging, com duas contas sintéticas e bootstrap temporário se ainda não existir proprietário. O proprietário temporário é removido/revogado no finally por UID conferido; não substitui um existente nem a conta de Mendes. Não rode isso em development:

```powershell
docker compose -p filiauto-staging --env-file filiauto/docker/staging.env -f filiauto/compose.yaml up -d --build --wait
.venv/Scripts/python.exe filiauto/tools/check_support.py
docker compose -p filiauto-staging --env-file filiauto/docker/staging.env -f filiauto/compose.yaml stop
```

A estação já preparada com Playwright/Chrome serve somente às capturas opcionais, não é dependência do aplicativo Docker. Após testes sempre desligue staging; não remova seus volumes.

## Reproduzir a verificação integrada

A inicialização padrão permanece um único comando:

```powershell
docker compose -f filiauto/compose.yaml up -d --build --wait
```

Abra http://127.0.0.1:8769/ e entre na conta de teste criada pelo próprio usuário. Nenhuma senha administrativa é presumida ou entregue em documentação. Para testes automatizados de backend, pare apenas o worker Filiauto e retome-o no finally:

```powershell
docker compose -f filiauto/compose.yaml stop worker
try {
  docker compose -f filiauto/compose.yaml exec -T backend python -m unittest discover -s tests -v
  docker compose -f filiauto/compose.yaml exec -T backend pip check
  docker compose -f filiauto/compose.yaml exec -T frontend npm run build
  docker compose -f filiauto/compose.yaml exec -T emulators node --test test-console-links.cjs test-state-health.cjs
} finally {
  docker compose -f filiauto/compose.yaml start worker
}
```

Ensaios opcionais na estação já preparada:

```powershell
.venv/Scripts/python.exe filiauto/tools/check_templates.py
.venv/Scripts/python.exe filiauto/tools/check_results.py
```

Eles criam contas sintéticas novas, não usam a conta de Mendes. Evidências privadas/locais ficam em test-output, ignorado pelo Git. Para conferir apenas os dados da fixture CSV depois de restart (não altera o banco):

```powershell
Get-Content filiauto/test-output/results-state.json -Raw | docker compose -f filiauto/compose.yaml exec -T backend python -m tests.results_recovery
```

A prova destrutiva CONTROLADA tests.integrated_recovery mutate só deve ser usada sobre a fixture sintética identificada, com backup confirmado e todos os gravadores interrompidos, seguida imediatamente de restore. Não é comando de uso cotidiano, não roda em staging/produção e não pode ser aplicado a contas reais. Procedimento completo de backup/restore está na seção correspondente acima; o arquivo contém chave e Auth e deve permanecer privado. O restore preserva o estado anterior nos volumes, sem prune/down -v.

O worker mantém calendário migrado em memória e consulta coleta/notificações/preparadores em cadência de 10 s; arte/importação/fila/bot/projeções conservam loop de 2 s. Isso reduz consultas periódicas auxiliares sem adicionar serviços. A fonte pública de imagem continua limitada a 5 MB/16 MP; PNG interno normalizado pode ocupar mais bytes e é cobrado integralmente da quota de armazenamento. Não é limite comercial aprovado nem garantia de capacidade em VPS.
