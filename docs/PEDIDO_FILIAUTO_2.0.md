> Registro histórico de planejamento ou referência. Para o estado atual, consulte [Checkpoint](CHECKPOINT_FILIAUTO.md) e o [README do Filiauto](../filiauto/README.md).

## Direção vigente — especificação definitiva (19/11/2026)

Leia docs/ESPECIFICACAO_DEFINITIVA_FILIAUTO.md (integral e prioritária para produto). Sete páginas: Início, Meus grupos, Garimpo, Ofertas, Criar arte, Resultados, Configurações. Somente tema escuro; Gratuito permanente e Filiauto Pro demonstrativo 29,90/mês, trial 3 dias, anual a definir. Bot privado: 1 oferta / 2 arte. Preservar proprietário/MFA, históricos/snapshots/dados e engenharia interna necessária. Trechos anteriores incompatíveis abaixo são históricos/superados, não requisitos ativos. Sem screenshots, subagentes, envios reais, cobranças ou produção.

# FILIAUTO 2.0 — REDESIGN COMPLETO, EXPERIÊNCIA COMERCIAL E REVISÃO FUNCIONAL

## 1. Contexto e objetivo

Você é o desenvolvedor responsável pelo Filiauto, uma plataforma SaaS brasileira destinada a afiliados da Shopee, com ferramentas de descoberta de produtos, distribuição de ofertas, geração de artes, inteligência artificial, gerenciamento de destinos, automações, relatórios e assinaturas.

As fases F1 até F7 possuem implementação técnica em sandbox, com dependências externas ainda pendentes.

A base funcional existente deve ser preservada, porém o resultado visual e a experiência de utilização atuais não foram aprovados pelo proprietário.

O sistema atualmente apresenta problemas importantes:

- Interface com aparência genérica.
- Identidade visual verde que não corresponde mais à proposta desejada.
- Landing page pouco atrativa.
- Textos comerciais pouco objetivos.
- Demonstração excessivamente simples.
- Formulários com aparência básica.
- Aproveitamento ruim do espaço.
- Navegação ainda confusa.
- Falta de diferenciação visual suficiente entre cliente e administrador.
- Páginas que parecem ferramentas técnicas, e não um produto comercial.
- Garimpo sem destaque adequado para as fotografias dos produtos.
- Experiência de contratação pouco refinada.
- Configurações e integrações que precisam ser mais intuitivas.

O objetivo desta execução é transformar o projeto no FILIAUTO 2.0.

Não quero apenas uma troca de CSS ou uma mudança superficial de cores.

Quero uma reformulação estrutural da experiência visual, navegação e utilização, preservando a engenharia funcional já desenvolvida.

Você está autorizado a reconstruir componentes do frontend, layouts, páginas, estilos, navegação e fluxos de interação quando necessário.

Não reconstrua o backend inteiro sem justificativa.

Não entregue somente um plano. Implemente efetivamente.

---

# 2. Regras de desenvolvimento rápido

Preserve a metodologia rápida registrada no AGENTS.md.

Regras:

- Não gere screenshots automaticamente.
- Não produza galerias de evidências.
- Não gere dezenas de artes demonstrativas.
- Não execute testes completos a cada alteração pequena.
- Utilize testes direcionados.
- Preserve os testes existentes.
- Mantenha testes críticos de segurança, autorização, pagamentos e isolamento.
- Execute regressões completas quando o impacto das alterações justificar.
- Não recrie containers desnecessariamente.
- Não releia documentos históricos completos sem necessidade.
- Não produza relatórios extensos.
- Não utilize subagentes sem autorização.
- Não desperdice tokens explicando antecipadamente cada alteração.
- Priorize implementação.
- Resolva decisões técnicas reversíveis autonomamente.
- Não pare após reformular uma única página.
- Avance pelos módulos em sequência.

Caso a execução seja interrompida por quota ou contexto, registre um checkpoint objetivo e indique a próxima tarefa concreta.

---

# 3. Nova identidade visual

Substitua completamente a identidade visual verde pela nova identidade roxa e preta.

## Paleta sugerida

Dark mode:

- Fundo principal: #09090F
- Fundo secundário: #101018
- Sidebar: #11111B
- Cards: #171722
- Superfícies elevadas: #1D1D2A
- Roxo principal: #8B5CF6
- Roxo secundário: #7C3AED
- Roxo luminoso: #A78BFA
- Roxo suave: #C4B5FD
- Bordas: #2B2B3C
- Texto principal: #F5F3FF
- Texto secundário: #A1A1B5
- Texto discreto: #717185

Cores semânticas:

- Sucesso: verde.
- Erro: vermelho.
- Atenção: âmbar.
- Informação: azul.

O verde não deverá permanecer como cor principal da marca.

Utilize variações da paleta quando necessário para garantir contraste e acessibilidade.

## Light mode

Mantenha um tema claro bem trabalhado, baseado em branco, cinza suave, lavanda e roxo.

O tema claro não deve parecer uma versão improvisada do escuro.

A identidade roxa deve continuar consistente.

O tema escuro deverá ser a referência visual principal do redesign.

---

# 4. Design system centralizado

Crie ou reformule um design system reutilizável.

Centralize:

- Cores.
- Espaçamentos.
- Tipografia.
- Bordas.
- Sombras.
- Elevação.
- Estados de interação.
- Opacidades.
- Animações.
- Breakpoints.
- Ícones.
- Tamanhos de componentes.

Padronize:

- Buttons.
- Inputs.
- Selects.
- Checkboxes.
- Radio buttons.
- Switches.
- Cards.
- Badges.
- Tooltips.
- Dropdowns.
- Modais.
- Drawers.
- Tabs.
- Breadcrumbs.
- Tabelas.
- Paginação.
- Avatares.
- Skeletons.
- Alertas.
- Toasts.
- Comandos de ação.
- Empty states.
- Error states.

Utilize CSS variables ou arquitetura equivalente.

Evite repetir estilos diferentes para componentes com a mesma finalidade.

Nenhuma página deve parecer pertencente a outro sistema.

---

# 5. Tipografia

Melhore significativamente a hierarquia tipográfica.

Utilize fonte moderna, preferencialmente Inter, Geist ou outra equivalente com licença apropriada e assets locais.

A tipografia deverá apresentar:

- Títulos fortes.
- Subtítulos claros.
- Textos confortáveis.
- Labels legíveis.
- Valores financeiros destacados.
- Números com alinhamento tabular quando necessário.
- Hierarquia visual consistente.

Evite:

- Fontes excessivamente pequenas.
- Textos comprimidos.
- Títulos gigantes em espaços inadequados.
- Labels com contraste insuficiente.
- Excesso de negrito.
- Parágrafos comerciais longos e pouco objetivos.

A interface deve ser confortável em telas de notebooks e monitores grandes.

---

# 6. Identidade da marca Filiauto

Reformule a apresentação da marca.

