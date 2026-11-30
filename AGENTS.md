## Central de automações Pro

- Com Sub ID ativo em `settings/affiliateLinks`, gere o link de divulgação Shopee com a credencial da operação e o controle existente de tráfego. Guarde o link recebido como origem e a URL do anúncio como evidência. Reutilize conversões pela versão da credencial, Sub ID e anúncio/variante. A regra vale para novos preparos, compartilhamentos e edições de texto. Preserve os snapshots das tarefas já preparadas e retenha os links de outros serviços.

- A foto de uma oferta de origem `auto_scout` fica disponível até o transporte aceitar a publicação. A transação de envio grava a solicitação de limpeza, e `Storage.retire_published_photos` reaproveita o fence e a baixa de bytes. Preserve fotos referenciadas por tarefas pendentes ou incertas, artes, favoritos e trabalho manual. Limpe só as referências de foto de registros automáticos elegíveis e conserve o histórico comercial.

- O reabastecimento canônico usa `queue_coverage` com snapshots aptos, janela, validade e cadência. A média persistida mede o tempo até uma reposição produtiva. Preserve o cursor, o fence da rodada e as esperas reais de fornecedor. `message_ai`, `scout_ai` e `ai_requested` registram somente evidência permitida. O [guia de cobertura e SmartFlow](docs/FILIAUTO_COBERTURA_SMARTFLOW.md) documenta o comportamento e os tokens visuais compartilhados em `premium.css`.

- Os estilos e **Escolher automaticamente** usam `message_styles.py` e revisões independentes em `messagePreferences`. Automático é a recomendação da prévia e o motor nativo padrão. Preserve a precedência dos modelos Pro e estilos por grupo. Resuma o nome de apresentação mantendo o nome canônico e os dados essenciais. Monte **COMPRE AQUI** seguido do link de afiliado em texto simples. `message_copy.py` remove avisos de comissão, rótulos publicitários e avisos genéricos no render e no preparo do payload do WhatsApp. Preserve os snapshots e a revisão já preparados, aplicando a limpeza no texto de saída de tarefas antigas. Calcule preço unitário apenas com quantidade verificável, itens equivalentes e preço fixo confirmado da unidade comercial. Identifique arredondamentos e dados informados manualmente. A análise opcional de IA em mensagens respeita opt-in, orçamento, validade de tarifa e revisão.
- `offer_preview.py` valida links oficiais e reutiliza a consulta Shopee com a rota de prévia sem gravar oferta, arquivo, snapshot comercial ou fila. A comparação dos cinco estilos reutiliza a mesma consulta e, sob autorização explícita, uma chamada de geração com o modelo salvo. Eventos `preview_ai` não comprovam uso operacional. O teste anterior à ativação avalia um grupo e usa transporte simulado em memória.

- Quando o proprietário habilitar o resumo de títulos automáticos, use a IA somente após a confirmação do anúncio Shopee. O título resumido fica no snapshot como texto de apresentação, preservando o nome canônico, os dados comerciais, o orçamento de IA e o fallback. Revalide a revisão ao enfileirar e não reescreva tarefas existentes.

- SmartFlow lê atividade do grupo, diagnósticos, previsão e eventos existentes. Consulte um grupo por vez, sob as permissões do backend. Correlacione a oferta preparada com a tarefa realmente incluída usando a execução e o ID da tarefa. Mantenha contagens do catálogo, candidatos conferidos, preparação, inclusão e fila atual distintas. O Garimpo canônico exige foto, identidade Shopee, link original e confirmação comercial antes de enfileirar.
- A aba lateral **Inteligência artificial** é exclusiva do proprietário da operação com acesso de IA. **Testar IA** consulta o catálogo autenticado, sem geração. Chave temporária de teste não é persistida. Rótulos de preço não substituem as guardas de autorização, tarifa e orçamento. A landing usa o catálogo comercial publicado e a demo interativa guarda o estado somente no navegador.
- A análise automática usa `ai_catalog.py`, grupos ativos por janela e fuso e métricas por tarefa. A previsão nunca vira cota mensal. Consultas de catálogo duram seis horas e são separadas por operação, provedor e versão da chave. Planos e cotas documentados não provam saldo nem tier. Mantenha teto zero por padrão, cobrança sob autorização explícita e controle transacional, referências com data e fallback nativo após 429 ou tarifa expirada.

- O Garimpo automático só prepara ofertas com fotografia válida do próprio anúncio. Use `offer_media.py` para validar fontes oficiais e PNG compatível. O despacho revalida a mídia do snapshot, inclusive de filas antigas. Uma falha anterior ao IPC pode adiar a oferta com limite de recuperação. Uma falha após chamar o SDK fica incerta e jamais deve ser repetida automaticamente ou convertida em texto avulso.

- A seleção nativa em `offer_selection.py` é obrigatória no Garimpo automático canônico. Compare cada candidato com os anúncios recentes e pendentes do próprio grupo. A IA pode ajustar a classificação entre elegíveis, sem autorizar nicho incerto nem atestar dados comerciais. Preço anunciado e preço observado têm significados distintos. Preços Shopee por anúncio/variante ficam em `offerPrices` por operação, com amostras limitadas. Trate o mínimo de uma faixa como agregado e exija equivalência comprovada para comparar lojas.
- Laboratório exclusivo do proprietário com MFA em `offer_lab.py`. Simulação e catálogo autorizado usam credenciais, resultados e histórico isolados. Provedores de IA são opcionais, com autorização, orçamento, cache, backoff e fallback nativo. O laboratório nunca importa o transporte nem escreve na fila.

- Logs operacionais usam `operationalEvents` com códigos e campos permitidos em `operational_logs.py`. Correlacione preparo e despacho por tarefa/rodada, preserve MFA na visão global e membership na operação, e separe retenção do histórico comercial. Nunca registre payloads do WhatsApp, fotos, links afiliados, identificadores de conversas ou respostas brutas de fornecedor.
- `whatsappProbe` é uma sondagem sem envio, vinculada ao grupo autorizado, à sessão/revisão, à versão da verificação e a um observado recente. O whatsapp-web.js 1.34.8 usa `announce` no `Chat.isReadOnly` de grupos. Confira a permissão da conta no modelo Web e aceite administrador confirmado quando o chat está gravável. Recusa real ou permissão não confirmada mantém tarefas pendentes. O aceite do aparelho não equivale a recebimento.

- `publication_schedule.py` calcula janelas locais pelo fuso IANA e cadência a partir de `confirmedAt`. Instantes persistidos usam fuso explícito. Janelas noturnas pertencem ao dia de abertura, e 24 horas exige `all_day`. Esperas de publicação podem ser reavaliadas na edição/retomada, sem antecipar bloqueios da Shopee, alterar pedidos de calendário ou reativar grupos pausados.

- Catálogo Shopee: HTTP 200 pode carregar erro GraphQL. Registre só categoria e código numérico. O código 10000 observado em termos individuais avança a varredura e preserva o cursor; HTTP 429 e GraphQL 10030 continuam parando a busca conforme a espera do fornecedor. Separe correspondência de nicho, elegibilidade após deduplicação e inserção.

