# FILIAUTO — IMPLEMENTAÇÃO DEFINITIVA, CORREÇÕES FUNCIONAIS E QUALIDADE VISUAL

## 1. CONTEXTO

O Filiauto está sendo desenvolvido para transformar o Achadinhos JR em uma plataforma SaaS de automação para afiliados da Shopee.

Entretanto, apesar das diversas implementações realizadas, ainda existem problemas funcionais, inconsistências visuais, funcionalidades excessivamente complicadas e fluxos que não correspondem ao que solicitei.

Já solicitei várias vezes a simplificação do sistema, mas algumas instruções foram interpretadas incorretamente ou aplicadas apenas parcialmente.

Esta especificação consolida minhas solicitações mais recentes.

Ela possui prioridade sobre instruções anteriores que sejam contraditórias.

Não quero outro planejamento, análise superficial ou relatório de possíveis melhorias.

Quero implementação, correção dos problemas e validação funcional.

## 2. FORMA DE TRABALHO

Execute a tarefa de maneira independente, seguindo todas as etapas deste documento.

Não interrompa o desenvolvimento para solicitar aprovação de cada alteração visual ou técnica reversível.

Utilize o código existente, as referências visuais anexadas, AGENTS.md, o checkpoint atual e a documentação vigente.

Se encontrar uma dependência que realmente necessite de credenciais, autorização externa ou decisão do proprietário:

- Documente objetivamente o impedimento.
- Não invente uma solução fictícia.
- Continue com todas as outras tarefas possíveis.
- Não abandone a implementação inteira por causa de uma integração.

Não faça alterações irreversíveis nos dados existentes.

Não realize cobranças, contratações, despesas ou publicações externas adicionais sem autorização.

Preserve a operação existente e realize os testes de automação com transporte simulado ou ambiente explicitamente autorizado.

## 3. PROPOSTA DEFINITIVA DO FILIAUTO

O Filiauto deverá ser uma plataforma extremamente fácil de utilizar.

O cliente cria sua conta, configura suas integrações, adiciona seus grupos e começa a operar.

A base funcional deverá continuar sendo o Achadinhos JR.

Não quero um ERP, CRM ou sistema administrativo complexo.

O produto deverá possuir dois principais modos de operação:

### Ofertas manuais

O cliente escolhe os produtos, cola seus links ou seleciona produtos no Garimpo.

O Filiauto prepara as mensagens e realiza a distribuição conforme as configurações autorizadas.

### Automação

O Filiauto encontra os produtos sozinho, aplica os filtros, escolhe as melhores oportunidades, prepara as mensagens, abastece a fila e realiza a distribuição autorizada.

Não quero precisar aprovar os produtos da automação.

Já existe a área manual para quando eu quiser escolher pessoalmente.

A criação de artes e os resultados são ferramentas complementares.

## 4. NAVEGAÇÃO DEFINITIVA

Preserve a sidebar atual, que possui uma organização adequada.

A navegação deverá conter:

- Início.
- Meus grupos.

DIVULGAÇÃO:

- Ofertas manuais.
- Garimpo.
- Automação.

FERRAMENTAS:

- Criar arte.
- Resultados.

PREFERÊNCIAS:

- Configurações.

Minha conta e assinatura na parte inferior.

As integrações deverão permanecer dentro de Configurações.

Não adicione páginas desnecessárias.

Não volte a criar calendário, equipe, chamados, notificações, editor avançado de artes ou construtores complexos de automação.

## 5. DESIGN SYSTEM GLOBAL

Quero que todas as páginas pareçam pertencer exatamente ao mesmo produto.

Padronize os componentes existentes.

Paleta de referência:

- Fundo principal: #09090F.
- Sidebar: #0C0B13.
- Cards: #171722.
- Fundo de campos: #1D1C28.
- Roxo principal: #7C3AED.
- Roxo secundário: #8B5CF6.
- Roxo claro: #A78BFA.
- Texto principal: #F5F3FF.
- Texto secundário: #A09AB3.
- Bordas: #292536.

Utilize uma única família tipográfica moderna em todo o sistema.

Geist, Manrope ou outra fonte adequada já disponível no projeto.

Padronize:

- Títulos.
- Subtítulos.
- Descrições.
- Pesos tipográficos.
- Tamanhos de fonte.
- Botões.
- Inputs.
- Selects.
- Checkboxes.
- Cards.
- Modais.
- Menus.
- Bordas.
- Cantos arredondados.
- Espaçamentos.
- Ícones.
- Estados de carregamento.
- Estados de erro.
- Estados desabilitados.
- Animações.
- Estados selecionados.

Não quero elementos que pareçam ter sido desenvolvidos por pessoas diferentes.

Não quero fontes pequenas demais.

Não quero campos com aparência de HTML padrão sem estilização.

Não quero informações espremidas, desalinhadas ou quebrando palavras de maneira inadequada.

Crie ou consolide componentes reutilizáveis.

Evite CSS duplicado e estilos improvisados.

Preserve contraste, acessibilidade e responsividade.

## 6. LAYOUT VERTICAL OBRIGATÓRIO

Já solicitei diversas vezes que os blocos principais das páginas Ofertas manuais e Automação fiquem UM EMBAIXO DO OUTRO.

Não quero o card de configuração à esquerda e a fila à direita.

Não quero o card de automação à esquerda e a atividade automática à direita.

Quero fluxo vertical.

Mesmo em monitores grandes.

A organização deverá ser:

Cabeçalho da página.

Card principal de controle.

Card de atividade, quando aplicável.

Card da fila.

Histórico ou informações secundárias.

Todos empilhados verticalmente.

Utilize uma largura de conteúdo confortável, aproximadamente entre 900 e 1100 pixels no desktop, ajustando conforme as necessidades reais.

Centralize o container dentro da área disponível após a sidebar.

Não centralize tomando como referência a largura total da janela quando houver sidebar.

Não utilize grid de duas colunas para os blocos principais dessas páginas.

Pequenos indicadores dentro de um mesmo card podem permanecer lado a lado.