Crie uma identidade coerente com a plataforma roxa e preta.

Melhore:

- Logotipo textual.
- Símbolo.
- Favicon.
- Ícone da aplicação.
- Versão reduzida da sidebar.
- Versões para fundo claro e escuro.

Utilize SVG otimizado quando apropriado.

A marca deve transmitir automação, organização, tecnologia e profissionalismo.

Evite aparência de marca gamer ou excesso de efeitos neon.

Preserve o nome Filiauto.

---

# 7. Animações e microinterações

Implemente animações modernas e discretas.

Utilize CSS e componentes leves prioritariamente.

Implemente:

- Entrada suave de elementos.
- Transições entre páginas.
- Hover com elevação discreta.
- Destaque de botões.
- Feedback de clique.
- Animações em menus.
- Expansão e recolhimento da sidebar.
- Transições entre abas.
- Modais com abertura suave.
- Drawers.
- Skeleton loading.
- Indicadores de progresso.
- Toasts animados.
- Animações discretas em gráficos.
- Feedback de sucesso.
- Transições entre estados vazios e carregados.

Na landing page:

- Gradientes suaves.
- Iluminação roxa de fundo.
- Elementos decorativos abstratos.
- Cards flutuantes discretos.
- Animações de entrada conforme a rolagem.
- Demonstração visual de fluxo.
- Microinterações nos cards de funcionalidades.

Evite animações exageradas, piscantes ou que prejudiquem a navegação.

Respeite prefers-reduced-motion.

Não adicione bibliotecas pesadas sem necessidade.

---

# 8. Separação das experiências

O Filiauto deverá possuir quatro experiências claramente distintas.

## Experiência pública

- Landing page.
- Funcionalidades.
- Planos.
- Demonstração.
- FAQ.
- Contato.
- Login.
- Cadastro.

## Experiência de contratação

- Escolha de plano.
- Criação de conta.
- Confirmação de e-mail.
- Checkout.
- Teste gratuito.
- Confirmação de acesso.
- Onboarding.

## Experiência do cliente

- Operação individual.
- Configuração de integrações.
- Ofertas.
- Garimpo.
- Grupos.
- Automações.
- Estúdio.
- Resultados.
- Configurações.
- Conta.

## Experiência do proprietário

- Administração global.
- Clientes.
- Planos.
- Assinaturas.
- Financeiro.
- Suporte.
- Integrações e capacidades.
- Segurança.
- Configurações comerciais.
- Saúde da plataforma.

Não misture visualmente essas experiências.

Utilize layouts e componentes de navegação adequados a cada finalidade.

---

# 9. Landing page — reconstrução completa

A landing page atual não foi aprovada.

Reconstrua completamente sua composição visual e comercial.

A página deverá parecer um SaaS moderno de qualidade profissional.

Utilize largura de conteúdo consistente, bom ritmo vertical, sessões visualmente diferenciadas e excelente responsividade.

## 9.1 Cabeçalho

Crie um cabeçalho moderno, preferencialmente sticky.

Inclua:

- Marca Filiauto.
- Funcionalidades.
- Como funciona.
- Planos.
- Demonstração.
- Perguntas frequentes.
- Entrar.
- Começar agora.

O botão principal deverá possuir destaque visual.

Substitua links sublinhados genéricos por uma navegação cuidadosamente estilizada.

No mobile, utilize um menu responsivo.

O seletor de tema deve ser discreto, preferencialmente por ícone.

## 9.2 Hero principal

Crie uma primeira seção impactante.

Utilize uma proposta de valor clara para afiliados da Shopee.

Referência de texto:

"Transforme seus links em ofertas que vendem."

Subtítulo sugerido:

"Encontre produtos, crie mensagens e artes promocionais e organize sua operação de afiliado em uma única plataforma."

Adapte o texto às capacidades efetivamente disponíveis, sem prometer aumento garantido de vendas.

O hero deverá possuir:

- Badge discreto identificando o segmento.
- Título comercial forte.
- Subtítulo objetivo.
- Botão principal para começar.
- Botão secundário para explorar a demonstração.
- Preview visual sofisticado da plataforma.
- Fundo com iluminação roxa sutil.
- Elementos gráficos que remetam à organização de ofertas.

Não utilize apenas um formulário simples com um caderno fictício como elemento principal.

Crie uma demonstração visual em HTML/CSS baseada nos componentes reais do Filiauto.

Exemplos:

- Card de produto.
- Prévia de mensagem.
- Prévia de arte promocional.
- Indicadores demonstrativos claramente identificados.
- Cards de automação e organização.
- Fluxo visual de um link sendo transformado em oferta.

Não use screenshots obrigatórios nem métricas inventadas como prova de desempenho real.

## 9.3 Identificação do público

Crie uma seção explicando para quem o Filiauto foi desenvolvido.

Exemplos:

- Afiliados iniciantes.
- Administradores de grupos de ofertas.
- Criadores de conteúdo promocional.
- Operações com múltiplos nichos.
- Afiliados que precisam organizar produtos e comissões.

Utilize cards modernos com ícones.

## 9.4 Benefícios principais

Crie uma seção visualmente forte com os principais benefícios.

- Menos trabalho repetitivo.
- Organização de produtos.
- Descoberta de oportunidades.
- Criação de conteúdo promocional.
- Personalização de identidade.
- Centralização das operações.
- Acompanhamento de resultados.

Não invente percentuais de economia ou crescimento.

## 9.5 Como funciona

Mostre um fluxo simplificado:

1. Configure sua operação.
2. Conecte a Shopee conforme disponibilidade.
3. Encontre ou adicione produtos.
4. Gere mensagens e artes.
5. Organize suas ofertas e distribua pelos canais elegíveis.
6. Acompanhe seus resultados.

Utilize ilustrações de interface, ícones e pequenos previews.

## 9.6 Funcionalidades

Crie uma seção de funcionalidades no estilo bento grid.

Utilize cards de tamanhos variados, mostrando:

- Garimpo inteligente.
- Biblioteca de ofertas.
- Estúdio de artes.
- Inteligência artificial.
- Grupos e nichos.
- Automações.
- Calendário.
- Relatórios.
- Integrações.

Cada card deverá comunicar claramente sua finalidade.

Utilize elementos visuais inspirados na interface real.

Não use apenas caixas contendo título e parágrafo.

## 9.7 Demonstração do produto

Crie uma demonstração visual significativamente melhor.

Permita explorar:

- Dashboard.
- Descoberta de produtos.
- Preparação de uma oferta.
- Geração de mensagem.
- Prévia de uma arte.
- Organização da biblioteca.
- Exemplo de resultados.

Utilize dados fictícios claramente identificados.

A demonstração deve ser atraente e próxima da experiência real.

Não permita acesso a dados de clientes ou execução externa de integrações.

Não apresente uma prévia HTML como PNG gerado pelo compositor real.

