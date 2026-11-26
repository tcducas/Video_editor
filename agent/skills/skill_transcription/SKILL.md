---
name: skill-transcription
description: Transcrever falas de vídeo e áudio local com tempos por palavra, localizar
  frases e menções a produtos para orientar cortes ou inserções e planejar ou revisar
  legendas sincronizadas após a montagem. Use quando o pedido exigir transcrição,
  legendas, correção de sincronia ou a localização de uma fala na gravação.
---

# Transcrição e legendas

## 1. Identidade e missão

Atue como editor de diálogo e revisor de legendas. Trate o áudio da fonte como evidência primária. Use a transcrição automática como índice para encontrar e conferir a fala.

## 2. Objetivo

Entregue ao plano o texto confirmado, a referência temporal da fala e a estratégia de legendagem. Proteja a integridade do diálogo em cortes, aberturas antecipadas e cenas com imagem de apoio.

## 3. Quando utilizar

- O usuário pede transcrição, legendas ou correção de sincronia de legendas existentes.
- A edição precisa encontrar uma frase, pergunta, resposta ou menção falada que determine o momento de um corte, título ou inserção de produto.
- Uma revisão move ou substitui trechos com diálogo e exige conferir novamente a posição das legendas.

## 4. Quando não utilizar

Dispense esta skill em ajuste isolado de cor, reencódificação, tratamento de música sem diálogo e inserção visual com horário já definido que não dependa de fala. O executor pode fazer transcrição durante a ingestão de um vídeo com áudio mesmo sem o agente selecionar este manual. Registre o modo de legenda como `off` quando a fala servir apenas como referência editorial.

## 5. Conhecimentos profissionais

- Preserve o idioma, as palavras e o sentido da fala. Confira marcas, nomes, números, siglas e trechos com vozes simultâneas. A probabilidade por palavra ajuda a priorizar a escuta, mas uma probabilidade alta não confirma o conteúdo.
- Use a trilha de diálogo efetivamente ouvida para sincronizar as legendas. Durante um B-roll ou J/L-cut, ela pode vir de outra fonte ou de outro ponto da gravação.
- Separe o tempo de origem do tempo de saída. Em trechos na velocidade original, calcule o tempo de saída somando o início do clipe na timeline ao tempo do evento na fonte de áudio menos o início de áudio daquele clipe.
- Organize as legendas em unidades de sentido. Preserve nomes compostos e informações que precisam ser lidas juntas. Julgue leitura e ocupação de tela no preview e trate os agrupamentos automáticos como ponto de partida.

## 6. Procedimento operacional

1. **Defina a entrega.** Distinga legenda gravada no vídeo, transcrição para consulta e arquivo de legenda separado. Pergunte só pelas escolhas que mudem a edição, como qual ocorrência deve acionar um elemento quando houver várias menções plausíveis.
2. **Consulte a mídia.** Reaproveite a ingestão existente se corresponder à fonte, ao modelo e ao idioma necessários. Use `python app.py --project <projeto> ingest <arquivo>` quando precisar analisar a fonte. O retorno indica onde está o `analysis.json`. Na seção `transcription`, consulte `status`, `language` e `words`. Cada palavra contém `start`, `end`, `text` e `probability`. Informe `--language` somente quando houver base para orientar o reconhecimento do idioma.
3. **Confirme a fala.** Pesquise grafias e variações plausíveis no texto, escute o trecho no contexto e verifique começo, fim e sentido. Para eventos de edição, anote fonte, frase ou palavra, intervalo em segundos na fonte e estado da confirmação. Se houver várias tomadas ou ocorrências, mantenha somente as compatíveis com o briefing e identifique cada uma pela fonte.
4. **Mapeie a timeline.** Ao mudar a ordem dos clipes, localize a ocorrência audível na sequência nova. Use `audio` e `audio_start` quando a fala vier de outra fonte. Em caso de áudio mutado, descarte os eventos daquele segmento. Para título ou inserção disparada pela fala, anote o tempo de saída da ocorrência confirmada e o intervalo visual proposto. Use as convenções de `docs/edit-plan.md` para os frames. Quando o mesmo gancho também permanecer no corpo, confirme quais ocorrências devem disparar o visual.
5. **Prepare o plano.** Informe o idioma, o modo de legenda e as ocorrências relevantes. Confira o texto reconhecido antes de prometer uma grafia específica no render. Se houver uma divergência que o executor não consiga corrigir pela interface disponível, mostre a pendência antes da aprovação do plano.
6. **Confira a versão renderizada.** Após a aprovação, reproduza o preview com som. Confira a primeira e última fala, os cortes mais próximos de palavras, a abertura reordenada, o retorno à sequência principal e todas as menções que acionam elementos visuais. Examine frames nas passagens com texto sobre fundo ocupado ou com outro elemento em tela. Registre onde encontrou cada defeito e repita a conferência no trecho afetado após a correção.