- O worker mantém até duas pesquisas agendadas e dois despachos no mesmo serviço. A publicação tem ciclo próprio de dois segundos e alterna a prioridade manual com a busca global. Meça a espera entre `dueAt` e a reserva em `queue_delay_seconds`. Distribua horários vencidos por agenda, preserve lease/fence e mantenha separados o controle compartilhado da Shopee e a fila do aparelho. No bootstrap, repare agenda ausente apenas de rotina canônica habilitada com consentimento, modo automático e acesso válido. Não reative grupos pausados.
- A remoção da fila cancela apenas tarefas elegíveis em transação com o worker, conserva o histórico e registra auditoria. Em automação, `queueDismissals` tem escopo de cliente, grupo e produto e evita recolocação por 30 minutos. Confira o marcador na seleção do Garimpo e na transação de enfileiramento.

- `automaticOrderAt` define a posição após embaralhar ou priorizar, sem alterar `dueAt` ou `calendarAt`. A fila usa posição compartilhada entre painel e worker, respeitando disponibilidade e antecipações. Atualize a revisão de destino na reserva apenas para tarefa automática pendente, canônica, com mesmo vínculo, oferta inalterada, regras aceitas e nenhuma tentativa anterior.

- No transporte local, libere a reserva imediatamente só com recusa anterior à chamada de envio confirmada pelo gateway, validando sessão, revisão e fence. Falha ambígua continua sem repetição automática. Nunca exponha erros brutos do SDK, QR, mensagens ou destinatários nos diagnósticos.

- A central usa o destino ativo como vínculo exclusivo e reaproveita a rotina canônica `group-automation`, o worker, o avanço de busca e as filas separadas por operação. Criação pausada e limite administrativo são validados na transação de grupos. Não criar um processo por grupo nem criar uma segunda rotina para um destino gerenciado.
- Mudanças de estado são por grupo e exigem versão atual. Expiração dos benefícios Pro mantém preferências, fila e histórico, bloqueia despachos e pausa a rotina no agendador. A retomada exige início explícito após a regularização.
- A seleção em lote da Central reaproveita os endpoints por grupo. Mantenha as confirmações de troca do modo manual e de exclusão, trate resultados parciais e aplique **Pausar todas** somente às automações ativas. A aceitação dirigida usa `check_automations_center.py --batch-only`.
- Teste dirigido em `filiauto/tests/test_automation_center.py`. Aceitação no Chrome sem capturas em `filiauto/tools/check_automations_center.py`, com reinicialização opcional só do backend de desenvolvimento.

## Documentação e branch de entrega

O Filiauto é publicado em `codex/filiauto`. O GitHub abre `main`, que contém o Achadinhos JR. Mantenha o [README do Filiauto](filiauto/README.md) e o [guia de instalação](filiauto/INSTALL.md) como referência de uso e configuração atuais. Os documentos de planejamento conservam contexto histórico. Confira o [checkpoint](docs/CHECKPOINT_FILIAUTO.md) para decisões posteriores e não interprete referências visuais como estado de integrações.

## Finalidade do produto e fila manual

`scout_niches` é o classificador comum. Preserve a precedência da finalidade específica, das categorias textuais quando fornecidas e da evidência de tipo. Campos do contrato Shopee continuam restritos à seleção validada. Nunca atribua nomes a IDs de categoria sem taxonomia homologada. IA de Garimpo tem opt-in próprio, cache por evidência e orçamento BYOK existente. A sugestão não libera produto incerto nem altera preço, link ou fila.

`scout_niches.py` também fornece o catálogo dos seletores, termos e orientação por nicho para a IA opcional. Guarde as palavras-chave do cliente separadas dos termos do catálogo e valide o cursor pelo tamanho real da lista. Mantenha os nomes anteriores reconhecidos e preserve nichos legados já salvos até o cliente escolher outro.

A execução manual usa `manualOrderAt` e, em registros antigos, `createdAt`. Novas ofertas entram no fim. `Embaralhar` ou `Priorizar` são ações explícitas e só mexem na posição. `Enviar agora` reserva um único item no documento de despacho do grupo, protegido por transação. A confirmação do worker continua governando cadência, deduplicação e resultado. O worker alterna a busca global normal com tarefas manuais recentes ou antecipadas para que um passivo global não retenha o novo envio.

## Ofertas manuais

O worker processa links em uma única thread separada do ciclo de distribuição. Preserve a lease e o fence de `linkIngestItems` e o acesso por operação. Em espera externa, o usuário pode preencher a oferta mantendo o link original, com revalidação atômica da espera e da revisão. O painel faz uma atualização por vez por lista e busca detalhes de produtos em lote. Preserve os timeouts e o estado de erro visível.

## Garimpo sem cotas demonstrativas

`Scout.cached_feed` atende Garimpo manual e automático. Cache por operação, versão da credencial, termo e página por 15 minutos. Resultados reutilizados mantêm o horário da consulta original. `scoutProfiles.daily_requests` e os tetos originais do seed sandbox v1 são históricos. Preserve somente cotas comerciais declaradas em planos editados/configurados e exceções administrativas vigentes. A cota diária explícita usa UTC e o histórico de consumo existente.

Consultas GraphQL de catálogo, produto e diagnóstico usam `shopee_gate.request_slot` no backend e no worker. O controle local admite até 2 chamadas em curso, com janela móvel de 12 inícios a cada 10 s por operação. HTTP 429 e GraphQL 10030 preservam no Firestore uma espera baseada em `Retry-After` (60 s na ausência), sem registrar conteúdo bruto. Nunca mude credenciais ou limpe esse estado para contornar uma espera. Diferencie a espera da Shopee, a frequência local, limites comerciais e respostas vazias. A migração de adiamentos antigos não altera as filas, as autorizações nem o histórico.

## Boas-vindas e orçamento de Garimpo (20/11/2026)

O fluxo de boas-vindas é tela cheia no primeiro dashboard elegível de uma operação nova. `affiliateWelcome` guarda respostas opcionais, revisão, etapa e conclusão por tenant, com acesso exclusivo do proprietário da operação. O painel global recebe somente agregados sob MFA; mantenha textos livres fora do payload administrativo. Preserve a apresentação de integração existente e não use as respostas para alterar grupos, publicar ou iniciar pagamentos. A personalização da etapa 4 renderiza o mesmo `MessagePreferences` de Configurações e passa pelo mesmo controle Pro no backend.

Grupos cadastrados em `groups.py` ignoram o antigo limite diário de publicação. Os campos históricos aceitos pelo servidor servem somente à compatibilidade e à assinatura anterior das tarefas. A rotina de migração revê só o adiamento atribuído exclusivamente ao limite removido. Preserve orçamentos Shopee e do plano, consentimento, intervalo, janela, pausa e deduplicação. O status de cota da Shopee refere-se a novas consultas e confirmações de produto.

## Versionamento obrigatório do Filiauto

Após cada implementação do Filiauto, confira a branch e o remoto com Git, revise status e diff, execute os testes relevantes e atualize o checkpoint. Adicione somente arquivos relacionados, incluindo as dependências do código alterado. Nunca versione credenciais, .env privados, sessões, bancos, backups, saídas de testes ou alterações do Achadinhos JR. Faça commit com mensagem descritiva em português e push para a branch correta sem force push. Verifique o hash remoto. Informe branch, mensagem, hash, status do push e link do commit. Se o push falhar, preserve o commit local e informe a causa.

## Controle operacional por grupo