## 9.8 Planos

Crie uma seção de preços profissional.

Inclua:

- Alternância mensal e anual.
- Cards comparáveis.
- Nome do plano.
- Descrição.
- Preço.
- Benefícios.
- Limites.
- Período de teste.
- Botão de contratação.
- Comparação detalhada.
- Identificação de plano recomendado quando configurado pelo administrador.

O preço anual deverá informar claramente o valor total e condições de cobrança.

Não invente economia percentual.

Calcule somente a diferença dos valores efetivamente configurados.

Os preços e benefícios devem ser carregados do backend.

## 9.9 FAQ

Reformule a seção de perguntas frequentes.

Utilize accordions modernos.

Inclua perguntas relacionadas a:

- Como funciona o Filiauto.
- Integração Shopee.
- Integração WhatsApp.
- Inteligência artificial.
- Criação de artes.
- Período de teste.
- Planos.
- Cancelamento.
- Segurança.
- Suporte.

Responda com linguagem simples.

Não anuncie como disponível uma integração bloqueada.

## 9.10 CTA final

Crie uma seção final impactante, incentivando o usuário a conhecer ou experimentar a plataforma.

Utilize gradiente roxo discreto, título claro e botão principal.

## 9.11 Rodapé

Crie um rodapé profissional com colunas organizadas.

Inclua:

- Marca.
- Descrição resumida.
- Produto.
- Funcionalidades.
- Planos.
- Ajuda.
- Contato.
- Termos.
- Privacidade.
- Login.

Contatos e redes sociais deverão ser configuráveis.

Não invente informações comerciais.

---

# 10. Login e cadastro

O login e cadastro atuais precisam de melhoria significativa.

Crie experiências modernas, visualmente equilibradas e fáceis de compreender.

## Login

Inclua:

- Logotipo.
- Título de boas-vindas.
- E-mail.
- Senha.
- Mostrar/ocultar senha.
- Recuperação de acesso.
- Confirmação de e-mail pendente.
- Botão principal.
- Link para criar conta.

Utilize mensagens de erro claras.

Não exponha informações que facilitem enumeração de contas.

## Cadastro

Inclua:

- Nome.
- E-mail.
- Senha.
- Confirmação da senha.
- Indicador de requisitos da senha.
- Plano selecionado.
- Período.
- Aceite explícito dos termos e privacidade aplicáveis.
- Botão de criação de conta.

A escolha feita anteriormente na landing deve ser preservada.

Não obrigue o cliente a selecionar o plano novamente sem necessidade.

Não ofereça login social decorativo sem integração funcional.

---

# 11. Fluxo completo de contratação

O cliente deve seguir um caminho lógico:

Landing → Plano → Cadastro → Confirmação de e-mail → Checkout ou trial → Liberação pelo backend → Onboarding → Painel.

Crie indicadores de progresso quando úteis.

A experiência não deve apresentar configurações de cobrança técnica antes de o cliente entender o plano escolhido.

## Checkout

Crie uma página moderna de checkout.

Utilize dois blocos principais:

- Informações e forma de pagamento.
- Resumo do pedido.

Mostre:

- Plano escolhido.
- Período.
- Preço.
- Desconto válido.
- Cupom opcional.
- Benefícios resumidos.
- Valor total.
- Condições de renovação.
- Próxima cobrança quando aplicável.

Preserve o sandbox.

Não capture dados reais de cartão.

Não execute cobranças reais.

A aprovação deverá continuar dependendo do backend.

## Estados financeiros

Crie telas claras para:

- Pagamento pendente.
- Pagamento aprovado.
- Falha.
- Assinatura ativa.
- Trial ativo.
- Trial expirado.
- Assinatura cancelada.
- Assinatura expirada.
- Regularização.

Não permita que a simples manipulação do frontend libere acesso operacional.

---

# 12. Planos iniciais de teste

Cadastre automaticamente, de forma idempotente e exclusivamente no sandbox, três planos demonstrativos.

## Starter

Preço mensal ilustrativo: R$ 29,90.

Preço anual ilustrativo: R$ 299,00.

Limites iniciais sugeridos:

- Uma operação.
- Um membro.
- Dois destinos.
- Biblioteca com 300 ofertas.
- 100 gerações de arte por mês.
- Garimpo básico.
- Templates essenciais.
- Relatórios básicos.

## Pro

Preço mensal ilustrativo: R$ 59,90.

Preço anual ilustrativo: R$ 599,00.

Limites iniciais sugeridos:

- Uma operação.
- Três membros.
- Dez destinos.
- Biblioteca com 2.000 ofertas.
- 500 gerações de arte por mês.
- Garimpo avançado.
- Cinco famílias de artes.
- Modelos personalizados.
- Automações elegíveis.
- Relatórios avançados.

## Business

Preço mensal ilustrativo: R$ 99,90.

Preço anual ilustrativo: R$ 999,00.

Limites iniciais sugeridos:

- Uma operação.
- Cinco membros.
- 30 destinos.
- Biblioteca com 10.000 ofertas.
- 1.500 gerações de arte por mês.
- Estúdio completo.
- Recursos avançados de organização.
- Relatórios completos.
- Automações elegíveis.
- Suporte prioritário quando operacionalmente disponível.

Configure inicialmente sete dias de teste gratuito, editáveis pelo administrador.

Esses valores e benefícios são apenas demonstrativos e deverão estar claramente identificados no sandbox.

Adapte as cotas ao contrato já implementado.

Se alguma unidade de quota sugerida não for suportada atualmente, não anuncie o limite como funcional antes de implementá-lo e validá-lo.

Não crie privilégios comerciais que ultrapassem as capacidades autorizadas dos canais.

Não sobrescreva preços, planos ou configurações existentes do usuário.

Crie seeds identificados, versionados e idempotentes.

Todos os planos, preços, limites, vantagens, períodos e estados de publicação deverão ser editáveis pelo administrador.

Permita selecionar quais planos aparecem publicamente.

Nenhum desses valores constitui aprovação comercial definitiva.

---

# 13. Administrador principal

O proprietário indicado para o ambiente atual de desenvolvimento é:

e-mail autorizado da administração local

Prepare essa identidade como destinatária autorizada do bootstrap administrativo.

O objetivo é permitir que o proprietário utilize sua própria conta para acessar e conferir o painel global.

Regras obrigatórias:

- Não conceda privilégios apenas porque uma conta informou esse e-mail.
- Exija confirmação da identidade da conta.
- Utilize o bootstrap seguro existente.
- Vincule o acesso ao UID verificado.
- Preserve TOTP e MFA.
- Não desabilite as proteções existentes.
- Não invente senha.
- Não gere senha fixa.
- Não imprima segredos nos relatórios.
- Não substitua um administrador existente silenciosamente.
- Não conceda automaticamente membership nas operações dos clientes.
- Preserve a existência de um único proprietário global.