No celular, adapte naturalmente o conteúdo.

Não altere novamente essa decisão.

## 7. MODERNIZAÇÃO DA NAVEGAÇÃO INTERNA

As abas Ler links, Enviar ofertas e Histórico possuem aparência muito simples e pouco profissional.

Não quero apenas trocar a cor do fundo selecionado.

Reconstrua a apresentação visual inteira dessa navegação.

Utilize três cards compactos de navegação.

CARD 1:

Ícone de link.

Ler links.

Descrição: Adicionar produtos.

CARD 2:

Ícone de envio.

Enviar ofertas.

Descrição: Gerenciar publicações.

CARD 3:

Ícone de histórico.

Histórico.

Descrição: Consultar envios.

Cada opção deverá possuir:

- Ícone Lucide.
- Título legível.
- Descrição curta.
- Cantos arredondados.
- Borda discreta.
- Espaçamento interno adequado.
- Hover.
- Transição suave.
- Estado ativo profissional.
- Indicador visual de seleção.

Não utilize retângulos roxos quadrados atrás dos textos.

Não utilize sublinhados improvisados.

A opção selecionada poderá possuir borda roxa, fundo discretamente destacado e indicador ativo.

Não exagere no tamanho dos cards.

Distribua-os horizontalmente quando houver espaço suficiente e adapte ao celular.

Preserve as rotas, estados e funcionalidades das abas.

Aplique o mesmo padrão visual em navegações operacionais equivalentes quando apropriado.

## 8. OFERTAS MANUAIS — LEITURA

Preserve a funcionalidade atual de leitura de produtos, que já apresenta informações úteis.

Quero o seguinte fluxo:

1. Colar um ou vários links da Shopee.
2. Clicar em Ler produtos.
3. Acompanhar o processamento.
4. Visualizar os produtos identificados.
5. Preparar para envio.

A leitura não deverá exigir WhatsApp conectado nem grupo selecionado.

Cada produto deverá apresentar:

- Fotografia.
- Nome.
- Preço atual.
- Preço original, quando confirmado.
- Desconto confirmado.
- Descrição disponível.
- Link de afiliado original.
- Status.
- Mensagem promocional gerada automaticamente.

Não mostre todas as informações secundárias simultaneamente.

Utilize um menu de três pontos para ações complementares:

- Ver mensagem.
- Editar mensagem.
- Copiar mensagem.
- Criar arte.
- Excluir da leitura.
- Tentar novamente, quando aplicável.
- Informar dados manualmente, quando aplicável.

Preserve as ações de falha facilmente acessíveis.

Não obrigue a abrir um editor separado para completar tarefas simples.

O processamento de múltiplos links deverá ser persistente no backend.

Não interrompa a leitura dos demais produtos quando um deles apresentar erro.

Não descarte links silenciosamente.

Respeite os limites configurados no plano.

Preserve exatamente o link de afiliado informado manualmente.

Não substitua o link por outro pertencente a uma conta diferente.

## 9. OFERTAS MANUAIS — PREPARAR PARA ENVIO

Ao clicar em Preparar para envio, o sistema deverá encaminhar as ofertas prontas ao fluxo de distribuição manual.

O cliente deverá selecionar o grupo desejado de maneira clara.

Não permita publicações sem um destino explicitamente selecionado.

Não altere silenciosamente o destino de ofertas previamente agendadas quando o usuário trocar o grupo exibido.

A aba Enviar ofertas deverá apresentar inicialmente:

- Grupo selecionado, com foto.
- Quantidade de ofertas prontas.
- Estado operacional.
- Configurar envio.
- Iniciar envio.

Abaixo, deverá existir exclusivamente o card de próximas ofertas da operação manual.

Nada lado a lado.

## 10. OFERTAS MANUAIS — CONTROLE DE ENVIO

Quero simplificar completamente o controle.

Não quero:

- Interruptor independente de envio automático.
- Botão de retomar envio manual separado.
- Vários controles de ativação.
- Configurações repetidas.
- Estados contraditórios.

Quero um único botão operacional:

Iniciar envio.

Quando estiver funcionando:

Pausar envio.

Dentro de Configurar envio, permita definir:

- Uma oferta.
- Quantidade específica.
- Todas as ofertas elegíveis.
- Intervalo entre publicações.
- Horários permitidos.
- Limites aplicáveis.
- Comportamento após concluir a quantidade selecionada.

Se houver opção contínua da fila manual, ela deve ser compreensível e utilizada como preferência, não como uma segunda automação concorrente.

Os produtos continuam sendo escolhidos manualmente pelo operador.

A distribuição poderá ocorrer automaticamente conforme as preferências e autorizações.

Ao atingir a quantidade escolhida, encerre a execução ou aguarde novas ofertas conforme a preferência salva.

Não inicie garimpo automático nesse fluxo.

## 11. CORRIGIR O TRAVAMENTO DO ENVIO MANUAL

O envio manual apresentou travamento e comportamento incorreto.

Investigue a causa real.

Analise:

- API acionada pelo botão.
- Persistência da fila.
- Estado operacional.
- Liberação de tarefas.
- Worker.
- Agendamento.
- Leases.
- Fencing.
- Idempotência.
- Conexão.
- Transporte.
- Confirmação de publicação.
- Atualização do frontend.

Não presuma que o problema seja somente visual.

Não altere apenas o texto do botão.

Corrija a origem da falha.

O usuário deverá receber feedback durante o processamento.

Em caso de bloqueio, apresente o motivo real de maneira curta.

Não deixe o botão travado indefinidamente.

Não marque uma publicação como enviada sem confirmação suficiente.

Não repita automaticamente uma mensagem quando o resultado anterior for incerto.

## 12. AUTOMATIZAÇÃO TOTALMENTE INDEPENDENTE

Esta é a funcionalidade mais importante do Filiauto.

Desconsidere qualquer instrução anterior que solicite aprovação individual obrigatória de produtos encontrados pela automação.

Eu não quero aprovar produtos.

Eu não quero selecionar produtos manualmente dentro da Automação.

Eu não quero liberar cada oferta.

