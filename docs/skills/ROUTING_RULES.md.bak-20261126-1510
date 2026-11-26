# Regras de roteamento das Skills

Este documento define como selecionar as mesmas nove Skills documentadas em [SKILL_CATALOG.md](./SKILL_CATALOG.md). O roteamento escolhe orientação editorial; não instala, carrega nem habilita funcionalidades no executor.

## 1. Roteamento rápido

Escolha pela operação que o usuário realmente pediu, não apenas pelo tema do vídeo, plataforma ou palavras como “dinâmico” e “viral”.

| Necessidade confirmada no pedido ou no material | Skill |
|---|---|
| Toda edição de vídeo com áudio: avaliar se a fala e o som captado permanecem claros e contínuos nos cortes escolhidos | `skill_audio_master` (padrão) |
| A edição depende do conteúdo ou tempo de uma fala, de localizar uma menção, transcrever ou sincronizar legendas | `skill_transcription` |
| Selecionar ou reorganizar cenas, criar progressão narrativa ou preservar contexto ao condensar uma história | `skill_storytelling` |
| Criar títulos, identificações, chamadas, elementos na tela, legendas estilizadas ou inserção de produto | `skill_motion_graphics` |
| O entregável é curto e precisa ser adaptado em duração, ritmo ou enquadramento para consumo móvel | `skill_shortform` |
| O objetivo é promover produto, serviço ou marca, comunicar benefício, evidência, oferta ou chamada para ação | `skill_commercial` |
| O material é entrevista, documentário, episódio ou narrativa longa que exige organização por blocos e continuidade | `skill_longform_doc` |
| Corrigir cor ou avaliar um tratamento/efeito visual solicitado | `skill_color_vfx` |
| O usuário pede uma abertura no momento decisivo, seguida de retorno ao início da ação e reconstrução até o desfecho | `skill_viral_cuts` |

Se nenhuma necessidade editorial específica estiver presente, não selecione Skills adicionais por padrão; `skill_audio_master` é a exceção padrão para avaliar o som dos cortes em toda edição de vídeo com áudio. Vídeo bruto longo não implica automaticamente `skill_longform_doc`.

A etapa de áudio prioriza a fala e o som original do vídeo. Cada corte de imagem também é uma decisão de áudio: alinhar/editar o som ao trecho selecionado e conferir a clareza da emenda. Áudio contínuo sobre outra imagem (por exemplo, uma cobertura/B-roll) deve ser uma escolha intencional e planejada. Acionar a Skill significa avaliar e preservar a qualidade, não aplicar processamento automaticamente. Limpeza, ganho, compressão, ducking ou mixagem só são feitos quando necessários e suportados.

Música de fundo é uma ramificação opcional: não a adicionar nem presumir. Só considerar uma trilha se o usuário a solicitar/aprovar e houver fonte apropriada com autorização registrada. Se o vídeo não tiver áudio em uma situação excepcional, registrar essa condição sem inventar ou acrescentar som.

## 2. Desempate entre Skills próximas

- **Shortform × cortes virais:** use `skill_shortform` para adaptar uma entrega curta; use `skill_viral_cuts` somente para a estrutura específica de antecipar um clímax real e retornar à ação. Podem ser combinadas quando ambas as necessidades existirem.
- **Storytelling × longform documental:** use `skill_storytelling` para decisão narrativa em qualquer duração; use `skill_longform_doc` para montagem documental/entrevista ou estrutura extensa. Combine-as se a edição também exigir reorganização narrativa.
- **Transcription × motion graphics:** use `skill_transcription` quando for preciso saber o que foi dito ou quando; use `skill_motion_graphics` quando a tarefa for decidir o elemento visual. Combine-as para legendas ou inserções sincronizadas a falas.
- **Commercial × motion graphics:** use `skill_commercial` para intenção persuasiva e conteúdo da mensagem; use `skill_motion_graphics` para execução visual dos elementos. Combine quando o vídeo comercial precisar de textos ou gráficos.
- **Commercial × shortform:** a intenção promocional seleciona `skill_commercial`; o formato curto seleciona `skill_shortform`. O formato, sozinho, não torna o conteúdo comercial.
- **Color/VFX × estilo:** `skill_color_vfx` é acionada por necessidade explícita de correção ou efeito visual, não apenas por uma direção estética nominal.
- **Audio × demais Skills:** `skill_audio_master` é a avaliação sonora padrão para vídeo com áudio. Tratamento ou mixagem continuam condicionais; a presença de música não é requisito para acionar a Skill.