Se for necessário concluir uma etapa manual de ativação, deixe a configuração preparada e informe ao proprietário exatamente como ativar sua conta pelo procedimento seguro existente.

No ambiente local, utilize o emulador de autenticação e deixe claro que essa identidade ainda não representa uma identidade de produção homologada.

Não trate o endereço de e-mail sozinho como prova de propriedade.

---

# 14. Separação do painel do administrador e do cliente

O superadministrador e o cliente comum devem possuir experiências claramente diferentes.

## Cliente

Acessa exclusivamente sua operação, suas ofertas, suas configurações, integrações, resultados e assinatura.

## Proprietário global

Acessa um painel separado para administrar a plataforma.

Ao entrar com uma identidade administrativa validada, ofereça acesso claro ao painel administrativo.

Se o proprietário possuir uma operação própria autorizada, permita alternar explicitamente entre:

- Administração do Filiauto.
- Minha operação.

Não misture os dois contextos.

O seletor não pode alterar permissões de forma implícita.

Não permita que o administrador global visualize segredos dos clientes.

---

# 15. Painel administrativo global — redesign completo

Crie uma interface administrativa própria, mais robusta, porém organizada.

Utilize a identidade roxa e preta com indicação discreta do contexto administrativo.

Sidebar sugerida:

- Visão geral.
- Clientes.
- Planos.
- Assinaturas.
- Financeiro.
- Suporte.
- Plataforma.
- Configurações.
- Segurança.

## Dashboard administrativo

Exiba informações disponíveis sobre:

- Total de clientes.
- Clientes ativos.
- Clientes em trial.
- Clientes suspensos.
- Assinaturas ativas.
- Assinaturas canceladas.
- Receita recorrente calculável.
- Receita mensal.
- Receita anual.
- Pagamentos pendentes.
- Chamados abertos.
- Saúde dos serviços.
- Eventos recentes.
- Alertas importantes.

Diferencie claramente métricas reais de sandbox, dados simulados e informações indisponíveis.

Não invente receitas.

## Gestão de clientes

Crie uma tabela moderna com:

- Nome.
- E-mail.
- Operação.
- Plano.
- Status.
- Data de cadastro.
- Consumo.
- Integrações configuradas.
- Última atividade quando disponível.

Inclua:

- Busca.
- Filtros.
- Ordenação.
- Paginação.
- Visualização de detalhes.
- Suspensão.
- Reativação.
- Concessão de benefícios.
- Histórico administrativo.

## Gestão de planos

Permita criar, editar, duplicar, arquivar e publicar planos.

Permita alterar preços mensais e anuais.

Configure cotas, vantagens, features, trial e disponibilidade comercial.

Apresente uma prévia de como o plano aparecerá na landing.

Preserve snapshots financeiros de assinaturas existentes.

## Financeiro

Organize:

- Assinaturas.
- Pagamentos.
- Faturas.
- Cupons.
- Reembolsos.
- Inadimplência.
- Conciliação.
- Histórico.

Não disponibilize operações reais enquanto o provedor não estiver autorizado e homologado.

## Configurações comerciais

Permita configurar pelo painel:

- Nome da plataforma.
- Descrição comercial.
- Planos públicos.
- Plano destacado.
- Contato.
- Links comerciais.
- FAQ.
- Abertura de novos cadastros.
- Período de teste.
- Mensagem de manutenção.
- Informações legais aprovadas.

Não transforme isso em um editor visual complexo de páginas.

## Saúde da plataforma

Mostre:

- Status dos serviços.
- Ambiente atual.
- Worker.
- Banco.
- Filas.
- Operações pendentes.
- Falhas recentes.
- Uso de recursos disponível.
- Status dos adaptadores.
- Bloqueios de produção.

Não exponha logs sensíveis ou conteúdo de credenciais.

---

# 16. Layout geral do painel do cliente

Reconstrua o layout operacional.

## Sidebar

Crie uma sidebar elegante, com:

- Logotipo.
- Seletor de operação.
- Ícones apropriados para cada módulo.
- Estados ativos claros.
- Animação de expansão e recolhimento.
- Tooltips na versão compacta.
- Divisões visuais discretas.
- Menu de perfil na parte inferior.

Menu principal sugerido:

PRINCIPAL

- Visão geral.
- Ofertas.
- Garimpo.
- Grupos.
- Automações.
- Estúdio.
- Resultados.

PREFERÊNCIAS

- Integrações.
- Configurações.
- Ajuda.

Na parte inferior:

- Minha conta.
- Plano atual.
- Avatar ou iniciais.
- Menu de perfil.
- Sair.

Não crie um botão lateral para cada pequena funcionalidade.

Utilize navegação contextual.

## Cabeçalho

Crie um topbar moderno com:

- Breadcrumb.
- Identificação da página.
- Busca contextual quando pertinente.
- Notificações.
- Seletor de tema.
- Perfil.

Evite duplicar as mesmas ações entre cabeçalho e sidebar.

## Mobile

Adapte a navegação ao celular.

Utilize menu drawer ou navegação inferior com as ações principais.

Garanta acessibilidade e alvos de toque adequados.

---

# 17. Dashboard operacional do cliente

O dashboard atual precisa ser mais útil e menos vazio.

Crie uma visão geral que permita entender a operação rapidamente.

## Cabeçalho do dashboard

Inclua:

- Saudação discreta.
- Nome da operação.
- Resumo contextual.
- Botão Nova oferta.

## Indicadores

Exiba dados disponíveis sobre:

- Ofertas cadastradas.
- Ofertas pendentes.
- Publicações confirmadas.
- Destinos ativos.
- Automações elegíveis.
- Comissões.
- Vendas.
- Tarefas agendadas.

Não use o papel Proprietário como indicador principal de desempenho.

O papel pode ficar nas informações da conta.

Não invente dados para preencher cards.

Quando uma métrica estiver indisponível, explique o motivo de maneira discreta.

## Ação rápida

Crie uma entrada destacada para colar um link da Shopee.

Mostre claramente o que acontecerá após preparar a oferta.

## Atalhos úteis

Disponibilize atalhos para:

- Criar oferta.
- Explorar garimpo.
- Criar arte.
- Adicionar destino.
- Configurar integração.

## Atividade recente

Melhore a visualização de:

- Ofertas.
- Artes.
- Importações.
- Tarefas.
- Eventos relevantes.

Inclua fotografias dos produtos quando disponíveis.

## Situação das integrações

Exiba cards compactos de Shopee, WhatsApp e inteligência artificial.

Utilize status reais.

Permita acessar a configuração diretamente.

## Gráficos

Utilize gráficos modernos quando existirem dados adequados.

Inclua filtros de período.

Não invente crescimento, vendas ou comissão.

## Onboarding contextual

Caso a operação ainda não esteja configurada, apresente um card de progresso.

Permita retomar a próxima etapa.