Já existe a área de Ofertas manuais para isso.

Quero:

1. Selecionar o grupo.
2. Configurar minhas preferências.
3. Clicar em Iniciar automação.
4. Deixar o sistema trabalhar.

A automação deverá realizar integralmente o fluxo, dentro das configurações, limites e permissões autorizadas.

Não quero precisar acompanhar a execução para que ela continue funcionando.

## 13. CONFIGURAÇÕES DA AUTOMAÇÃO

A página Automação deverá apresentar um card principal contendo:

- Foto do grupo.
- Nome do grupo.
- Estado da automação.
- Resumo do nicho.
- Resumo da faixa de preço.
- Prioridade.
- Frequência.
- Editar preferências.
- Iniciar automação ou Pausar automação.

Não deixe o formulário completo aberto permanentemente.

Ao clicar em Editar preferências, abra uma janela ou painel contendo:

- Nicho.
- Preço mínimo.
- Preço máximo.
- Comissão mínima.
- Prioridade de seleção.
- Somente produtos com desconto confirmado.
- Promoções disponíveis na API, quando suportado.
- Horário inicial.
- Horário final.
- Intervalo entre ofertas.
- Limite diário.
- Modelo de mensagem.
- Imagem opcional junto da mensagem.

Preserve as opções úteis e suportadas do Garimpo manual.

Não crie um segundo sistema de filtros independente.

Os campos opcionais deverão aceitar valores vazios.

A configuração deve permanecer salva por grupo.

Não obrigue o cliente a salvar tudo novamente antes de iniciar.

## 14. PRIORIDADE DOS PRODUTOS

O campo O que deseja priorizar deverá possuir as opções disponíveis no Garimpo.

Exemplos:

- Melhores oportunidades.
- Maior comissão em reais.
- Maior percentual de comissão.
- Produtos mais vendidos.
- Maiores descontos confirmados.
- Menores preços.
- Melhores avaliações.

Utilize somente informações realmente disponibilizadas pelas fontes autorizadas.

Primeiro aplique os filtros obrigatórios.

Depois classifique os produtos elegíveis conforme a prioridade selecionada.

Não confunda percentual de desconto com taxa de comissão.

Não invente avaliações, vendas ou comissões.

A opção selecionada deverá afetar a execução real do backend, não somente um campo armazenado na configuração.

## 15. CORRIGIR A AUTOMAÇÃO QUE NÃO ABASTECE A FILA

Atualmente a interface chegou a mostrar:

140 produtos encontrados.

0 produtos na fila.

0 produtos enviados.

A automação não realiza o trabalho esperado.

Investigue profundamente o motivo.

Verifique:

- A execução da consulta.
- Os produtos retornados.
- A compatibilidade com o nicho.
- Os filtros aplicados.
- Categorias.
- Preços.
- Comissão.
- Descontos.
- Disponibilidade de links.
- Deduplicação.
- Validação dos produtos.
- Preparação das mensagens.
- Registros de destino.
- Criação das tarefas.
- Estados antigos de aprovação.
- Persistência.
- Worker.
- Agendamento.
- Limites.
- Horários.
- Estado operacional.
- Conexões.

Não considere o contador de produtos encontrados como prova de funcionamento da automação.

O fluxo esperado é:

Consulta autorizada.

Seleção de produtos elegíveis.

Preparação das ofertas.

Abastecimento da fila.

Agendamento.

Distribuição autorizada.

Confirmação.

Registro do resultado.

Manutenção da fila conforme necessário.

Se a fila estiver vazia, a interface deverá informar o motivo verdadeiro.

Não quero números fictícios ou estados contraditórios.

## 16. ELIMINAR APROVAÇÃO INDIVIDUAL NA AUTOMAÇÃO

A modalidade totalmente automática não deverá depender de aprovação manual dos produtos.

Remova essa etapa da experiência operacional da automação independente.

Analise registros antigos que ainda estejam presos em estados como:

- Aguardando aprovação.
- Aguardando liberação.
- Revisão necessária.

Não libere indiscriminadamente tarefas antigas ou registros de origem desconhecida.

Após confirmação explícita do operador ao iniciar uma nova rotina, aplique a nova configuração aos produtos preparados pelo fluxo automático autorizado.

Preserve registros históricos e controles internos de segurança.

Não confunda aprovação individual de produtos com autorização geral do operador para utilizar determinado grupo.

A autorização do grupo, consentimento dos participantes, limites, horários e restrições do transporte continuam obrigatórios.

## 17. EXECUÇÃO EM SEGUNDO PLANO

A automação e as filas devem ser executadas pelo backend e worker existentes.

O navegador deverá servir somente como interface de controle.

A execução deverá continuar quando:

- O cliente trocar de página.
- Recarregar o navegador.
- Fechar o navegador.
- Acessar outra funcionalidade.

O funcionamento depende de o servidor permanecer ligado.

Não prometa execução quando a máquina que hospeda o sistema estiver desligada.

Preserve configurações e estados após reinicializações.

Trate interrupções de maneira segura.

Não execute novamente tarefas já confirmadas.

Não dependa de timers do navegador para realizar publicações.

## 18. EXCLUSIVIDADE DOS MODOS POR GRUPO

Um mesmo grupo não poderá possuir simultaneamente:

- Distribuição contínua da fila manual.
- Garimpo e distribuição totalmente automáticos.

Grupos diferentes poderão funcionar em modos diferentes.

Implemente um estado operacional consistente por grupo.

Estados principais da interface:

- Parado.
- Envio manual em andamento.
- Automação em andamento.

Se o usuário tentar iniciar um modo enquanto outro estiver ativo, apresente uma confirmação curta para trocar de modo.

A mudança deverá ser aplicada de forma consistente no backend.

Não basta desabilitar visualmente um botão.

Preserve filas pendentes de ambos os modos.

Trocar de modo não deverá apagar produtos.

Evite concorrência e publicações duplicadas.

Considere múltiplas abas, múltiplos workers e reinicializações.

## 19. SEPARAÇÃO DAS FILAS

