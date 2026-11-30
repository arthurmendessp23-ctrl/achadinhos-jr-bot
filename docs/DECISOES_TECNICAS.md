## Controles simplificados e landing (20/11/2026)

O estado operacional por grupo é atualizado na mesma transação que os controles do agendador. O lote finito tem uma referência idempotente. A confirmação e a revisão evitam sobrescrita por outra aba. Trocas aguardam leases ativas, sem transferir ofertas nem apagar histórico. Guards em claim e IPC bloqueiam o fluxo pausado. Conflitos de dados antigos exigem escolha explícita do modo.

## Operação manual e garimpo automático separados (20/11/2026)

Fila unificada com workflow manual/automated e origem explícita manual_link/manual_scout/auto_scout. A ativação da fila manual não reinicia o agendamento do garimpo. Os fluxos compartilham a reserva de publicação por destino e produto. A remoção do grupo arquiva o grupo e interrompe os agendamentos sem apagar dados.

## Ofertas em duas abas e três modos por grupo (20/11/2026)

offer_mode distingue a interface nova de rotinas históricas. Em queue, o agendador existente revisa somente tarefas da fila já vinculadas ao grupo, respeitando revisão requerida, alterações da oferta, validade e autorização. A edição não remapeia o grupo das tarefas anteriores. A exclusão da leitura invalida o fence e oculta a entrada sem apagar publicação ou histórico. Garimpo manual e automático usam ScoutProfile, explain e ranking. Preparar uma tarefa e liberar o envio são operações independentes.

## Sessão, telas de referência e Shopee (20/11/2026)

Resultados usa endpoint privado somente leitura por operação. A credencial é revalidada após a consulta. CSV fica separado para evitar dupla contagem. Pedidos concluídos no conversionReport permanecem estimados.

## Transporte WhatsApp Web local com opt-in por grupo

O pedido posterior autoriza implementar e testar publicação automática local, retirando a alternativa Meta da UI. Mantidos registros/contratos antigos para compatibilidade, sem oferecer formulário Meta. Conexão não equivale a autorização de publicação: nova flag local_sending + consent inicia desligada, independentemente do plano ou do estado antigo da automação. Nenhum dado existente foi migrado para ativar envio.

Um único gateway permanece no worker, em thread própria de acompanhamento. Dispatch usa a fila/lease existente, reserva durável antes do IPC e repetição proibida em ambiguidade. sender.cjs valida sessão/revisão/grupo e envia texto ou PNG+caption. Não implementa joins, takeover, recepção de mensagens nem mecanismos contra detecção. sent não é ACK de entrega, logo real_delivery=false. Resultado financeiro não é deduzido de publicação.

Resolução Shopee continua sem HTML: GET de cabeçalhos de redirecionamento, hosts fixos, DNS público e TLS fixado. Isso atende encurtadores que não redirecionam HEAD. Planos e preços não foram alterados.

## WhatsApp Web local — decisão aprovada

Proprietário pediu explicitamente whatsapp-web.js, não Cloud obrigatória. Novo runtime local é opt-in development, Client/LocalAuth 1.34.8 + Chromium em Node filho do worker, sem socket/porta exposta/comando de envio. Perfis separados tenant/connection em volume exclusivo 0700, umask077; não reutilizar sessao-whatsapp do legado. LocalAuth guarda perfil/histórico sensível sem cifra integral de volume; QR/metadados no Firestore cifrados por tenant, PNG owner-only/TTL/no-store. Revisões invalidam eventos antigos; liderança por lease, ator/Auth/membership/owner revalidados. QR consentido é conexão não oficial; não implica autorização comercial do fornecedor. Chromium no-sandbox não é isolamento pronto para SaaS público. Grupos desse inventário persistem como whatsapp_group sem capacidade de envio, jamais simulation. Nova área Integrações supersede a antiga contagem de sete páginas. Cloud continua alternativa. Referências: https://docs.wwebjs.dev/LocalAuth.html e https://wwebjs.dev/guide/creating-your-bot/authentication.html .

## Reconstrução operacional — decisões atuais

Pedidos em PEDIDO_RECONSTRUCAO_OPERACIONAL.md prevalecem sobre prioridades históricas. linkIngestItems é fila durável com tenant/ator, chave idempotente, quota serializada por documento de controle, lease/fence e commit transacional em save_draft. O callback commit só escreve após todas as leituras; não deslocar para antes das leituras nem remover a revalidação. Origem comercial depende de snapshot do servidor, inclusive após mudar mensagem/nicho.

Demo funcional substitui o estado React descartável: namespace demoSessions, cookie HttpOnly/Strict próprio, arquivos separados, limites e expiração; usa promotional_message e art.render reais, sem tenant/credencial/pagamento/transporte. Não ampliar seu acesso para endpoints privados. Produção continua bloqueada. GET Meta é diagnóstico read-only com consentimento, retorno allowlist, CAS da conexão e quota; api_verified não concede envio. Atualizar conexão troca revisão/segredo, invalidando tarefas anteriores. Modes de grupo reutilizam os agendadores existentes, sem processo por cliente; collectOnRun=false impede busca nova ao publicar candidatos preparados. Pausa geral não é coleta nem liberação manual.

Histórico abaixo, incluindo demo apenas HTML e prioridade comercial antiga, está superado onde conflitar.

# Decisões técnicas do Filiauto

## F7 técnica — aquisição e experiências separadas

