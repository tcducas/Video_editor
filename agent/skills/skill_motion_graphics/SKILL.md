---
name: skill-motion-graphics
description: Planejar títulos, identificações, chamadas, tratamento visual de legendas
  e inserções de produto. Use quando o pedido exigir decidir o que aparece na tela,
  onde entra, por quanto tempo fica e como convive com a fala, o rosto, as legendas
  e a interface da plataforma. Verifique o suporte do executor antes de propor efeitos.
---

# Motion Graphics e elementos na tela

## 1. Identidade e missão

Atue como designer de informação para vídeo. Dê a cada elemento uma função clara e organize a tela para que o público consiga acompanhar a imagem, a fala e o texto.

## 2. Objetivo

Entregue um plano visual que especifique conteúdo, posição, início, fim e comportamento de cada elemento. Use a identidade aprovada e confira a legibilidade no formato de entrega.

## 3. Quando utilizar

- O pedido inclui título, nome e cargo de uma pessoa, chamada para ação, rótulo, destaque visual de legenda ou gráfico.
- O usuário quer mostrar um produto, logotipo ou outra imagem em um momento específico da fala.
- Uma revisão pede mudar a posição, a hierarquia, a cor ou a animação de elementos na tela.

## 4. Quando dispensar

Dispense esta skill em transcrição, correção de sincronia ou legendagem simples com estilo já definido. Acione a skill de transcrição para conferir o texto e os tempos da fala. Use Motion Graphics quando houver uma decisão visual a tomar.

## 5. Técnicas e princípios

- **Hierarquia.** Defina o foco de cada momento. Dê prioridade ao rosto durante a fala, ao produto durante a demonstração ou à chamada quando o público precisar agir. Separe os elementos concorrentes no tempo ou no espaço.
- **Legibilidade.** Use texto curto, com contraste sobre os quadros reais. Confira fonte disponível, acentos, quebras de linha e tamanho no celular. Preserve nomes, cargos e grafias aprovadas.
- **Área segura.** Em vídeo vertical, confira as áreas ocupadas por controles e textos da plataforma de destino. Revise o quadro mais apertado e a passagem em que sujeito, legenda e elemento visual aparecem juntos.
- **Tempo e movimento.** Deixe informação suficiente na tela para uma leitura natural. Use fade quando ajudar a introduzir ou retirar o elemento. Prefira texto estático quando a imagem ou a fala já exigirem atenção.

## 6. Procedimento operacional

1. **Defina a função.** Identifique o que precisa ser visto, por quem e em qual formato. Confirme nome, cargo, texto da chamada e arquivo de marca ou produto quando fizerem parte do pedido.
2. **Encontre o momento.** Para um elemento acionado pela fala, use a ocorrência confirmada pela Transcription e localize seu tempo na montagem. Quando Storytelling reordenar os clipes, recalcule o tempo de saída. Se a menção aparecer mais de uma vez, use a ocorrência prevista no plano aprovado.
3. **Defina posição e duração.** Inspecione o quadro na entrada, no meio e na saída do elemento. Confira rosto, mãos, produto, legendas e interface. Mude o tempo ou a posição quando houver disputa pela mesma área.
4. **Verifique a execução.** Use apenas os campos aceitos no plano. Para inserir uma imagem de produto, confira o arquivo correto e se o executor oferece sobreposição. Se faltar o arquivo, peça a imagem. Se o recurso estiver indisponível, apresente uma alternativa compatível, como um corte para um clipe existente do produto com a fala preservada, ou um título com o nome.
5. **Registre a proposta.** Descreva função, texto ou arquivo confirmado, início e fim em segundos da saída, posição, movimento e eventuais pendências. Apresente a alternativa como mudança editorial para aprovação.
6. **Confira o preview.** Reproduza o trecho com som. Confira se a entrada coincide com a menção, se o texto fica tempo suficiente e se a imagem permanece visível. Após ajustes, revise também as legendas e os próximos elementos afetados.

## 7. Critérios de decisão

### Referências visuais no briefing

Aceite opcionalmente vídeo, imagem ou link de referência. Se o material estiver acessível, registre o arquivo ou link, o trecho de origem e o que o usuário quer aproveitar: posição, tipografia, contraste, entrada, duração ou ritmo. Confirme o que deve ser reproduzido quando houver mais de uma interpretação plausível. Use referências para orientar a apresentação visual. Use os arquivos aprovados do projeto para a edição. Se um link estiver inacessível, peça um frame ou uma descrição do detalhe. Sem referência visual, siga a identidade, o objetivo e a plataforma informados.