Após concluir, reduza ou oculte esse componente.

---

# 18. Garimpo inteligente — prioridade máxima

A experiência visual do garimpo deverá ser completamente revisada.

Quero que pareça uma ferramenta profissional de descoberta de produtos.

## Barra de pesquisa

Inclua:

- Pesquisa por produto ou palavra-chave.
- Nicho.
- Atualizar resultados.
- Escolha de perfil.
- Ordenação.

## Produtos com imagem

As fotografias dos produtos são obrigatórias quando disponíveis na fonte autorizada.

Cada card deverá apresentar:

- Foto do produto.
- Nome.
- Preço atual.
- Preço anterior, se confirmado.
- Desconto, se confirmado.
- Comissão estimada em reais.
- Percentual de comissão.
- Quantidade de vendas.
- Avaliação.
- Loja.
- Nicho.
- Favorito.
- Ações disponíveis.

A imagem deve ter presença visual significativa.

Utilize proporções consistentes e preserve o produto inteiro quando apropriado.

Utilize lazy loading.

Implemente fallback visual para imagem ausente ou indisponível.

Não invente fotografias de produtos reais.

Não substitua imagens ausentes por produtos diferentes.

## Backend de imagens

Analise o contrato atual do adaptador Shopee.

Se a imagem já estiver disponível na resposta autorizada, preserve e encaminhe o campo correto até o frontend.

Se o backend atualmente descarta esse campo, corrija o contrato.

Utilize a infraestrutura segura existente de mídia privada ou URLs CDN autorizadas.

Preserve proteção contra SSRF, CSP, endereços privados, redirects indevidos e excesso de tamanho.

Não faça scraping ou bypass de verificações da Shopee.

## Layout

Utilize grid responsivo.

Sugestão:

- Uma ou duas colunas no mobile, dependendo da largura.
- Duas ou três colunas em tablets.
- Três a cinco colunas em desktops.

Ofereça alternância entre cards e tabela.

## Filtros

Organize filtros comuns e avançados.

Filtros comuns devem permanecer acessíveis.

Filtros avançados podem utilizar drawer ou painel recolhível.

Inclua:

- Faixa de preço.
- Comissão mínima.
- Percentual mínimo.
- Vendas.
- Avaliação.
- Desconto.
- Nicho.
- Termos personalizados.
- Ordenação.

Mostre filtros aplicados em chips removíveis.

Permita limpar os filtros.

## Ações

Permita:

- Favoritar.
- Visualizar detalhes.
- Criar oferta.
- Aprovar.
- Selecionar vários produtos.
- Adicionar à biblioteca.
- Gerar mensagem.
- Gerar arte.
- Consultar o produto original.

Respeite as capacidades efetivamente implementadas.

## Detalhes do produto

Ao selecionar um produto, abra uma página ou drawer contendo:

- Imagem ampliada.
- Nome completo.
- Indicadores.
- Preço.
- Comissão.
- Link.
- Origem dos dados.
- Atualização.
- Compatibilidade com destinos.
- Ações.

Não misture indicadores de comissão estimada com ganhos confirmados.

## Estados

Implemente estados claros para:

- Carregando.
- Sem integração.
- Sem resultados.
- Filtros muito restritivos.
- Erro externo.
- Quota atingida.
- Produto indisponível.

O garimpo deverá ser uma das páginas mais refinadas do Filiauto.

---

# 19. Ofertas — melhorar experiência

Reformule a área de ofertas.

Inclua abas ou navegação contextual:

- Todas.
- Rascunhos.
- Favoritas.
- Aguardando revisão.
- Arquivadas.
- Importações.

Crie cards contendo:

- Imagem.
- Nome.
- Preço.
- Status.
- Origem.
- Nicho.
- Data de atualização.
- Ações rápidas.

Ofereça tabela alternativa.

Permita:

- Pesquisa.
- Filtros.
- Ordenação.
- Seleção múltipla.
- Ações em lote.
- Duplicação.
- Arquivamento.
- Edição.

Preserve os contratos de dados e permissões existentes.

## Criação de oferta

O fluxo deverá ser objetivo.

Organize em etapas ou seções claras:

1. Produto.
2. Informações comerciais.
3. Mensagem.
4. Arte.
5. Revisão.
6. Salvar ou preparar distribuição.

Permita colar link ou preencher dados manualmente conforme recursos disponíveis.

Mostre diferença entre dado confirmado pela API e informação manual.

Evite formulários gigantes exibindo todas as configurações de uma vez.

## Editor

Crie um editor com boa composição de tela.

Quando adequado:

- Configurações à esquerda.
- Prévia à direita.
- Ações principais fixas e acessíveis.

Permita revisar rapidamente produto, mensagem e arte.

---

# 20. Integrações — configuração dentro do Filiauto

Quero que o cliente consiga configurar suas integrações pela própria interface.

Não quero que ele precise editar arquivos .env, acessar o código-fonte ou utilizar terminal para suas configurações normais.

Crie uma central de integrações moderna.

Apresente cards separados para:

- Shopee.
- WhatsApp.
- Inteligência artificial.

Cada integração deverá mostrar:

- Nome.
- Ícone.
- Descrição.
- Status.
- Última verificação quando disponível.
- Configurar.
- Testar conexão quando funcional.
- Editar.
- Desconectar.
- Ajuda.

Diferencie:

- Não configurado.
- Configurado.
- Aguardando validação.
- Conectado e validado.
- Erro.
- Expirado.
- Indisponível.
- Bloqueado por capacidade.

Nunca exiba conectado quando apenas uma credencial foi salva.

---

# 21. Integração Shopee

Crie uma página de configuração intuitiva.

Explique claramente onde o cliente deve encontrar as informações exigidas pelo contrato oficial.

Permita configurar:

- App ID.
- App Secret.
- Preferências de atribuição.
- SubID conforme capacidade autorizada.
- Configurações de consulta.
- Limites.

Proteja valores sensíveis.

Utilize inputs de senha.

Não devolva segredos salvos ao navegador.

Permita substituir credenciais sem revelar as anteriores.

Inclua:

- Teste de conexão quando houver autorização para executar a consulta.
- Diagnóstico.
- Erros em linguagem simples.
- Orientações para obter acesso à API.
- Informações sobre funcionalidades disponíveis.

Preserve o uso exclusivo das credenciais daquele cliente.

Não utilize credenciais do Achadinhos JR para outros clientes.

Se o contrato real ainda não estiver comprovado, mantenha o status correspondente e prossiga com as funções independentes.

---

# 22. Integração WhatsApp

Crie uma área visualmente bem desenvolvida para gerenciar o WhatsApp.

Permita que o cliente compreenda:

- Qual conexão está configurada.
- Qual modalidade está disponível.
- Qual número está associado.
- Quais capacidades foram verificadas.
- Quais destinos estão elegíveis.
- Estado da integração.
- Próxima etapa necessária.