Identifique persistentemente a origem das ofertas:

- Link manual.
- Garimpo manual.
- Garimpo automático.

Os links inseridos pelo operador e os produtos escolhidos pessoalmente no Garimpo pertencem à operação manual.

Produtos encontrados e selecionados pelo bot pertencem à automação.

Não misture as listas nas interfaces.

As operações de consulta, pausa, liberação, agendamento e distribuição deverão respeitar o cliente, grupo e fluxo correspondente.

O mesmo mecanismo interno de fila pode ser reaproveitado.

Não é necessário criar bancos ou serviços separados para cada modalidade.

Preserve deduplicação entre os modos para o mesmo destino.

Não invente origens para registros antigos.

## 20. HORÁRIOS PREVISTOS DOS PRODUTOS

Quero visualizar o horário previsto de envio de cada oferta.

Exemplo:

Produto 1 — 20:50:00.

Produto 2 — 20:55:00.

Produto 3 — 21:00:00.

Produto 4 — 21:05:00.

Os horários precisam ser derivados do agendamento real do backend.

Considere:

- Intervalo configurado.
- Última publicação confirmada.
- Próximo horário permitido.
- Ordem da fila.
- Limites diários.
- Estado da conexão.
- Pausas.
- Trocas de modo.
- Resultados incertos.
- Alterações na configuração.

Identifique os horários como previstos quando dependerem de condições futuras.

Exiba a data quando a próxima publicação ocorrer em outro dia.

Utilize o fuso horário da operação, inicialmente America/Sao_Paulo.

Não apresente um horário fictício em produtos que não podem ser agendados.

## 21. CONTAGEM REGRESSIVA

Acima da lista de próximas ofertas, apresente um card profissional com:

Próxima oferta em

00:04:30

Envio previsto às 20:50:00.

Intervalo configurado: cinco minutos.

Adicione uma barra de progresso moderna, proporcional ao tempo restante.

Não quero aquela linha cinza fina e sem acabamento do modelo atual.

Utilize tipografia numérica consistente e legível.

O contador deverá derivar do horário persistido no backend.

O frontend poderá atualizar a representação visual do tempo.

A execução real será responsabilidade do worker.

Não faça um contador começar do zero toda vez que a página for recarregada.

Não reinicie o temporizador sem motivo.

Se não houver uma próxima publicação elegível, mostre o estado correspondente:

- Envio pausado.
- Aguardando produtos.
- Aguardando horário.
- Conexão indisponível.
- Preparando ofertas.

Não exiba uma contagem fictícia.

## 22. ENVIAR AGORA

Preserve a opção Enviar agora nas filas manual e automática.

Quero conseguir antecipar uma oferta elegível quando desejar.

A ação deverá aparecer claramente na próxima oferta e ficar disponível nas ações secundárias das demais ofertas elegíveis.

Ao utilizar Enviar agora:

- Valide o produto.
- Valide o grupo.
- Valide o modo ativo.
- Valide autorização e conexão.
- Respeite limites e restrições aplicáveis.
- Reserve a tarefa de forma segura.
- Evite concorrência com o worker.
- Registre a confirmação.
- Recalcule os próximos horários.

O temporizador deverá reiniciar após o envio confirmado.

Exemplo ilustrativo:

Uma oferta estava prevista para 20:50.

Foi antecipada e enviada às 20:48.

Com intervalo de cinco minutos, a próxima previsão passa a ser 20:53, desde que esse horário seja permitido.

Não reinicie o timer como se o envio tivesse acontecido quando houver falha.

Não permita que a ação produza publicação duplicada.

Não transforme Enviar agora em mecanismo para ignorar frequência, autorização ou restrições do canal.

## 23. VISUAL DA FILA

A lista de próximas ofertas está visualmente ruim.

Existem textos pequenos, desalinhados, palavras quebradas e ações soltas.

Reconstrua essa apresentação.

Quero uma lista vertical moderna.

Cada produto deverá ocupar uma linha ou card horizontal, com:

- Fotografia proporcional, aproximadamente 64 a 88 pixels.
- Nome legível.
- Preço destacado.
- Horário previsto.
- Estado.
- Ações.

A imagem ficará à esquerda.

As informações principais ficarão no centro.

O horário e as ações ficarão em uma região bem alinhada.

Não permita que o status Aguardando seja quebrado em duas partes por falta de espaço.

Não deixe menus de três pontos isolados em linhas vazias.

Não repita a origem, revisão e estado em vários locais.

Utilize espaçamentos consistentes.

Adicione separadores discretos.

O nome completo deverá permanecer acessível quando houver truncamento.

Utilize ícones claros.

O botão Enviar agora deverá seguir o padrão visual geral do Filiauto.

A próxima oferta poderá possuir destaque discreto.

Não exagere no tamanho dos cards.

## 24. PÁGINA AUTOMAÇÃO — ESTRUTURA VISUAL

Organize a página em blocos verticais.

PRIMEIRO BLOCO: CONTROLE

- Foto e nome do grupo.
- Estado da automação.
- Resumo das preferências.
- Editar preferências.
- Iniciar ou pausar.

SEGUNDO BLOCO: ATIVIDADE

- Produtos encontrados.
- Ofertas na fila.
- Ofertas enviadas.

Os indicadores deverão representar o escopo e período corretos.

TERCEIRO BLOCO: PRÓXIMAS OFERTAS

- Contagem regressiva.
- Horário previsto.
- Produtos da fila.
- Enviar agora.
- Ações secundárias.

QUARTO BLOCO: HISTÓRICO

Disponível de maneira secundária, sem dominar a página.

Não coloque os blocos principais lado a lado.

Não crie uma lista obrigatória de aprovação.

A finalidade da página é acompanhar o trabalho independente do bot.

## 25. GARIMPO — FUNCIONAMENTO

Preserve o Garimpo como uma ferramenta de pesquisa manual.

Quero selecionar um nicho, configurar os filtros e clicar em Encontrar ofertas.

A pesquisa não deverá iniciar publicação ou automação automaticamente.

Preserve:

- Nicho.
- Preço mínimo.
- Preço máximo.
- Comissão mínima.
- Prioridade.
- Descontos.
- Promoções disponíveis.
- Outros critérios relevantes já suportados.

O usuário poderá selecionar um produto e adicionar às Ofertas manuais.

Essa operação deve ser direta.

Não encaminhe todos os botões para um editor genérico.

Preserve a possibilidade de criar artes a partir de produtos encontrados.

## 26. GARIMPO — APRESENTAÇÃO DOS PRODUTOS

Atualmente as imagens dos produtos estão gigantes.

Não quero dois cards enormes ocupando quase toda a tela.

Utilize uma lista vertical de cards horizontais.

Um produto embaixo do outro.

Cada produto deverá apresentar:

- Fotografia real.
- Nome.
- Avaliação, quando disponível.
- Preço original riscado, quando confirmado.
- Preço promocional em destaque.
- Desconto confirmado.
- Taxa de comissão.
- Valor estimado da comissão em reais.
- Ações.

Exemplo fictício:

Fone Bluetooth sem fio.

★ 4,5/5.

De: R$ 89,90.

Por: R$ 39,90.

Taxa de comissão: 15%.

Comissão estimada: R$ 5,99.

Utilize uma estrela dourada discreta junto da avaliação.

Apresente o preço original riscado.

Destaque o preço atual.

Diferencie claramente desconto e comissão.

Não invente preço original, avaliação, percentual ou valor estimado.

Não calcule um preço original presumido a partir de um desconto isolado.

Quando determinada informação não estiver disponível pela fonte, omita o campo ou apresente uma indicação curta.

Investigue o significado real dos percentuais atualmente apresentados como informados pela API.

Identifique corretamente cada informação.

Ações:

- Adicionar às ofertas manuais.
- Ver produto.
- Criar arte.

Mantenha ações secundárias organizadas, sem poluição visual.

## 27. FOTOGRAFIAS DOS PRODUTOS

Utilize as fotografias reais dos produtos obtidas por fontes autorizadas.

Não substitua fotografias reais por imagens aleatórias ou geradas por IA.

Não distorça os produtos.

Use armazenamento e cache adequados.

Proteja o carregamento de imagens externas.

Implemente fallback visual quando uma fotografia não estiver disponível.

Não repita uma imagem em produtos diferentes.

Mantenha tamanhos proporcionais.

## 28. MEUS GRUPOS

Quero identificar facilmente os grupos do WhatsApp.

Cada grupo deverá apresentar:

- Foto real do grupo, quando acessível.
- Nome real identificado pela conexão.
- Estado.
- Número responsável, quando necessário.
- Modo atual.
- Menu de ações.

Utilize as capacidades disponíveis e autorizadas da conexão existente para obter a fotografia.

Caso a foto não esteja disponível, utilize um avatar com as iniciais.

Não invente imagens como se fossem fotos reais do grupo.

Atualize nome e fotografia durante sincronizações apropriadas.

Preserve privacidade e segregação entre clientes.

Aplique a mesma identificação visual nos seletores de grupo das páginas Ofertas manuais e Automação.

Não transforme Meus grupos em outro formulário de automação.

Essa página deverá servir principalmente para adicionar, visualizar, identificar e gerenciar os grupos.

## 29. WHATSAPP

Preserve a integração existente e os fluxos que já tenham sido comprovadamente utilizados.

Não reconstrua nem substitua a conexão sem necessidade.

A interface deverá permitir gerenciar:

- Conexão.
- Status.
- Número.
- Sessão.
- Reconexão.
- Desconexão.
- Grupos elegíveis.

Mantenha sessões e credenciais isoladas por cliente.

Não compartilhe a sessão original do Achadinhos JR.

Não exponha tokens ou sessões na interface, relatórios ou repositório.

Não utilize mecanismos para contornar restrições do fornecedor.

Não trate um envio bem-sucedido como comprovação automática de autorização comercial do transporte.

Registre objetivamente capacidades e limitações verificadas.

Utilize ambientes simulados para testes de distribuição sem autorização específica.

## 30. SHOPEE E GERAÇÃO DE MENSAGENS

Preserve a integração Shopee com App ID e App Secret.

O cliente deverá conseguir configurar a integração pelo painel.

Mantenha leitura de links individuais e em lote.

Preserve:

- Nome do produto.
- Fotografia.
- Preço.
- Descrição disponível.
- Desconto confirmado.
- Comissão.
- Link de afiliado.

A geração de mensagens deverá funcionar sem exigir IA obrigatoriamente.

Utilize o modelo padrão do Achadinhos JR como referência.

Quando existir uma integração de IA autorizada, utilize-a opcionalmente para melhorar a chamada promocional.

Não permita que a IA invente informações comerciais.

Preserve os links originais inseridos pelo usuário.

Mantenha identificação publicitária ou de afiliado quando aplicável.

## 31. CRIAÇÃO DE ARTES

Não quero que esta funcionalidade seja esquecida durante as correções.

A ferramenta deverá permitir:

1. Colar link.
2. Buscar produto.
3. Carregar fotografia, nome e preço.
4. Selecionar formato.
5. Gerar imagem.
6. Visualizar.
7. Baixar PNG.
8. Copiar link de afiliado.

Preserve o compositor real existente.

Não utilize uma prévia HTML como substituição do arquivo gerado.

Quero somente um modelo profissional, adaptado para:

- Stories e Status: 1080 × 1920.
- Feed quadrado: 1080 × 1080.
- Feed vertical: 1080 × 1350.

A fotografia precisa estar integrada à composição.

Não distorça ou descaracterize o produto.

Preserve personalização simples da marca.

Não volte a criar editor avançado ou biblioteca enorme de modelos.

## 32. BOT PRIVADO

Preserve a funcionalidade do bot privado.

O operador autorizado envia um link.

O bot responde com duas opções:

1 — Criar oferta.

2 — Criar arte.

Utilize os mesmos serviços do painel.

A opção de oferta retorna o texto promocional.

A opção de arte retorna a imagem e o link quando suportado pelo transporte autorizado.

