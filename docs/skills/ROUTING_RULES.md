# Regras de roteamento das Skills

Este documento seleciona orientação editorial para o modelo único de edição descrito em [AGENTS.md](../../AGENTS.md). O usuário dirige a edição; a IA atua como copiloto. Roteamento não cria modos ou motores de edição, não instala recursos e não amplia os contratos do executor.

## 1. Princípios universais

1. Selecione pela operação editorial necessária, não por palavra-chave, tema, plataforma, formato de entrega ou nome de um programa.
2. Preserve um único plano estruturado como fonte das decisões editoriais. Não mantenha planos divergentes para MP4 e para um destino profissional.
3. Preserve as mídias originais e, dentro dos campos suportados, as referências à fonte, intervalos de origem e saída, sequência, áudio, legendas e elementos visuais. Reutilize ingestões válidas e revise somente o que mudou.
4. Distinga decisões editoriais de meio de entrega. Premiere, XML, SRT/VTT, plugin UXP e interface própria não são Skills nem critérios de seleção. Não prometa esses recursos sem implementação e validação.
5. Antes de converter uma recomendação de Skill em operação, confira o formato e os campos aceitos pelo executor. Se algo não for suportado, informe a limitação e não simule um artefato editável.
6. Preserve os Gates existentes. Alterações do plano devem voltar à aprovação do Gate 1; alterações manuais feitas fora do executor não são sincronizadas automaticamente.

### Artefatos e editabilidade: limite atual

O executor mantém briefing, intenção/draft, estado e EDL JSON interna em `edit_plan.json`. A EDL registra clipes, fontes e seus intervalos, posições de saída, áudio por trecho, configuração de legendas, gráficos de texto suportados e evidências das fontes. `revise` aceita operações JSON Pointer `add`, `replace` e `remove` no draft, valida novamente o plano e invalida aprovações e candidatos anteriores. Ingestões e originais permanecem preservados; não é necessário refazer uma ingestão válida para cada revisão.

Isso não equivale a uma timeline externa editável. O renderer gera MP4 e grava as legendas em ASS no vídeo; o plano aceita `captions: off|phrases|dynamic`, mas não expõe eventos de legenda com texto e tempos editáveis manualmente, nem correção textual de transcrição pelo contrato atual. `graphics` registra texto nos campos aceitos, mas não aceita imagens ou logotipos como sobreposição. A CLI não exporta projeto nativo de Premiere, XML, SRT/VTT, não importa correções de um NLE e não disponibiliza interface própria. Não declare esses formatos ou comportamentos compatíveis sem implementação e teste reais.

O objetivo de editabilidade significa preservar e revisar o projeto estruturado que existe hoje, além de registrar claramente as lacunas para um destino externo. Não significa que a EDL JSON possa ser aberta diretamente no Premiere.

## 2. Identificadores e disponibilidade

Os identificadores de pasta abaixo são os nomes editoriais usados neste documento. Os quatro manuais de referência não são argumentos válidos de `load-skill`.

| Skill | Identificador do executor (`MANUALS`) | Disponibilidade |
|---|---|---|
| Áudio e masterização | `skill_audio_master` | Carregável |
| Transcrição e legendas | `skill_transcription` | Referência editorial; não carregável |
| Storytelling | `skill_storytelling` | Referência editorial; não carregável |
| Motion graphics | `skill_motion_graphics` | Carregável |
| Shortform | `skill_shortform` | Carregável |
| Comercial | `skill_commercial` | Referência editorial; não carregável |
| Longform documental | `skill_longform_doc` | Carregável |
| Cor e VFX | `skill_color_vfx` | Carregável |
| Cortes virais | `skill_viral_cuts` | Referência editorial; não carregável |

O executor permite `load-skill` somente para `skill_shortform`, `skill_longform_doc`, `skill_color_vfx`, `skill_audio_master` e `skill_motion_graphics`. Leia essas Skills pelo comando quando forem pertinentes. Consulte os manuais de Transcrição, Storytelling, Comercial e Cortes virais diretamente como referência; não tente carregá-los por `load-skill` nem confunda consulta editorial com capacidade implementada.

`skill_news` permanece fora do MVP e não integra a lista das nove Skills.