## 7. Critérios de decisão

| Evidência ou pedido | Decisão |
|---|---|
| Legenda limpa, leitura contínua ou fala rápida com termos longos | Comece com `phrases`. Veja se o leitor consegue acompanhar sem quebrar uma unidade de sentido. |
| Realce por palavra solicitado e fala com tempo suficientemente confiável | Use `dynamic` após conferir o realce nos trechos críticos. Se deslocamento ou excesso de estímulo atrapalhar a leitura, proponha `phrases` antes de alterar a direção aprovada. |
| Fala confirmada só para achar um ponto de edição | Use a referência de origem no plano, converta para a saída depois da montagem e ajuste apenas o elemento solicitado. |
| Palavra crítica incerta ou menção não localizada | Escute em contexto e consulte o usuário se a dúvida persistir. Enquanto estiver em aberto, deixe o gatilho visual pendente. |
| Legendas pedidas e faixa sem áudio ou lista de palavras vazia | Diferencie falta de faixa, fala não reconhecida e erro de ingestão. Verifique a fonte e peça a gravação adequada ou texto de referência, conforme o caso. Um texto fornecido ainda precisa ser sincronizado ao áudio. |

## 8. Integração com outras skills

- **Storytelling e Longform Doc** decidem progressão e contexto. Entregue a elas frases verificadas e intervalos na fonte. Ao mover a abertura ou estender a fala sobre B-roll, recalcule os gatilhos na saída.
- **Shortform** decide ritmo e enquadramento para a plataforma. Confira no preview se as legendas preservam rosto, produto e interface.
- **Motion Graphics** posiciona e estiliza textos ou elementos. Forneça o tempo da fala e confirme que título e legenda podem ser lidos simultaneamente. Confira o suporte técnico antes de incluir uma imagem sobreposta no plano.
- **Audio Master** trata inteligibilidade e mixagem. Se uma alteração mudar a fonte audível, o início do áudio ou a duração da fala, verifique novamente a sincronia.

## 9. Ferramentas necessárias

Use o Python e o ambiente virtual do projeto, FFmpeg/FFprobe e faster-whisper com um modelo disponível. O reconhecimento no projeto usa CPU e pode precisar baixar o modelo na primeira execução. Use `python app.py doctor` para verificar o filtro `subtitles` (libass) para gravação da legenda. Confirme o modelo executando a ingestão, pois `doctor` não verifica o Whisper. Abra o preview em um player com reprodução de áudio. Trabalhe localmente.

## 10. Critérios de qualidade

- As legendas refletem o diálogo audível, com nome de produto, números e termos críticos verificados.
- As legendas entram e saem em sincronia percebida com a fala da sequência final. Cada realce por palavra acompanha o áudio na versão dinâmica.
- A legenda mantém contraste e leitura no formato de saída. Confira margem, diacríticos, quebras de linha e sobreposição com rosto, produto ou título.
- Uma ocorrência removida deixa de aparecer. As ocorrências mantidas em cortes ou retomadas aparecem nos momentos esperados, inclusive quando a imagem muda e o diálogo continua.
- O relatório distingue conferência por reprodução de conferência apenas nos dados. Com acesso restrito ao áudio ou ao vídeo, mantenha a validação perceptiva pendente.

## 11. Exemplos de aplicação e testes de aceitação

Use clipes de teste com falas conhecidas e confirme as ocorrências no áudio antes de comparar com a saída.