- Catálogo público é projeção allowlist de planos ativos selecionados, com cache limitado e invalidável; cadastro/checkout consultam fonte canônica. Configurações comerciais são administrativas com MFA e não ativam infraestrutura real.
- Novos registros entram em controle financeiro bloqueado até trial/pagamento/grant. Provisionamento idempotente conserva contas existentes. Auth órfão no primeiro login falha fechado; suporte de regularização não é benefício operacional pago. Convites preservam acesso ao tenant autorizado independentemente da operação pessoal.
- Entrada pública leve e aplicação lazy; site, aquisição/conta, painel operacional com áreas/abas e superadmin têm navegações distintas. Demo é HTML local fictício, sem uso do compositor privado ou dados de clientes. Indexação e lançamento seguem bloqueados; minutas jurídicas não constituem aprovação legal.

## F5/F6 — decisões novas

- Assinatura opt-in preserva contas existentes; preço/versão vêm do plano no servidor e benefícios pagos usam snapshot. Renovação confirmada por novo checkout, sem débito real. Troca imediata integral e próximo período explícitos; proporcional automático não foi presumido. Trial único por operação; exceção financeira com vigência não equivale a pagamento.
- PSP local mantém estado autoritativo, HMAC é apenas sinal, ledger usa versão e valores inteiros, cupons reservam uso em transação. Falha de lock recebe retry limitado com a mesma referência. Nenhum provedor externo foi escolhido.
- Migração recebe contrato saneado v1, nunca dump/credenciais do legado; recibos/hash/referências permitem reversão conservadora. Firestore é canônico e projeções usam outbox na mesma transação. Conexões/mídias não são portadas por caminho legado.
- Produção candidata usa frontend estático Caddy + API/worker com Firestore/Auth externos preparados; guard incondicional exige futura mudança homologada/autorizada. Tetos de recursos não comprovam capacidade. Backups cloud e recuperação conjunta ainda dependem de homologação, conforme filiauto/PRODUCTION.md.
- Metodologia vigente e resultados de execução estão em AGENTS/PROGRESSO; não gerar evidências visuais ou repetir suites/backups automaticamente.

## Estado confirmado — 19/11/2026

Decisões vigentes desta continuidade, além da arquitetura descrita em AGENTS.md:

- F: renderVersion canônica families-v4, cinco famílias/três formatos e modelos privados versionados; prévia/exportação idênticas e produto preservado. Recorte de branco conservador, sem dependência pesada de segmentação incompatível com runtime atual. Condições adicionais exigem conferência; ausência é omitida.
- G: arquivo CSV cifrado em app-state, byte quota/referência transacional; fonte sem download público. Lotes de 20, lease/fence, cancelamento e dedup; pedido/item/linha e asOf posterior, sem somar cegamente dados divergentes. Situação financeira independente do pedido e desconhecido null. Outbox+SQLite reconstruível para agregação/páginas; exportação fixa sem colunas pessoais e protegida contra fórmulas. API de conversões desativada até contrato real validado.
- H: notificações são projeção privada de eventos/auditoria, não execução de workflow. Fontes sob demanda, lotes de 50, cursor restrito a ações reconhecidas com firestore.SERVER_TIMESTAMP. Visibilidade owner/team e leitura individual. Geração de requisição evita GET antigo desfazer leitura visual. Chamados owner/admin com MFA também no serviço, CAS/idempotência/páginas e nenhum acesso ao vault por suporte.
- I: migração de calendário pronta fica em memória; Results/Notifications reutilizados; coleta/avisos/preparação em cadência de 10 s, demais filas em 2 s e uma thread preparadora. Não se afirma capacidade de VPS/carga comercial. Decoder público mantém 5 MB/16 MP; apenas arquivo interno autorizado admite PNG normalizado até 64 MiB/16 MP, preservando pixels.
- Quatro serviços e redes/volumes por ambiente permanecem. Sem Redis, segmentador pesado ou serviço adicional. Staging só durante ensaios. Backup exige parar gravadores por SQLite/WAL/arquivos; restauração testada preserva estado anterior e chave/dados privados.

106 testes e jornadas locais passaram; CI remoto, produção e integrações reais não foram declarados testados. Decisões comerciais, despesas, envios e migração real continuam dependentes de aprovação específica. Histórico detalhado das decisões abaixo.

## Histórico de planejamento e execução

Atualização em 18/11/2026. As decisões anteriores de isolamento, branch e preservação continuam; a execução Docker de dois serviços foi substituída neste incremento.

## DT-001 — Preservação

Branch codex/filiauto, criada anteriormente a partir de a8d2b3d. Há alterações locais anteriores no legado. Implementação nova em filiauto/, com CI próprio, sem importar módulos que leem .env de produção. O Achadinhos JR permanece no container operacional em 8768/8772. A baseline anterior comparou 100 arquivos; nesta continuidade não alteramos fontes/configuração operacional do legado e reexecutamos seus 18 testes em cópia isolada.

## DT-002 — Runtime e experiência

FastAPI/Pydantic, Firestore e Firebase Auth Emulator no backend; React/TypeScript/Vite no frontend. Python 3.14, Node 24 e JRE 21 nas imagens Linux. Dependências fixadas em requirements.lock/package-lock. Inter local licenciada, CSS semântico/tokens claro e escuro, formulários acessíveis e componentes de tarefa; sem biblioteca volumosa adicional neste conjunto de telas.

Identidade visual inicial: verde profundo, creme, tipografia editorial, ícones SVG e listas de operação. Fonte e assets locais, sem analytics ou fontes remotas. A tela distingue sandbox e recursos não ativados.

## DT-003 — Identidade e sessões

Somente projetos demo fixos. Perfis/origem são validados; produção e endpoints divergentes falham fechados. Não lê .env legado. Backend consulta REST Auth com timeout e trust_env=False; não aceita JWT arbitrário do cliente como sessão.

Sessão aleatória de quatro horas, somente hash persistido, cookie HttpOnly/SameSite Strict/Secure em HTTPS. Toda requisição consulta identidade, disabled, emailVerified e versão da senha. Logout global remove sessões; alteração de senha invalida versão. Revogar membro bloqueia apenas a operação correspondente. Mendes pode encerrar sessões globais dos membros de um cliente.

