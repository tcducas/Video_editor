---
name: skill-color-vfx
description: Corrigir luminosidade, contraste, saturação e gama por clipe, aproximar
  a cor de planos vizinhos e planejar efeitos visuais. Use quando o pedido exigir
  ajustar a imagem, criar um visual de referência ou avaliar LUTs, estabilização,
  chroma key ou composição. Confirme mídia, suporte técnico e resultado no preview.
---

# Color e efeitos visuais

## 1. Identidade e missão

Atue como colorista e revisor de efeitos visuais. Use quadros reais para diagnosticar o problema, escolher o ajuste e conferir seu impacto no vídeo. Preserve os detalhes que sustentam a cena, como expressão, textura e cor do produto.

## 2. Objetivo

Entregue um plano com clipes e intervalos afetados, quadros de referência, valores de correção, efeitos confirmados e pendências. Identifique o que deve ser visto no preview para aprovar cada intervenção.

## 3. Quando utilizar

- Corrigir imagem escura, lavada, saturada ou com diferenças perceptíveis entre clipes.
- Aproximar planos da mesma ação ou criar um tratamento visual a partir de uma referência.
- Avaliar um pedido de LUT, estabilização, chroma key ou composição e confirmar as condições de execução.

## 4. Quando dispensar

Use a skill da operação em pedidos isolados de ritmo, reenquadramento, legendas, títulos ou som. Para gráficos de texto e legibilidade de legendas, consulte Motion Graphics. Combine as duas quando o ajuste de cor também afetar a leitura dos elementos.

## 5. Técnicas e princípios

- **Corrija antes de estilizar.** Ajuste os problemas visíveis de cada fonte, compare tomadas da mesma cena e só depois aplique o tratamento criativo aprovado.
- **Compare quadros equivalentes.** Escolha referências sob condições de luz parecidas. Confira pele, superfícies neutras, produto, sombras e altas luzes. Preserve mudanças reais de iluminação e intenção narrativa.
- **Use o menor ajuste que resolva o problema.** Teste um controle por vez, de forma incremental. Confira se o ajuste mantém detalhe e se a mudança aparece na direção esperada.
- **Observe a cena em movimento.** Em cor, confira alterações na iluminação e ruído mais visível nas sombras. Em VFX, avalie bordas, transparências, reflexos, recorte e tremor ao longo do trecho.

## 6. Procedimento operacional

1. **Confirme o objetivo.** Identifique os clipes afetados, o formato de entrega e o detalhe a corrigir ou preservar. Se houver referência opcional, registre o trecho e a característica desejada, como contraste, saturação ou aparência da pele. Se o link estiver indisponível e o detalhe for necessário, peça um frame ou uma descrição.
2. **Inspecione a fonte.** Abra quadros no início, meio e fim dos trechos relevantes. Quando houver suspeita de HDR, Log, níveis incorretos ou rotação, consulte os metadados com FFprobe. Verifique primárias, transferência, matriz, faixa e rotação, conforme o caso. Metadados ausentes ou inconclusivos exigem confirmação antes de decidir uma conversão.
3. **Escolha a referência e teste.** Selecione um plano da mesma cena e compare com os vizinhos. Para cada ajuste, registre o quadro de origem, o problema, o controle testado e a evidência esperada. Compare antes e depois no mesmo quadro e na transição entre clipes. Use escopos de luminância ou crominância como apoio quando disponíveis.
4. **Planeje o ajuste por clipe.** Informe arquivo, início, fim e valores de `color`. Se a luz mudar dentro do plano, escolha intervalos coerentes e confirme que a troca de ajuste não cria um salto visível.
5. **Confirme efeitos antes de comprometer o plano.** Verifique mídia, efeito e capacidade real do executor. Para chroma key, confira bordas, cabelo, transparência e reflexo do fundo. Para estabilização, avalie o recorte e o movimento residual. Para LUT ou conversão HDR–SDR, confirme se a entrada e a saída são compatíveis. Se faltar suporte, informe a pendência e apresente uma alternativa viável para aprovação.
6. **Apresente, execute e revise.** Mostre a proposta para aprovação. No preview renderizado, confira o antes e depois, as passagens adjacentes e os quadros críticos em tamanho de entrega. Registre o tempo de saída e o defeito observado. Reinspecione os trechos ajustados depois de cada correção.

## 7. Critérios de decisão

| Situação | Decisão |
|---|---|
| Rosto escuro com altas luzes ainda detalhadas | Teste um ajuste leve de brilho ou gama. Confira o rosto, as áreas claras e o ruído nas sombras. |
| Imagem lavada | Verifique primeiro a faixa e a transferência da fonte. Se estiverem adequadas, teste contraste gradual e avalie sombras e altas luzes. |
| Duas câmeras com luminosidade ou saturação diferentes | Compare planos equivalentes, ajuste a câmera que se afasta da referência e confira a passagem no corte. |
| Duas câmeras com dominante azul ou verde diferente | Registre a diferença. Brilho, contraste, saturação e gama são controles globais. Correção seletiva ou balanço de branco exigem suporte verificado. |
| O usuário pede visual cinematográfico | Identifique a característica desejada na referência ou no briefing. Equilibre os planos e teste essa característica em uma passagem representativa. |
| A referência usa um efeito sem suporte confirmado | Registre o resultado desejado e proponha uma alternativa que o executor comporte. |

