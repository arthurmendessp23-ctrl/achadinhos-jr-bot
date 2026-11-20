<div align="center">
  <img src="web/src/favicon.svg" alt="Marca Filiauto" width="56" height="56">
  <h1>filiauto.</h1>
  <p>Encontre ofertas, organize suas filas e divulgue produtos da Shopee.</p>
  <p><code>Python 3.14</code> · <code>React 19</code> · <code>TypeScript</code> · <code>Docker</code> · <code>Firebase Emulator Suite</code></p>
</div>

> **Ambiente de desenvolvimento.** Pagamentos são simulados. Produção permanece bloqueada no código.

[Funcionalidades](#funcionalidades) · [Tecnologias](#tecnologias) · [Arquitetura](#arquitetura) · [Instalação](#instalação) · [Configuração](#configuração) · [Como usar](#como-usar) · [Automação](#automação) · [Planos](#planos) · [Solução de problemas](#solução-de-problemas) · [Segurança](#segurança)

## Sobre o projeto

O Filiauto é uma plataforma de automação para afiliados da Shopee. A operação reúne descoberta de produtos, mensagens promocionais, filas por grupo, divulgação autorizada e criação de artes. Cada cliente usa sua própria operação e suas próprias credenciais. Este projeto convive com o [Achadinhos JR](../README.md), que tem documentação e execução próprias.

## Funcionalidades

| Área | O que está disponível |
| --- | --- |
| Ofertas manuais | Leitura de múltiplos links, correção de dados, foto quando disponível, prévia de mensagem, fila e histórico por grupo. |
| Garimpo | Pesquisa via Shopee, preço e comissão estimada, filtros, paginação, cache identificado e classificação por finalidade. Depende de acesso de afiliado autorizado. |
| Automação | Varredura progressiva e reabastecimento preventivo. Publicação separada da busca, com intervalo, janela, pausa e autorizações. |
| Fila manual | Ordem persistente, previsão e contagem regressiva, **Embaralhar** e **Enviar agora**. Antecipação reserva a oferta para o próximo horário permitido. |
| Shopee e WhatsApp | API de Afiliados com credencial própria. WhatsApp Web local experimental por QR, com lista de grupos elegíveis. |
| Mensagens | Modelo padrão no Gratuito. Editor e prévia com variáveis, formatação e modelo por grupo no Pro e no trial elegível. |
| Criar arte | Compositor do worker, PNG para Story, feed quadrado ou vertical e identidade da operação quando configurada. |
| Bot privado | Simulador com contatos autorizados. Menu de mensagem e arte. Envio externo pelo bot privado está pendente. |
| Resultados | Conversões Shopee quando a conta tem acesso, além de importação CSV, gráficos e ranking. Valores estimados, confirmados e simulações aparecem separados. |
| Conta e administração | Cadastro, boas-vindas, assinatura sandbox, planos configuráveis, MFA administrativo, controle de novos cadastros e perfil agregado dos afiliados. |

A imagem abaixo é uma **arte demonstrativa** já usada na landing do Filiauto.

<img src="web/src/assets/landing-oferta-demo.png" alt="Arte promocional de produto demonstrativo gerada pelo Filiauto" width="280">

## Tecnologias

| Camada | Implementação |
| --- | --- |
| Frontend | React, TypeScript e Vite, com Inter local e CSS do Filiauto. |
| API | Python 3.14, FastAPI, Pydantic e Uvicorn. |
| Dados e login | Emuladores Firestore e Firebase Auth. SQLite FTS5 para projeção local de busca de ofertas. |
| Worker | Processos Python para leitura, garimpo, distribuição, artes, importações e manutenção. Gateway Node.js/Chromium via stdio privado para WhatsApp Web. |
| Integrações | GraphQL assinado da Shopee, `whatsapp-web.js` no desenvolvimento local, OpenAI ou Gemini opcionais por chave própria. |
| Mídia | Armazenamento privado em volume, metadados e referências por cliente. Composição PNG com Pillow. |
| Execução | Docker Compose. Imagens usam Node.js 24, Python 3.14, Java 21 e Firebase CLI 15.36.0. Dependências em lockfiles. |

## Arquitetura

```mermaid
flowchart LR
    Browser["Navegador · 127.0.0.1:8769"] --> Frontend["frontend · React / Vite"]
    Frontend -->|"/api"| Backend["backend · FastAPI"]
    Backend --> Emulators["emulators · Auth / Firestore"]
    Worker["worker · filas e tarefas"] --> Emulators
    Backend --> Storage["app-state · arquivos, SQLite, chave"]
    Worker --> Storage
    Emulators --> State["sandbox-state · snapshots"]
    Backend --> Shopee["API Shopee · credencial de afiliado"]
    Worker --> Shopee
    Backend -. "opcional" .-> AI["OpenAI / Gemini"]
    Worker -. "opcional" .-> AI
    Worker -->|stdio| WA["Chromium / WhatsApp Web local"]
    WA --> WhatsState["whatsapp-state · sessão local"]
```

O navegador usa a mesma origem para a interface e a API. Compose mantém DNS privado, portas públicas vinculadas a loopback e volumes separados. Firestore mantém os registros canônicos. O worker usa operações transacionais e reservas para que retomadas não dupliquem trabalho.

### Estrutura

| Caminho | Finalidade |
| --- | --- |
| [web/](web/) | Aplicação React, landing, demonstração, painel e imagens. |
| [server/](server/) | API, modelos, autorização, adaptadores e worker. |
| [whatsapp/](whatsapp/) | Gateway e transporte local experimental. |
| [docker/](docker/) | Emuladores, exemplo de homologação e esboço de produção. |
| [tests/](tests/) e [tools/](tools/) | Testes, fixtures sintéticas e jornadas de aceitação. |
| [../docs/](../docs/) | Documentação, especificação, progresso e histórico. |

## Instalação

**Requisitos:** Git e Docker com Compose v2 ou posterior e daemon ativo. Docker Desktop no Windows ou macOS, Docker Engine com plugin Compose no Linux. O primeiro build precisa baixar imagens base e dependências. Node.js, Python e Java são instalados nas imagens.

```sh
git clone --branch codex/filiauto https://github.com/arthurmendessp23-ctrl/achadinhos-jr-bot.git
cd achadinhos-jr-bot/filiauto
docker compose -f compose.yaml config --quiet
docker compose -f compose.yaml up -d --build --wait
docker compose -f compose.yaml ps
```

Abra [Filiauto](http://127.0.0.1:8769/), [Demonstração](http://127.0.0.1:8769/demo) ou [Console Firebase local](http://127.0.0.1:14000/). A API disponibiliza [healthcheck](http://127.0.0.1:8769/api/v1/health). Para encerrar mantendo volumes, execute `docker compose -f compose.yaml stop`. O [guia de instalação](INSTALL.md) cobre staging, atualização, testes e recuperação.

## Configuração

O Compose funciona com os valores padrão. Para declarar o ambiente explicitamente, copie [`.env.example`](.env.example) para `.env` no diretório `filiauto/` e execute os comandos nessa pasta. O arquivo de exemplo contém apenas parâmetros locais.

| Variável | Padrão | Uso |
| --- | --- | --- |
| `FILIAUTO_ENV` | `development` | Separa desenvolvimento e homologação. |
| `FILIAUTO_PROJECT` | `demo-filiauto-development` | Identificador do projeto Firebase de emuladores. |
| `FILIAUTO_ORIGIN` | `http://127.0.0.1:8769` | Origem aceita pelo backend. Deve corresponder à porta web. |
| `FILIAUTO_WEB_PORT` | `8769` | Porta web no host. |
| `FILIAUTO_AUTH_PORT` | `19099` | Porta do Auth do emulador no host. |
| `FILIAUTO_FIRESTORE_PORT` | `18089` | Porta do Firestore no host. |
| `FILIAUTO_CONSOLE_PORT` | `14000` | Porta do console local. |

Compose define `FILIAUTO_CONTAINER`, `FILIAUTO_DATA`, `FIRESTORE_EMULATOR_HOST` e `FIREBASE_AUTH_EMULATOR_HOST` internamente. Os valores de projeto de homologação estão em [`docker/staging.env`](docker/staging.env). Cadastre credenciais externas próprias em **Integrações**. O .env de desenvolvimento dispensa segredos.

## Como usar

1. **Criar conta e escolher plano.** Abra a landing, selecione o plano disponível e crie a conta. No sandbox, use o console local do Auth para obter o link de verificação da sua conta de teste. Depois, entre por **Entrar**. Se escolher Pro, conclua o trial ou checkout simulado na área de assinatura.
2. **Boas-vindas.** Personalize os nichos e preferências em cinco etapas. Você pode pular e editar as respostas depois em **Configurações**.
3. **Conectar Shopee.** Em **Integrações → Shopee**, salve o App ID e o App Secret da API de Afiliados habilitada. Execute o teste de conexão da área para conferir o retorno.
4. **Conectar WhatsApp e adicionar grupos.** Em **Integrações → WhatsApp**, clique em **Conectar WhatsApp** e confirme a avaliação local. No celular, abra **Aparelhos conectados → Conectar aparelho** e escaneie o QR. Depois, em **Meus grupos**, escolha a conexão e um grupo disponível. O pareamento exige o aparelho. Envio real local também exige autorização explícita naquele grupo e consentimento dos destinatários. Para experimentar sem destinatários reais, use **Demonstração**.
5. **Preparar e iniciar ofertas manuais.** Em **Ofertas manuais → Ler links**, cole um endereço de afiliado por linha, clique em **Ler produtos** e revise foto, nome, preço e mensagem. Se necessário, use **Informar dados**. Clique em **Preparar para envio**, selecione o grupo e adicione os produtos à fila. Revise **Configurar envio** e clique em **Iniciar envio**.
6. **Gerenciar a fila.** **Embaralhar** altera a ordem dos itens reordenáveis daquele grupo. **Enviar agora** seleciona o item para a próxima oportunidade permitida. Em **Remover ofertas**, pesquise e marque uma ou várias ofertas pendentes na fila manual ou automática. Ofertas retiradas ficam no histórico. A automação evita recolocar o mesmo produto naquele grupo por 30 minutos e continua procurando alternativas.
7. **Usar Garimpo.** Escolha nicho, faixa de preço e prioridade, depois clique em **Encontrar ofertas**. Adicione os itens desejados às ofertas manuais ou use-os para criar arte. **Ver produto** abre a página de produto. Confira o link que será divulgado na prévia da mensagem.
8. **Configurar, iniciar e pausar Automações.** Com Pro ou trial ativo, abra **Automações → Adicionar automação**. Escolha um grupo disponível e configure nicho, preços, comissão, descontos, prioridade, frequência, horários, modelo de mensagem e fotografia. **Criar automação** salva a rotina pausada. Clique em **Iniciar automação** com o destino autorizado. Repita em outros grupos e acompanhe as rotinas na mesma tela. O menu de cada card abre preferências, fila, histórico e remoção.
9. **Personalizar mensagens.** No Pro ou trial elegível, abra **Configurações → Modelo de mensagem** e selecione o padrão da operação ou um grupo. Insira as variáveis, mantenha o link obrigatório, confira a prévia e salve. A mudança vale para novas mensagens.
10. **Criar arte.** Abra **Criar arte**, cole o link, busque o produto e revise os dados. Escolha o formato, gere e baixe o PNG após a conclusão.
11. **Experimentar o bot privado.** Em **Integrações → WhatsApp → Bot privado e números autorizados**, use o simulador e a lista autorizada se o recurso estiver habilitado. O menu de teste oferece **1** para mensagem e **2** para arte.
12. **Acompanhar vendas.** Em **Resultados**, escolha Shopee ou importação CSV, selecione um período e confira indicadores e gráfico. Sub ID para rastreamento deve ser aplicado na geração do link na Shopee. O Filiauto preserva o link e ainda não adiciona Sub ID automaticamente.

## Automação

Abra **Ver logs** no menu da automação ou na fila para acompanhar pesquisa, preparação, reserva e publicação. Filtre por grupo, automação, gravidade ou período e expanda o evento para consultar o código e a correlação. Em grupos onde só administradores podem postar, o gateway valida a permissão da conta vinculada. Uma restrição real ou uma permissão ainda não confirmada mantém a oferta pendente. **Resultado incerto** indica que a tarefa não será repetida automaticamente. **Envio aceito pelo aparelho** é diferente de recebimento confirmado no grupo. A visão global fica na área administrativa e exige MFA. A retenção de logs pode ser configurada de 1 a 30 dias e preserva o histórico de ofertas.

Os horários de publicação são interpretados no fuso do grupo. Uma janela de 22:00 a 06:00 atravessa a meia-noite. Use **Permitir publicações 24 horas** para retirar a restrição de horário. Ao editar uma rotina ativa, a previsão é recalculada com a fila existente e com o intervalo desde o último envio confirmado. A pesquisa de produtos tem seu próprio agendamento.

O Garimpo pode avançar para outro termo do nicho quando o catálogo devolve o erro GraphQL 10000 em uma consulta individual. Pausas por limite da Shopee continuam visíveis e respeitadas. Na atividade, compare produtos encontrados, elegíveis após deduplicação e ofertas na fila.

Cada grupo pode ter uma rotina cadastrada. O limite total é administrado por plano. Pausar ou remover uma rotina preserva fila e histórico. O envio contínuo manual e a automação são exclusivos dentro de um grupo. A troca pede confirmação e preserva as ofertas das duas filas. Ao vencer o Pro, as rotinas são bloqueadas e pausadas. Após recuperar o acesso, inicie novamente as rotinas desejadas.

A busca visita termos e páginas, aplica filtros de preço, comissão e finalidade e prepara produtos elegíveis antes que a fila esvazie. O cache guarda o horário original. Produtos sem evidência suficiente ficam fora da seleção automática. IA opcional pode sugerir uma categoria sob opt-in, sem liberar um produto por conta própria.

A publicação usa a fila do grupo, janela no fuso configurado, intervalo após a confirmação do transporte, autorização ativa e revisão das condições comerciais. Uma publicação com resultado incerto bloqueia reenvio automático. A repetição de um produto depende de uma mudança de preço comprovada e da regra do destino. O orçamento de consultas e as esperas do fornecedor são independentes da fila de publicação.

## Planos

| Plano | Catálogo inicial do sandbox |
| --- | --- |
| Gratuito | Um grupo e uma conexão WhatsApp, ofertas manuais, Garimpo manual, mensagem padrão, artes e resultados básicos. |
| Filiauto Pro | Mais grupos e conexões de acordo com a configuração, Garimpo automático, automação por canal elegível, mensagens personalizadas e resultados avançados. |

O catálogo inicial tem Gratuito permanente e Pro demonstrativo a **R$ 29,90/mês**, com **três dias de teste**. O painel administrativo é a fonte dos valores e benefícios vigentes em cada ambiente. Valor anual e limites comerciais finais estão em definição. Checkout, faturas e pagamentos são sandbox. A área **Administração** usa MFA. O procedimento de ativação local está no [guia](INSTALL.md#administração-local).

## Solução de problemas

| Sintoma | O que verificar |
| --- | --- |
| WhatsApp desconectado | Abra **Integrações → WhatsApp**, use **Reconectar** e confira **Aparelhos conectados** no celular. Use **Atualizar grupos** após sincronizar. |
| Shopee recusou credenciais | Confira o App ID, o App Secret e se sua conta tem acesso à API de Afiliados. Teste a integração pelo painel. |
| Produto não identificado | Confira o endereço, tente o link completo ou use **Informar dados**, preservando o link original de divulgação. |
| Fila vazia ou automação pausada | Confirme grupo, modo, horário, autorização, grupo selecionado e elegibilidade. Veja **Atividade automática** e o motivo de cada bloqueio. |
| Produto incompatível | Ajuste nicho e filtros de busca. Um item de finalidade incerta permanece fora da automação. |
| Limitação da Shopee | Confira se aparece HTTP 429 ou GraphQL 10030, aguarde o horário informado e acompanhe as ofertas que já estavam na fila. Limites comerciais e controles internos têm avisos próprios. |
| Worker indisponível | Execute `docker compose -f compose.yaml ps` e revise privadamente os logs do serviço. Depois de corrigir a causa, execute `docker compose -f compose.yaml restart worker`. |
| Container ou banco indisponível | Confira daemon, portas, projeto do Compose e healthcheck de emuladores. Consulte a [recuperação](INSTALL.md#backup-e-recuperação) antes de intervir nos volumes. |

## Segurança

- Backend valida sessão, função, assinatura e escopo de cada operação. Administração global usa TOTP e elevação temporária de sessão.
- Cookie de sessão opaco, HttpOnly e SameSite Strict. O backend valida origem e estado do usuário.
- Credenciais de integração são cifradas por operação. Mídia e dados privados são acessados com autorização. Backups e volumes exigem proteção do host.
- QR, vínculo e inventário de WhatsApp são sensíveis. O perfil Chromium é separado por operação e guardado em volume privado. A biblioteca local é não oficial e o aceite pelo aparelho não comprova entrega nem homologação comercial.
- Limites e deduplicação são revalidados no servidor antes de publicar. Projetos e volumes do sandbox não devem ser expostos publicamente. A Cloud API da Meta não é oferecida na interface atual.
- Lance produção somente após concluir [pendências e homologação](../docs/PENDENCIAS_FILIAUTO.md). O [roteiro de produção](PRODUCTION.md) descreve a configuração candidata e o bloqueio vigente.

## Documentação

[Instalação, atualização e recuperação](INSTALL.md) · [Especificação do produto](../docs/ESPECIFICACAO_DEFINITIVA_FILIAUTO.md) · [Matriz de funcionalidades](../docs/MATRIZ_DE_FUNCIONALIDADES.md) · [Checkpoint](../docs/CHECKPOINT_FILIAUTO.md) · [Progresso](../docs/PROGRESSO_FILIAUTO.md) · [Testes](../docs/TESTES_FILIAUTO.md) · [Pendências](../docs/PENDENCIAS_FILIAUTO.md) · [Convenções](../AGENTS.md)