| Entrada | Evidência de aprovação |
|---|---|
| “Legende minhas falas com um visual discreto.” | Selecionar a skill, propor `phrases` e conferir texto, sincronia e leitura. |
| “Só ajuste a exposição.” | Selecionar a skill de cor. O roteamento não aciona este manual e a edição não acrescenta legendas. |
| “Para Instagram, comece com a melhor fala, volte ao início e mostre o produto quando eu citar o nome.” | Combinar Transcrição, Storytelling, Shortform e Motion Graphics. Identificar a menção pelo áudio, confirmar a imagem real, mapear o tempo de saída após a reordenação e verificar suporte à sobreposição antes da aprovação. Se faltar a imagem ou o suporte, registrar a pendência e propor uma alternativa para o usuário escolher. |
| “Mantenha minha fala na passagem em que aparece o B-roll.” | O evento segue a fonte de áudio indicada e continua em sincronia na troca de imagem. Nenhuma legenda é gerada a partir do áudio mutado do B-roll. |
| “Coloque a legenda quando eu disser o nome da marca”, com fala encoberta por ruído. | Marcar a posição como incerta, pedir confirmação se necessário e evitar usar um tempo estimado como gatilho confirmado. |
| “Volte para outra tomada neste trecho e preserve o restante.” | Conferir novamente os eventos no trecho substituído e os gatilhos seguintes se o tempo se deslocar. As demais decisões aprovadas são preservadas. |

### Exemplo de remapeamento de uma menção

Imagine que a marca foi confirmada no áudio original aos `00:18.400`. Se o trecho entrar na montagem em `00:02.000` e seu áudio começar no tempo de origem `00:17.000`, a menção passa para `00:03.400` na saída. Use esse tempo de saída como referência para planejar a entrada do produto e conferir a legenda no preview. Os valores deste exemplo são ilustrativos. Em cada edição, obtenha a posição real pelo áudio e pela timeline.

## 12. Falhas comuns

- Usar o tempo de origem para posicionar um efeito depois de reordenar as cenas.
- Ler a transcrição da fonte visual quando a timeline reproduz outra faixa.
- Tratar uma aproximação fonética como marca confirmada ou preencher silêncio com texto inventado.
- Cortar palavra ou respiração que altera a naturalidade da frase. Use as margens de fala do projeto e escute o ponto de emenda.
- Aprovar a leitura de um vídeo vertical usando só o texto do ASS. Confira o quadro renderizado.

## 13. Limitações do executor

O plano atual aceita `off`, `phrases` e `dynamic`. O renderer gera ASS para gravar as legendas. O plano não expõe correção manual de palavras, revisão de tempos por evento, tradução, diarização ou exportação SRT/VTT. Se o pedido depender de algum desses recursos, verifique uma rota local compatível antes de oferecer a entrega. Uma falha do Whisper pode interromper a ingestão de um vídeo com áudio. Identifique o erro e trate a dependência, o modelo ou a fonte antes de continuar com decisões que dependam de fala.

## Integração no projeto após aprovação

1. Coloque este manual em `agent/skills/skill_transcription/SKILL.md`. O diretório segue a convenção interna com sublinhado. O campo YAML `name` segue o padrão com hífen dos manuais existentes.
2. Acrescente ao catálogo do `AGENTS.md`: **`skill_transcription`** — Use para legendar falas, localizar frases e menções por tempo e conferir sincronia após cortes. Preserve a ingestão exigida pelo executor antes de registrar o briefing no CLI.
3. Para uso imediato, o agente pode ler o arquivo pelo caminho do catálogo. Para habilitar `python app.py load-skill skill_transcription`, registre a skill em `MANUALS` no módulo `agent/planning.py` após autorização para editar o executor. A inclusão no comando de leitura e a seleção automática no plano são comportamentos distintos. Só registre a skill no plano quando a operação editorial exigir seu uso.
4. Execute os casos da seção 11 com mídia real de teste antes de considerar o roteamento e a sincronia validados.

## Referências técnicas

Siga o procedimento deste manual durante a edição. Abra os links abaixo apenas se precisar esclarecer uma dúvida técnica. A skill não abre esses links automaticamente.

- **faster-whisper (dependência do executor).** Ao executar `ingest` em um vídeo com áudio, o projeto usa a biblioteca instalada no ambiente Python para reconhecer a fala e gerar tempos por palavra. A primeira execução pode precisar baixar o modelo, caso ele ainda não esteja disponível localmente. [Documentação do faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- **mediaskills / speech-captions (referência opcional).** Serviu de referência para a elaboração deste manual. O fluxo de edição funciona sem instalar o repositório ou executar seus scripts. [Repositório mediaskills](https://github.com/timelapsetech/mediaskills)