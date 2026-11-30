> Registro histórico de planejamento ou referência. Para o estado atual, consulte [Checkpoint](CHECKPOINT_FILIAUTO.md) e o [README do Filiauto](../filiauto/README.md).

Continue o desenvolvimento do Filiauto na branch codex/filiauto.

Leia todos os documentos de referência, AGENTS.md, registros de progresso e pendências. Preserve toda a infraestrutura Docker implementada e o funcionamento independente do Achadinhos JR.

O incremento atual está aprovado para continuidade, mas a F2 ainda possui pendências.

## 1. Reformulação visual

A interface atual funciona, porém ainda parece básica para um SaaS comercial.

Quero uma evolução significativa do design, mantendo a identidade visual verde do Filiauto.

Melhore:

- Aproveitamento do espaço disponível.
- Hierarquia visual.
- Tipografia e tamanhos dos textos.
- Contraste entre superfícies.
- Menu lateral expansível e recolhível.
- Ícones e identidade da marca.
- Cards de indicadores.
- Navegação mobile.
- Microinterações e feedback visual.
- Skeletons e estados de carregamento.
- Estados vazios.
- Modais, notificações e formulários.
- Consistência entre os temas claro e escuro.

Evite grandes espaços vazios, excesso de bordas, fontes pequenas, interfaces monótonas e elementos excessivamente simples.

O resultado deve transmitir qualidade comercial.

## 2. Dashboard operacional

Transforme a visão geral em uma verdadeira central de operação.

Prepare indicadores para:

- Ofertas publicadas.
- Ofertas pendentes.
- Grupos ativos.
- Automações ativas.
- Vendas atribuídas.
- Comissões pendentes e confirmadas.
- Desempenho por período.
- Atividade recente.
- Status das integrações.
- Próximas publicações.
- Problemas que precisam de atenção.

Mostre métricas somente quando houver fontes reais. Em funcionalidades futuras, indique indisponibilidade em vez de inventar números.

Adicione uma ação rápida para colar um link da Shopee diretamente no dashboard.

## 3. Biblioteca de ofertas

A biblioteca atual está muito básica.

Implemente:

- Pesquisa por nome.
- Filtros por nicho, preço, status, favorito e data.
- Ordenação.
- Paginação.
- Visualização em cards e lista.
- Seleção múltipla.
- Ações em lote.
- Edição de ofertas.
- Duplicação de rascunhos.
- Arquivamento.
- Indicadores de origem e atualização dos preços.
- Nomes extensos truncados visualmente, com acesso ao nome completo.

A interface deve funcionar bem com uma oferta ou milhares de ofertas.

## 4. Finalização das pendências da F2

Implemente as melhorias independentes das validações externas:

- Resolução segura de links curtos autorizados da Shopee.
- Preservação dos links de afiliado originais.
- Paginação.
- Controle de armazenamento.
- Limpeza de mídias órfãs.
- Idempotência e cancelamento de geração de artes.
- Tratamento de ofertas indisponíveis.
- Revisão após alterações comerciais relevantes.
- Integração funcional com IA opcional por chave individual do cliente.
- Timeout, limites e fallback determinístico de geração de texto.

Valide o contrato e as capacidades da Shopee somente com credenciais de teste autorizadas. Se essas credenciais não estiverem disponíveis, mantenha a pendência explícita.

## 5. Garimpo inteligente

Preserve e evolua o garimpo existente do Achadinhos JR.

Implemente uma área específica para descoberta de ofertas com:

- Pesquisa por produtos e palavras-chave.
- Nichos predefinidos e personalizados.
- Comissão mínima em reais.
- Taxa de comissão mínima.
- Preço mínimo e máximo.
- Avaliação mínima.
- Quantidade de vendas.
- Desconto.
- Ordenação por popularidade, comissão, vendas ou relevância.
- Prévia dos produtos.
- Aprovação individual ou em lote.
- Histórico.
- Favoritos.
- Prevenção de duplicidade.
- Perfis de busca por grupo.
- Garimpo manual e automático quando autorizado e habilitado.

Não utilize dados inventados como resultados reais e respeite as capacidades autorizadas da API.

## 6. F3 — Grupos, nichos e automações

Desenvolva o núcleo de distribuição multicliente.

Cada cliente deve conseguir administrar vários destinos simultaneamente, com configurações independentes.

Cada grupo ou destino deverá possuir:

- Nome.
- Nichos associados.
- Status ativo ou pausado.
- Intervalo de publicação.
- Limite diário.
- Janelas de horário.
- Fuso horário.
- Filtros de produto.
- Comissão mínima.
- Template de mensagem.
- Template de arte.
- Identidade visual.
- Histórico.
- Configuração de automação.
- SubID e referência de atribuição.