## 3. Regras de seleção

| Necessidade confirmada | Skill e critério |
|---|---|
| Toda edição de vídeo com áudio | `skill_audio_master` por padrão: avaliar inteligibilidade, som captado e emendas. Isso não significa adicionar música ou processar o áudio automaticamente. |
| Localizar, conferir ou selecionar fala; identificar erros ou repetições faladas; transcrever; legendar; sincronizar ou corrigir texto/tempo de fala | `skill_transcription`. A fala e seu tempo devem ser confirmados no áudio; transcrição automática é índice, não prova. |
| Reorganizar cenas/blocos, selecionar momentos, criar progressão ou gancho, condensar história ou preservar contexto narrativo | `skill_storytelling`. Não a selecione para todo corte técnico. |
| Entrevista/documentário/episódio ou montagem narrativa extensa por blocos, com continuidade ou B-roll | `skill_longform_doc`. A duração do arquivo, sozinha, não basta. Combine com Storytelling somente se também houver decisão narrativa ampla. |
| Adaptação efetiva para vídeo curto/móvel: duração, ritmo ou enquadramento para Reels, Shorts, TikTok ou recorte independente | `skill_shortform`. O nome da plataforma, isoladamente, não basta se não houver decisão de adaptação curta. |
| Anúncio, demonstração comercial, vídeo de marca, benefício, evidência, oferta ou chamada para ação | `skill_commercial`. Não a selecione para conteúdo sem intenção promocional. |
| Decisão visual de título, lower third, chamada, apresentação de produto, estilização de legenda, animação ou hierarquia de elementos | `skill_motion_graphics`. Legendas simples sem escolha visual usam Transcrição, não Motion Graphics. |
| Correção visual de luminosidade, contraste, saturação, gama, continuidade de cor ou avaliação de efeito solicitado | `skill_color_vfx`. Confirme o suporte antes de propor o efeito. |
| Abrir deliberadamente no clímax/momento decisivo, voltar ao começo da ação e reconstruir até o desfecho | `skill_viral_cuts`. Exige clímax real e contexto; combine com Storytelling se a progressão/contexto exigir decisões narrativas mais amplas. |

### Decupagem inteligente

Quando o pedido envolver remoção ou redução de erros, falas repetidas, hesitações ou pausas:

- Selecione `skill_transcription` para localizar o conteúdo e os timestamps das falas e confirmar palavras no áudio.
- Selecione `skill_audio_master` em toda edição de vídeo com áudio para avaliar emendas, continuidade e inteligibilidade.
- Acrescente `skill_storytelling` somente se houver reorganização narrativa ou se for preciso preservar contexto entre blocos.
- Diferencie silêncio dispensável, ruído/room tone, respiração e pausa expressiva. Não corte automaticamente todas as respirações nem trate toda pausa como erro.
- Preserve sentido, ressalvas, fonemas e naturalidade. Marque casos incertos para revisão do usuário.
- Mantenha no plano suportado a referência à fonte e os intervalos de origem/saída para que os pontos de corte possam ser localizados e ajustados. O executor não guarda uma justificativa editorial individual arbitrária em cada corte; não prometa metadados que o schema não aceite.

### Legendagem e sincronização

Quando a tarefa envolver transcrição, legendas, palavras, pontuação ou sincronização, selecione `skill_transcription`. Acrescente `skill_motion_graphics` somente se houver escolha de apresentação visual — por exemplo, estilo, animação, tipografia ou posição; `dynamic` é realce de palavra e não implica animações personalizadas.

Mapeie as falas para a timeline resultante depois de ordenar e cortar os clipes. Preserve os tempos de origem e calcule os tempos de saída usando a sequência e a fonte de áudio efetivamente ouvida. Reconfira a sincronia após cada revisão que deslocar clipes ou áudio.

Não confunda:

- **Legenda gravada no MP4:** o renderer atual cria ASS e aplica as legendas ao vídeo.
- **Configuração preservada no plano:** `captions`, cor e evidências de transcrição disponíveis no plano.
- **Legenda editável por evento:** texto e intervalos ajustáveis como itens independentes no destino — não oferecido pelo contrato atual.