O pedido vigente está em `docs/FILIAUTO_CORRECOES_DEFINITIVAS.md`. Ele substitui trechos anteriores sobre aprovação por produto, blocos lado a lado, configurações repetidas, filas misturadas e múltiplos comandos de início ou pausa. A partir de um novo início explícito, a automação gerenciada prepara tarefas sem aprovação individual. Registros antigos em revisão continuam preservados. A autorização do grupo, limites e idempotência continuam obrigatórios.

Ofertas manuais e Automação usam a mesma infraestrutura de fila e mantêm fluxos separados. Alteração operacional deve passar por groups/{id}/operation com revisão e confirmação quando houver troca de modo. Claim, promoção e despacho aplicam o estado do grupo. Depois de iniciar um lote finito, apenas tarefas marcadas com sua referência são elegíveis. A troca preserva as filas e bloqueia enquanto existir envio em andamento. Não remova as guardas para testar. A landing usa preços e trial do catálogo administrativo. Sempre valide a alegação do título antes de publicação comercial.

- `NavigationCards` é o componente das navegações internas operacionais. Preserve a sidebar e os estados acessíveis de seleção.
- A previsão da fila vem de `distribution/schedule` e usa o fuso do grupo. `expedite` só antecipa a ordem de trabalho. Claim e IPC revalidam autorização, janela, intervalo, limites e modo. A reserva `settings/dispatch` é exclusiva por grupo e avança `confirmedAt` somente após aceite do transporte ou simulação concluída. Aceite no aparelho não comprova entrega.
- O início de lotes finitos grava `queueCommands` junto com o modo do grupo. O worker libera tarefas em etapas de oito com cursor durável. O despacho aguarda a conclusão do lote e revalida seu vínculo com o grupo. A pausa invalida a preparação anterior. A fila operacional calcula até 500 previsões dentro do horizonte de validade.
- A atividade da Automação conta os produtos que passaram pelos filtros na última rodada. Próxima busca e horário de publicação são eventos distintos. Consultas do Garimpo acontecem na thread de automação e não ocupam o loop principal do worker.
- O Garimpo automático reaproveita candidatos recentes do mesmo nicho sob critérios atuais e usa IDs canônicos da Shopee para confirmar o produto preservando o link de afiliado. Guarde preços/condições originais até verificar a manutenção dos dados comerciais.
- A automação gerenciada possui uma única varredura. `scout_niches.py` classifica tipos, sinônimos e exclusões. Use somente campos comprovados do catálogo. O cursor `scan` avança sob o fence da rotina a cada página. Trabalho cheio ou desconectado não consome uma execução do Garimpo. Busca e confirmação respeitam o orçamento persistente e a distribuição aplica a cadência do grupo. O agendador de perfis antigos não roda em paralelo para grupos gerenciados.
- O reabastecimento gerenciado tem marca persistida e usa a cobertura em minutos para decidir quando abrir e encerrar um ciclo. A reserva tem teto interno de 30 e respeita o horizonte de validade. Não use a cadência do garimpo na publicação. Cota de consultas e indisponibilidade têm esperas próprias.
- Os lotes de páginas e confirmações são limites por passagem do worker. Quando ainda não abasteceu a fila, a busca continua em 2 s a partir do cursor persistido enquanto houver páginas, termos ou verificações pendentes. Após completar a varredura, volta ao ciclo de 30 s. Preserve a espera da Shopee, as cotas comerciais, filtros e foto obrigatória.
- Modelos de mensagem pertencem ao tenant e exigem `custom_messages` no backend para alterações. Registros `messagePreferences` têm revisão e padrão por operação ou grupo. O texto gerado usa dados comerciais verificados e preserva o link. Texto individual editado e snapshots de tarefas já programadas são preservados. Após perder o benefício, novas gerações voltam ao padrão mantendo as preferências salvas. IA segue opcional e o backoff 429 é isolado por operação, provedor e versão da chave.
- URLs de fotos de grupos são privativas e cifradas com o inventário. O avatar autenticado usa CDN permitida, miniatura e cache separado por operação. Use iniciais na ausência de fotografia, sem expor a URL do provedor.

## Incremento operacional local — pedido posterior (19/11/2026)

O usuário removeu a alternativa Meta da interface e autorizou implementar/testar envio automático local via whatsapp-web.js. Isso substitui o veto anterior à implementação do transporte, não autoriza disparos de teste para destinatários não especificados. Não executar mensagens externas nesta validação. Cada grupo exige local_sending + consent explícitos, desligados por padrão; vincular QR nunca ativa envio. local_delivery.py revalida tenant/owner/sessão/grupo/fence/pausa/conteúdo e reserva dispatchAttemptedAt antes do IPC. Resultado incerto nunca repete. sent significa aceito pelo aparelho, não entregue/lido; real_delivery continua false sem ACK comprovado. Worker acompanha conexão numa thread independente; quatro serviços preservados. Sessões/QR permanecem privados, sem capturas/logs. Meta removida da UI; contratos históricos internos/dados não foram apagados. Fontes visuais permanecem docs/referencias-visuais/. Resultado corrente no topo de PROGRESSO/CHECKPOINT.

## WhatsApp Web local e Integrações

A aba **Inteligência artificial** usa `ai_center.py`. A gravação atômica e revisionada publica provedor, chave cifrada e usos independentes `messages` e `selection` em `offerAdvisor`. Antes da primeira gravação, os fluxos legados continuam ativos conforme suas preferências. Geração e seleção compartilham orçamento, cache e backoff por operação. A prévia exige autorização por execução e usa produto fictício. Endpoints compatíveis são HTTPS do administrador. A rota gratuita aplica Ollama local ou variantes `:free` verificadas no OpenRouter com teto zero. Laboratório conserva MFA e credenciais isoladas.

Em diagnóstico, use o mesmo limite de frescor de `observed_status` no painel e na fila. Separe heartbeat do gateway e consulta de inventário. Falha de inventário não confirma desconexão nem permite publicar em um grupo ausente. Se o emulador estiver em falha de heap com snapshot atrasado, preserve os volumes e peça autorização antes de restaurar um ponto antigo.

Vinculação por telefone e QR compartilham a sessão local e as mesmas verificações. Proteja o código no endpoint do proprietário, com expiração, criptografia e revisão vigente. Consuma uma única vez a solicitação de pareamento no worker. Para telefone, confirme o número autenticado antes de publicar inventário. Nunca registre telefone solicitado, código, QR ou links de sessão.

WhatsApp/Shopee/IA ficam em Integrações. Marca, mensagens e segurança ficam em Configurações. WhatsApp Web por QR é experimental e somente no desenvolvimento. A Cloud API não é oferecida na interface atual. O consentimento do proprietário não equivale à homologação pelo fornecedor. Referências históricas em docs/REFERENCIAS_DEFINITIVAS.md e docs/referencias-visuais/.

Gateway Node via stdio privado do worker. A distribuição por aparelho só é elegível no desenvolvimento, com vínculo, grupo e consentimento revalidados. Testes continuam simulados sem autorização externa específica. Sessões ficam em volume whatsapp-state, separado do legado e fora dos backups. QR, número e inventário são cifrados no Firestore. Nunca registre o QR, as sessões ou dados dos grupos. Diferencie aceite pelo aparelho de confirmação de entrega. O bot privado permanece simulado.