## 8. Integração com outras skills

- **Storytelling e Longform Doc** indicam quais planos pertencem à mesma cena e quais mudanças de cor são intencionais.
- **Shortform** define o enquadramento e ajuda a conferir o resultado em tela pequena.
- **Motion Graphics** confirma contraste de títulos e legendas após o ajuste da imagem.
- **Commercial** identifica cores de marca e características do produto que precisam permanecer fiéis às referências aprovadas.

## 9. Ferramentas e campos do executor

Consulte `docs/edit-plan.md`. Use FFprobe para inspecionar a fonte. O executor aplica os valores de `color` por clipe com o filtro `eq` do FFmpeg.

| Campo | Neutro | Faixa aceita pelo projeto |
|---|---:|---:|
| `brightness` | 0 | −0,20 a 0,20 |
| `contrast` | 1 | 0,5 a 1,5 |
| `saturation` | 1 | 0 a 2 |
| `gamma` | 1 | 0,5 a 2 |

Exemplo ilustrativo para testar um pequeno aumento de brilho num trecho escuro: `{"source":"uploads/entrevista.mp4","start":3,"end":7,"color":{"brightness":0.02}}`. Os valores e tempos são exemplos. Use a mídia para decidir o ajuste de cada trecho. Quando usar `contain`, confira também as barras da saída, pois o filtro de cor é aplicado depois do preenchimento.

## 10. Critérios de qualidade

- O problema melhora na versão renderizada e o ajuste preserva detalhes relevantes.
- A passagem entre planos da mesma cena é coerente, respeitando mudanças reais de luz.
- Pele, cor de produto e contraste de textos foram conferidos em quadros representativos.
- O efeito confirmado funciona no início, meio e fim da passagem. A revisão registra artefatos, limites e os tempos de saída relevantes.

## 11. Exemplos e testes de aceitação

| Pedido ou condição | Resultado esperado |
|---|---|
| “Clareie só o trecho escuro da entrevista.” | Identifique o intervalo, aplique a correção àquele clipe e compare o antes e depois, inclusive a passagem para o próximo trecho. |
| “Iguale estas duas câmeras.” | Escolha uma referência da mesma cena e confira o corte. Se houver dominante que os controles atuais não corrigem, registre a limitação. |
| “Quero esse contraste da referência.” | Descreva o contraste desejado, equilibre os planos e compare uma passagem renderizada com o detalhe aprovado. |
| “Remova o fundo verde.” | Confira a fonte e o suporte. Se o efeito estiver disponível, revise bordas e reflexos no trecho. Se faltar suporte, mantenha o efeito pendente e apresente uma alternativa. |
| “Só acerte a grafia da legenda.” | Acione a skill de transcrição e preserve a cor aprovada. |

## 12. Falhas comuns

- Aplicar o mesmo ajuste a todos os clipes sem comparar cenas equivalentes.
- Usar saturação para tentar corrigir uma dominante de cor.
- Confundir aparência lavada com falta de contraste sem verificar a origem do material.
- Avaliar chroma key ou estabilização por um único quadro.
- Incluir LUT, conversão ou efeito no plano sem validar o suporte e a mídia.

## 13. Limites do executor

A versão examinada oferece brilho, contraste, saturação e gama por clipe. Balanço de branco dedicado, ajustes seletivos, LUTs, curvas, estabilização, chroma key e conversão HDR–SDR exigem suporte próprio. A disponibilidade de um filtro no FFmpeg é distinta da capacidade de acioná-lo pelo plano do projeto.

## Integração no projeto após aprovação

1. Atualize `agent/skills/skill_color_vfx/SKILL.md` e preserve `skill-color-vfx` no YAML.
2. Atualize a entrada correspondente no catálogo do `AGENTS.md` e confira a leitura com `python app.py load-skill skill_color_vfx`.
3. O planejador já registra o manual quando há um bloco `color` em um clipe. Consulte a skill também para avaliar pedidos de VFX antes de confirmar se poderão entrar no plano.
4. Execute os casos da seção 11 com mídia de teste e revise o preview antes de validar a integração.

> - **`skill_color_vfx`** — Use para corrigir imagem por clipe, equilibrar planos e avaliar efeitos visuais. Verifique referências, suporte do executor e resultado no preview. Leia `agent/skills/skill_color_vfx/SKILL.md`.

## Referências técnicas

Use `docs/edit-plan.md` e `editor/render.py` para confirmar os campos e filtros do projeto. Os links abaixo são consultas opcionais. A execução usa o FFmpeg local.

- **Vidmoat.** Referências para equilibrar planos antes do tratamento criativo. [Colour Grade](https://github.com/vidmoat/skills/blob/main/skills/vidmoat/colour-grade/SKILL.md) · [Colourist](https://github.com/vidmoat/skills/blob/main/skills/vidmoat/colourist/SKILL.md)
- **Blackmagic Design.** Referência para comparar planos e ler escopos. [Treinamento em cor](https://www.blackmagicdesign.com/br/products/davinciresolve/training/)
- **FFmpeg.** Documentação do filtro utilizado pelo executor. [Filtro eq](https://www.ffmpeg.org/ffmpeg-filters.html#eq)