Não afirme que o texto reconhecido pode ser corrigido no plano atual: `captions` só aceita `off`, `phrases` e `dynamic`; o renderer usa as palavras transcritas. Se correção textual ou pontuação específica for requisito, sinalize que o executor não oferece essa edição estruturada e não apresente o resultado como corrigido/editável.

## 4. Combinações condicionais e critérios mantidos

- **Áudio × qualquer Skill:** áudio é a avaliação padrão em toda edição de vídeo com áudio. Limpeza, ganho, compressão, ducking e mixagem são condicionais; a presença de música não é requisito.
- **Transcrição × Motion Graphics:** combine para legenda estilizada, animação, texto ou inserção sincronizada à fala. Transcrição decide texto/tempo; Motion Graphics decide a apresentação visual.
- **Transcrição × Storytelling/Longform:** use Transcrição para confirmar fala e localização; a Skill narrativa decide a seleção, a ordem e o contexto. Remapeie legendas depois da montagem.
- **Shortform × Cortes virais:** use `skill_shortform` para adaptar uma entrega curta/móvel; use `skill_viral_cuts` somente para a estrutura específica de abertura no clímax e retorno à ação. Combine quando as duas necessidades estiverem presentes.
- **Storytelling × Longform documental:** Storytelling trata a progressão narrativa; Longform Doc trata montagem documental/entrevista extensa por blocos. Combine se ambas forem necessárias.
- **Commercial × Motion Graphics:** Comercial decide mensagem e evidência; Motion Graphics decide execução visual dos elementos. Combine apenas se houver ambas as necessidades.
- **Commercial × Shortform:** finalidade promocional seleciona Comercial; formato curto efetivamente adaptado seleciona Shortform. Não inferir um pelo outro.
- **Color/VFX × estilo:** a Skill exige necessidade de correção ou efeito visual, não apenas uma direção estética nominal.
- **Storytelling:** não acione para correções puramente técnicas, legendagem simples ou cortes sem impacto narrativo.
- **Longform Doc:** não acione apenas porque a fonte é longa.
- **Transcription:** não acione para cor, música sem diálogo ou inserção visual com horário já definido que não dependa de fala.
- **Motion Graphics:** não acione para legendagem simples com estilo já definido, nem por haver texto falado.
- **Viral Cuts:** não acione por “mais interessante”, “dinâmico” ou “viral” sem o pedido de estrutura de clímax/retorno.
- Não adicione música por padrão. Use fonte apropriada e autorização registrada quando a trilha for solicitada/aprovada.

## 5. Exemplos obrigatórios

Em todos os casos, mantenha o plano estruturado e as fontes originais. “Excluídas” significa não selecionar sem uma necessidade adicional explicitada; não impede ativação condicional indicada no caso. Para vídeo com áudio, a avaliação de `skill_audio_master` permanece padrão.