Crie uma interface intuitiva para cadastrar destinos, editar regras e acompanhar sua operação.

Implemente um motor de distribuição que determine quais destinos são compatíveis com cada oferta.

## 7. WhatsApp

Desenvolva a camada modular de integração oficial e o gerenciamento independente por cliente.

Inclua a infraestrutura necessária para:

- Gerenciar conexões.
- Identificar capacidades disponíveis.
- Exibir status.
- Reconectar ou desconectar.
- Receber webhooks autenticados.
- Controlar permissões.
- Registrar falhas e confirmações.
- Isolar conexões, destinatários e credenciais.

A automação de grupos convencionais permanece um requisito comercial importante cuja viabilidade ainda está sendo avaliada.

Não remova definitivamente essa proposta, não implemente evasão de políticas e não apresente compartilhamento manual como automático.

Se a validação externa impedir envios reais, implemente e teste o restante da arquitetura utilizando adaptadores de teste claramente identificados.

## 8. Bot privado

Preserve a experiência do Achadinhos JR em um canal autorizado.

O usuário autorizado envia um link da Shopee e recebe opções:

1 — Gerar arte promocional.

2 — Gerar mensagem promocional.

O fluxo deverá funcionar também quando a escolha preceder o link.

Implemente whitelist individual por cliente, gestão de operadores autorizados, estado persistente da conversa, expiração, deduplicação e revalidação da autorização.

Cada cliente configura seu próprio acesso.

Os pedidos privados não devem publicar automaticamente para terceiros.

## 9. Filas e agendamento

Implemente uma estrutura persistente de distribuição por destino, respeitando:

- Isolamento multicliente.
- Prioridades.
- Agendamento.
- Limites do plano.
- Limites do grupo.
- Consentimento aplicável.
- Pausa e retomada.
- Cancelamento.
- Concorrência.
- Deduplicação.
- Recuperação após reinicializações.
- Controle de tentativas.
- Tratamento de falhas ambíguas.
- Revalidação de preço.
- Histórico e auditoria.

Crie um calendário funcional que diferencie publicações automáticas elegíveis de lembretes destinados a publicação assistida.

Não efetue publicações reais sem autorização.

## 10. Estúdio de Artes

Continue aprimorando o compositor Vitrine Moderna.

O cliente deve poder salvar sua identidade visual, com:

- Logomarca.
- Cores principais e secundárias.
- Nome da marca.
- Preferências de composição.
- Modelos padrão por grupo.

O preço promocional deve ser o destaque visual principal.

A imagem do produto precisa estar integrada ao cenário, sem aparência de uma fotografia simplesmente colada sobre um fundo.

Refine sombras, fundos, máscaras, posicionamento, margens, tipografia e tratamento de imagens complexas.

Preserve a fidelidade do produto.

Apresente exemplos reais do compositor em diferentes proporções.

As demais famílias de templates continuam obrigatórias na F4.

## 11. Docker

Mantenha a arquitetura existente com frontend, backend, worker e emulators.

Não adicione containers ou serviços desnecessários.

Toda nova funcionalidade precisa funcionar pelo Docker Compose atual.

Teste:

- Build.
- Inicialização.
- Healthchecks.
- Persistência.
- Reinicialização.
- Recuperação de tarefas.
- Consumo de RAM e CPU.
- Isolamento dos ambientes.

Não altere os containers do Achadinhos JR.

## 12. Critérios de entrega

Execute as etapas independentes em incrementos verificáveis. Não avance sobre portões externos que ainda não foram aprovados.

Execute todos os testes existentes e acrescente testes para os novos módulos.

Atualize:

- AGENTS.md
- PROGRESSO_FILIAUTO.md
- TESTES_FILIAUTO.md
- PENDENCIAS_FILIAUTO.md
- DECISOES_TECNICAS.md
- EVIDENCIAS_FILIAUTO.md

Entregue screenshots de todas as novas interfaces, desktop e mobile, nos dois temas.

Apresente evidências das artes geradas, testes de isolamento entre dois clientes, comportamento da fila, regras dos destinos e funcionalidades disponíveis.

Não realize cobranças, contratações, envios reais ou alterações em produção.

Não marque fases como integralmente concluídas quando existirem critérios de aceitação pendentes.

Implemente efetivamente as funcionalidades, corrigindo problemas encontrados e tomando decisões técnicas reversíveis de maneira autônoma.