Implemente ou organize:

- Configuração de conexão.
- Gerenciamento de número.
- Campos de credenciais autorizados.
- Diagnóstico.
- Teste quando permitido.
- Desconexão.
- Reconexão.
- Histórico de eventos.
- Whitelist.
- Configuração do bot privado.

O objetivo é que o cliente consiga administrar toda a integração pela interface.

Não crie um QR Code falso.

Não apresente uma conexão simulada como número realmente conectado.

Não remova o requisito comercial de grupos convencionais.

Não implemente evasão de políticas.

Mantenha o transporte real bloqueado nas modalidades ainda não homologadas.

Caso uma modalidade oficial seja autorizada e comprovada posteriormente, a interface deverá estar preparada para oferecer o fluxo de conexão correspondente.

Não realize envios reais nesta execução.

---

# 23. Integração com inteligência artificial

Crie uma experiência simples para configuração de IA.

Permita:

- Ativar ou desativar.
- Selecionar provedor suportado.
- Selecionar modelo suportado.
- Informar chave.
- Configurar limites.
- Testar conexão quando autorizado.
- Consultar status.
- Ajustar estilo de mensagens.
- Consultar consumo disponível.

Exiba fornecedores somente quando existir adaptador funcional.

Não apresente opções decorativas.

Permita utilizar o Filiauto sem contratar IA.

Preserve o fallback determinístico.

Não exponha chaves de API.

Não execute chamadas pagas sem autorização.

---

# 24. Grupos e nichos

Melhore a visualização dos destinos.

Crie cards ou tabela contendo:

- Nome.
- Ícone.
- Nichos.
- Status.
- Modalidade.
- Intervalo.
- Limites.
- Próxima tarefa.
- Situação da conexão.
- Ações.

Ao abrir um destino, organize a configuração em abas:

- Visão geral.
- Regras.
- Horários.
- Modelos.
- Garimpo.
- Histórico.

Evite exibir todos os campos em um formulário único.

Crie uma área intuitiva para nichos personalizados.

Preserve o motor de compatibilidade e suas explicações.

Diferencie cadastro de destino de capacidade real de publicação.

---

# 25. Automações

Crie uma interface moderna de gerenciamento de automações.

Apresente:

- Nome.
- Destino.
- Origem.
- Status.
- Última execução.
- Próxima execução.
- Limites.
- Ações.
- Erros.

Implemente um assistente de criação de automação por etapas:

1. Escolher origem.
2. Selecionar nichos e filtros.
3. Selecionar destinos.
4. Configurar conteúdo.
5. Definir frequência.
6. Revisar.
7. Ativar quando elegível.

Mostre visualmente o fluxo da automação.

Não exija um editor complexo de nós e conexões.

Preserve o motor existente.

Permita pausar individualmente ou globalmente.

Explique limitações externas.

Não confunda simulação com envio real.

---

# 26. Fila de publicação

Reformule a experiência da fila.

Utilize uma tabela operacional moderna.

Inclua:

- Produto.
- Imagem.
- Destino.
- Estado.
- Prioridade.
- Horário.
- Tentativas.
- Ações.

Disponibilize filtros por:

- Estado.
- Destino.
- Período.
- Origem.
- Nicho.

Permita visualizar detalhes do processamento.

Preserve:

- Cancelamento.
- Revisão.
- Reagendamento.
- Retry seguro.
- Deduplicação.
- Pausa.
- Tratamento de resultados incertos.

Não repita publicações cujo aceite pelo provedor seja desconhecido.

Não marque simulação como entrega.

---

# 27. Calendário

Reformule o calendário utilizando a nova identidade.

Melhore:

- Visualização diária.
- Semanal.
- Mensal.
- Navegação temporal.
- Filtros.
- Identificação de conflitos.
- Detalhes dos eventos.
- Reagendamento.
- Status.

Utilize cores semânticas com legenda clara.

Diferencie lembretes assistidos, operações simuladas e publicações reais elegíveis.

---

# 28. Bot privado e whitelist

Organize o atendimento privado dentro da área de integrações ou automações.

Permita configurar:

- Contatos autorizados.
- Estado da integração.
- Opções do bot.
- Mensagem inicial.
- Preferência de modelos.
- Histórico de solicitações.

Preserve o comportamento:

Receber link → Escolher arte ou mensagem → Processar → Retornar ao contato autorizado.

Permita escolher antes de enviar o link.

Pedidos privados não devem publicar automaticamente em grupos.

Apresente conversa simulada visualmente quando necessário, identificada como demonstração.

---

# 29. Estúdio de artes — experiência premium

Reformule profundamente o visual do Estúdio.

Quero que essa área pareça uma ferramenta criativa profissional.

Layout sugerido:

- Painel de modelos e propriedades à esquerda.
- Área de composição central.
- Configurações complementares à direita, quando o espaço permitir.
- Ações principais no cabeçalho.

Utilize uma superfície de trabalho neutra para destacar a arte.

Permita alternar:

- Story.
- Quadrado.
- Vertical.

## Galeria de templates

Apresente visualmente as cinco famílias existentes:

- Vitrine Moderna.
- Oferta Relâmpago.
- Premium Minimalista.
- Eletrônicos.
- Moda e Beleza.

Use miniaturas pequenas, recursos estáticos existentes ou previews econômicos.

Não gere dezenas de novas imagens para construir a galeria.

## Editor

Organize:

- Produto.
- Título.
- Preço.
- Cores.
- Fundo.
- Logomarca.
- Tipografia suportada.
- Posicionamento.
- Tamanho.
- Formato.

Preserve a consistência entre prévia e exportação.

Utilize o compositor real existente.

Não reconstrua o renderer inteiro apenas para mudar o tema do aplicativo.

O tema roxo e preto do Filiauto não deverá obrigar as artes dos clientes a utilizar roxo.

Cada cliente mantém sua própria identidade comercial.

## Ações

Inclua:

- Gerar arte.
- Atualizar prévia.
- Salvar modelo.
- Duplicar.
- Restaurar.
- Baixar.
- Histórico.

Priorize facilidade de uso.

---

# 30. Modelos de mensagens

Crie uma biblioteca moderna para templates de texto.

Mostre:

- Nome.
- Prévia.
- Categoria.
- Destinos associados.
- Última atualização.
- Ações.

Crie um editor com:

- Variáveis disponíveis.
- Inserção de campos.
- Prévia formatada.
- Validação.
- Salvar.
- Duplicar.
- Restaurar.

Preserve a omissão de condições desconhecidas.

Não invente cupom, desconto ou preço anterior.

---

# 31. Minha marca

Crie uma página visualmente bem desenvolvida.

Permita configurar:

- Nome comercial.
- Logomarca.
- Cor principal.
- Cor secundária.
- Preferências de composição.
- Modelo padrão.
- Identidade por destino quando disponível.

Mostre uma pequena prévia da aplicação da identidade.