| Caso | Selecionadas | Excluídas, salvo necessidade adicional | Editabilidade e limites a preservar |
|---|---|---|---|
| **1. Decupagem simples com remoção de erros** | `skill_transcription` + `skill_audio_master` (se a fonte tiver áudio) | `skill_storytelling`, salvo reorganização/contexto entre blocos; `skill_longform_doc` salvo entrevista/doc extenso; `skill_motion_graphics`, `skill_shortform`, `skill_commercial`, `skill_color_vfx`, `skill_viral_cuts` sem seus gatilhos próprios | Conservar fonte e intervalos de origem, cortes de entrada/saída e áudio no plano; distinguir erro confirmado de pausa expressiva/respiração. Apresentar os cortes incertos para aprovação. Não prometer uma lista editável de erros ou transcrição corrigida fora dos campos atuais. |
| **2. Decupagem de entrevista** | `skill_longform_doc` + `skill_transcription` se seleção depender das falas + `skill_audio_master` (se houver áudio) | `skill_storytelling` salvo reorganização narrativa/contextual; `skill_shortform` só para adaptação curta; demais Skills sem gatilho específico | Preservar fonte, tempos de origem, ordem dos blocos, áudio escolhido e contexto necessário no plano. O schema guarda sequência/clipes e áudio; não presume metadados livres por fala ou projeto nativo de NLE. |
| **3. Legendas simples** | `skill_transcription` + `skill_audio_master` quando integra uma edição de vídeo com áudio | `skill_motion_graphics` se o estilo já estiver definido e não houver decisão visual; `skill_storytelling`, `skill_shortform`, `skill_commercial`, `skill_longform_doc`, `skill_color_vfx`, `skill_viral_cuts` sem necessidade própria | Mapear legenda à fonte de áudio e à saída após cortes. O executor grava ASS no MP4; preserva configuração/transcrição disponível no plano, mas não expõe eventos de legenda independentes para correção manual. Não tratar a legenda gravada como editável. |
| **4. Legendas animadas/estilizadas** | `skill_transcription` + `skill_motion_graphics` + `skill_audio_master` quando houver áudio | `skill_shortform` só se houver adaptação curta; as demais sem gatilho próprio | Preservar tempos e configuração aceitos. O executor suporta `phrases`/`dynamic`, cor e alguns gráficos de texto com `none`/`fade`; `dynamic` destaca palavras e não é animação customizada. Não prometer animação complexa ou legenda de evento editável. |
| **5. Correção de pontuação** | `skill_transcription` + `skill_audio_master` se fizer parte da edição de vídeo com áudio | `skill_motion_graphics` sem alteração de aparência; Skills narrativas, de plataforma e cor sem suas necessidades específicas | Conferir pontuação contra fala e preservar referência temporal. O contrato atual não aceita texto corrigido por evento nem revisão manual do transcript no draft; sinalizar a limitação e não declarar pontuação corrigida no artefato renderizado sem suporte. |
| **6. Cortes virais com abertura no clímax** | `skill_viral_cuts` + `skill_audio_master` se houver áudio; `skill_transcription` se falas determinarem o gancho/cortes; `skill_storytelling` se contexto/progressão exigir reorganização ampla | `skill_shortform` salvo adaptação para consumo curto/móvel; `skill_motion_graphics` sem títulos/sinalização; `skill_commercial` e `skill_color_vfx` sem objetivo próprio | Registrar fonte e intervalos do clímax, retorno e desfecho; preservar ocorrência da fala e mapear seus tempos de saída. Não inventar clímax, contexto ou efeito. |
| **7. Edição comercial** | `skill_commercial` + `skill_audio_master` se houver áudio; `skill_transcription` se falas/menções forem usadas como evidência; `skill_motion_graphics` se houver texto/apresentação visual; `skill_shortform` se a peça for adaptada como curta | `skill_longform_doc`, `skill_viral_cuts`, `skill_color_vfx` e `skill_storytelling` sem respectivos gatilhos | Preservar clipes, fontes, intervalos, textos/gráficos nos campos aceitos e evidência para as afirmações. Não inventar benefícios. Imagens sobrepostas e chamada comercial continuam sujeitas ao suporte e à aprovação. |
| **8. Entrega profissional no Premiere** | Nenhuma Skill é acionada apenas por escolher Premiere. Se a edição envolver fala/cortes/áudio, aplique as Skills correspondentes acima, inclusive `skill_audio_master` como avaliação padrão de vídeo com áudio | Todas as Skills sem necessidade editorial concreta; não adicionar uma Skill para “exportar Premiere”, integração, XML, SRT ou plugin | Preservar EDL JSON interna, fontes e decisões no plano único. O executor não exporta projeto Premiere ou XML, não gera SRT e não importa correções externas. Informar que transferência editável compatível ainda precisa ser desenvolvida e validada. |
| **9. Revisão manual de um corte ou legenda** | Para corte de fala: `skill_transcription` + `skill_audio_master` se houver áudio; `skill_storytelling` só se a revisão alterar narrativa/contexto. Para legenda: `skill_transcription`; acrescente `skill_motion_graphics` se a revisão alterar estilo/posição | Skills não relacionadas ao elemento revisado; `skill_longform_doc` apenas se houver decisão documental por blocos; Shortform/Commercial/Color/Viral apenas se seus gatilhos forem atingidos | No agente, preservar ingestões válidas, alterar o draft via `revise` dentro do schema e manter intervalos/fonte. Alteração feita manualmente num NLE não é lida nem sincronizada de volta. Texto de legenda não pode ser editado pelo contrato atual; não prometer correção externa refletida no plano. |