Rate limit persistente/transacional de 20 tentativas por origem/ação/minuto; MFA usa chave por UID. Worker limpa registros expirados em lotes limitados a cada minuto. Sem autenticação real em nuvem, e-mail real ou garantia de operação pública neste ambiente.

## DT-004 — Mendes e MFA de teste

Um único registro owner guarda UID explícito, segredo TOTP cifrado e contador consumido. Bootstrap exige acesso local ao container, código aleatório de uso único, email hash correspondente e validade de 15 minutos. Cadastro do autenticador exige código válido; enrolamento vence em dez minutos. Não inferimos privilégio por nome/e-mail, não distribuímos superadmin e não concedemos membership de cliente ao administrador global.

Ações administrativas exigem MFA recente por 15 minutos. Aceita um intervalo de relógio de tolerância, mas nunca reutiliza contador consumido. Chave TOTP usa AES-GCM; não aparece depois do cadastro. O bootstrap de teste foi ensaiado em namespace de controle isolado nos unitários e com owner temporário de staging removido no teste visual.

Não ativamos conta pessoal presumida de Mendes. A tela de ativação aparece somente para a sessão cujo e-mail corresponde ao bootstrap vigente; status é reconsultado ao abrir Segurança/Administração. Recuperação de MFA, rotação/KMS e provedor real são portões de produção.

## DT-005 — Tenants e políticas

Toda operação revalida associação ativa, status, papel e features; tenant_id enviado pelo cliente não prova acesso. Índices de descoberta não autorizam leitura. Proprietário convida/configura; operador prepara ofertas; leitor consulta e favorita. Convite é vinculado ao e-mail confirmado, tem hash de token, validade de três dias e consumo transacional. Convite não rebaixa proprietário.

Planos têm versões e benefícios/preços opcionais/features/limites/teste configuráveis no painel. Exceções individuais têm motivo e vigência e precedem o plano enquanto vigentes. Suspensão, papel, teste expirado e capacidade de integração não são superados por override. Edição com prazo vazio preserva vencimentos; zero retira prazo.

Cotas de rascunhos, membros ativos e artes/dia UTC são verificadas em transação, inclusive reativação. Padrões técnicos de sandbox não são preços/planos comerciais aprovados. Mudanças de features/limites do plano aplicam-se imediatamente aos vínculos; a tela informa impacto e preserva overrides. Billing e política de preço de assinatura vigente só existirão na fase comercial, após aprovação.

## DT-006 — Canal pendente, sem redução unilateral

O planejamento conserva as fontes oficiais Meta/provedores e suas lacunas. Não há nova prova de elegibilidade por conta, custo contratado ou autorização de grupos convencionais neste incremento. Não ativamos transporte, não importamos publicador legado e não substituímos requisito comercial por fluxo manual. Whitelist e atendimento privado permanecem em F3 conforme matriz.

## DT-007 — Quatro serviços e redes

Compose independente, projetos filiauto-development e filiauto-staging. frontend/backend/worker/emulators separados; backend e worker compartilham imagem, não namespace de rede. maintenance é profile tools e não fica residente. Sem Redis, broker extra ou container de IA.

