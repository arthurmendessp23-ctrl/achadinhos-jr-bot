> Registro histórico de planejamento ou referência. Para o estado atual, consulte [Checkpoint](CHECKPOINT_FILIAUTO.md) e o [README do Filiauto](../filiauto/README.md).

# Continuidade do Filiauto — F2, F3 e F4

Continue o desenvolvimento na branch codex/filiauto.

Leia AGENTS.md e os documentos de planejamento, auditoria, roadmap, matriz de funcionalidades, progresso, decisões técnicas, testes, evidências, pendências e PEDIDO_INCREMENTO_F2_F3.md.

O incremento visual está autorizado para continuidade. Preserve o novo dashboard, a identidade visual, a biblioteca de ofertas, o brand kit e o compositor Vitrine Moderna v3.3.

Autorizo a implementação das funcionalidades pendentes da F2, da F3 e da F4, respeitando suas dependências e os limites de autorização externa.

Não produza apenas um planejamento. Implemente efetivamente.

## 1. Finalização da F2 — Ofertas

- Resolução segura e autorizada de links curtos da Shopee.
- Preservação do link de afiliado original.
- Seleção múltipla de ofertas.
- Ações em lote.
- Duplicação e arquivamento.
- Tratamento de produtos indisponíveis.
- Revalidação de alterações de preço.
- Controle de armazenamento por cliente.
- Limpeza segura de mídias órfãs.
- Consultas indexadas e paginação eficiente.
- Histórico completo.
- Melhorias de acessibilidade e desempenho.

Evite varrer coleções inteiras do Firestore a cada consulta.

## 2. Inteligência artificial

Implemente a integração funcional com IA utilizando a chave individual de cada cliente.

Inclua:

- Seleção de provedores e modelos suportados.
- Teste de conexão.
- Configuração de limites.
- Tratamento de erros 429.
- Timeout e backoff.
- Controle de consumo.
- Geração de chamadas promocionais.
- Classificação de produtos.
- Sugestão de nichos.
- Personalização de mensagens.
- Fallback determinístico sem IA.

Preserve as informações comerciais verificadas. A IA nunca deverá inventar preços, comissões, cupons, descontos ou especificações.

Não exponha credenciais no frontend.

## 3. Garimpo inteligente

Analise e reaproveite as funcionalidades úteis do garimpo original do Achadinhos JR, sem importar configurações globais ou credenciais do legado.

Implemente:

- Pesquisa por produto e palavra-chave.
- Busca por nichos.
- Nichos personalizados.
- Busca geral.
- Comissão mínima em reais.
- Comissão mínima percentual.
- Faixa de preço.
- Avaliação mínima.
- Quantidade de vendas.
- Desconto.
- Ordenação por comissão, relevância, popularidade e vendas.
- Favoritos.
- Histórico de produtos encontrados.
- Aprovação individual e em lote.
- Prevenção de sugestões duplicadas.
- Perfis de garimpo.
- Garimpo manual e automático.
- Configurações independentes por destino.
- Explicação dos critérios utilizados para recomendar produtos.

O garimpo deve ser capaz de trabalhar com grandes catálogos sem realizar consultas desnecessárias ou desperdiçar quota.

Utilize APIs e fontes autorizadas. Não invente resultados quando uma integração estiver indisponível.

## 4. F3 — Grupos e nichos

Crie uma área completa de gerenciamento de destinos e nichos.

Cada cliente deverá conseguir administrar múltiplos grupos ou destinos simultaneamente, conforme as capacidades disponíveis.

Cada destino deverá possuir:

- Nome e identificação.
- Nichos associados.
- Status ativo ou pausado.
- Horários de funcionamento.
- Intervalo entre publicações.
- Limite diário.
- Fuso horário.
- Comissão mínima.
- Faixa de preço.
- Avaliação mínima.
- Desconto mínimo.
- Filtros personalizados.
- Modelo de mensagem.
- Modelo de arte.
- Identidade visual.
- SubID.
- Histórico.
- Configuração de automação.
- Perfil de garimpo associado.