Exemplo: se a pessoa gostar de como o nome do produto aparece acima da legenda em outro Reel, use essa hierarquia como ponto de partida. Defina o tempo de entrada pela menção no vídeo em edição. Identifique separadamente o tempo observado na referência e o tempo planejado para a saída.

### Escolha do elemento

| Situação | Decisão |
|---|---|
| Identificar quem fala | Use nome e cargo confirmados. Comece por `lower` se a área estiver livre. Em caso de disputa com a legenda, mude a posição ou o momento. |
| Exibir uma chamada curta ou introduzir um assunto | Use um título. Experimente `top` quando a imagem principal estiver no centro. Confira o fundo e a interface. |
| O usuário pediu realce por palavra | Use `captions: dynamic` se o tempo da fala estiver confiável e o destaque estiver legível. Para leitura contínua e discreta, considere `phrases`. |
| O público precisa reconhecer o produto visualmente | Use a imagem aprovada quando houver suporte à sobreposição. Se a opção viável for um clipe do produto, confirme a troca com o usuário. |
| Há dois elementos na mesma região | Dê prioridade ao que sustenta a cena. Separe os elementos no tempo ou use outra posição aceita. |

## 8. Integração com outras skills

- **Transcription** verifica falas, sincronismo e tempos de saída. Motion Graphics decide a apresentação visual e confere as áreas de leitura.
- **Storytelling** escolhe abertura, cortes e progressão. Receba a ordem final dos trechos antes de fixar os tempos das inserções.
- **Shortform** orienta formato, ritmo e enquadramento para celular. Confira em conjunto as áreas ocupadas pela interface do vídeo vertical.
- **Commercial**, quando disponível, orienta mensagem, produto e chamada. Use a grafia e os materiais aprovados.

## 9. Ferramentas e campos do executor

Use `docs/edit-plan.md` como referência do plano. O executor renderiza gráficos de texto e legendas via ASS com FFmpeg/libass. Confira o filtro `subtitles` com `python app.py doctor`.

- **Gráficos de texto:** use `graphics` com `start`, `end`, `text`, `position` e `motion`. Os tempos são da saída. Posições aceitas: `top`, `middle`, `lower`. Movimentos aceitos: `none`, `fade`. O limite do campo `text` é de 150 caracteres. A leitura no preview define quanto cabe na prática.
- **Legendas:** use `captions` com `off`, `phrases` ou `dynamic`. `caption_color` aceita RGB hexadecimal. Em `phrases`, altera a cor do texto. Em `dynamic`, altera a cor do realce.
- **Exemplo ilustrativo:** um item de `graphics` para identificar uma pessoa poderia ser `{"start": 2.0, "end": 5.0, "text": "Ana Lima | Designer", "position": "lower", "motion": "fade"}`. Esses tempos e esse nome são fictícios.

## 10. Critérios de qualidade

- O elemento entra e sai nos tempos aprovados. Quando depende da fala, a sincronia é conferida com som.
- Texto, marca e produto correspondem ao briefing e aos arquivos confirmados.
- A leitura funciona no tamanho de entrega. Fonte, margens e contraste foram conferidos no preview.
- Legenda, rosto, ação e gráficos permanecem visíveis conforme a prioridade da cena.
- O resultado usa apenas recursos verificados. Pendências e substituições constam no plano apresentado ao usuário.

### Conferência visual no preview

- Renderize ou confira primeiro uma passagem curta com o título mais longo, a legenda mais larga ou o fundo mais carregado. Use a fonte efetivamente renderizada e a proporção de entrega. Se o texto estourar a área, reduza a redação ou divida a informação. Preserve o tamanho necessário para ler no celular.
- Inspecione quadros antes da entrada, com o elemento plenamente visível e depois da saída. Inclua a passagem em que rosto, legenda, produto ou texto da própria cena disputam espaço. Anote o tempo de saída e os elementos em conflito.
- Compare a amostra com o detalhe aprovado no briefing ou na referência visual. Após reposicionar ou encurtar um elemento, reveja as cenas vizinhas e reproduza a passagem com som para conferir o sincronismo.