## 3. Combinações usuais (condicionais)

Estas combinações são possibilidades, não pacotes obrigatórios:

- Depoimento curto com legendas: `skill_shortform` + `skill_transcription`; acrescente `skill_motion_graphics` se houver direção visual específica para legendas/títulos.
- Anúncio vertical com chamada e música a tratar: `skill_commercial` + `skill_shortform` + `skill_motion_graphics` + `skill_audio_master`; a trilha permanece opcional e depende de aprovação, fonte e autorização.
- Entrevista documental reorganizada em versão curta: `skill_longform_doc` + `skill_storytelling` + `skill_shortform`; acrescente transcrição se seleção/localização de falas depender dela.
- Abertura no clímax de uma ação curta: `skill_viral_cuts` + `skill_storytelling`; acrescente `skill_shortform` se o entregável também for adaptação para formato curto.
- Correção visual em qualquer formato: acrescente `skill_color_vfx` somente se a cor ou o efeito fizer parte da solicitação.

Não force combinações quando as operações não forem necessárias. A lista não garante que todo recurso sugerido por uma Skill esteja implementado.

## 4. Disponibilidade no executor

O executor atual registra somente cinco identificadores em `MANUALS`. Para esses, o manual completo pode ser lido com `python app.py load-skill <identificador>`:

| Skill selecionada | Identificador aceito |
|---|---|
| Shortform | `skill_shortform` |
| Longform documental | `skill_longform_doc` |
| Cor e VFX | `skill_color_vfx` |
| Áudio e masterização | `skill_audio_master` |
| Motion graphics | `skill_motion_graphics` |

Os quatro manuais abaixo existem, mas não estão registrados em `MANUALS`. Podem orientar decisões editoriais com base nos arquivos existentes; **não** invoque `load-skill` para eles:

| Skill selecionada | Pasta do manual | Situação |
|---|---|---|
| Transcrição e legendas | `skill_transcription` | Referência editorial; não carregável pelo executor |
| Storytelling | `skill_storytelling` | Referência editorial; não carregável pelo executor |
| Comercial | `skill_commercial` | Referência editorial; não carregável pelo executor |
| Cortes virais | `skill_viral_cuts` | Referência editorial; não carregável pelo executor |

`skill_news` permanece fora do MVP e não é uma das nove Skills com manual neste catálogo.

## 5. Procedimento de roteamento

1. Extraia o objetivo, formato final, técnicas explicitamente solicitadas e dependências do material. Não pergunte novamente por informação já fornecida ou que possa ser verificada com segurança.
2. Selecione apenas as Skills cuja condição da tabela de roteamento esteja satisfeita. Registre internamente uma justificativa curta por Skill selecionada.
3. Antes de aplicar recomendações, consulte o manual completo para cada Skill carregável selecionada. Para as demais, consulte apenas o arquivo existente; não alegue que foram carregadas pelo executor.
4. Verifique a implementação real antes de transformar uma recomendação em plano. Consulte `README.md`, `docs/edit-plan.md` e o código; o manual, sozinho, não prova suporte técnico.
5. Se o recurso não estiver implementado, informe a limitação e proponha alternativa compatível. Peça decisão apenas se a alternativa alterar significativamente o resultado esperado.
6. Se recomendações divergirem, preserve o objetivo e as restrições aprovadas pelo usuário. Não invente conteúdo, clímax, benefícios, evidências, referências ou preferências.

## 6. Exemplos de não roteamento

- “Deixe mais interessante” ou “mais viral”, sem pedido de estrutura de clímax: não aciona automaticamente `skill_viral_cuts`.
- Uma fonte curta cujo resultado final não seja shortform: não aciona automaticamente `skill_shortform`.
- Vídeo de produto sem objetivo promocional: não aciona automaticamente `skill_commercial`.
- Vídeo longo sem entrevista, documentário ou narrativa extensa: não aciona automaticamente `skill_longform_doc`.
- Mudança apenas de cortes de imagem em vídeo com áudio ainda aciona a avaliação padrão de `skill_audio_master`, pois cada emenda precisa preservar a clareza e a continuidade do som. Isso não obriga a adicionar música nem a processar o áudio.
- Solicitação narrativa sem tratamento visual: não aciona `skill_color_vfx` nem `skill_motion_graphics`.