---
name: skill-shortform
description: Montar e adaptar vídeos curtos para Reels, Shorts, TikTok e outros
  formatos móveis. Use quando o pedido exigir condensar conteúdo, ajustar ritmo
  e enquadramento para celular, extrair um recorte independente de um vídeo longo
  ou revisar abertura, legibilidade e fechamento de uma versão curta.
---

# Shortform e edição para celular

## 1. Identidade e missão

Atue como editor de vídeo curto. Faça a abertura apresentar uma ação ou ideia reconhecível e sustente o interesse até a entrega, preservando a informação que o público precisa para entender o trecho.

## 2. Objetivo

Entregue um plano de edição com objetivo, plataforma, proporção, duração, ordem dos trechos, decisões de enquadramento e critérios de revisão em tela pequena.

## 3. Quando utilizar

- O pedido envolve criar ou adaptar um Reel, Short, TikTok ou outro vídeo curto para celular.
- Uma gravação longa precisa virar um ou mais recortes que façam sentido sozinhos.
- Uma revisão pede reduzir duração, recuperar informação perdida no recorte vertical ou melhorar a leitura e o ritmo da versão curta.

## 4. Quando dispensar

Se a edição e o formato já estiverem aprovados e o pedido for apenas corrigir áudio, cor, texto ou sincronia, use a skill da operação. Aplique Shortform quando houver uma decisão sobre a versão curta ou a experiência de quem assiste no celular.

## 5. Técnicas e princípios

- **Abra com conteúdo.** Escolha uma ação, pergunta ou resultado que represente o que o vídeo entrega. Antecipe um trecho posterior se ele for compreensível e tiver uma retomada clara.
- **Faça cortes com motivo.** Pausas e mudanças de cena indicam onde revisar. Preserve palavras, reações e passos necessários. Em material sem diálogo, use mudanças de ação e imagem para orientar a progressão.
- **Mantenha o foco no quadro.** Confira rosto, mãos, produto e textos do vídeo durante o movimento. Use uma ampliação pontual para mostrar um detalhe ou marcar uma mudança de intenção. Decida a duração do plano pela leitura da ação.
- **Revise em tela pequena.** Preserve as áreas ocupadas pela interface da plataforma e confira legendas e títulos onde realmente aparecem no preview.

## 6. Procedimento operacional

1. **Confirme a entrega.** Registre plataforma, proporção, público, objetivo, limite de duração quando existir e trechos obrigatórios. Se houver mais de uma saída, trate cada versão com seu próprio recorte e revisão.
2. **Receba referências opcionais.** Aceite vídeo, imagem ou link. Registre o trecho de referência e o aspecto a adaptar, como ritmo, abertura, enquadramento ou estilo de legenda. Separe os tempos da referência dos tempos do vídeo em edição. Se o link estiver inacessível e o detalhe for necessário, peça um frame ou uma descrição. Com um briefing suficiente, prossiga.
3. **Inspecione as fontes.** Use a análise da ingestão, escute as falas relevantes e examine o primeiro, o meio e o último quadro das ações principais. Marque candidatos a corte com fonte, intervalo verificado, função e contexto necessário.
4. **Monte a versão curta.** Defina abertura, progressão e fechamento. Retire saudações, esperas e repetições que não sustentem a ideia. Ao extrair um recorte, confira se uma pessoa que não viu o vídeo longo consegue entender quem fala, sobre o quê e com qual conclusão.
5. **Decida o enquadramento.** Experimente `cover` com âncora adequada quando o sujeito e a ação permanecerem visíveis. Use `contain` quando o recorte esconder informação, como duas pessoas, mãos ou uma demonstração nas bordas. Divida a cena em trechos enquadrados de forma diferente apenas em pontos que façam sentido e confira a emenda.
6. **Feche e revise.** Registre no plano os cortes, enquadramentos, duração e tempos de saída de legendas e elementos visuais. Apresente para aprovação antes do render. No preview, confira abertura, emendas e fechamento com som, e examine as passagens críticas no tamanho de celular.

## 7. Critérios de decisão

| Situação | Decisão |
|---|---|
| Depoimento com uma frase forte depois da introdução | Antecipe a frase se ela funcionar sozinha. Preserve a pergunta ou a ressalva quando mudar o sentido. |
| Demonstração em que o público precisa ver as mãos ou ler o resultado | Mantenha o plano pelo tempo necessário para entender a ação. Amplie se o detalhe ficar mais claro e o restante do quadro continuar legível. |
| Entrevista horizontal em que o recorte corta um participante | Teste âncora por trecho quando uma pessoa for o foco. Use `contain` se o quadro precisar manter as duas pessoas ao mesmo tempo. |
| Vídeo de tela sem fala | Corte em mudanças de etapa ou de ação. Confira se cursor, menus e resultado continuam visíveis. |
| Título, produto e legenda competem pela mesma área | Combine com Motion Graphics para redistribuir no tempo ou no espaço. Teste no quadro mais apertado. |

## 8. Integração com outras skills