Permita que o cliente crie, edite, pause, arquive e organize seus destinos.

Implemente um motor de compatibilidade que identifique quais ofertas atendem às regras de cada destino.

Explique ao usuário por que uma oferta foi aceita ou rejeitada.

## 5. F3 — Automações

Crie uma área específica para configurar e acompanhar automações.

Permita configurar:

- Origem das ofertas.
- Nichos.
- Destinos.
- Filtros.
- Frequência.
- Limites.
- Aprovação manual ou automática.
- Geração de mensagem.
- Geração de arte.
- Agendamento.
- Prioridade.
- Pausa e retomada.

Implemente um botão geral para interromper automações do cliente, além dos controles individuais.

As automações deverão respeitar permissões, plano, consentimento, capacidade dos canais, horários e limites configurados.

Nunca represente uma automação indisponível como funcional.

## 6. F3 — WhatsApp

Desenvolva a integração modular do WhatsApp por cliente, utilizando capacidades oficialmente autorizadas.

Implemente a infraestrutura de:

- Conexões independentes.
- Configuração de credenciais.
- Validação de capacidades.
- Diagnóstico.
- Status.
- Desconexão.
- Reconexão.
- Webhooks autenticados.
- Registro de eventos.
- Confirmações de entrega.
- Tratamento de erros.
- Controle de frequência.
- Deduplicação.
- Isolamento multicliente.

A automação de grupos convencionais continua sendo um requisito comercial importante do Filiauto.

Não elimine definitivamente esse requisito, não implemente mecanismos de evasão de políticas e não apresente compartilhamento manual como envio automático.

Caso ainda não exista uma capacidade oficial comprovada, mantenha essa funcionalidade bloqueada e documente a limitação.

Implemente o restante da arquitetura utilizando ambientes de teste e adaptadores simulados claramente identificados.

Não realize envios reais sem autorização específica.

## 7. F3 — Bot privado e whitelist

Preserve a experiência original do Achadinhos JR.

Uma pessoa autorizada envia um link da Shopee para o número conectado e recebe as opções:

1 — Gerar arte promocional.
2 — Gerar mensagem promocional.

Permita também escolher a opção antes de enviar o link.

Implemente:

- Whitelist independente por cliente.
- Cadastro e remoção de números autorizados.
- Normalização de números.
- Estado persistente das conversas.
- Expiração de solicitações.
- Deduplicação.
- Controle de tarefas simultâneas.
- Revalidação de autorização.
- Histórico de solicitações.
- Tratamento de falhas.

O bot deverá reutilizar os mesmos serviços de consulta, mensagem e geração de arte disponíveis no painel.

Pedidos privados não deverão publicar automaticamente em grupos ou enviar mensagens para terceiros.

Respeite as capacidades e janelas de atendimento do canal autorizado.

## 8. F3 — Fila de distribuição

Implemente uma fila persistente, independente por cliente e destino.

Estados sugeridos:

- Pendente.
- Consultando produto.
- Aguardando revisão.
- Pronta.
- Agendada.
- Processando.
- Enviada ao provedor.
- Entregue.
- Falha.
- Verificar envio.
- Cancelada.
- Expirada.

Implemente:

- Prioridades.
- Reservas transacionais.
- Controle de concorrência.
- Deduplicação.
- Retry seguro.
- Backoff.
- Cancelamento.
- Pausa e retomada.
- Recuperação após reinicializações.
- Revalidação de preços.
- Controle de cotas.
- Registro de tentativas.
- Auditoria.
- Tratamento de falhas ambíguas.

Não repita automaticamente uma publicação quando o provedor possa ter aceitado o envio anterior.

Crie interfaces separadas para fila manual e automática quando isso melhorar a experiência.

## 9. F3 — Calendário

Crie um calendário de publicações integrado à fila.

Disponibilize:

- Visualização diária.
- Visualização semanal.
- Visualização mensal.
- Filtros por grupo, nicho e status.
- Detalhes da oferta.
- Reagendamento.
- Cancelamento.
- Identificação de conflitos.
- Horários configuráveis.

