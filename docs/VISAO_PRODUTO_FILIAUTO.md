> Registro histórico de planejamento ou referência. Para o estado atual, consulte [Checkpoint](CHECKPOINT_FILIAUTO.md) e o [README do Filiauto](../filiauto/README.md).

## Direção vigente — especificação definitiva (19/11/2026)

Leia docs/ESPECIFICACAO_DEFINITIVA_FILIAUTO.md (integral e prioritária para produto). Sete páginas: Início, Meus grupos, Garimpo, Ofertas, Criar arte, Resultados, Configurações. Somente tema escuro; Gratuito permanente e Filiauto Pro demonstrativo 29,90/mês, trial 3 dias, anual a definir. Bot privado: 1 oferta / 2 arte. Preservar proprietário/MFA, históricos/snapshots/dados e engenharia interna necessária. Trechos anteriores incompatíveis abaixo são históricos/superados, não requisitos ativos. Sem screenshots, subagentes, envios reais, cobranças ou produção.

# FILIAUTO — CONTEXTO CENTRAL DO PRODUTO E OBJETIVO COMERCIAL

Antes de continuar o desenvolvimento do Filiauto 2.0, compreenda profundamente a verdadeira proposta deste projeto.

Esta instrução complementa todos os requisitos anteriores e deverá orientar permanentemente as decisões de produto, interface, arquitetura, navegação e implementação.

## 1. O que realmente é o Filiauto

O Filiauto é uma plataforma SaaS de automação comercial para afiliados da Shopee.

Seu principal objetivo é ajudar afiliados a gerar comissões através da divulgação de produtos utilizando seus próprios links de afiliado.

Não é simplesmente um gerenciador de produtos, um editor de imagens, uma ferramenta de relatórios ou um painel administrativo.

Todas essas funcionalidades existem para complementar o objetivo principal: transformar oportunidades de produtos em compras atribuídas ao afiliado.

## 2. Modelo de negócio dos clientes

O cliente do Filiauto geralmente trabalha da seguinte maneira:

1. Cria um ou mais grupos de ofertas no WhatsApp.
2. Define o público e os nichos de cada grupo.
3. Investe, quando desejar, em tráfego pago para atrair membros interessados.
4. As pessoas entram voluntariamente nos grupos.
5. O afiliado divulga ofertas da Shopee nesses grupos.
6. Os participantes acessam os links de afiliado.
7. Quando realizam compras elegíveis, o afiliado recebe comissão.

O Filiauto deverá reduzir o trabalho manual envolvido nessa operação.

O tráfego pago é uma estratégia de aquisição de público utilizada pelo cliente. Não é necessário transformar o Filiauto em um gerenciador de anúncios.

## 3. Principal diferencial do Filiauto

O principal diferencial é a automação da operação de afiliados.

O cliente configura sua operação, seus grupos, seus nichos, seus critérios de seleção e suas preferências.

O Filiauto deverá:

- Buscar produtos relevantes.
- Analisar oportunidades.
- Identificar produtos compatíveis com o público.
- Considerar preço, vendas, avaliação, desconto e comissão.
- Preparar mensagens promocionais.
- Preservar ou gerar links de afiliado conforme contrato autorizado.
- Organizar publicações.
- Distribuir ofertas pelos canais autorizados.
- Acompanhar resultados.

O objetivo é permitir que o afiliado dedique menos tempo às tarefas repetitivas.

## 4. Exemplo prático da automação

Um cliente possui um grupo de WhatsApp especializado em produtos de cozinha.

Ele configura no Filiauto:

- Nome do grupo.
- Nicho de cozinha.
- Termos e categorias relevantes.
- Comissão mínima.
- Avaliação mínima.
- Faixa de preço.
- Quantidade de vendas.
- Horários permitidos.
- Intervalo entre publicações.
- Limite diário.
- Modelo de mensagem.

A automação deverá procurar produtos compatíveis com essas regras, selecionar oportunidades, preparar o conteúdo promocional, verificar as informações comerciais e encaminhar as ofertas à fila de publicação.

Quando o canal estiver autorizado e homologado, realizará as publicações automaticamente.

O cliente não deverá precisar procurar manualmente cada produto, criar cada mensagem ou organizar cada publicação.

## 5. Múltiplos grupos e nichos

Cada cliente poderá possuir diferentes grupos com públicos distintos.

Exemplos:

- Cozinha.
- Casa e decoração.
- Eletrônicos.
- Moda masculina.
- Moda feminina.
- Beleza.
- Produtos para bebês.
- Pets.
- Ferramentas.
- Variedades.

Cada grupo deverá possuir configurações próprias.

O sistema deverá evitar enviar produtos incompatíveis com o nicho configurado.