Ao iniciar, o worker reabre o perfil persistente das conexões ativas sob lease e revalida a prontidão do transporte. O gateway encerra o Chrome sem logout na parada. **Reconectar** cria uma revisão para recuperar o mesmo perfil sem pedir telefone. Falhas transitórias têm até duas novas tentativas com espera. Se o WhatsApp exigir vinculação, pare e apresente **Vincular novamente**. Desconexões voluntárias e vínculos esquecidos ficam inativos.

## Histórico — reconstrução operacional aprovada (19/11/2026)

Pedido integral em docs/PEDIDO_RECONSTRUCAO_OPERACIONAL.md. Substitui a prioridade anterior: núcleo funcional → automação → complementos → experiência → preparação comercial. Achadinhos é referência comportamental, nunca importar seus módulos/configurações. Operação autorizada com credenciais próprias cadastradas no painel; testes externos somente com consentimento específico. Sem envios/cobranças/despesas/produção. Não solicitar segredos no chat. Sete páginas e segurança preservadas. Esta execução reconstrói Ofertas com backend persistente; docs/PROGRESSO_FILIAUTO.md registra o estado real, sem declarar integrações homologadas. Nova demo em namespace demoSessions e arquivos demo separados, nunca tenants/results/billing; PNG usa compositor real, sessão HttpOnly própria, sem login ou credenciais reais.

## Regras técnicas da especificação definitiva

- Produto atual em docs/ESPECIFICACAO_DEFINITIVA_FILIAUTO.md; checkpoint sempre no topo de docs/CHECKPOINT_FILIAUTO.md. Documentos/trechos antigos incompatíveis são históricos, mesmo que digam vigente no título original.
- product_policy.py é seed sandbox versionado. Gratuito permanente exige freeEligible explícito e plano administrativo canônico. Assinatura/trial válido usa snapshot anterior; suspensão não recebe fallback. Planos antigos saem de novas aquisições, preservando direitos/snapshots/renovação já adquirida. Não apagar dados por downgrade. Cotas não definidas comercialmente são demonstrativas.
- groups.py grava conexão/grupo elegível + destino/nicho/perfil/automação/agendamentos na mesma transação, com CAS/cotas/binding. Simulador tem grupo identificado como fictício; não fabricar grupos/QR reais.
- Distribuição grava automationId em novas tarefas e revalida Pro/consentimento/pausa antes e depois do transporte simulado. Origem antiga indeterminada após downgrade exige revisão manual. Comando manual idempotente usa manualOverride sem despausar automações. Edição de mensagem/prioridade/horário muda fence e retorna review; preservar link original.
- productPublications reserva produto/grupo e último preço verificado. unknown/running bloqueiam repetição; sem limiar ou sem dois preços comprovados, bloquear. Histórico anterior é projetado em lotes de 50 antes de executar. Nunca repetir somente por dias decorridos.
- PendingOffers guarda link incompleto sem produto/preço falso; conclusão e save da oferta são transacionais. Não registrar dados brutos/telefones/links sensíveis em logs.
- UI é dark-only, sete áreas e componentes simples. Removidos os componentes mortos após análise de dependências; não reintroduzir centrais técnicas. Renderer/históricos e APIs internas necessárias permanecem por compatibilidade. CSV é secundário lazy; suporte cliente usa WhatsApp administrativo; /admin separado exige MFA.
- Bot: 1 oferta / 2 arte; silêncio fora da whitelist; PNG + link separado, sem publicar em grupos. Divisão por plano e Google OAuth real continuam pendentes, sem capacidades fictícias.
- Sem screenshots/galerias/subagentes, cobrança/envio/publicação reais ou produção. Testes dirigidos tests.test_definitive/test_queue_definitive; regressão para impacto geral. check_definitive.py é DOM local sem capturas, desativa a conta sintética. Worker ativo ao entregar, quatro serviços dev; staging desligado. Nunca repetir bootstrap do owner.

## Histórico técnico preservado

## Histórico — especificação definitiva (19/11/2026)

Leia docs/ESPECIFICACAO_DEFINITIVA_FILIAUTO.md (integral e prioritária para produto). Sete páginas: Início, Meus grupos, Garimpo, Ofertas, Criar arte, Resultados, Configurações. Somente tema escuro; Gratuito permanente e Filiauto Pro demonstrativo 29,90/mês, trial 3 dias, anual a definir. Bot privado: 1 oferta / 2 arte. Preservar proprietário/MFA, históricos/snapshots/dados e engenharia interna necessária. Trechos anteriores incompatíveis abaixo são históricos/superados, não requisitos ativos. Sem screenshots, subagentes, envios reais, cobranças ou produção.

## Filiauto 2.0 — contexto e referência vigentes

Retomada integral vigente em docs/PEDIDO_RETOMADA_FILIAUTO_2.0.md; estado atual sempre no topo de CHECKPOINT_FILIAUTO.md. Não repetir bootstrap quando manage status indicar owner ativado. account.py é perfil pessoal do UID da sessão, com CAS e sem privilégio de tenant; e-mail administrativo vem do Auth provisionado, nunca de campo de perfil. Preferências do bot são privadas, owner-only, com CAS; desativar impede eventos e invalida processamento pendente. Modelos são revalidados por tenant/versão; o menu obrigatório e silêncio fora da whitelist permanecem. Composição padrão fica em settings/composition, separada de Brand, e só vale para oferta nova sem composição/modelo explícitos; editor novo carrega a preferência sem reescrever os campos comerciais. Atualização de SearchIndex.review usa lock SQLite, reconstrução paginada e 503 até pronta; Firestore não é migrado. Detalhes administrativos exigem MFA também no serviço e retornam apenas metadados allowlist. Gráfico financeiro deve representar negativos abaixo de zero, desconhecidos ausentes e não calcular percentual sobre base zero.

Antes de alterações relevantes, leia docs/VISAO_PRODUTO_FILIAUTO.md e docs/REFERENCIA_VISUAL_FILIAUTO.md. O Filiauto é automação comercial de afiliados Shopee: garimpo, grupos/nichos, links do próprio cliente, mensagens e distribuição autorizada são o centro; Estúdio e relatórios complementam. Nunca trocar links entre operações ou apresentar estimativa como comissão confirmada.

Referência visual oficial tem prioridade sobre navegações históricas: sidebar 270/76 px, fundo #0C0B13, marca filiauto. com raio branco/roxo, seis áreas de operação e três preferências; Grupos e automações unifica destinos, nichos, regras, rotinas, fila e calendário. Whitelist/bot privado fica em Integrações. Conta financeira no perfil inferior. Preservar permissões e funcionalidades ao agrupar. Identidade do aplicativo roxo/preto; cores e artes comerciais dos clientes não mudam.

Pedido integral docs/PEDIDO_FILIAUTO_2.0.md, continuidade em docs/CHECKPOINT_FILIAUTO.md. Progresso histórico permanece preservado. Sem screenshots/galerias/subagentes, testes proporcionais e produção bloqueada. Grupos convencionais WhatsApp são pendência comercial CENTRAL e exigem validação oficial antes de comercializar a proposta completa.
## Metodologia vigente — F5/F6/F7 (19/11/2026)

Os pedidos posteriores F5 e autorização complementar F6 substituem instruções conflitantes anteriores. Consulte AGENTS.md, somente o resumo atual de PROGRESSO e os arquivos relevantes; não releia todo o histórico em cada sessão. F5 sandbox, preparação F6 e preparação técnica F7 estão autorizadas. A autorização F7 posterior inclui landing, aquisição, navegação contextual e administração separada, sem abertura comercial. Produção/PSP externo/cobrança/envio/migração reais/contratações/publicação continuam bloqueados.