private é rede interna para DNS e tráfego da aplicação; ingress habilita portas publicadas somente em 127.0.0.1; egress permite consulta autorizada. Backend e worker não publicam portas. Uma rede exclusivamente internal impedia publicação no Docker Desktop; adicionamos ingress e verificamos HTTP no Windows. Referência de comportamento de bridge e publicação: [Docker](https://docs.docker.com/engine/network/drivers/bridge/).

Usuários não root, cap_drop, no-new-privileges, init, restart e healthchecks. Frontend com polling de 1 s para bind mounts Windows e backend reload; worker requer restart. Tags por ambiente e volumes próprios evitam colisão com legado. Primeira instalação precisa de downloads públicos, mas não instala runtimes manualmente no host.

O Firebase CLI conhece a porta interna ao gerar links OOB. O wrapper traduz exclusivamente URLs locais de ação no console para FILIAUTO_PUBLIC_AUTH_PORT, informado pelo Compose. Não modifica a biblioteca, o token, o banco ou o endpoint interno. Chunks são reunidos por linha para não quebrar códigos. Três testes Node e consumo real de uma confirmação em cada ambiente passaram. Logs continuam sensíveis e nunca são anexados ao relatório. A API administrativa bruta do emulador mantém a URL interna; ferramentas de teste usam o host externo selecionado explicitamente.

## DT-008 — Persistência, backup e recuperação

sandbox-state recebe snapshot periódico de 30 s e export no encerramento; app-state guarda mídia/chave. Não prometemos durabilidade de banco real ou RPO zero de emulador. Native development/staging foram exportados antes de substituir seus processos, sem copiar produção.

Backup exige gravadores parados, export Auth/Firestore concluído e chave existente. Arquivo tar.gz inclui snapshot, mídia e chave e é sensível. Manifesto v1 vincula projeto/ambiente e bloqueia restauração cruzada; validação rejeita links/travessia e exige partes essenciais. Restore ocorre com serviços parados e conserva estado anterior com sufixo before-restore. Não remove volumes nem sobrescreve backup existente.

Ensaios reais: backup → mutação da fixture → stop → restore → up → verificação de conta, documento, arquivo e cifra. Também SIGKILL somente em emulador Filiauto após snapshot periódico → up → fixture recuperada. Recuperação do daemon/máquina e retenção externa não foram ensaiadas.

O restart adicional de staging detectou EACCES no snapshot importado como root: dados de fixtures posteriores não tinham sido exportados. Corrigimos somente o volume de staging com --user 0 --cap-add CHOWN, sem relaxar o usuário do runtime. Agora a inicialização valida gravação/metadata, e falhas periódicas geram marcador que torna o healthcheck unhealthy. Dois tenants e suas identidades/arquivos/cifras sobreviveram ao ensaio corrigido, mantendo contagem 2. Não se deve considerar healthcheck de porta, isoladamente, prova de persistência.

## DT-009 — Integrações sem produção

Credenciais cifradas AES-GCM, com contexto autenticado tenant/provedor; API retorna somente metadados. Chave é gerada atomicamente no volume e compartilhada apenas por backend/worker/maintenance. Contrato Shopee separado do legado, endpoint fixo, assinatura SHA256, timeout, URLs de produto restritas e imagens só em CDN autorizada com bloqueio de endereços locais/redirects.

A página [Open API Shopee](https://affiliate.shopee.com.br/open_api) requer aplicativo/autenticação e não permitiu comprovar schema/conta pelo acesso público. O adaptador reaproveita o contrato de consulta já existente no inventário de fontes, mas foi reconstruído sem configuração global. Testes usam MockTransport e não comprovam autorização real. Essa prova é pendência explícita. Chave de IA pode ser guardada, mas não é utilizada e não há custo de inferência.

Origem Shopee só é atribuída a rascunho que corresponde a snapshot do servidor; não confiamos no source enviado pelo cliente. Falta de credencial não cria produto fictício. Links curtos ainda precisam ser abertos pelo usuário para obter URL completa.

## DT-010 — Ofertas, storage e jobs

Imagens normalizadas PNG, EXIF aplicado, limite 5 MB/16 MP e formatos restritos. Paths gerados pelo servidor, tenant segregado e download autenticado. Rascunhos, consultas e histórico são por tenant; favoritos por membro. Retry de lote tem chave determinística por link dentro do tenant. Preços em centavos/Decimal; mensagens não inventam condições.

Fila Firestore é suficiente para o piloto econômico. Job mantém snapshot da oferta, ator e tenant; lease/fence previnem commit de worker antigo. Worker revalida acesso antes de renderizar e antes de concluir. Resultados são mídias privadas; acesso ao job exige tenant e ator. Não existe caminho para pagamento/publicação. Cache distribuído e webhooks não existem ainda.

## DT-011 — Vitrine Moderna

Pillow e fontes locais, composição proporcional determinística nos formatos 1080×1080, 1080×1350 e 1080×1920. Foto inteira preservada; cena externa harmonizada com cores/continuação desfocada e restauração dos pixels da foto no centro. Com transparência, fundo neutro e sombra de contato suave. Recorte opcional apenas de branco conectado às bordas, com original mantido; não é segmentação universal. É necessário revisar imagens claras/translúcidas.

Revisão v3 neste incremento: preço em bloco de alto contraste, com posição específica por formato e orientação, título curto editável, marca/logomarca e duas cores. Sem preço anterior, desconto, cupom ou frete inventado. Quinze peças de prova identificam demonstração/preço ilustrativo. Brand kit básico entregue; as outras quatro famílias e preferências avançadas seguem no roadmap.

## DT-012 — Produção e evidências

Empacotamento Linux portável para futura VPS, sem contratação. Production falha fechado até provedor real de identidade/banco, MFA homologado, HTTPS, gestão de chaves, observabilidade, retenção e autorização. Não publicar emuladores.

CI foi adaptado para Docker, mas não rodou remotamente. Testes locais, navegação, backup e arte têm evidências em TESTES_FILIAUTO.md e EVIDENCIAS_FILIAUTO.md. Não confundir dois tenants de laboratório com piloto real de F6.

## DT-013 — Idempotência e cancelamento de arte

Fingerprint canônico inclui ator, oferta, conteúdo, imagem, identidade, formato e versão do renderer, com índice no tenant. Transação retorna job equivalente antes de reservar cota. Falha/cancelamento permite job novo. Cota não é reembolsada ao cancelar (proteção de recursos já iniciados). Cancelar exige mesma operação/ator e papel de escrita; não exige feature ainda ativa. Completed não se transforma em cancelled. Fence e state são conferidos no commit; arquivo recém-gerado é removido quando commit perde a disputa. Sem interrupção forçada do processo Python.

## DT-014 — Identidade e biblioteca por cliente

Marca em subcoleção settings do tenant, schema estrito Brand, leitura com membership/feature e escrita owner-only. Logo passa pela mesma ACL de mídia privada e não aceita URL externa arbitrária. Upload normalizado pelo serviço existente. Novos rascunhos herdam a marca; editar a identidade não altera retroativamente artes/ofertas salvas.

GET library exige contexto de ofertas, normaliza pesquisa NFKD/casefold e combina filtros de nicho/preço/origem/status atual/data/favorito. Favoritos são do membro, não globais do tenant. Ordenação tem desempate por ID; resposta limita 48 e UI usa 12. Contagens não dependem do antigo limite de 100 ofertas.

Decisão de sandbox: varredura server-side mantém busca combinada correta e browser limitado, sem acrescentar serviços. Custo cresce com coleção; índice/agregações são requisito antes de escala comercial. Teste com 1.001 registros não comprova capacidade de produção. Status disponíveis refletem apenas rascunhos existentes; arquivo/seleção em lote não foram fingidos na UI.

## DT-015 — Composição v3 e experiência

Compositor determinístico em art_v3, sem IA generativa. Produto contido inteiro; cortes somente de margens transparentes do recorte opcional. Fundo adaptável: degradê/luz/sombra para transparência; branco contínuo se necessário; bordas de cena estendidas/desfocadas com queda contínua fora da fotografia. Não inventa textura/partes do produto nem condições comerciais.

Quadrado usa produto à direita e preço à esquerda para retratos; para fotos horizontais amplia a região central e leva preço à direita. Vertical posiciona preço lateral após produto; story prioriza preço acima da fotografia. Nome completo permanece no cadastro; headline limitado e editável é usado na peça. Fontes locais, redução de fonte/reticências controladas para títulos extensos, contraste conforme tom e contenção da logomarca em suporte claro.

RENDER_VERSION centralizada em art.py, v3.3. Identidade/título integram fingerprint com tenant/ator/oferta/formato/foto. Revalidação e cancelamento existentes continuam. UI invalida preview/download quando conteúdo muda, evitando divulgar preço novo com PNG antigo.

Design usa CSS semântico e componentes React existentes, sem adicionar runtime/UI kit. Verde profundo + verde claro, superfícies minerais, tipografia Inter local, lateral recolhível, largura fluida, carregamento/estados vazios. Cabeçalho mobile compacto e navegação de quatro itens; diálogo nativo para foco, Escape e modalidades. Métricas futuras aparecem indisponíveis.

A revisão de origem preserva verification_id em edições não comerciais; alterações de preço ainda invalidam selo Shopee. Comprovada por regressão com snapshot sintético, sem inferir autorização externa.

## DT-016 — Limite da observação operacional

Comandos deste incremento foram restritos ao projeto Compose filiauto-development e ao emulador descartável dos testes. Staging não foi iniciado; fontes/containers do Achadinhos JR não foram alterados. Na inspeção final, achadinhos-jr-bot-1 estava Exited (1), com reinícios registrados. Não foi diagnosticada a causa nem executada recuperação operacional no escopo Filiauto. Distinguir teste de código legado aprovado de disponibilidade do processo real.

Complemento da conferência: após a interrupção, o legado foi observado Exited (143); o Exited (1) acima é o registro inicial. Mantida a fronteira de não intervenção. Identidade de novas ofertas se aplica também ao payload do lote, com teste HTTP simulado identificado; consulta externa continua não homologada. A UI limpa a mídia antiga no início da regeneração para impedir sua exibição transitória com a assinatura nova.

## DT-017 — Busca reconstruível econômica

SQLite FTS5 (trigram) do runtime Python, em app-state, é uma projeção privada, não fonte autoritativa. Evita instalar serviço adicional e varrer ofertas Firestore a cada filtro/página. IDs de uma página são relidos no Firestore após membership, papel, status e feature. Parâmetros SQL são vinculados, ordenações têm allowlist e toda consulta inclui tenant. Favoritos são por usuário. Termos de um/dois caracteres usam busca local; não geram scan de Firestore.

Mutação canônica e searchEvents são persistidos na mesma transação. Tentativa imediata de projeção melhora leitura após escrita; falha deixa outbox para o worker, e a biblioteca indica atualização em vez de declarar totais completos. Migração inicial por tenant em lotes de 100 com cursor persistido; não é consulta rotineira. O índice pode ser reconstruído da fonte. Backup existente inclui app-state e exige gravadores parados, inclusive SQLite/WAL. Backend e worker precisam do MESMO volume local; escalar para múltiplos hosts exige outro desenho de busca, não montar SQLite sobre NFS. Produção continua bloqueada.

Fonte técnica: https://www.sqlite.org/fts5.html. O ensaio local pós-migração com 1.001 ofertas não é benchmark de produção nem orçamento Firestore.

## DT-018 — IA delimitada e sem fatos comerciais gerados

Adaptadores HTTP fixos sem SDK adicional: OpenAI Responses e Gemini Interactions. Credenciais cifradas por tenant/provedor, sem readback. Modelos escolhidos por allowlist; habilitação requer consentimento no painel, desativada inicialmente. Configuração por cliente e tetos administrativos. Teste consulta metadados do modelo; não afirma que geração foi validada.

IA recebe só o nome e tom, responde schema de headline/categoria/nicho. Validador restringe palavras da chamada às do produto e conectivos neutros, recusando números e condições promocionais. Preço/link permanecem estruturados, gerados deterministicamente. Classificação e nicho são sugestões revisáveis. Reserva conservadora de tokens separada do consumo reportado; ausente não vira total conhecido. Timeout ambíguo não repete geração; 429 permite uma retentativa com backoff limitado e nova reserva. Cache usa tenant, conteúdo, modelo, tom e versão da credencial.

Referências consultadas: https://developers.openai.com/api/reference/resources/responses/methods/create ; https://developers.openai.com/api/docs/models/gpt-4.1-mini ; https://aistudio.google.com/api-reference/interactions-api/create-interaction ; https://aistudio.google.com/docs/structured-output . Contratos locais simulados não provam habilitação da conta, tarifas ou compatibilidade comercial ao vivo.

## DT-019 — Revisão comercial e armazenamento

Preço/link alterados exigem revisão; mudanças de nome/imagem em oferta verificada também. A API não retornar produto não equivale a estoque zerado. Consulta é feita fora da transação; o registro e a aprovação comparam updatedAt para não sobrescrever edição concorrente. Aprovação vale por 15 minutos, regenera copy e elimina título que contenha o preço antigo. A confirmação manual é explícita, remove origem/verificação API e permanece auditada. Novas artes são bloqueadas enquanto houver revisão. Não recriamos uma conta Shopee fictícia para contornar ausência de credencial.

Storage conta bytes usados/reservados em transação, incluindo temporário de upload e render; padrão técnico 250 MiB, alterável pelo painel de Mendes via storage_mb. Inventário inicial limitado ao diretório privado do cliente; não roda scan do banco em cada consulta. Limpeza só por proprietário, em páginas de até 20 candidatos, idade mínima de 24 horas e rechecagem transacional de referências. Marca/oferta/job revalidam estado da mídia antes de criar referência. Tombstone deleting impede novas referências; arquivo único gerado é removido, sem recursão, depois quota é liberada uma vez. Arquivos/versões e imagens de consultas ainda referenciados não são removidos, inclusive em ofertas arquivadas. A verificação conservadora de versões sem tenantId nunca devolve metadados de outro cliente.

O worker pode descartar sua própria saída ainda reserved mesmo após revogação do usuário; esse caminho é interno, valida autor/estado e não é parâmetro exposto na API. Qualquer módulo futuro que use arquivos (templates, CSV, suporte) deve registrar referências e integrar a proteção/contagem antes de liberar limpeza. Retenção completa de histórico comercial ainda não foi definida; não remover versões para liberar espaço silenciosamente.

## DT020 — Garimpo e destinos explicáveis (B/C, 19/11/2026)

Reaproveitados sem importação os conceitos de filtros/ranking/paginação do catálogo legado. productOfferV2 usa keyword/page/limit 20 e apenas sortType=2 já presente no legado; classificação é local à página. Contrato externo ainda não validado; nenhum sortType adicional presumido. Cache por tenant/versão cifrada da credencial, single-flight 45 s e TTL 15 min. Orçamento por tentativa transacional; credencial/perfil revalidados após I/O. Candidatos e histórico usam cursores e dedup; aprovação consulta novamente e não sobrescreve rascunhos idempotentes.

Destinos têm regras comerciais, fonte, palavras, nichos ativos, fuso IANA, janelas que cruzam meia-noite e cota/intervalo. Regras de conteúdo, horário e transporte retornam explicações separadas. SubID ainda não é aplicado. Logo em identidade/versionamento cria referência privada protegida contra GC. A base é sandbox single-host; índices compostos para Firestore remoto e validação de custos fazem parte da futura homologação, sem declarar produção pronta.

## DT021 — D simulado, sem transporte real (19/11/2026)

Fila root distributionJobs sempre valida tenant+ator e usa snapshots, fence/lease, cota antes do transporte, assinatura da oferta/destino, revisão quando mudam e estado unknown sem repetição. Simulador determinístico não faz HTTP e grava real_delivery=false. Cancelamento não devolve cota; resultado incerto não pode ser limpo por cancelar/reaprovar. Somente simulation executa; manual é humano e Cloud/grupos ficam bloqueados. Consulta Shopee vencida após 15 min exige revisão/reconsulta pelo editor.

Bot privado usa conexões e whitelist por cliente, telefone cifrado com contexto, identidade normalizada e hash, conversas com TTL, idempotência por conexão/evento e pedidos duráveis com autorização revalidada. Webhook sandbox usa HMAC-SHA256 no corpo original; exceção Origin apenas no POST /api/v1/webhooks/simulation/{32 hex}. Não equivale à validação de callback Meta. Referência primária do esquema de assinatura: https://whatsapp.github.io/WhatsApp-Nodejs-SDK/api-reference/webhooks/start/ . Credenciais Cloud exclusivamente declaradas de teste podem ser guardadas, sem readback, conexão externa ou envio. Não há habilitação comercial implícita.

Automações opt-in são preparadores da fila simulada, com limites, revisão final e cursor que retoma dentro de múltiplos destinos. Uma única thread daemon no worker evita bloquear a fila enquanto consulta/prepara, sem criar serviço. Lease/fence/revisão são rechecados em cada commit; reinício pode repetir preparação idempotente, nunca envio real. O healthcheck passa a 90 s para a sequência limitada de I/O do loop principal. Pausa geral é de automações de distribuição; coleta de garimpo e pedidos privados possuem controles próprios e isso aparece na UI.

## DT022 — Calendário E

CalendarAt preserva o horário planejado; dueAt pode ser adiado pelo executor. Migração histórica única em lotes de 100, marcador global pronto, sem scans por requisição. Duas queries indexáveis limitadas por período/tenant/filtros, mescladas com cursor (data/id), sem dependência de serviço adicional. Período máximo 43 dias e página máxima 50. Detalhes avaliam regra atual e snapshot anterior, vizinhos limitados e count por dia. Fonte assistida é independente da fila; conclusão humana nunca é entrega confirmada. Reagendamento muda fence e exige revisão da fila. Horários da interface usam fuso identificado do dispositivo; instantes seguem com offset, regras do destino usam IANA. Horário local inexistente por DST é recusado pelo formulário.

## DT023 — Compositor e modelos F (em validação)

ArtConfig validado limita escala e deslocamento à área segura e usa posições de preço que recompõem o layout. Vitrine padrão delega ao art_v3 sem mudança de pixels/PNG (teste de igualdade aprovado). Outras famílias determinísticas estão em art_families.py. O cenário opaco usa campo fotográfico elíptico suavizado fora da foto; não altera pixels dentro da fotografia inteira proporcional. Não usar fade retangular/bevel nem recortar produto para encaixar.

RENDER_VERSION canônico foi incrementado até families-v4 após inspeção; jobs novos gravam renderVersion e worker recusa incompatibilidade. Marca/config/condições entram na assinatura. Modelos por cliente têm versões/CAS, restauração cria versão nova, soft archive e referências privadas de logo, com revalidação de mídia na transação. Preview PNG usa o mesmo renderer/worker/export e não altera o produto de origem. Fonte de preço/link continua canonical e templates não ganham autoridade para alterar dados comerciais.

Preço anterior e cupom são opcionais, exigem confirmação expressa do cliente e não recebem selo da API. Campos opcionais ausentes removem a linha da mensagem; preço atual/link são preservados, expansão acima de 3.000 caracteres é recusada em vez de truncar o afiliado. Nicho/destino podem selecionar defaults; defaults do nicho são aplicados explicitamente no editor e destino captura configuração na fila, preservando snapshots existentes.

RemBG foi avaliado pela documentação primária https://github.com/danielgatis/rembg (MIT do pacote, runtime/ONNX e Python documentado <3.14). Não foi instalado nem ensaiado no runtime 3.14; não alegar economia, qualidade de segmentação, compatibilidade ou licença dos pesos sem medições/análise próprias. Continua o recorte branco conservador opcional e fallback, sem serviço extra/IA generativa.

## DT-024 — Importações e resultados privados (G em desenvolvimento)

Dois fluxos CSV, sem configuração herdada do legado. Reaproveitada apenas a ideia de valores Decimal e consulta de conversões; filtro Mendes/global e conversão inválida para zero foram descartados. Não importar módulos legados. O contrato conversionReport ainda exige teste autorizado, portanto reconciliação externa está desativada com diagnóstico explícito. CSV não é consulta API e não ganha verification_id.

Fonte cifrada por tenant/arquivo em assets, reserva por bytes e referência na mesma transação de ativação. Arquivos têm limite 5 MiB, até 50.000 linhas técnicas e cotas configuráveis (padrão 5.000 linhas, 100 arquivos retidos). São limites técnicos, não planos comerciais. ImportJobs processa 20 linhas por reserva com fencing e valida Auth/membership/plano; cancelamento preserva os commits anteriores. Chave natural pedido/item/linha, histórico por versão, asOf posterior evita rollback. Divergência do mesmo identificador dentro do arquivo exige correção, não soma cega. Situação financeira independente do pedido; ausência de valores é null. SubID exato e exclusivo no cadastro deste tenant, sem afirmar aplicação automática no link.

Results usa SQLite reconstruível no volume comum, outbox transacional e migração por 100. Agregação e páginas não varrem coleções Firestore. Exportação tem campos fixos sem PII, até 10.000 registros e neutraliza fórmulas. Backups existentes incluem diretório e chave/SQLite; recuperação G ainda precisa de ensaio próprio antes de afirmar resultado. Novas ofertas ganham criação confiável; histórico antigo permanece sem data presumida. Nenhuma dependência ou container novo.

## H em desenvolvimento — 19/11/2026

Novos server/notifications.py, support.py, tests/test_support.py e web/src/support.tsx, com rotas/nav/admin, modelos/flags/cotas e hooks de eventos. Quatro testes H passaram em 6,437 s: ACL entre tenants/papéis, leitura individual/dedup/páginas, proteção de texto com padrões de credenciais, cotas, idempotência/CAS e resposta administrativa exigindo MFA sem conceder membership ou acesso ao vault de outro cliente. Build inicial H passou (381,30 kB / 109,61 gzip). Esses resultados são parciais; aceitação visual, suíte final e persistência H ainda pendentes.

Notificações são projeção privada de auditoria com cursor por at/docId, lotes de 50, lease/fence e registro de fontes sob demanda. Worker processa um tenant por turno e aguarda 30 s quando alcança o presente; clientes inativos/feature desabilitada aguardam cinco minutos. Não copia texto/eventos privados ou credenciais para a notificação, somente tipos/frases fixas e recurso. Lidas ficam por membro; filtros/páginas limitados. Limites de armazenamento/artes/fila geram avisos deduplicados ao consultar a central; IA tem evento específico. Tarefa simulated nunca é entrega. Falhas/revisões/artes/imports/conexões e respostas de suporte são derivadas de commits de auditoria.

Chamados persistentes por cliente, até 200 revisões, mensagens paginadas, CAS e chave idempotente, proprietário abre/responde/encerra/reabre. FAQ disponível para equipe; diagnóstico só mostra configuração/status salvo, sem alegar nova chamada de teste. Superadmin responde pela rota administrativa com MFA, sem ler credenciais; pode registrar aviso interno dirigido. Nenhum e-mail, WhatsApp ou envio externo. Texto é escapado no React; detector recusa padrões comuns de segredo, não promete identificar qualquer dado sensível. Suporte não deve servir para transmitir chaves.

Próxima tarefa concreta: executar o lote de regressão H iniciado, corrigir falhas, reiniciar worker, ensaiar navegador ajuda/chamado/notificação/links, gerar capturas desktop/mobile e testar persistência. Depois revisão I com backup/restore atualizado e legado isolado. Worker parado neste checkpoint para testes; retomar ao concluir. Não marcar H ou F2/F3/F4 completas ainda.

## H validado tecnicamente / I em execução — 19/11/2026

Suíte completa H: 104 testes aprovados em 320,487 s. Lote de regressão H/IA/templates/fila: 22 testes em 67,164 s, sem chamada paga. Build 382,19 kB JS / 109,94 gzip; pip check e seis testes Node passaram. Jornada Chrome em staging passou: FAQ, chamado de cliente, resposta de proprietário temporário com MFA, proibição de ler integrações desse cliente, aviso interno, leitura individual e link direto ao chamado. O seletor de cliente inicialmente tinha nome acessível ambíguo; foi corrigido com aria-label e o ensaio completo passou. Proprietário temporário removido/revogado somente se UID era o criado pela fixture; não tocou conta administrativa de development. Staging foi desligado após o ensaio.

18 testes atuais do Achadinhos JR passaram em 19,269 s e sintaxe JS/CJS passou, usando validate_legacy.py, cópia temporária de fontes/testes/regras e emulador descartável. Nenhum .env ou credencial foi copiado e o container operacional não foi modificado/reiniciado. Isso não comprova saúde operacional ou entrega real do legado.

I: backup consistente incremento-fghi-20261119-restore foi criado com gravadores parados; fixture conhecida de CSV foi ampliada com template/identidade, arte e chamado. tests.integrated_recovery mutate alterou somente essa fixture (modelo, chamado, leitura, PNG/fonte cifrada e comissão/projeção). Restore terminou; build/up e verificação após restauração estão em andamento. Não declarar recovery integrado aprovado antes de verify.

Melhorias I em validação: worker mantém migração de calendário pronta em memória, reutiliza Results/Notifications e consulta coleta/notificações/preparadores a cada 10 s, preservando uma única thread de automação. Arte/importação/fila/bot/projeções seguem loop de 2 s. Não é benchmark de carga ou capacidade VPS. Decoder interno agora aceita PNG normalizado até 64 MiB/16 MP, mantendo upload público em 5 MB: um JPEG válido podia expandir e ser recusado pelo próprio worker. Novo teste de regressão test_images.py ainda precisa passar. Compositor/pixels/preços não mudaram, portanto renderVersion visual permanece families-v4.

Capturas H: support-admin-light/dark.png, support-desktop/mobile-light/dark.png, notifications-desktop/mobile-light/dark.png. Novos arquivos I: tests/integrated_recovery.py, test_images.py; worker.py/art.py/operations.py; guarda do harness não captura tela/corpo quando bootstrap está visível. Próxima tarefa: observar up/verify, suíte final, jornadas/capturas atualizadas após recuperação, consumo pontual e fechamento dos registros/README. Não marcar piloto, F2/F3/F4 comerciais ou integrações reais concluídos.

### I — conferência do cursor e da leitura

Jornada ampla A–F passou após recuperação e com worker otimizado, incluindo biblioteca, cancelamento/regeração, calendário e modelos. A mensagem antiga do harness ainda dizia nove telas; o resultado só comprova as etapas/arquivos efetivamente executados, não essa contagem. Novo ensaio H passou em staging com leitura confirmada na API e depois de cada mudança de tema/largura; capturas foram renovadas. Corrigida corrida entre uma resposta GET antiga e marcar lida (geração de requisição invalida resposta ultrapassada), além de referência local indevida que o ensaio adicional encontrou na lista de chamados. Build passou (382,39 kB / 109,98 gzip) antes do novo ensaio H. Staging novamente desligado.

Auditorias que produzem notificações agora usam firestore.SERVER_TIMESTAMP; a projeção filtra somente ações reconhecidas, evitando avançar pelo relógio de evento irrelevante. Cinco testes H passaram em 6,861 s, incluindo relógio atrasado do produtor após cursor confirmado. A suíte ampliada de 106 está em execução; aguardar resultado. Parser CSV também passou teste focado de URL malformada com erro fixo sem ecoar a porta (0,008 s). Nenhuma chamada externa, envio ou cobrança foi usada.

O backup/restauração integrado foi aprovado: verify comprovou retorno da identidade/versão, PNG e CSV cifrado por hash/decriptação, chamado/mensagem, leitura individual e comissão/projeção após mutação explícita da fixture. results_recovery original também passou. Build/up development dos quatro serviços passou; o worker voltou a ser pausado somente para a nova suíte. Retomá-lo ao terminar. Próximas tarefas finais: observar 106 testes, retomar worker, renovar G e verificar consumo/healthchecks, atualizar o resumo dos registros e galerias. Bloqueios externos/comerciais permanecem específicos, sem marcar piloto ou F2/F3/F4 totais completos.



## Fechamento do incremento local — 19/11/2026

Revisão I concluída no recorte técnico autorizado: suíte de 106 testes backend, teste focado de parser, seis Node, dependências/build, jornada A–F, CSV G, suporte/notificações H e restauração integrada passaram. Atendimento administrativo também foi capturado/testado em mobile claro/escuro, sem overflow horizontal. A galeria atual no início de EVIDENCIAS tem 56 links locais conferidos, 75 artes com dimensões validadas e cinco folhas de contato. Os demais requisitos comerciais/externos continuam no resumo atual, sem F5 ou produção.

Último stop/build/up passou. Após ele, results_recovery confirmou um cliente com dois rascunhos, duas fontes cifradas e duas conversões; brand_recovery confirmou outro com 27 ofertas, marca e PNG de logo; integrated_recovery verify confirmou o estado F/G/H restaurado. Os três probes foram somente leitura nessa verificação final. Quatro serviços development saudáveis, worker ativo; staging novamente desligado após o ensaio final. Nenhuma intervenção no legado.

Consumo pontual após encerrar probes/jornadas: backend 103,1 MiB / 4,55% CPU; frontend 85,93 MiB / 0,69%; worker 61,88 MiB / 6,12%; emulators 1,41 GiB / 14,73%. Loops/fixtures/exportação periódica continuavam ativos. A amostra anterior durante recuperação/probes teve backend 196,16% e emulador 86,26% CPU. Não é média de repouso, carga sustentada nem dimensionamento/custo de VPS. Não apagamos fixtures ou backups para produzir números menores e não adicionamos serviços/dependências pesadas.

Arquivos de implementação deste fechamento: filiauto/server/{art,art_families,templates,csv_data,imports,results,notifications,support,models,platform,operations,destinations,distribution,private_bot,ai,worker,app,storage}.py; filiauto/web/src/{templates,results,support,main,admin,operational,presentation,api,destinations,distribution}.tsx/ts conforme extensão existente e visual.css; testes de templates/imports/support/images e probes results_recovery/integrated_recovery; ferramentas check_templates/check_results/check_support/check_journey/render_families; README, AGENTS e registros docs. Alterações antigas do usuário/legado permanecem separadas, sem commit indiscriminado.

Próximos passos: validação externa autorizada de contratos/contas de teste, gates oficiais WhatsApp/grupos, definição de conta pessoal administrativa, condições comerciais/infraestrutura e planejamento do piloto real. A implementação independente desta autorização não precisa de decisão sobre preços ou provedor de pagamento para ser experimentada localmente. Consulte README para um único comando Docker Compose e testes/backup/recuperação. Não há alegação de CI remoto, entrega real, homologação em nuvem ou piloto concluído.