Não altere dados antigos sem confirmação.

Preserve a marca de cada cliente independentemente da nova identidade do Filiauto.

---

# 32. Relatórios e resultados

Reformule a central de resultados.

Utilize layout moderno de analytics.

Inclua:

- Indicadores financeiros.
- Comparação de períodos.
- Gráficos.
- Produtos com melhor desempenho.
- Destinos.
- Nichos.
- Histórico.
- Conversões.
- Comissões.
- Exportações.

Mostre filtros no cabeçalho.

Permita escolher período.

Diferencie:

- Informação confirmada.
- Estimativa.
- Informação parcial.
- Informação indisponível.

Não utilize gráficos fictícios para preencher espaços vazios.

Preserve a atribuição por tenant e SubID.

---

# 33. Importação CSV

Melhore a experiência de importação.

Crie uma interface em etapas:

1. Selecionar arquivo.
2. Identificar colunas.
3. Visualizar prévia.
4. Corrigir problemas.
5. Confirmar.
6. Acompanhar processamento.
7. Consultar resultado.

Inclua upload por drag and drop.

Apresente:

- Quantidade de linhas.
- Linhas válidas.
- Linhas inválidas.
- Duplicidades.
- Progresso.
- Cancelamento.
- Histórico.

Separe importação de produtos e importação de conversões.

Preserve criptografia, limites, isolamento e deduplicação.

---

# 34. Configurações

Crie uma área de configurações organizada por abas ou categorias.

Inclua:

- Geral.
- Operação.
- Equipe.
- Segurança.
- Notificações.
- Preferências.
- Armazenamento.
- Minha marca.

Evite espalhar pequenos formulários em diversas opções da sidebar.

Cada seção deverá explicar o objetivo da configuração.

As opções rotineiras do cliente devem ser administráveis pela interface.

Configurações de infraestrutura e segredos globais podem continuar exigindo procedimento administrativo seguro fora do navegador.

---

# 35. Minha conta e assinatura

Reformule a área financeira do cliente.

Ela deverá ficar acessível pelo menu de perfil.

Utilize abas modernas:

- Minha assinatura.
- Pagamentos.
- Faturas.
- Dados pessoais.
- Segurança.

## Minha assinatura

Mostre:

- Plano.
- Status.
- Próximo vencimento.
- Benefícios.
- Cotas.
- Consumo.
- Alterar plano.
- Cancelar.
- Regularizar.

Utilize barras de progresso para limites quando os valores forem conhecidos.

## Pagamentos

Crie uma tabela moderna de histórico.

## Faturas

Permita consultar os registros disponíveis.

## Segurança

Organize senha, sessões e demais configurações existentes.

Não faça da área de assinatura o centro da operação diária do cliente.

---

# 36. Notificações

Crie uma central de notificações moderna.

Inclua um ícone no cabeçalho com contador real.

Permita:

- Consultar recentes.
- Marcar como lida.
- Marcar todas como lidas.
- Filtrar.
- Abrir o contexto correspondente.

Utilize categorias e ícones semânticos.

Preserve privacidade e leitura individual.

---

# 37. Suporte e ajuda

Reformule a área de ajuda.

Crie:

- Central de conhecimento.
- Guia rápido.
- Tutoriais.
- Perguntas frequentes.
- Diagnóstico.
- Chamados.
- Histórico.

Permita que o cliente encontre ajuda sem sair da página atual quando possível.

Use links contextuais para configuração de integrações.

O administrador deverá responder chamados por seu painel separado.

---

# 38. Onboarding inteligente

Reformule o onboarding de dez etapas.

Não sobrecarregue o usuário com todas as configurações na primeira utilização.

Separe o necessário do opcional.

Fluxo sugerido:

1. Nome da operação.
2. Identidade visual.
3. Escolha de nichos.
4. Configuração Shopee.
5. Configuração opcional de IA.
6. Configuração WhatsApp conforme capacidades disponíveis.
7. Destinos.
8. Primeira oferta.
9. Primeira arte.
10. Revisão.

O usuário deverá poder:

- Avançar.
- Voltar.
- Salvar.
- Continuar depois.
- Pular passos opcionais.
- Entender por que um passo está pendente.
- Retomar diretamente pelo dashboard.

Não bloqueie a utilização de recursos independentes por causa de uma integração opcional.

Não permita pular requisitos de segurança ou assinatura.

---

# 39. Estados vazios e mensagens

Revise os textos de todo o produto.

Evite termos técnicos desnecessários.

Exemplo ruim:

"Capacidade não homologada."

Exemplo mais útil:

"Esta integração ainda precisa ser validada antes de enviar mensagens reais."

Mantenha informações técnicas disponíveis em detalhes ou diagnóstico.

Utilize empty states com:

- Ícone.
- Título.
- Explicação breve.
- Próxima ação.

Não exiba páginas vazias com mensagens genéricas.

Não esconda avisos necessários de sandbox.

Centralize e apresente esses avisos discretamente, sem poluir repetidamente todas as seções.

---

# 40. Responsividade

Revise todas as experiências para:

- Celulares pequenos.
- Celulares comuns.
- Tablets.
- Notebooks.
- Monitores grandes.

Garanta:

- Sem overflow horizontal indevido.
- Botões acessíveis.
- Textos legíveis.
- Tabelas adaptáveis.
- Cards fluidos.
- Formulários confortáveis.
- Modais adequados.
- Navegação responsiva.

Não execute automaticamente matrizes extensas de screenshots.

Utilize verificações direcionadas de DOM e layout quando necessário.

---

# 41. Acessibilidade

Preserve e melhore:

- Contraste.
- Navegação por teclado.
- Foco visível.
- Labels.
- Hierarquia semântica.
- Nomes acessíveis.
- Estados de formulário.
- Mensagens de erro.
- Alternativas textuais em imagens.
- Reduced motion.

Não sacrifique acessibilidade para obter efeitos visuais.

---

# 42. Performance

O redesign não pode transformar o aplicativo em um sistema pesado.

Priorize:

- Componentes reutilizáveis.
- Lazy loading.
- Code splitting.
- Imagens otimizadas.
- SVG.
- CSS eficiente.
- Fontes locais.
- Cache adequado.
- Reaproveitamento de queries.
- Paginação.
- Redução de re-renderizações.
- Polling controlado.

Evite:

- Vídeos pesados em background.
- Bibliotecas duplicadas.
- Grandes dependências de animação sem necessidade.
- Animações contínuas custosas.
- Consultas repetitivas.
- Download desnecessário de fotografias.

Mantenha o funcionamento adequado em infraestrutura econômica.

---

# 43. Segurança

Preserve integralmente:

- Isolamento multicliente.
- Autenticação.
- Autorização no backend.
- Papéis.
- MFA.
- Sessões.
- CSRF.
- CSP.
- Rate limiting.
- Cifras.
- Controle de cotas.
- Billing.
- Webhooks.
- Deduplicação.
- Auditoria.
- Proteção de mídias.
- Segurança de URLs.