Preserve a whitelist.

Não responda contatos não autorizados.

Não transforme o bot privado em um sistema de atendimento complexo.

## 33. LANDING PAGE — RECONSTRUÇÃO OBRIGATÓRIA

A landing page atual continua ruim.

Já apresentei vários prints mostrando:

- Layout torto.
- Hero deslocado para a esquerda.
- Espaço enorme e vazio à direita.
- Imagens repetidas.
- Imagens sem relação com as funcionalidades.
- Tipografia mal distribuída.
- Textos pequenos.
- Aparência de template genérico gerado por IA.

Não quero outra alteração superficial.

Reconstrua a composição da landing.

Analise o problema real do layout atual, incluindo CSS, containers, grids, breakpoints, margens e alinhamento.

Não quero que a primeira seção ocupe somente metade da tela sem justificativa.

Todos os elementos deverão estar corretamente centralizados dentro de uma estrutura consistente.

## 34. REFERÊNCIAS DA LANDING

Utilize como referência de qualidade visual:

- Linear.
- Raycast.
- Vercel.
- Sites premium de SaaS de automação.

Não copie integralmente suas marcas, textos ou layouts.

Quero uma identidade própria do Filiauto.

Características:

- Fundo preto.
- Iluminação roxa sofisticada.
- Gradientes discretos.
- Tipografia moderna.
- Espaçamento profissional.
- Composição equilibrada.
- Animações suaves.
- Elementos reais do produto.

Não utilize efeitos neon exagerados.

Não utilize visual gamer.

Não utilize desenhos genéricos de robôs ou imagens sem relação com afiliados.

## 35. CABEÇALHO DA LANDING

O cabeçalho deverá apresentar:

- Logo Filiauto.
- Entrar.
- Cadastrar.

Quando o visitante estiver autenticado, utilize a ação correspondente para acessar sua operação.

Preserve a navegação funcional.

Não crie um menu público com dezenas de opções.

O cabeçalho deverá estar corretamente alinhado com o container das demais seções.

## 36. HERO

Quero um título centralizado:

"Filiauto, a melhor plataforma para afiliados".

Preserve essa escolha no ambiente de desenvolvimento e revise a alegação comparativa antes de eventual publicação comercial.

Subtítulo sugerido:

"Encontre produtos, prepare suas ofertas e automatize seus grupos em um só lugar."

CTA principal:

"Experimentar o Filiauto".

Não quero dois botões principais competindo.

O título deverá utilizar tipografia profissional.

Não comprima o texto desnecessariamente.

Não force quebras de linha inadequadas.

O fundo deverá possuir iluminação roxa elegante e animação discreta.

A demonstração visual deverá parecer parte da composição, e não um card jogado embaixo do título.

## 37. DEMONSTRAÇÃO DA AUTOMAÇÃO NA LANDING

Crie uma representação visual sofisticada do funcionamento do Filiauto.

Fluxo demonstrativo:

Shopee.

Produto encontrado.

Mensagem preparada.

Oferta adicionada à fila.

Contagem regressiva.

Mensagem aparecendo em um grupo fictício.

Utilize componentes reais ou representações em HTML, CSS e SVG.

Não quero uma imagem estática genérica fingindo ser o painel.

Adicione animações coerentes:

- Produtos surgindo.
- Conexões entre etapas.
- Mensagens sendo preparadas.
- Indicadores atualizando.
- Ofertas aparecendo no grupo fictício.

As animações deverão ser leves.

Evite consumo desnecessário de CPU.

Respeite prefers-reduced-motion.

A demonstração deverá funcionar sem cadastro e sem credenciais reais.

Identifique discretamente os dados demonstrativos.

## 38. IMAGENS REAIS NA LANDING

Este requisito é obrigatório.

Pare de utilizar a mesma fotografia em todas as seções.

Cada seção deverá possuir uma demonstração visual coerente com sua finalidade.

Exemplos:

GARIMPO:

Uma lista de produtos reais e variados.

OFERTAS MANUAIS:

Uma demonstração de leitura de links e produtos identificados.

AUTOMAÇÃO:

Uma fila com produtos diferentes, horários e controles.

ARTES:

Uma arte promocional realmente produzida pelo compositor do Filiauto utilizando dados de exemplo.

RESULTADOS:

Indicadores demonstrativos e gráficos coerentes.

Utilize fotografias autorizadas de produtos.

Não reutilize a mesma Air Fryer ou o mesmo fone em todas as seções.

Garanta correspondência entre imagem, nome e produto demonstrado.

Prefira utilizar componentes reais da aplicação.

Não mostre dados reais de clientes, números privados ou suas conversas.

Não utilize imagens geradas por IA para representar produtos reais.

## 39. SEÇÕES DA LANDING

Quero uma landing de tamanho médio e visualmente interessante.

Não quero cinco cards minúsculos com textos quase ilegíveis.

Use seções com demonstrações maiores.

A landing deverá possuir:

- Hero.
- Demonstração do funcionamento.
- Apresentação visual dos principais recursos.
- Planos.
- Rodapé.

As descrições deverão ser curtas.

O foco deve estar na demonstração do produto.

Não transforme a página em uma documentação.

## 40. PLANOS

Preserve as decisões comerciais existentes.

GRATUITO:

- Acesso gratuito permanente.
- Um grupo.
- Operação manual.
- Garimpo limitado.
- Artes limitadas.
- Resultados básicos.

FILIAUTO PRO:

- R$ 29,90 mensais como preço provisório.
- Mais grupos.
- Múltiplas conexões conforme limites.
- Automação.
- Mais ofertas.
- Mais artes.
- Personalização.
- Resultados completos dentro do escopo simplificado.

Preserve:

- Trial de três dias.
- Assinatura anual configurável.
- Limites administrativos.

Não invente preço anual definitivo.

Não invente limites comerciais ainda não definidos.

Arquive planos antigos sem excluir históricos ou direitos adquiridos.

Não realize cobranças reais.

## 41. CADASTRO E CONFIGURAÇÃO INICIAL

Preserve a sequência definida:

Cadastro.

Escolha do plano.

Configuração inicial.

As etapas da configuração inicial:

1. Shopee.
2. WhatsApp.
3. Grupo.

Cadastro por nome, e-mail e senha.

Login Google quando configurado oficialmente.

Modo manual disponível sem API Shopee.

Não exija WhatsApp conectado para simplesmente criar ofertas e artes.

Para publicações reais, preserve os requisitos de conexão, autorização e destino.

Não volte a criar onboarding de dez etapas.

## 42. DASHBOARD

Preserve uma página inicial simples.

Mostre:

- Vendas.
- Comissões.
- Ofertas enviadas.
- Ofertas pendentes.
- Grupos.
- Situação das rotinas.
- Estado das conexões.

Mantenha atalhos para as principais funcionalidades.

Diferencie operação manual e automática.

Não invente valores financeiros.

Não apresente indicadores internos de infraestrutura para clientes comuns.

Não transforme o dashboard em uma central administrativa.

## 43. RESULTADOS

Preserve uma página simples com:

- Vendas.
- Comissões.
- Produtos mais vendidos.
- Histórico por período.
- Gráfico simples, quando útil.

Diferencie:

- Comissão estimada.
- Comissão confirmada.
- Comissão efetivamente recebida, quando comprovada.

Não invente atribuições por grupo.

Não crie relatórios financeiros empresariais.

Mantenha importação de dados existente quando necessária.

## 44. CONFIGURAÇÕES

Centralize as configurações existentes.

Utilize cards claros para:

- WhatsApp.
- Shopee.
- IA opcional.
- Minha marca.
- Modelo de mensagem.
- Bot privado.
- Segurança.

Não exponha parâmetros técnicos desnecessários.

Não duplique configurações já presentes em outros locais.

Preserve os mecanismos internos necessários.

## 45. ADMINISTRAÇÃO GLOBAL

Preserve o painel administrativo separado.

Não redefina meu proprietário administrativo.

Não repita o bootstrap.

Preserve MFA e controles de acesso.

Mantenha:

- Clientes.
- Planos.
- Assinaturas.
- Preços.
- Limites.
- Cupons.
- Concessão de acesso.
- Suspensão.
- Status das integrações.
- Receita.
- Saúde da plataforma.

Não exponha credenciais privadas de clientes.

Não misture o painel administrativo com a operação cotidiana do afiliado.

## 46. DEMONSTRAÇÃO E OPERAÇÃO REAL

Preserve um ambiente demonstrativo coerente.

Quero poder experimentar funcionalidades sem depender de todas as integrações externas.

Entretanto, não substitua funcionalidades reais permanentemente por demonstrações.

Um teste simulado não comprova que uma integração externa funciona.

Separe dados, conexões, filas, resultados e publicações demonstrativas dos reais.

Utilize um indicador discreto de demonstração.

Não espalhe explicações técnicas repetitivas pelas páginas.

Não permita envios externos ou cobranças acidentais.

## 47. PRESERVAR A BASE EXISTENTE

Não reinicie o desenvolvimento do zero.

Não modifique o Achadinhos JR original.

Não apague bancos, volumes ou dados existentes.

Não altere desnecessariamente a arquitetura que já funciona.

Preserve:

- Autenticação.
- Firebase.
- Persistência.
- Docker.
- Workers.
- Filas.
- Criptografia.
- Isolamento multicliente.
- Planos.
- Assinaturas.
- Controle de acesso.
- Administração.
- Auditoria necessária.
- Histórico.
- Idempotência.

Não exclua mecanismos internos sem verificar suas dependências.

Remova apenas código comprovadamente obsoleto, preservando compatibilidade e segurança.

## 48. ORDEM DE IMPLEMENTAÇÃO

Execute as etapas na seguinte ordem.

FASE A — DIAGNÓSTICO FUNCIONAL

Identifique as causas reais da falha no envio manual e da automação que encontra produtos sem abastecer a fila.

FASE B — CORREÇÃO DO BACKEND

Corrija os problemas de fila, fluxo, estados, agendamento, worker e exclusividade dos modos.

FASE C — AGENDAMENTO

Implemente horários previstos, contagem regressiva consistente e envio antecipado seguro.

FASE D — INTERFACE OPERACIONAL

Aplique layout vertical, simplifique os controles, modernize a fila, as abas e a apresentação dos produtos.

FASE E — GARIMPO E GRUPOS

Corrija as informações comerciais, fotografias, avaliações, taxas de comissão e identificação visual dos grupos.

FASE F — LANDING

Reconstrua completamente a landing, corrigindo alinhamento, composição, tipografia, demonstrações e imagens repetidas.

FASE G — PADRONIZAÇÃO

Padronize os componentes de toda a aplicação sem alterar funcionalidades que já estão corretas.

FASE H — VALIDAÇÃO E ENTREGA

Valide os fluxos principais, corrija regressões e finalize o versionamento.

Não deixe a landing para uma tarefa futura.

Ela faz parte obrigatória desta implementação.

## 49. CRITÉRIOS DE ACEITAÇÃO FUNCIONAL

Uma funcionalidade somente deverá ser considerada concluída quando seu comportamento estiver comprovado de maneira adequada.

Valide:

- Leitura de um link.
- Leitura de múltiplos links.
- Processamento persistente.
- Tratamento de links inválidos.
- Fotografias.
- Geração de mensagens.
- Preservação de links de afiliado.
- Preparação de ofertas manuais.
- Seleção correta do grupo.
- Início e pausa da fila manual.
- Resolução do travamento relatado.
- Aplicação dos filtros do garimpo.
- Seleção automática dos produtos.
- Abastecimento da fila automática.
- Automação sem aprovação individual.
- Exclusividade dos modos por grupo.
- Separação das filas.
- Ausência de publicações duplicadas.
- Horários previstos.
- Contagem regressiva.
- Enviar agora.
- Recálculo de horários.
- Persistência após reinicialização.
- Respeito aos horários e limites.
- Fotografias dos grupos.
- Geração real de PNG.
- Isolamento entre contas.