## 6. Contrato de carregamento e divergências conhecidas

`agent/planning.py` declara em `MANUALS` somente cinco identificadores: `skill_shortform`, `skill_longform_doc`, `skill_color_vfx`, `skill_audio_master` e `skill_motion_graphics`. Os demais quatro manuais existem, mas `load-skill` rejeita `skill_transcription`, `skill_storytelling`, `skill_commercial` e `skill_viral_cuts`. Consulte-os diretamente como referência editorial; não tente carregá-los na CLI.

O planejador chama `load_skill` para o manual associado ao estilo, acrescenta áudio por padrão, cor quando há parâmetros de cor e Motion Graphics para gráficos ou legendas `dynamic`. Isso não equivale ao roteamento editorial completo deste documento: o executor não registra automaticamente Transcription para legendas/decupagem, nem Storytelling, Commercial ou Viral Cuts. Não altere o código nem afirme que os manuais de referência foram carregados.

Contratos relevantes:

- `brief` exige `objective`, `deliverable`, `platform`, `audience`, `pace` e `aspect`; não acrescente campos não aceitos.
- `plan` compila a intenção validada em `output/<projeto>/edit_plan.json`. Intervalos de fonte são convertidos em frames de saída; clipes mantêm ordem e referência de áudio. Legendas aceitam somente `off`, `phrases` ou `dynamic`.
- `graphics` aceita texto, tempos de saída, posição `top|middle|lower` e movimento `none|fade`; não representa arquivos de imagem/logotipo.
- `revise` aceita `add`, `replace` e `remove` por JSON Pointer no draft; revalida o plano e invalida aprovações/candidatos anteriores.
- `approve-plan`, `render-preview`, `release-preview`, `approve-preview` e `render-final` são os comandos de aprovação e entrega MP4 atuais. Não há comando de exportação para NLE.

Antes de declarar editabilidade, verifique o arquivo real produzido e a compatibilidade no destino. Não confunda existência de transcrição, EDL JSON ou ASS intermediário do render com uma sequência editável importável.

## 7. Procedimento de roteamento

1. Identifique operação editorial, evidência necessária, presença de áudio e resultado desejado. Plataforma ou destino de software, por si só, não seleciona Skills.
2. Aplique os critérios da tabela e registre uma justificativa breve para cada Skill selecionada e para combinações condicionais.
3. Consulte o manual completo: `load-skill` apenas para os cinco nomes registrados; leitura direta para as quatro Skills de referência.
4. Verifique a implementação em `README.md`, `docs/edit-plan.md` e no executor antes de transformar uma recomendação em promessa.
5. Preserve o plano único, mídia original, intervalos e decisões não afetadas. Ao revisar no executor, use `revise` quando o campo for aceito; atualize Gates conforme o workflow.
6. Se a saída editável esperada não existir ou não for compatível, explique a pendência sem simular exportação, integração ou sincronização.
7. Se recomendações divergirem, prevalecem objetivo aprovado, sentido/contexto e evidência real. Não invente fala, pausa, erro, clímax, benefício ou preferência.

## 8. Exemplos que não acionam Skills por associação de palavras

- “Deixe mais interessante” ou “mais viral”, sem estrutura de clímax/retorno: não seleciona automaticamente `skill_viral_cuts`.
- Uma fonte curta cujo destino não seja uma adaptação curta/móvel: não seleciona automaticamente `skill_shortform`.
- Vídeo de produto sem objetivo promocional: não seleciona automaticamente `skill_commercial`.
- Vídeo longo sem entrevista, documentário ou narrativa por blocos: não seleciona automaticamente `skill_longform_doc`.
- Mudança de corte em vídeo com áudio: mantém avaliação de `skill_audio_master`, mas não adiciona automaticamente música, limpeza ou mixagem.
- “Quero legenda” com estilo simples definido: seleciona `skill_transcription`, não `skill_motion_graphics` só porque há texto na tela.
- “Estilo cinematográfico” sem pedido de correção ou efeito de cor: não seleciona automaticamente `skill_color_vfx`.
- Pedido de Premiere ou “arquivo profissional” sem uma operação editorial específica: não seleciona Skill de integração, não existente; esclarece a limitação do executor.