- Implementar diretamente, sem subagentes, planejamento excessivo ou relatórios extensos.
- Sem screenshots, prints, galerias ou dezenas de artes automáticas. Ferramentas antigas ficam preservadas para uso explicitamente solicitado, sem execução automática.
- Testes dirigidos aos módulos alterados; preservar segurança, isolamento, pagamentos, concorrência e integridade. Regressão completa para impacto geral, release ou mudança significativa. Não repetir verificações aprovadas sem justificativa e não retestar legado sem impacto nele.
- Sem jornadas extensas para pequenas alterações, backups/restores demonstrativos repetidos ou rebuild de todos os serviços quando reload/restart dirigido basta.
- PROGRESSO é o registro principal: entregas, testes, bugs/bloqueios, pendências e próxima tarefa. Outros documentos só mudam quando seu assunto muda; não duplicar registros. Histórico é preservado.
- As seções históricas abaixo mantêm contexto, não restabelecem exigências antigas de geração visual, leitura integral, validação repetitiva ou veto à preparação F5/F6/F7.


### Preparação F7 e navegação

- main.tsx é entrada pública leve; application.tsx carrega por lazy import somente em /app, /conta/* e /admin. Site público nunca consulta dados privados; /demo é estado React fictício local, sem IA/API/render/envio externo. Não apresentar a prévia HTML como PNG do compositor real.
- commercial.py publica apenas planos selecionados pelo admin, ativos, com campos allowlist; cache público de 15 s/64 namespaces, invalidado em alterações de plano/configuração. Cadastro e checkout sempre relêem dados canônicos; cache nunca concede acesso. Configuração pública não autoriza produção ou vendas.
- Registro público provisiona billingManaged com escolha de plano no servidor. Login de Auth ainda sem user doc também falha fechado; provisionamento idempotente preserva contas existentes. Trial/pagamento/grant liberam benefícios no backend. Suporte permanece acessível ao owner ativo mesmo sob restrição financeira; suspensão/Auth disabled continuam negando. Operador convidado pode usar cliente autorizado sem pagar pela operação pessoal.
- Nove áreas operacionais usam navigation.tsx/abas internas. Pagamentos ficam em Minha conta; /admin tem navegação global e exige MFA no backend. Primeiros passos desaparece quando concluído. Não acrescentar cada função à sidebar. Não deixar convites presos no checkout da operação pessoal.
- Cancelamento de trial/expirada invalida tentativa e libera cupom transacionalmente; pagamento já observado exige conciliar antes. Recuperação de período encerrado cria pending novo; nunca reativar pelo navegador. As rotas de cancelamento/recuperação reutilizam billing.
- Metadados/favicon/404/manutenção e minutas legais preparados. noindex/robots bloqueados nesta fase; canonical/sitemap/domínio/TLS e documentos jurídicos finais aguardam homologação. check_f7.py faz aceitação DOM dirigida sem screenshots, utiliza fixtures e desativa suas contas ao terminar. Harnesses visuais antigos são históricos e podem precisar de adaptação às novas rotas/áreas; não executá-los automaticamente.

### Fundação F5/F6

- billing.py/payments.py: PSP somente simulado; frontend não confirma benefício. Preço/plano versionado no backend, invoice/coupon/subscription/ledger transacionais; webhook HMAC é referência e relê provedor. Apenas POST /api/v1/webhooks/payments/simulation tem a nova exceção CSRF exata. Cupom usa reserva concorrente; refunds são totais acumulados. Checkout conserva chave nas repetições, inclusive retry limitado de Aborted. Contas antigas ficam unmanaged até checkout; exceção financeira tem vigência e MFA. Portal financeiro owner permanece acessível após expiração dos benefícios.
- migration.py: somente fixture saneada v1; jamais lê banco/arquivo legado. Manifesto cifrado privado, lotes/lease/fence/recibos, dedup sem overwrite, source manual, destinos pausados, automações/coleta desativadas. Cada oferta/resultado escreve outbox na mesma transação. Reversão compara hash e referências; protege alterações posteriores, pode ser parcial. Mídia/conexões/credenciais devem ser recadastradas. Limites 500 linhas/600 KB validados por pacote e quota do cliente. Dados de teste não comprovam migração real.
- onboarding.py calcula progresso canônico; cockpit.py exige MFA global e entrega só metadados, sem membership/vault. Canais/suporte/financeiro simulados precisam manter limites explícitos na UI.
- compose.production.yaml/production.py/production_ops.py e PRODUCTION.md preparam VPS/Firebase/HTTPS/recuperação, mas guard incondicional impede ADC/rede/ativação real. Não remover por variável nem testar contra projeto real. Helpers de backup só testados em temporários com chave falsa. Dev continua quatro serviços; staging desligado; não reconstruir todos quando restart/reload basta.
# Desenvolvimento do Filiauto

## Contexto obrigatório

Antes de alterar código, leia integralmente docs/AUDITORIA_FILIAUTO.md, PLANEJAMENTO_FILIAUTO.md, PROMPT_MESTRE_FILIAUTO.md, MATRIZ_DE_FUNCIONALIDADES.md e ROADMAP_FILIAUTO.md. Leia também PROGRESSO_FILIAUTO.md, DECISOES_TECNICAS.md, PENDENCIAS_FILIAUTO.md e TESTES_FILIAUTO.md em docs, e filiauto/README.md. A autorização posterior do usuário permite desenvolvimento: frases antigas de revisão sem implementação não anulam essa autorização. Não confunda entrega técnica de sandbox com piloto/comercialização aprovados.

## Regras obrigatórias

- Trabalhe na branch codex/filiauto. Consulte git status; há muitas alterações preexistentes do usuário no Achadinhos JR. Não as reverta, commite indiscriminadamente nem altere o legado para implementar Filiauto.
- Novo runtime e infraestrutura ficam em filiauto/. Não importe settings.py, firebase_db.py ou executores legados; eles podem ler configuração/credenciais reais no import.
- Não leia/copie/imprima segredos de .env, credenciais/, perfis pessoais, chaves, backups ou banco legado. Nunca inclua esses caminhos no build. A allowlist .dockerignore é parte da segurança.
- Sem escrita em produção, envios, cobranças, contratações ou publicação real sem autorização específica. Não substitua/interrompa containers do Achadinhos JR (8768/8772). Filiauto usa 8769.
- Grupos convencionais WhatsApp continuam requisito comercial pendente de validação oficial. Não remova definitivamente nem descreva fluxo humano como automação.
- Use somente projetos demo-filiauto-development e demo-filiauto-staging. Produção falha fechado. Chaves de integrações devem ser exclusivamente de teste e autorizadas.
- Não crie um superadmin por nome/e-mail presumido. Bootstrap local é de uso único, email-bound e exige TOTP; apenas um UID pode ser proprietário. Nunca registre segredo TOTP, cookies, código de bootstrap ou links OOB nos relatórios.
- Não use subagentes sem instrução explícita do usuário ou orientação aplicável. Resolva detalhes técnicos reversíveis autonomamente.

## Arquitetura

- O Estúdio envia o mesmo contrato para prévia e exportação. `studio_art.py` compõe com Pillow e QR Code local. Prévia privada sem escrita, exportação pela fila com cotas e idempotência, paletas com revisão por operação e modelos pela biblioteca existente. Estilos novos ficam em `ArtConfig.studio`. Preserve o renderizador legado para estilos antigos, a URL original e a validação de mídia por operação.

- FastAPI/Pydantic em filiauto/server; React/TypeScript/Vite em filiauto/web. Uma origem pública via proxy do frontend. Nenhum serviço legado importado.
- config.py fixa perfis/origem; container usa DNS emulators e portas internas comuns, com projetos e volumes distintos. Não relaxe guardas para aceitar projeto ou host arbitrário.
- repository.py mantém identidade de operação, memberships e sessões opacas com hash. Cada requisição consulta Auth e verifica versão da senha, disabled e emailVerified. Cookie HttpOnly/SameSite Strict, Secure em HTTPS.
- platform.py concentra único proprietário, TOTP cifrado/replay/step-up, planos versionados, exceções com vigência, trials, cotas e convites vinculados a e-mail. Nenhum privilégio global implica membership de cliente.
- Papéis são owner/operator/reader; apenas owner convida e configura credenciais. Reativar membro também verifica limite ativo. Suspendido não acessa recursos; o administrador pode reativar.
- Toda operação revalida membership/status/papel/features. Queries root de jobs exigem tenant + ator. Files/media são privados e identificadores são validados. Transações revalidam pré-condições e cotas.
- operations.py: mídias privadas, snapshots de consulta, rascunhos, favoritos por membro e fila durável de arte. Retries em lote têm import_key. Origem Shopee exige snapshot correspondente; campos enviados pelo navegador não comprovam consulta.
- shopee.py é adaptador separado de endpoint fixo, assinatura, timeout e CDN restrita. Contrato simulado passou; autorização/capacidades reais ainda não foram ensaiadas. Não faça consulta real com credencial de produção.
- vault.py AES-GCM com contexto por tenant/provedor e chave no volume app-state. Sem readback de credenciais na API. Backup inclui chave, portanto é sensível.
- worker.py não envia nem cobra. Usa leases/fencing, snapshot da oferta e revalidação antes de publicar mídia; recupera trabalho abandonado e limpa registros transitórios expirados em lotes.
- art.py gera PNG sem IA generativa: produto inteiro proporcional, pixels preservados na foto, fundo harmonizado/estendido fora da foto, preço real informado e recorte branco opcional conservador. Revise visualmente bordas. Não invente descontos/condições.
- Dinheiro em centavos/Decimal no backend; valores em reais na UI. Erros em português sem ecoar payloads. Modelos rejeitam campos desconhecidos.
- Interface com tokens claro/escuro, Inter local licenciada, estados úteis, foco visível, alvos de toque e navegação mobile. Mostre apenas ações implementadas e respeite flags/papéis.

## Docker e desenvolvimento

Comando padrão: docker compose -f filiauto/compose.yaml up -d --build --wait.

Quatro serviços: frontend, backend, worker e emulators. maintenance só no profile tools. Os serviços NÃO compartilham namespace de rede: private é interna; ingress habilita loopback publicado; egress permite API externa autorizada. Não volte ao antigo esquema web + emulators. Use notificações de arquivo no frontend por padrão, com `FILIAUTO_VITE_POLL=1` como opção. O Firestore exporta a cada cinco minutos e no encerramento gracioso, aguardando uma exportação em curso. A manutenção usa intervalos maiores quando ociosa. Preserve o ciclo de publicação de dois segundos, os fences e a recuperação de tarefas expiradas.

Volumes sandbox-state e app-state pertencem ao projeto Compose. Snapshot Auth/Firestore a cada 30 s + shutdown; pode haver perda após último export em falha abrupta. Nunca use down -v/prune. Backup consistente para gravadores, exporta emuladores e inclui arquivos/chave; restore exige serviços parados e manifesto do mesmo ambiente. Procedimentos completos em filiauto/README.md.

Staging: docker compose -p filiauto-staging --env-file filiauto/docker/staging.env -f filiauto/compose.yaml up -d --build --wait. Porta 8770; volumes/redes/tags próprios. Pare staging quando não estiver em uso. Produção ainda bloqueada, não homologada na nuvem.

## Verificação e continuidade

- Execute dentro do Docker: exec -T backend python -m unittest discover -s tests -v; exec -T backend pip check; exec -T frontend npm run build, com o mesmo prefixo Compose.
- Execute também exec -T emulators node --test test-console-links.cjs test-state-health.cjs, dentro do Linux não root. O wrapper corrige apenas URLs OOB locais no console para a porta pública; nunca imprima logs de contas. tools/check_action_links.py comprova o link de uma fixture sem expor o conteúdo dos logs.
- Importações manuais podem trazer snapshot root-owned: não desabilite a guarda de gravação ou o healthcheck. Para corrigir, pare somente o ambiente afetado e use o comando de CHOWN do README, com capability explícita, apenas em seu volume /state. A exportação falhou silenciosamente para o operador em um ensaio antigo de staging; as novas guardas e o teste de stop/up dos dois tenants são obrigatórios após migração de dados.
- check_journey.py é automação visual complementar de teste; --environment staging --admin usa e desfaz somente um owner temporário se ainda não existir. Nunca aplique esse fixture contra conta real de Mendes. check_browser.py aponta para essa jornada atual.
- validate_legacy.py executa fontes/testes/regras copiados para temp sem .env em Firestore descartável, e node --check. Não execute testes legados apontando para configuração operacional.
- Teste acesso cruzado API/repositório/mídia/job, CSRF, replay MFA, sessão, suspensão, convites, concorrência, cotas, expiração, restart e restore. Não declare testes de webhooks/cache se esses módulos não existem.
- Capturas/backs/logs/builds/dependências são ignorados pelo Git. Fixtures de produto são públicas e têm atribuição em tests/fixtures/README.md; preços são ilustrativos.
- Atualize os quatro registros de execução a cada incremento: fase, entregas, pendências, arquivos, testes reais, problemas, próximos passos, bloqueios e decisões. Não marque F0 comercial, F1 em produção, F2 completa ou piloto concluídos sem evidência.
- CI novo usa Docker; não alegue execução remota sem observar o resultado. Não exponha segredos em diff, prints, comentários ou relatórios.

## Incremento F2 — tarefas de arte

artKeys por tenant guarda fingerprint de ator/oferta/conteúdo/formato/versão. Repetições pending/running/completed reutilizam job; cancelled/failed permitem nova tentativa. Cancelamento é transacional, revalida ator/tenant, invalida fence e não devolve cota. Worker verifica state e fence antes de commit e descarta saída nova se perdeu a disputa. Incremente a versão do fingerprint quando mudar o compositor. Pedido ampliado F2/F3 de 18/11 permanece em execução; não marcar concluído.

Leia também docs/PEDIDO_INCREMENTO_F2_F3.md: é o escopo ampliado aprovado, ainda pendente além do primeiro incremento de tarefas. Capturas de cancelamento foram geradas e a jornada passou; não reutilize isso como evidência de redesign/F3 concluídos.

## Incremento visual entregue em 18/11/2026

O recorte posterior do usuário autorizou apenas redesign e Estúdio nesta execução. Ambos foram implementados; F2/F3 integral não foi concluída. Não avançar para WhatsApp, automações ou envios sem respeitar o próximo escopo.

- presentation.py instala rotas de biblioteca/marca na aplicação. Marca fica em tenants/{tid}/settings/brand, escrita somente pelo owner; logomarca deve ser uma mídia privada do mesmo tenant. Novas ofertas herdam a identidade; existentes mantêm o snapshot. Não permitir que consulta Shopee descarte cores/logo.
- Biblioteca retorna páginas de 12 (máximo 48), mas ainda filtra/ordena a coleção no servidor. Não confundir paginação de resposta com índice de busca. Antes de escala comercial, implementar índice/agregações e medir custo. Teste atual: 1.001 fixtures, cinco itens na última página.
- art.py conserva validação/recorte/extensão e delega composição para art_v3.py. scene_envelope suaviza somente cenário externo; produto inteiro proporcional. Branco conectado às bordas não equivale a segmentação universal.
- art.RENDER_VERSION é a única versão canônica do fingerprint; aumente-a em qualquer mudança visual para impedir reuso de PNG antigo. Título, cores e logo também integram a assinatura. Worker carrega logo privado no snapshot de render sem persistir objeto PIL.
- Frontend usa presentation.tsx e visual.css para Library/BrandEditor, tokens e responsividade. Menu lateral recolhível usa preferência local. Mobile mostra quatro atalhos e diálogo nativo acessível para o restante. Campos seletivos devem ter nomes acessíveis explícitos.
- Preview/download de arte só aparecem se a assinatura dos campos/formato coincide com a solicitação concluída. Nunca mostrar PNG antigo como representação de preço/título novos.
- verification_id válido é preservado ao reeditar título/mensagem. Mudança em nome/preço/url/foto invalida a origem. Nenhum source do navegador substitui snapshot do servidor.
- tools/check_journey.py verifica seis telas/sete larguras/dois temas, biblioteca com 26 ofertas e cancelamento/regen, salvando capturas e metadados não secretos em test-output. tests/brand_recovery.py lê visual-state.json pelo stdin e comprova marca/logo/26 ofertas após stop/up, somente em development.
- Quinze exemplos (cinco produtos × três formatos) são gerados em Docker com render_examples.py. Não usar gerador externo para fingir saída do compositor. Preços demonstrativos identificados e créditos das fotos nas fixtures.
- No encerramento deste incremento, Filiauto tinha quatro serviços saudáveis; o legado foi observado Exited (1). Não afirmar saúde operacional do Achadinhos com base em testes isolados. Não reiniciar/alterar seu container como parte de uma tarefa Filiauto.

Conferência de retomada: o legado foi observado Exited (143); Exited (1) é a observação anterior, não presumir causa. O harness aguarda decode de fotos antes de screenshots e compara src/ID de arte antes/depois da edição. Ao iniciar geração, limpe a mídia anterior antes de atribuir assinatura nova. O lote herda a identidade salva; sua prova de payload usa respostas HTTP simuladas e não comprova Shopee.

## Nova continuidade F2/F3/F4

Leia docs/PEDIDO_CONTINUIDADE_F2_F3_F4.md, autorização vigente que amplia o antigo recorte visual. Siga A–I sequencialmente. O incremento A está em execução; não marcar concluído nem pular armazenamento/revalidação/testes. PROGRESSO contém checkpoint e próxima tarefa.

search_index.py é projeção privada SQLite/FTS5 em app-state; Firestore permanece canônico. Mutação + searchEvents devem compartilhar transação; não escrever ofertas/favoritos sem atualizar a projeção/outbox. Queries da biblioteca relêem apenas IDs paginados sob autorização, e não devem voltar a stream integral. Migração inicial usa cursor/lotes. Backend e worker exigem mesmo volume LOCAL. Backups exigem gravadores parados também por SQLite/WAL.

IA (ai.py) usa BYOK, endpoints/modelos allowlist, configurações desativadas inicialmente, cotas e reserva conservadora por tentativa; nunca usar saída textual como fonte de preço/condições. Testes de provedor devem ser MockTransport. Não executar chamadas pagas como validação automática. short_links.py só navega por redirects oficiais com IP público fixado e TLS do hostname, sem ler HTML, preservando link original.

No checkpoint atual: 38 testes da suíte intermediária passaram; cinco testes de IA foram executados separadamente. Build passou; aceitação visual/builder final ainda pendentes. As evidências antigas não comprovam B–I nem cinco famílias de arte.

## Continuidade A validada

51 testes Python e seis Node, build/browser e backup/restore passaram; ver PROGRESSO. Próximo passo B, autorizado pelo novo pedido F2/F3/F4. Não encerrar a continuidade em A nem afirmar que F2/F3/F4 inteiras estão concluídas.

Storage (storage.py) usa reservas por byte e estado reserved/active/deleting/deleted. Toda referência a mídia precisa revalidar o documento dentro da mesma transação; marca/oferta/job já fazem isso. Novos módulos devem registrar referências (subcoleção media/{id}/references ou proteção equivalente) antes de ligar GC. Limpeza pública exige owner, idade >24h e ausência de refs; descarte failed_write é caminho interno somente para arquivos reserved do próprio autor, inclusive após revogação. Não expor esse parâmetro na API.

Aprovação comercial usa expected_revision e snapshot do servidor; não sobrescrever edições concorrentes nem exibir metadados API antigos após alteração manual. Preserve o fluxo de adicionar foto a oferta manual sem uma confirmação redundante. recovery_probe agora verifica índice, favorito, cota e PNG para fixtures novas, mantendo as antigas.

## Continuidade A/B/C

A está validado tecnicamente em sandbox: biblioteca SQLite FTS5/outbox, links curtos seguros, IA BYOK opcional, revisão comercial, armazenamento/GC. B/C novos em server/scout.py e destinations.py: cache de catálogo por tenant e versão da credencial, reserva diária, ranking somente da página, aprovação idempotente e coleta opt-in sem envio. Destinos/nichos têm regras explicáveis, janelas IANA e capacidade separada de compatibilidade. SubID armazenado não significa aplicado. Cloud/grupos continuam sem envio real. Logo em destino cria media/{id}/references e permanece protegida por suas versões. Reinicie worker após alterações. Próxima etapa D somente sandbox/simulação; não marcar F2/F3/F4 integrais ou piloto aprovados. Veja registros mais recentes e PEDIDO_CONTINUIDADE_F2_F3_F4.md.

## Incremento D sandbox (19/11/2026)

server/distribution.py, private_bot.py e automations.py não têm transporte HTTP de envio. Somente simulation executa; estado simulated sempre inclui real_delivery=false. Cloud/grupos continuam bloqueados. Não transforme configurar credencial cifrada de teste em prova de conexão/eligibilidade. A única exceção CSRF é POST /api/v1/webhooks/simulation/{32 hex}, com HMAC obrigatório nos bytes originais; nunca amplie para outros endpoints.

Workflows duráveis e webhook sem sessão consultam Auth via Platform.actor_active fora das transações e continuam revalidando membership/papel/features dentro delas. Mantenha a guarda também antes do commit de resultados. Conta Auth desativada não pode processar tarefas; não autorizado na whitelist não recebe resposta nem cria conversa. Telefone fica cifrado; nunca registre texto/eventos/chaves nos logs.

Queue tem snapshot/revisão, pausa, validade padrão 24h, limites/intervalos, fence/lease, backoff somente para falha comprovada antes do transporte. unknown nunca repete, inclusive após tentativa de cancelamento. Arte usa queue_art com apresentação restrita a marca/cores/logo e guard; nunca substitua produto/preço por dados do navegador. Toda mídia referenciada em fila/bot/destino cria media/{id}/references na mesma transação e valida state=active para bloquear corrida com GC.

Uma única thread daemon no worker prepara automações; lease/fence e cursor com deslocamento por destino impedem sobreposição/pular destinos. Healthcheck do loop principal é 90 s. Pausa geral de distribuição não significa parar coleta independente ou atendimento privado; UI explica os controles separados. Para testes determinísticos, stop worker, execute suíte, start worker. Nunca deixe-o parado ao entregar.

83 testes Python e jornada visual A–D passaram. Backup/restauração de continuidade está sendo verificado; consulte o último PROGRESSO antes de afirmar resultado. E–I não iniciados neste checkpoint. Não reutilize 15 Vitrine PNG como evidência de cinco famílias. Pedido completo segue em execução.

## Calendário E

server/calendar.py combina distributionJobs (calendarAt, independente de dueAt) e calendarReminders com cursor/data, período <=43 dias, queries limitadas e autorização. Migração inicial é por lotes de 100 no worker; não retorne calendário histórico incompleto como completo. Lembrete assistido exige pessoa, não cria envio e completed_assisted nunca equivale a entrega. Reagendar queue muda fence e retorna review. Conflitos são planejamento, execução revalida reservas. UI identifica fuso do dispositivo e backend guarda instantes aware; destino aplica regras IANA. 87 testes e jornada E passaram. Próximo F ainda pendente; os registros finais dizem o estado atualizado.

## F validado / continuidade G

93 testes completos passaram (211,607 s), Chrome focado F passou e 75 PNGs families-v4 foram gerados pelo compositor real. Padrão Vitrine preservado byte a byte; previews usam config/conditions/headline/logo e renderVersion. Modelos privados em templates.py têm versões, CAS, arquivo, restauração, padrões de nicho/destino e condição comercial explicitamente confirmada. Cinco famílias não são segmentação universal: fundo branco conectado às bordas permanece conservador. tools/check_templates.py gera capturas próprias sem assumir conta administrativa.

G está em desenvolvimento em csv_data.py/imports.py/results.py e web/src/results.tsx. CSV bruto fica cifrado no app-state como {id}.csv.enc, contabilizado em Storage e com referência transacional. Não retornar esse arquivo por endpoint de mídia nem imprimir dados brutos. Storage aceita SOMENTE .png/.csv.enc e nomes temporários gerados. Importação usa status pending, lease/fence, lotes de 20, progresso e cancelamento transacionais. Não reprocessar linhas nem sobrescrever rascunhos já editados. Conversions usam pedido/item/linha, asOf posterior e situação financeira explícita; completed do pedido não confirma comissão. Métricas ausentes são null. SubID é igualdade exata dentro do tenant, ambiguidade não atribui. resultEvents participa da transação; Results projeta SQLite e recusa leitura durante reconstrução/outbox pendente. Arquivo/SQLite requerem mesmo volume backend-worker e backup com gravadores parados. Reconciliação API conversões bloqueada até contrato/conta autorizada; não alegar validação externa. Novas ofertas registram createdAt; antigas sem criação conhecida não devem ganhar data presumida. H/I não iniciados neste checkpoint.

G validado em sandbox: 100 testes completos + 11 focados + filtro financeiro, build/Chrome/stop-up e results_recovery aprovados. Consulte o fechamento G em PROGRESSO; próxima tarefa H. Backup/restore G ainda pertence à revisão I. Worker retomado, quatro serviços saudáveis. Não confundir CSV financeiro informado com confirmação por API.

H em desenvolvimento em notifications.py/support.py. Notificações são projeção de auditoria (frases/tipos fixos), não execução de workflow: cursor, lote 50, lease/fence e leitura por membro. Fonte registrada sob demanda; worker dorme 30 s por tenant atualizado, cinco minutos se inativo/flag desligada. Nenhum texto bruto/telefone/chave copiado. Suporte owner e admin com MFA nas rotas; admin não ganha membership/vault. Mensagens e status usam CAS/idempotência/páginas; proibir segredos comuns no texto não garante sanitização universal. Quatro testes específicos passaram; H visual/integrado/recovery pendentes. Worker deve ser retomado depois da regressão iniciada; consulte PROGRESSO.

## Fechamento local A–I — 19/11/2026

Leia o resumo atual no início de PROGRESSO/TESTES/PENDENCIAS: checkpoints anteriores foram preservados como histórico, não como pendências atuais. F/G/H funcionais em sandbox; I revisado localmente. 106 testes Python + seis Node + 18 legados isolados, builds, jornadas e restore integrado passaram. Não declarar F2/F3/F4 comerciais, piloto real ou produção completos. Grupos convencionais, Cloud, conversões API, credenciais de teste, preços/pagamentos e hospedagem definitiva continuam gates específicos.

Notificações: eventos produtores usam firestore.SERVER_TIMESTAMP; a query do cursor filtra somente EVENTS. Não reintroduzir relógio do produtor (perde eventos após cursor). Cinco testes H incluem produtor atrasado; geração no frontend impede GET antigo de desfazer marcar lida. Lidas são por membro, visibilidade owner/team. Suporte administrativo exige MFA também no serviço; não passar bool como bypass do parâmetro admin, use a sessão validada. Admin não obtém membership/vault. No harness, não capture corpo/tela em exceção que possa conter campos de acesso.

Worker: calendário pronto em cache, Results/Notifications reutilizados, coleta/notificações/preparação em cadência de 10 s, demais filas/projeções em loop de 2 s; uma única thread preparadora. Reinicie ao alterar código. Decoder art.product_image(stored=True) é SOMENTE para arquivo interno autorizado: até 64 MiB/16 MP para PNG normalizado; upload público mantém 5 MB. Isso corrige JPEG válido que expandia ao normalizar, sem alterar pixels ou versão visual.

CSV bruto fica cifrado, com bytes/ref em Storage e sem download público. Retry de upload pode reutilizar somente mídia csv_source já deleted e sem referências; imagens não reutilizam ID. Mutação do resultado e resultEvents permanecem na mesma transação. Dinheiro centavos, desconhecido null, CSV parcial, status financeiro separado, SubID exato exclusivo do tenant. Não marcar completed do pedido como comissão confirmada. Planos aceitam até 32 cotas allowlist; novos flags/cotas estão no painel administrativo.

Probes opcionais results_recovery e brand_recovery são read-only sobre fixtures explícitas. integrated_recovery mutate é exclusivamente para conta sintética CSV conferida, backup prévio e restauração imediata: nunca use sobre conta real. Backup testado incremento-fghi-20261119-restore, estado anterior preservado. Startup único e quatro serviços permanecem; development 8769, staging 8770 desligado ao entregar. Nenhuma alteração/ação no legado. CI remoto e capacidade comercial/VPS não comprovados.

Verificação final: I local concluído, incluindo administrador mobile claro/escuro, 75 PNGs com dimensões conferidas e galeria de 56 links. Probes de dois tenants e do estado restaurado passaram após o último stop/build/up. Development quatro healthy/worker ativo; staging desligado. Consumo pontual e limites constam em PROGRESSO. Não repetir toda a suíte sem mudança/falha nova que justifique; gates comerciais/externos continuam pendentes.