Permita também grupos de variedades e grupos associados a múltiplos nichos.

## 6. Configuração simplificada da automação

Criar uma automação não deverá exigir conhecimentos técnicos.

O cliente deverá conseguir configurar sua operação através de um fluxo intuitivo:

1. Selecionar o grupo ou destino.
2. Escolher o nicho.
3. Definir critérios de produtos.
4. Definir frequência e horários.
5. Escolher o modelo promocional.
6. Revisar a configuração.
7. Ativar a automação quando o canal estiver elegível.

Não obrigue o cliente a navegar por diversas páginas diferentes para configurar uma única automação.

Reúna as configurações relacionadas em uma experiência integrada.

Permita utilizar configurações recomendadas e personalizá-las posteriormente.

## 7. Garimpo inteligente

O garimpo é uma funcionalidade central, não secundária.

Sua finalidade é encontrar oportunidades comerciais que possam gerar conversões e comissões.

O garimpo deverá considerar:

- Compatibilidade com o público.
- Preço.
- Comissão estimada.
- Percentual de comissão.
- Histórico de vendas.
- Avaliações.
- Desconto confirmado.
- Disponibilidade.
- Repetição de produtos.
- Histórico de divulgação.
- Limites e critérios do cliente.

Não selecione produtos exclusivamente pela maior comissão.

Um produto com comissão elevada, mas baixa relevância para o público, pode apresentar desempenho inferior.

Utilize critérios de classificação explicáveis.

Não invente probabilidades de venda ou garantias de conversão.

Exiba fotografias reais dos produtos sempre que disponíveis em fontes autorizadas.

## 8. Mensagens promocionais

A geração de mensagens tem como finalidade divulgar produtos de forma clara, atraente e comercial.

Uma mensagem poderá conter:

- Chamada promocional.
- Nome do produto.
- Preço anterior confirmado.
- Preço atual.
- Cupom confirmado.
- Desconto confirmado.
- Link de afiliado.
- Chamada para ação.
- Aviso sobre possível alteração das condições.
- Identificação publicitária ou de link de afiliado quando aplicável.

Permita personalização por grupo, nicho e cliente.

Não altere informações comerciais verificadas nem invente condições para aumentar conversões.

Não substitua o link de afiliado do cliente por links pertencentes a outras contas.

## 9. Estúdio de artes

O Estúdio existe para complementar a divulgação comercial.

O principal caso de uso é criar artes promocionais para:

- WhatsApp Status.
- Instagram Stories.
- Publicações em redes sociais.
- Compartilhamento de ofertas.

O afiliado informa ou seleciona um produto e o sistema gera uma arte contendo fotografia, nome, preço, identidade visual e demais informações comerciais verificadas.

O link de afiliado deve permanecer associado à oferta.

Facilite copiar o link junto com a arte para publicação no canal escolhido.

Quando a plataforma de destino permitir inserir links clicáveis, explique ou disponibilize o fluxo correspondente.

Não apresente um link desenhado em um PNG como se fosse clicável.

O Estúdio é uma ferramenta adicional de conversão, não o objetivo principal do Filiauto.

## 10. Atendimento privado

O bot privado também existe para facilitar o trabalho do afiliado.

O operador autorizado poderá enviar um link da Shopee e escolher:

1 — Criar uma arte promocional.

2 — Criar uma mensagem promocional.

O sistema deverá preparar o conteúdo utilizando as configurações, identidade e credenciais da operação correspondente.

A whitelist protege o atendimento contra utilização indevida.

O atendimento privado não deverá publicar automaticamente em grupos sem uma ação de distribuição separada e autorizada.

## 11. Relatórios e atribuição

Os relatórios devem ajudar o afiliado a compreender quais estratégias estão gerando resultados.

Priorize:

- Comissões estimadas.
- Comissões confirmadas.
- Vendas atribuídas.
- Produtos com melhor desempenho.
- Grupos com melhor desempenho.
- Nichos com melhor desempenho.
- Histórico de ofertas.
- Comparação de períodos.
- Atribuição por SubID quando efetivamente disponível.
- Cancelamentos e estornos.

O objetivo não é simplesmente mostrar números bonitos.

O objetivo é ajudar o cliente a decidir quais produtos e estratégias merecem maior atenção.

Não confunda comissão potencial de um produto com comissão efetivamente recebida.

Não atribua vendas a grupos sem evidência suficiente.

## 12. Dashboard orientado a resultados

O dashboard deverá ser uma central da operação comercial do afiliado.

Priorize informações como:

- Comissões.
- Vendas.
- Grupos ativos.
- Automações ativas.
- Próximas publicações.
- Ofertas prontas.
- Produtos em destaque.
- Atividade recente.
- Problemas que exigem atenção.
- Situação das integrações.