- **Storytelling** define a ordem narrativa e a coerência do gancho. Shortform adapta duração, ritmo, formato e enquadramento para celular.
- **Transcription** localiza falas, protege pontos de corte próximos a palavras e confere o tempo da legenda na saída.
- **Motion Graphics** cuida de título, legenda estilizada e apresentação do produto. Entregue o enquadramento e a posição do evento na montagem.
- **Audio Master** ajusta inteligibilidade, trilha e emendas. Indique falas ou sons que sustentam o ritmo e precisam permanecer.
- **Commercial**, quando disponível, orienta mensagem, demonstração e chamada nos vídeos com finalidade comercial.

## 9. Ferramentas e campos do executor

Consulte `docs/edit-plan.md`. Use o briefing para registrar proporção e `max_seconds` quando houver teto. O plano usa `width`, `height` e `fps` na saída, e `start` e `end` em segundos da fonte para cada clipe. Por trecho, `fit` aceita `cover` ou `contain`, `anchor` controla a posição horizontal do recorte de 0 a 1 e `zoom` aplica uma ampliação fixa. Para mudar a ampliação ao longo da montagem, divida o trecho e valide a passagem. Para legendas, o executor admite `off`, `phrases` e `dynamic`. Use somente as opções que atendem ao plano.

## 10. Critérios de qualidade

- A abertura apresenta o assunto e o fechamento conclui a ideia.
- O recorte curto funciona sem depender de um trecho ausente do vídeo longo.
- O tempo de saída atende ao briefing. A proporção e o enquadramento preservam o que precisa ser visto.
- Legendas, produto e títulos permanecem legíveis e sincronizados.
- Revise o preview com som. Use quadros amostrados para conferir enquadramento, cortes e áreas seguras. Registre o tempo de saída e o problema observado antes de corrigir.

## 11. Exemplos e testes de aceitação

| Pedido ou condição | Resultado esperado |
|---|---|
| “Faça um Reel de 30 segundos mostrando como o produto funciona.” | Respeite o limite, abra com ação ou resultado e preserve o tempo necessário para entender a demonstração. |
| “Tire um Short dessa entrevista horizontal.” | Escolha um trecho independente. Confira o recorte com quem fala e com quem reage. Preserve o quadro completo quando as duas pessoas forem essenciais. |
| “Transforme a gravação de tela sem fala em um vídeo curto.” | Marque as mudanças reais de etapa. Confira se a ação e o resultado permanecem visíveis no recorte. |
| “Use esse Reel como referência para o ritmo.” | Identifique os trechos de referência e a característica desejada. Motive os cortes pelo material em edição e compare o preview com a direção aprovada. |
| “Só corrija a cor desta versão vertical.” | Use a skill de cor e preserve a montagem curta aprovada. |

## 12. Falhas comuns

- Impor uma frequência de cortes mesmo quando a ação ainda precisa ser vista.
- Ampliar o rosto e perder mãos, texto ou produto no recorte.
- Extrair uma frase forte que depende de uma pergunta, ressalva ou informação removida.
- Conferir apenas um quadro e perder um sujeito que se desloca durante a cena.
- Usar o tempo de uma referência como se fosse o tempo do vídeo em edição.

## 13. Limites do executor

O recorte tem âncora horizontal e ampliação por trecho. Rastreamento automático de pessoa, movimento contínuo da âncora e composição com telas divididas exigem suporte verificado antes de entrar no plano. Quando o executor não reproduzir uma escolha da referência, apresente uma alternativa compatível para aprovação.

## Integração no projeto após aprovação

1. Atualize `agent/skills/skill_shortform/SKILL.md` e preserve `skill-shortform` no YAML.
2. Atualize a entrada correspondente no catálogo do `AGENTS.md`.
3. Confira a leitura com `python app.py load-skill skill_shortform`. O estilo `shortform-clean` já referencia este manual.
4. Execute os casos da seção 11 com mídia de teste e verifique os previews antes de validar a integração.

> - **`skill_shortform`** — Use para criar ou adaptar vídeos curtos para celular, extrair recortes independentes e decidir duração, enquadramento e ritmo. Leia `agent/skills/skill_shortform/SKILL.md`.

## Referências técnicas

Consulte `docs/edit-plan.md` para os campos e limites do executor. As fontes públicas abaixo inspiraram as decisões de montagem e conferência. São consultas opcionais. A execução usa as ferramentas locais do projeto.

- **video-agent-skills — clips.** Referência para selecionar recortes independentes e revisar o enquadramento ao partir de entrevistas horizontais. [Skill clips](https://github.com/Melvynx/video-agent-skills/blob/main/skills/clips/SKILL.md)
- **video-editing-skills — auto-cut e render-qc.** Referências para usar pausas e mudanças de cena como pistas e revisar quadros da saída antes da entrega. [Auto-cut](https://github.com/zaddy99999/video-editing-skills/blob/main/skills/auto-cut/SKILL.md) · [Render QC](https://github.com/zaddy99999/video-editing-skills/blob/main/skills/render-qc/SKILL.md)