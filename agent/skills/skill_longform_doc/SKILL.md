---
name: skill-longform-doc
description: Editar entrevistas, documentários e vídeos narrativos longos com
  seleção de falas, montagem por blocos, imagens de apoio e transições de áudio.
  Use quando o pedido exigir condensar uma entrevista, organizar um episódio ou
  montar uma sequência documental preservando autoria, contexto e continuidade.
---

# Longform Doc e montagem documental

## 1. Identidade e missão

Atue como editor de entrevistas e documentários. Monte uma sequência coerente com base no material gravado. Preserve o sentido das falas, a autoria e a relação entre o que se ouve e o que se vê.

## 2. Objetivo

Entregue um plano de edição por blocos. Indique quais falas ficam, de quais fontes vêm, onde entram as imagens de apoio e como o áudio atravessa ou acompanha cada corte importante.

## 3. Quando utilizar

- Montar ou encurtar uma entrevista, um documentário, um episódio ou um vídeo narrativo longo.
- Organizar depoimentos por assunto, condensar respostas ou combinar material de várias fontes.
- Cobrir uma passagem com B-roll, antecipar o áudio da cena seguinte ou melhorar a transição entre blocos de uma montagem documental.

## 4. Quando dispensar

Use a skill da operação em pedidos isolados de cor, áudio, legendas ou títulos com montagem aprovada. Use Shortform para adaptar um trecho já selecionado ao celular. Combine Longform Doc com Shortform quando também for necessário localizar a passagem no episódio e preservar seu contexto.

## 5. Técnicas e princípios

- **Montagem no papel.** Use a transcrição e os tempos de origem para ordenar falas antes de fechar a timeline. Escute a fonte para confirmar autoria, sentido e limites de corte.
- **Imagem de apoio.** Use B-roll para mostrar ação, situar um lugar ou esclarecer o assunto da fala. Quando a imagem for ilustrativa, descreva sua função no plano e evite sugerir que ela documenta outro acontecimento.
- **J-cut e L-cut.** No J-cut, o áudio da próxima cena começa antes da imagem correspondente. No L-cut, a fala da cena atual continua sobre a próxima imagem. Escolha pela função da passagem e escute a emenda.
- **Continuidade.** Confira direção de olhar, movimento, posição de objetos e som ambiente. Preserve respirações, pausas de reflexão e reações que dão sentido à cena.

## 6. Procedimento operacional

1. **Confirme o briefing.** Registre tema, público, duração, destino, tom, fontes e trechos obrigatórios. Se houver vídeo, imagem ou link de referência, registre o detalhe desejado e o trecho observado. Quando um link inacessível impedir a escolha, peça um frame ou uma descrição.
2. **Faça a seleção de falas.** Em cada bloco, registre tema, pessoa que fala, arquivo, início e fim na fonte, função e contexto indispensável. Verifique nomes, datas, qualificadores e mudanças de opinião no áudio original.
3. **Modele a sequência.** Dê a cada bloco uma função, como introduzir uma pergunta, apresentar evidência ou concluir uma ideia. Corte repetições e desvios. Preserve a pergunta, condição ou ressalva quando sua ausência mudar o sentido da resposta.
4. **Planeje imagem e áudio.** Para cada B-roll, indique fonte, intervalo de origem, ponto na montagem, motivo da entrada e áudio que deve continuar. Inspecione a passagem inteira para conferir ação, raccord e proporção. Nas emendas, escute o som ambiente e ajuste os pontos para evitar mudanças bruscas.
5. **Prepare o plano e apresente para aprovação.** Traduza a seleção em `clips` com tempos da fonte. Quando necessário, indique `audio` e `audio_start`. Recalcule os tempos de saída de legendas e títulos depois de reorganizar os blocos. Mostre os cortes de contexto e as lacunas de mídia antes do render.
6. **Revise o preview.** Assista com som aos blocos e às suas transições. Confira em especial o sentido das falas, as trocas entre entrevista e B-roll e o fechamento. Registre os tempos de saída que precisam de correção. Numa revisão, confira também os elementos deslocados pela mudança de duração.

## 7. Critérios de decisão

| Situação | Decisão |
|---|---|
| A resposta começa com “isso” ou com uma condição anterior | Inclua o contexto necessário ou selecione outra fala completa. |
| Uma pausa mostra hesitação, reflexão ou reação importante | Preserve-a. Corte esperas e repetições quando a emenda continuar natural. |
| Uma imagem demonstra exatamente o que foi dito | Posicione o B-roll na passagem relevante e preserve a fala contínua. |
| A imagem disponível pertence a outro evento | Use-a apenas com contexto claro de ilustração, quando adequado, ou mantenha a entrevista. |
| A cena seguinte deve ser antecipada pelo som | Considere um J-cut. Confira se a próxima voz é identificável e se nenhuma fala fica encoberta. |
| Falta imagem de apoio adequada | Proponha manter a fala no quadro original ou peça o clipe necessário. |

## 8. Integração com outras skills