Ofereça ações rápidas:

- Criar automação.
- Configurar grupo.
- Encontrar produtos.
- Colar link de afiliado.
- Criar arte.
- Consultar resultados.

Evite utilizar informações técnicas ou administrativas como principais indicadores.

## 13. Navegação orientada ao objetivo comercial

Organize o sistema em torno da rotina do afiliado.

A navegação principal deverá priorizar:

- Visão geral.
- Grupos e automações.
- Garimpo.
- Ofertas.
- Estúdio de artes.
- Resultados.

Integrações, equipe, segurança, assinatura e demais configurações deverão permanecer acessíveis, mas não dominar a operação diária.

O cliente deverá conseguir entender rapidamente o que precisa fazer para configurar uma automação.

Não crie páginas desnecessárias para funcionalidades que deveriam estar agrupadas.

## 14. Comunicação comercial da landing page

Reformule os textos comerciais para refletir a verdadeira proposta.

Referência de posicionamento:

"Automatize sua operação de afiliados."

Referência de título:

"Seu grupo de ofertas, trabalhando por você."

Referência de subtítulo:

"Encontre produtos da Shopee, prepare ofertas personalizadas e organize a divulgação dos seus links de afiliado em uma única plataforma."

Destaque:

- Garimpo inteligente.
- Automação por grupo e nicho.
- Mensagens promocionais.
- Artes para Stories e Status.
- Links de afiliado.
- Acompanhamento de comissões.
- Economia de trabalho manual.

Não prometa renda garantida, vendas automáticas garantidas ou integrações ainda não homologadas.

A comunicação deve transmitir o potencial do produto sem apresentar capacidades simuladas como reais.

## 15. WhatsApp como requisito central

A automação de grupos convencionais do WhatsApp é uma parte central da proposta comercial original.

Não trate a ausência de um transporte real homologado como uma pequena pendência irrelevante.

Preserve esse requisito como prioridade de produto.

A solução deverá permitir uma operação sustentável, segura e compatível com as políticas e capacidades autorizadas dos fornecedores.

Considere consentimento, limites de frequência, preferências do público, possibilidade de interrupção e prevenção de mensagens indesejadas.

Não utilize mecanismos de evasão de políticas.

Não apresente envio manual, compartilhamento assistido ou simulador como automação real.

Enquanto uma solução autorizada para grupos convencionais não estiver comprovada, mantenha o bloqueio explícito e desenvolva as demais funcionalidades independentes.

A ativação real dessa capacidade exige homologação específica antes da comercialização da proposta completa.

## 16. Prioridades do produto

Classifique as funcionalidades da seguinte forma.

PRIORIDADE MÁXIMA:

- Integração Shopee.
- Links de afiliado.
- Garimpo.
- Grupos e nichos.
- Automações.
- Mensagens promocionais.
- Fila de distribuição.
- Integração WhatsApp autorizada.

PRIORIDADE ALTA:

- Estúdio de artes.
- Atendimento privado.
- Relatórios.
- Atribuição.
- Identidade visual.
- Biblioteca de ofertas.

FUNCIONALIDADES DE SUPORTE:

- Equipe.
- Segurança.
- Notificações.
- Chamados.
- Configurações.
- Assinaturas.
- Administração global.

Todas são importantes, mas o produto não deve perder seu foco principal.

## 17. Princípio de decisão

Sempre que estiver criando uma página, funcionalidade, configuração ou componente, pergunte:

Esta implementação ajuda o afiliado a encontrar boas oportunidades, divulgar seus links, organizar sua operação ou compreender suas comissões?

Caso contrário, avalie se realmente é necessária.

Não transforme o Filiauto em um sistema genérico de gestão empresarial.

Priorize simplicidade, automação, produtividade e utilidade comercial.

## 18. Continuidade do desenvolvimento

Salve este documento integralmente em:

docs/VISAO_PRODUTO_FILIAUTO.md

Atualize AGENTS.md para estabelecer a leitura obrigatória dessa visão de produto antes de alterações relevantes.

Adicione essa referência ao CHECKPOINT_FILIAUTO.md e ao megaprompt Filiauto 2.0.

Ajuste as implementações em andamento para refletir essa proposta.

Não reinicie o projeto.

Preserve tudo que já funciona.

Mantenha a identidade visual roxa e preta, o redesign premium, os planos demonstrativos e a separação entre cliente e administrador.

Continue utilizando a metodologia de desenvolvimento rápido, sem screenshots, relatórios redundantes ou testes repetitivos.

Nenhuma autorização para despesas, cobranças, envios reais ou ativação de produção é concedida por este documento.

O objetivo final é construir uma plataforma especializada em automação de afiliados da Shopee, orientada à geração de oportunidades de comissão.