Diferencie claramente publicações automáticas elegíveis, tarefas pendentes e lembretes de publicação assistida.

## 10. F4 — Estúdio de Artes completo

Preserve e aprimore o compositor Vitrine Moderna v3.3.

Implemente as cinco famílias obrigatórias de templates:

### Vitrine Moderna

Design comercial equilibrado, produto integrado ao cenário, sombras naturais e preço destacado.

### Oferta Relâmpago

Cores expressivas, contraste elevado, preço dominante e destaque de condições promocionais verificadas.

### Premium Minimalista

Composição elegante, espaço negativo equilibrado, tipografia moderna e foco no produto.

### Eletrônicos

Composição tecnológica, iluminação, profundidade e destaque para especificações verificadas.

### Moda e Beleza

Cores complementares, texturas discretas, formas harmoniosas e valorização visual do produto.

Todos deverão suportar:

- Quadrado: 1080 × 1080.
- Vertical: 1080 × 1350.
- Stories: 1080 × 1920.

## 11. F4 — Qualidade das artes

Não quero imagens com aparência de uma fotografia branca simplesmente colada sobre um template.

Priorize:

- Integração visual entre produto e fundo.
- Produto com destaque proporcional.
- Fundos adaptáveis.
- Degradês.
- Iluminação.
- Sombras coerentes.
- Composições específicas para cada formato.
- Recorte de fundo opcional e reversível.
- Fallback para imagens complexas.
- Preservação da imagem original.
- Preço promocional extremamente destacado.
- Preço anterior riscado somente quando confirmado.
- Cupons e descontos reais.
- Títulos curtos e editáveis.
- Legibilidade em telas pequenas.

Avalie alternativas econômicas de segmentação local de fundo, considerando consumo de RAM, CPU, licenças e qualidade.

Não adicione dependências pesadas sem justificativa.

Não utilize IA generativa para modificar a aparência real dos produtos.

## 12. F4 — Editor de templates

Transforme o Estúdio em uma ferramenta prática de personalização.

Permita:

- Selecionar modelos.
- Alterar cores.
- Alterar textos.
- Adicionar logomarca.
- Ajustar tamanho e posicionamento do produto.
- Ajustar posição do preço.
- Configurar fundos.
- Escolher formatos.
- Visualizar prévia.
- Salvar modelos personalizados.
- Duplicar modelos.
- Restaurar configurações padrão.
- Definir modelo padrão por grupo ou nicho.
- Baixar PNG.
- Gerar novas versões.
- Consultar histórico.

Priorize controles intuitivos em vez de criar um editor excessivamente complexo.

Garanta consistência entre prévia e exportação.

Preserve o versionamento do renderer e a idempotência de geração.

## 13. F4 — Templates de mensagens

Crie uma biblioteca de modelos promocionais editáveis.

Permita utilizar variáveis como:

- Nome do produto.
- Preço atual.
- Preço anterior.
- Desconto.
- Cupom.
- Link de afiliado.
- Marca.
- Chamada promocional.

Campos indisponíveis devem ser omitidos adequadamente.

Permita salvar, duplicar e selecionar modelos por grupo ou nicho.

Ofereça uma prévia da mensagem antes da aprovação.

## 14. F4 — Relatórios e comissões

Analise a implementação original de relatórios da Shopee e reaproveite suas regras úteis.

Crie uma central de resultados contendo:

- Ofertas preparadas.
- Publicações realizadas.
- Entregas confirmadas.
- Falhas.
- Produtos com melhor desempenho.
- Pedidos atribuídos.
- Vendas atribuídas.
- Comissões estimadas.
- Comissões pendentes.
- Comissões confirmadas.
- Cancelamentos e estornos.
- Desempenho por grupo.
- Desempenho por nicho.
- Desempenho por produto.
- Comparação entre períodos.

Implemente filtros por data, produto, destino e situação.

Use gráficos somente quando existirem dados adequados.

Diferencie zero real, informação indisponível, informação parcial e estimativa.