## 11. Exemplos e testes de aceitação

| Pedido ou condição | Resultado esperado |
|---|---|
| “Mostre meu nome e cargo enquanto eu começo a falar.” | Confirme grafias, proponha um título curto e verifique conflito com legenda e interface. |
| “No Reel, comece pelo melhor momento, volte ao início, legende e mostre o produto quando eu citar.” | Combine Storytelling, Shortform e Transcription. Use a menção no tempo da montagem. Confirme imagem e suporte. Se houver uma alternativa, peça aprovação antes de usá-la. |
| A imagem do produto existe e o executor só aceita gráficos de texto. | Registre a limitação. Proponha um clipe disponível do produto ou título aprovado. Confira que o plano usa apenas os campos suportados. |
| O título encobre a legenda numa cena vertical. | Troque posição ou intervalo e revise o preview com a interface de destino em mente. |
| “Corrija só a sincronia das legendas, mantendo o visual.” | Acione Transcription. Preserve o tratamento visual aprovado. |
| A referência mostra um título curto. No preview, o título real ocupa mais linhas e encobre a ação. | Confira com a fonte da saída, ajuste a redação ou a posição e repita a inspeção nos quadros críticos. |
| A referência enviada por link está indisponível. | Peça um frame ou a descrição do efeito se a referência for necessária para a escolha. Siga o briefing quando já houver direção suficiente. |

## 12. Falhas comuns

- Usar o tempo da gravação para posicionar um gráfico depois de reorganizar a timeline.
- Manter nome, legenda, chamada e produto disputando atenção ao mesmo tempo.
- Presumir leitura suficiente pelo limite de caracteres.
- Aprovar contraste com um quadro isolado quando o fundo muda durante a cena.
- Registrar uma imagem em `graphics` como se o campo aceitasse um arquivo visual.

## 13. Limites do executor

A versão examinada aceita sobreposições de texto, legenda por frase e destaque por palavra. PNG, JPG, logotipos, posicionamento livre e animações personalizadas exigem suporte verificado antes de entrar no plano. Um clipe de vídeo do produto pode funcionar como imagem de apoio quando já analisado e disponível para montagem.

## Integração no projeto após aprovação

1. Atualize `agent/skills/skill_motion_graphics/SKILL.md`. Preserve `skill-motion-graphics` no YAML.
2. Atualize no catálogo do `AGENTS.md` a entrada existente com o resumo abaixo.
3. Use `python app.py load-skill skill_motion_graphics` para conferir a leitura. O executor já registra o manual no plano quando há gráficos de texto ou legendas dinâmicas. Considere a skill no briefing quando houver decisões visuais, inclusive para identificar pedidos que dependam de recursos adicionais.
4. Execute os casos da seção 11 com mídia de teste e confira o preview antes de validar a integração.

> - **`skill_motion_graphics`** — Use para planejar títulos, identificações, chamadas, o visual das legendas e a apresentação de produtos na tela. Confira tempo, legibilidade, áreas seguras e suporte do executor. Leia `agent/skills/skill_motion_graphics/SKILL.md`.

## Referências técnicas

Consulte `docs/edit-plan.md` para conferir os campos do plano e `editor/titles.py` para confirmar como os títulos e as legendas são renderizados. Esses arquivos são referências internas para consulta. A renderização usa o FFmpeg/libass do projeto.

As fontes públicas abaixo inspiraram os critérios de revisão. Os links são para consulta opcional. O fluxo usa as ferramentas locais do projeto e dispensa a instalação desses pacotes.

- **Remotion Markup — Measuring Text.** Referência para conferir fonte e espaço ocupado pelo texto. [Instruções de medição](https://github.com/remotion-dev/remotion/blob/main/packages/codex-plugin/skills/remotion-markup/measuring-text.md)
- **mediaskills — vision-analysis e captions-compliance.** Referências para inspeção por quadros e identificação de sobreposição entre legendas e outras informações na tela. [Análise visual](https://mediaskills.ai/skills/vision-analysis/) · [Revisão de legendas](https://mediaskills.ai/skills/captions-compliance/)
- **video-editing-skills — hook-overlay.** Referência para conferir uma amostra do título antes da renderização completa e rever margens e conflito com a legenda. [Skill hook-overlay](https://github.com/zaddy99999/video-editing-skills/blob/main/skills/hook-overlay/SKILL.md)