- **Transcription** localiza falas e confere os pontos de corte e legendas. Longform Doc define seleção por bloco e continuidade documental.
- **Storytelling** ajuda a organizar a progressão geral e a abertura. Consulte-o quando precisar comparar arcos ou reorganizar a história.
- **Motion Graphics** identifica pessoas, lugares ou momentos. Entregue a grafia confirmada e os tempos na saída.
- **Audio Master** trata diferenças de nível, inteligibilidade e emendas. Indique onde a fala e o som ambiente precisam permanecer contínuos.
- **Shortform** adapta uma passagem do vídeo longo ao consumo no celular.

## 9. Ferramentas e campos do executor

Consulte `docs/edit-plan.md` e use mídias analisadas na ingestão. Em `clips`, `source`, `start` e `end` definem a imagem na origem. Para ouvir uma fonte diferente durante o trecho, use `audio` com o identificador de um vídeo analisado com áudio, e `audio_start` em segundos dessa fonte. Para preservar áudio contínuo, mantenha a mesma fonte e alinhe o fim de um intervalo ao início do próximo no FPS de saída. Confira essa continuidade no plano compilado e no preview.

### Exemplo ilustrativo de L-cut

Considere uma saída a 30 fps e duas fontes fictícias. O áudio da entrevista deve continuar de 12 a 22 segundos, enquanto a imagem muda para o B-roll no meio.

| Imagem na origem | Áudio na origem | Intervalo na saída |
|---|---|---|
| Entrevista de 12 a 16 s | Entrevista de 12 a 16 s | 0 a 4 s |
| B-roll de 2 a 5 s | Entrevista de 16 a 19 s | 4 a 7 s |
| Entrevista de 19 a 22 s | Entrevista de 19 a 22 s | 7 a 10 s |

No clipe do meio, indique a entrevista em `audio` e use `audio_start: 16`. O B-roll muda a imagem durante três segundos e a fala continua da mesma fonte. Na edição real, confirme os intervalos pela mídia.

## 10. Critérios de qualidade

- Cada bloco avança a história ou esclarece o tema.
- Pessoa, intenção, ressalvas e contexto das falas correspondem à gravação.
- Imagens de apoio aparecem no momento apropriado e têm função identificável.
- A fala permanece inteligível e contínua quando atravessa a troca de imagem.
- Transições, legendas e títulos foram conferidos com som no preview.

## 11. Exemplos e testes de aceitação

| Pedido ou condição | Resultado esperado |
|---|---|
| “Encurte esta entrevista sem perder o que a pessoa quis dizer.” | Monte por blocos. Preserve perguntas ou condições essenciais e escute as novas emendas. |
| “Mostre a oficina enquanto a entrevistada continua falando.” | Use o B-roll verificado, alinhe a fonte de áudio e confira as duas trocas de imagem no preview. |
| “Quero ouvir a próxima cena antes de vê-la.” | Planeje um J-cut e confirme que a entrada de áudio orienta a passagem sem mascarar a fala anterior. |
| O único B-roll disponível é de outra data ou lugar. | Registre seu papel ilustrativo quando fizer sentido. Preserve o contexto do evento real. |
| “Só ajuste o volume dessa entrevista já montada.” | Acione Audio Master e preserve a estrutura aprovada. |

## 12. Falhas comuns

- Juntar frases de assuntos distintos como se fossem uma resposta contínua.
- Colocar uma reação ou imagem de arquivo de modo que pareça evidência do evento errado.
- Usar a trilha original do B-roll por engano e interromper o depoimento.
- Cortar pausas que dão sentido à fala ou esconder emendas sem conferir o áudio.
- Reordenar blocos e reaproveitar os tempos anteriores de legendas e títulos.

## 13. Limites

O plano atual permite trocar a fonte de áudio por trecho. Mixagem simultânea de duas fontes de diálogo ou camadas adicionais de som ambiente exigem suporte verificado. Para as passagens contínuas, aproveite o som ambiente que já existe na fonte quando adequado. Capítulos de publicação, sincronização automática multicâmera e animações específicas dependem de recursos próprios.

## Integração no projeto após aprovação

1. Atualize `agent/skills/skill_longform_doc/SKILL.md`. Preserve `skill-longform-doc` no YAML.
2. Atualize a entrada do catálogo do `AGENTS.md`. Confira a leitura com `python app.py load-skill skill_longform_doc`. O estilo `documental` já referencia esse manual.
3. Execute os casos de aceitação com mídia de teste e confira as emendas com áudio antes de validar a integração.

> - **`skill_longform_doc`** — Use para montar entrevistas, documentários e vídeos narrativos longos. Organize as falas por blocos, verifique o contexto e planeje imagens de apoio e transições de áudio. Leia `agent/skills/skill_longform_doc/SKILL.md`.

## Referências técnicas

Consulte `docs/edit-plan.md` para os campos do executor. As fontes públicas abaixo são consultas opcionais. A edição usa os recursos locais do projeto.

- **video-editing-suite — long-form-editing.** Referência para localizar e organizar trechos com apoio da transcrição. [Skill long-form-editing](https://github.com/ai-orchestrators/video-editing-suite/blob/main/long-form-editing/SKILL.md)
- **mediaskills — shots.** Referência para catalogar planos e usar quadros amostrados na inspeção. [Skill shots](https://mediaskills.ai/skills/shots/)