Implemente atribuição independente por cliente e SubID, respeitando o contrato oficial da Shopee.

Preserve o histórico e evite duplicar pedidos ou comissões.

## 15. F4 — Importação e exportação CSV

Crie dois fluxos distintos de importação.

### CSV de produtos e ofertas

Permita importar arquivos contendo, conforme o formato efetivamente disponível:

- Item ID.
- Nome.
- Preço.
- Quantidade de vendas.
- Loja.
- Percentual de comissão.
- Comissão estimada.
- Link do produto.
- Link de afiliado.

Permita filtrar, ordenar, selecionar e transformar produtos importados em rascunhos ou candidatos ao garimpo.

### CSV de vendas e conversões

Permita importar relatórios da Shopee e reconciliá-los com os registros existentes.

Implemente:

- Detecção de separador e codificação.
- Mapeamento de colunas.
- Prévia.
- Validação.
- Erros por linha.
- Deduplicação.
- Processamento em lotes.
- Progresso da importação.
- Cancelamento seguro.
- Histórico de importações.
- Reconciliação com a API.

Permita exportar relatórios e histórico respeitando filtros, permissões, proteção de dados e prevenção de fórmulas maliciosas em CSV.

## 16. F4 — Notificações

Crie uma central de notificações dentro do painel.

Notifique sobre:

- Alterações de preço.
- Ofertas que precisam de revisão.
- Falhas de integração.
- Desconexões.
- Tarefas concluídas.
- Falhas de publicação.
- Artes disponíveis.
- Imports concluídos.
- Limites atingidos.
- Avisos administrativos.

Permita marcar como lida, filtrar notificações e navegar diretamente para o problema correspondente.

Evite notificações duplicadas.

## 17. F4 — Central de ajuda e suporte

Implemente uma área de ajuda integrada ao sistema.

Inclua:

- Perguntas frequentes.
- Tutoriais de configuração.
- Explicação das funcionalidades.
- Guia de primeiros passos.
- Diagnóstico de integrações.
- Abertura de chamados.
- Histórico de chamados.
- Respostas administrativas.
- Status dos atendimentos.

O superadministrador deverá conseguir acompanhar e responder os chamados sem acessar credenciais privadas dos clientes.

## 18. Dashboard e navegação

Integre todas as funcionalidades realmente implementadas ao dashboard e à navegação existente.

Organize o sistema em módulos coerentes:

- Visão geral.
- Ofertas.
- Garimpo.
- Grupos e nichos.
- Automações.
- Fila.
- Calendário.
- Estúdio.
- Relatórios.
- Integrações.
- Minha marca.
- Minha equipe.
- Segurança.
- Suporte.
- Configurações.

Você possui liberdade para agrupar módulos quando isso melhorar a navegação.

Não crie páginas meramente decorativas.

Mantenha consistência entre desktop e mobile, temas claro e escuro e diferentes permissões de usuário.

O dashboard deverá utilizar exclusivamente métricas reais disponíveis.

## 19. Docker e economia de recursos

O projeto já está dockerizado.

Preserve os quatro serviços existentes:

- frontend.
- backend.
- worker.
- emulators.

Não adicione containers desnecessários.

Mantenha somente Achadinhos JR e Filiauto Development como ambientes normalmente ativos, conforme disponibilidade e necessidade.

Staging deverá permanecer desligado quando não estiver sendo utilizado.

Não modifique, reinicie ou substitua o container operacional do Achadinhos JR como parte desta tarefa.

Priorize:

- Baixo consumo de RAM.
- Baixo consumo de CPU.
- Consultas indexadas.
- Cache com isolamento multicliente.
- Processamento em lotes.
- Controle de concorrência.
- Polling reduzido.
- Backoff adequado.
- Prevenção de desperdício de quota.
- Persistência.
- Recuperação após falhas.

Não utilize comandos destrutivos contra volumes ou bancos.

## 20. Segurança

Preserve e amplie o isolamento multicliente.

Todas as funcionalidades novas devem respeitar:

- Associação ao tenant.
- Papéis e permissões.
- Status da conta.
- Limites e funcionalidades do plano.
- Exceções administrativas.
- Credenciais cifradas.
- Auditoria.
- Autorização do backend.
- Proteção de arquivos privados.
- Validação de entradas.
- Revogação de acesso.
- Proteção contra duplicidades.
- Segurança de webhooks.

Teste tentativas de acesso cruzado entre clientes, inclusive em jobs, notificações, templates, relatórios, arquivos, cache e integrações.

Não exponha dados sensíveis.

## 21. Ordem de execução

Execute os seguintes incrementos em sequência:

A — Finalização das ofertas, IA e consultas eficientes.

B — Garimpo inteligente.

C — Grupos, nichos e regras.

D — Automações, WhatsApp autorizado, bot privado e filas.

E — Calendário.

F — Estúdio completo e templates de mensagens.

G — Relatórios, comissões, CSV e exportações.

H — Notificações, central de ajuda e suporte.

I — Revisão integrada, testes e melhorias de desempenho.

Ao terminar um incremento, teste, corrija, documente e continue para o seguinte quando os requisitos e as dependências permitirem.

Se uma integração externa estiver bloqueada, registre o impedimento, mantenha o recurso correspondente desativado e prossiga com funcionalidades independentes.

Não interrompa toda a implementação por uma credencial, fornecedor ou decisão comercial pendente.

Não marque etapas como concluídas sem evidências.

## 22. Testes e critérios de aceitação

Execute os testes existentes e adicione novos testes para:

- Isolamento multicliente.
- Permissões.
- Links curtos.
- Limites de utilização.
- Falhas de IA.
- Erros 429.
- Garimpo.
- Paginação.
- Grupos e regras.
- Automações.
- Webhooks simulados.
- Conversas privadas.
- Filas.
- Concorrência.
- Deduplicação.
- Agendamento.
- Cancelamento.
- Recuperação após reinício.
- Compositor.
- Importações CSV.
- Exportações.
- Relatórios.
- Notificações.
- Suporte.
- Responsividade.
- Persistência.

Valide builds e execução através do Docker Compose atual.

Preserve os testes do Achadinhos JR em ambiente isolado.

## 23. Evidências e documentação

Atualize continuamente:

- AGENTS.md
- PROGRESSO_FILIAUTO.md
- TESTES_FILIAUTO.md
- PENDENCIAS_FILIAUTO.md
- DECISOES_TECNICAS.md
- EVIDENCIAS_FILIAUTO.md
- MATRIZ_DE_FUNCIONALIDADES.md
- ROADMAP_FILIAUTO.md

Registre quais requisitos estão:

- Implementados e testados.
- Implementados com validações pendentes.
- Bloqueados por dependências externas.
- Em desenvolvimento.
- Ainda não iniciados.

Gere screenshots das interfaces desenvolvidas em desktop e mobile, nos temas claro e escuro.

Gere pelo menos 15 artes PNG reais do compositor, cobrindo as cinco famílias e os três formatos.

Não utilize imagens externas como se fossem evidências do funcionamento do sistema.

Documente comandos para reproduzir os testes e experimentar as funcionalidades.

## 24. Autonomia e limites

Tome decisões técnicas pequenas e reversíveis de forma autônoma.

Não peça autorização a cada incremento.

Solicite autorização específica para:

- Contratações.
- Despesas reais.
- Alterações em produção.
- Migração de dados reais.
- Envios reais.
- Cobranças reais.
- Redução de funcionalidades essenciais.
- Decisões comerciais irreversíveis.

Não avance para F5, pagamentos reais, migração comercial ou lançamento público.

O objetivo desta autorização é implementar o máximo possível da F2, F3 e F4 dentro das capacidades comprovadas, entregando software funcional e não apenas interfaces ou documentação.

Se a execução for interrompida por limite de contexto ou quota, registre um checkpoint preciso com arquivos modificados, testes realizados, incremento atual e próxima tarefa concreta.

Comece a implementação agora.