Utilize dados de teste e transporte simulado para as verificações que não possuam autorização de envio real.

Não utilize grupos reais para disparos de teste sem minha autorização.

## 50. CRITÉRIOS DE ACEITAÇÃO VISUAL

Verifique:

- Ofertas manuais com blocos verticais.
- Automação com blocos verticais.
- Nenhum card principal lado a lado nessas duas páginas.
- Navegação interna modernizada.
- Fila visualmente organizada.
- Fotografias proporcionais.
- Horários legíveis.
- Status sem quebra inadequada.
- Botões consistentes.
- Uma única família tipográfica.
- Garimpo com produtos um abaixo do outro.
- Estrelas e avaliações corretamente apresentadas.
- Preços e comissões organizados.
- Fotos dos grupos.
- Landing corretamente centralizada.
- Ausência de grande espaço vazio injustificado.
- Fotografias variadas na landing.
- Demonstração coerente do produto.
- Layout desktop.
- Layout mobile.

Não considere a tarefa visual concluída apenas porque o build passou.

Faça verificações reais da composição e do DOM.

## 51. METODOLOGIA DE TESTES

Não quero desperdício de tempo com testes repetitivos, geração de centenas de screenshots ou documentação excessiva.

Execute verificações direcionadas.

Utilize testes suficientes para garantir:

- Correção dos problemas relatados.
- Ausência de regressões relevantes.
- Segurança.
- Consistência da fila.
- Concorrência.
- Persistência.
- Responsividade.

Não declare testes aprovados sem execução.

Não execute rebuilds repetitivos sem necessidade.

Não deixe processos auxiliares desnecessários utilizando recursos.

Preserve os ambientes existentes.

Não ative produção.

## 52. DOCUMENTAÇÃO E CONTINUIDADE

Salve esta especificação em:

docs/FILIAUTO_CORRECOES_DEFINITIVAS.md

Atualize:

- AGENTS.md.
- CHECKPOINT_FILIAUTO.md.
- PROGRESSO_FILIAUTO.md.
- PENDENCIAS_FILIAUTO.md.
- TESTES_FILIAUTO.md.

Quando necessário, atualize as referências de produto vigentes.

Identifique instruções anteriores contraditórias como superadas.

Especialmente:

- Aprovação individual obrigatória na automação.
- Blocos principais lado a lado.
- Configuração duplicada de automações.
- Mistura entre manual e automático.
- Landing com imagens repetidas.
- Múltiplos controles de iniciar e pausar.

Não volte a implementar comportamentos já rejeitados.

Atualize o checkpoint após cada etapa significativa.

Se a sessão for interrompida, deixe registrado exatamente o que foi concluído e o que falta executar.

## 53. COMMIT E PUSH PARA O GITHUB — OBRIGATÓRIO

Esta exigência é permanente para todas as tarefas de implementação do Filiauto.

Ao concluir as alterações:

1. Verifique a branch atual.
2. Verifique o repositório remoto.
3. Execute git status.
4. Revise git diff.
5. Confira os testes.
6. Atualize o checkpoint.
7. Verifique se existem informações sensíveis nas alterações.
8. Adicione somente os arquivos relacionados à tarefa.
9. Crie um commit descritivo.
10. Realize o push para o GitHub na branch correta.
11. Confirme a sincronização do commit remoto.

Não utilize git add indiscriminadamente quando existirem alterações alheias.

Não inclua:

- Arquivos .env reais.
- Sessões WhatsApp.
- Tokens.
- Senhas.
- App Secrets.
- Credenciais.
- Bancos privados.
- Dados de clientes.
- Backups.
- Arquivos desnecessários.
- Alterações do Achadinhos JR original.

Não utilize force push.

Não sobrescreva alterações alheias.

Não altere o histórico remoto indevidamente.

Sugestão de commit:

feat: corrige automação e envio manual, moderniza filas e reconstrói landing do Filiauto

Se o push falhar por algum impedimento, preserve o commit local e informe objetivamente o motivo.

Torne essa regra explícita no AGENTS.md.

## 54. ENTREGA FINAL

Ao terminar, deixe o Filiauto disponível no ambiente local existente, quando possível.

Não entregue um relatório enorme.

Quero um resumo objetivo contendo:

- Causa real da falha da automação.
- Causa real do travamento manual.
- Correções implementadas.
- Funcionamento dos horários previstos.
- Funcionamento da contagem regressiva.
- Funcionamento do Enviar agora.
- Estado da separação entre manual e automático.
- Alterações visuais.
- Estado da landing.
- Testes executados.
- Integrações efetivamente verificadas.
- Pendências reais.
- Branch.
- Hash do commit.
- Status do push.
- Link do commit no GitHub.

Não afirme que algo funciona de verdade se somente foi testado em simulação.

## 55. RESULTADO QUE ESPERO

Quando eu abrir o Filiauto, quero encontrar um sistema:

- Simples.
- Bonito.
- Moderno.
- Funcional.
- Consistente.
- Fácil para uma pessoa leiga.
- Visualmente profissional.
- Sem informações desnecessárias.
- Sem estados contraditórios.
- Sem rotinas travadas.

Quero conseguir colar links, preparar ofertas, selecionar um grupo e iniciar a distribuição.

Quero entrar na Automação, configurar o nicho, preço mínimo, prioridade e frequência, apertar Iniciar automação e deixar o bot trabalhar conforme as regras autorizadas.

Não quero aprovar cada produto.

Não quero supervisionar a fila o tempo inteiro.

Quero visualizar quando a próxima oferta será enviada.

Quero conseguir pausar ou antecipar uma oferta de maneira clara.

Quero que a landing represente um produto profissional.

O Filiauto precisa recuperar a praticidade do Achadinhos JR, utilizando uma estrutura SaaS segura e moderna.

Não quero mais soluções provisórias apresentadas como definitivas.

Não entregue apenas planejamento.

Execute as fases, corrija os problemas, preserve o que funciona, valide o resultado e finalize com commit e push para o GitHub.

COMECE A IMPLEMENTAÇÃO.