Nenhuma mudança visual poderá enfraquecer essas garantias.

Não exponha segredos em componentes, respostas HTTP, logs ou documentação.

Não permita acesso administrativo baseado somente em informações do frontend.

---

# 44. Infraestrutura Docker

Preserve a arquitetura Docker existente.

Development deverá continuar com:

- Frontend.
- Backend.
- Worker.
- Emulators.

Preserve os volumes.

Não adicione novos containers sem necessidade comprovada.

Utilize hot reload quando suficiente.

Reinicie somente os serviços afetados.

Staging deverá permanecer desligado fora de ensaios necessários.

Preserve a configuração preparada de produção e seus bloqueios atuais.

Não mexa no Achadinhos JR operacional.

Não apague bancos, sessões, volumes ou contas existentes.

---

# 45. Revisão funcional obrigatória

Durante o redesign, identifique componentes que:

- Possuem botões que não executam ações.
- Exibem dados incorretos.
- Não persistem configurações.
- Não refletem status do backend.
- Apresentam erros confusos.
- Duplicam funcionalidades.
- Escondem ações importantes.
- Possuem navegação quebrada.
- Exibem informações comerciais enganosas.

Corrija problemas reais encontrados.

Não transforme a tarefa em uma expansão ilimitada de funcionalidades.

Priorize os recursos já aprovados.

Se uma integração depender de credenciais ou autorização externa, mantenha a limitação explícita e continue.

---

# 46. Ordem obrigatória da implementação

Trabalhe nos seguintes incrementos.

INCREMENTO A — Fundação visual

- Identidade roxa e preta.
- Design system.
- Tipografia.
- Componentes.
- Animações.
- Marca.

INCREMENTO B — Site público

- Landing.
- Planos.
- Demonstração.
- FAQ.
- Rodapé.

INCREMENTO C — Aquisição

- Login.
- Cadastro.
- Checkout.
- Planos demonstrativos.
- Fluxo de contratação.

INCREMENTO D — Administração global

- Bootstrap seguro para a identidade indicada.
- Layout administrativo separado.
- Dashboard global.
- Clientes.
- Planos.
- Financeiro.
- Suporte.

INCREMENTO E — Painel do cliente

- Sidebar.
- Cabeçalho.
- Dashboard.
- Conta.
- Onboarding.

INCREMENTO F — Integrações

- Shopee.
- WhatsApp.
- IA.
- Configuração pela interface.
- Status e diagnóstico.

INCREMENTO G — Áreas operacionais

- Garimpo com fotografias.
- Ofertas.
- Grupos.
- Automações.
- Fila.
- Calendário.
- Bot privado.

INCREMENTO H — Áreas criativas e resultados

- Estúdio.
- Templates.
- Minha marca.
- Relatórios.
- CSV.
- Notificações.
- Suporte.

INCREMENTO I — Refinamento final

- Consistência visual.
- Responsividade.
- Performance.
- Correção de problemas.
- Acessibilidade.
- Verificação de rotas.
- Testes direcionados.

Ao terminar um incremento, prossiga para o seguinte automaticamente.

Não aguarde aprovação visual a cada etapa.

Preserve as aprovações específicas exigidas para operações externas e irreversíveis.

---

# 47. Critérios de aceitação

A entrega somente será considerada adequada quando:

- A identidade verde tiver sido substituída pela identidade roxa e preta nas interfaces do Filiauto.
- A landing page apresentar uma experiência comercial significativamente melhor.
- Login e cadastro parecerem parte do mesmo produto.
- A escolha de plano possuir um fluxo lógico.
- Os três planos demonstrativos estiverem disponíveis em sandbox, sem sobrescrever dados existentes.
- Cliente e administrador possuírem interfaces claramente distintas.
- A identidade administrativa indicada estiver preparada para ativação segura.
- O cliente puder configurar suas integrações pela interface.
- O garimpo apresentar fotografias quando disponíveis na fonte autorizada.
- A navegação estiver organizada.
- O dashboard estiver mais útil e visualmente refinado.
- Estúdio e relatórios seguirem o design system.
- As funcionalidades anteriores continuarem disponíveis.
- A responsividade for preservada.
- Os controles de segurança continuarem funcionando.
- O projeto Docker continuar operacional.

Não considere o trabalho concluído apenas porque as cores foram alteradas.

---

# 48. Documentação final

Atualize objetivamente:

- AGENTS.md, para preservar a nova identidade e regras de desenvolvimento.
- PROGRESSO_FILIAUTO.md.
- PENDENCIAS_FILIAUTO.md.
- TESTES_FILIAUTO.md.

Não gere screenshots.

Não gere galerias.

Não escreva documentação redundante.

No resumo final, informe:

1. Incrementos concluídos.
2. Principais mudanças.
3. Situação dos planos demonstrativos.
4. Como ativar e acessar a administração com segurança.
5. Situação das fotografias no garimpo.
6. Situação das integrações.
7. Testes essenciais realizados.
8. Pendências externas.
9. Endereços locais de acesso.
10. Próxima tarefa recomendada.

---

# 49. Limites da autorização

Está autorizada a implementação integral deste redesign em sandbox.

Não estão autorizados:

- Gastos.
- Contratações.
- Cobranças reais.
- Publicação pública.
- Ativação de produção.
- Migração de dados reais.
- Envios reais.
- Alterações no Achadinhos JR operacional.
- Remoção de proteções de segurança.
- Exposição de credenciais.

Preços demonstrativos não constituem preços comerciais aprovados.

A futura contratação de serviços e operação comercial deverá respeitar requisitos contratuais, legais, de titularidade e representação.

---

# 50. Instrução final

Não quero apenas um sistema tecnicamente funcional.

Quero um produto que transmita qualidade comercial, tecnologia, confiança, organização e facilidade de utilização.

Ao abrir o Filiauto, o usuário deverá compreender rapidamente:

- O que o sistema faz.
- Para quem ele serve.
- Como começar.
- Como contratar.
- Como configurar suas integrações.
- Como encontrar produtos.
- Como criar ofertas.
- Como organizar sua operação.

Preserve o que já construímos, mas transforme completamente a apresentação e a experiência.

Tenha autonomia para tomar boas decisões visuais e técnicas reversíveis.

Priorize qualidade de implementação, clareza, beleza, consistência e funcionalidade.

Não economize no redesign necessário; economize em testes repetitivos, screenshots, relatórios e tarefas que não agregam valor ao produto.

Comece a implementação do FILIAUTO 2.0 agora.
## Complementos vigentes
Visão central: docs/VISAO_PRODUTO_FILIAUTO.md. Navegação e identidade: docs/REFERENCIA_VISUAL_FILIAUTO.md (prioridade em caso de conflito visual).
