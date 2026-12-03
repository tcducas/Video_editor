# Catálogo de Skills

Este documento inventaria as Skills com manuais presentes no projeto, seus usos recomendados e a disponibilidade real no executor. O catálogo não habilita uma Skill nem adiciona capacidades ao motor.

## Identificadores e carregamento

- **Nome YAML** é o valor `name:` no cabeçalho de `SKILL.md`.
- **Pasta** é o diretório do manual em `agent/skills/`.
- **Identificador do executor** é o nome aceito por `python app.py load-skill <identificador>`.
- O executor atual carrega somente as cinco Skills indicadas como **Carregável**. As demais têm manual, mas não estão registradas em `agent/planning.py` (`MANUALS`); não tente carregá-las pelo comando.

## Skills

| Skill | Nome YAML | Pasta / identificador do executor | Quando usar | Escopo e limites | Carregável |
|---|---|---|---|---|---|
| Áudio e masterização | `skill-audio-master` | `skill_audio_master` | Etapa padrão em toda edição de vídeo com áudio: alinhar/editar o som original aos trechos escolhidos e avaliar cada emenda, fala e som captado. | Cada corte de imagem também é uma decisão de áudio. Áudio contínuo sobre outra imagem deve ser intencional e planejado. Limpeza, mixagem e música de fundo são condicionais; não adicionar música por padrão. Registrar fontes excepcionalmente sem áudio. | Sim |
| Transcrição e legendas | `skill-transcription` | `skill_transcription` | Quando a edição depende de falas, localizar menções, transcrever ou sincronizar/revisar legendas. | Transcrição e tempos precisam ser conferidos no material; o manual não amplia as operações existentes no executor. | Não |
| Storytelling | `skill-storytelling` | `skill_storytelling` | Seleção e ordenação de trechos, ganchos, condensação ou reorganização narrativa. | Preservar contexto, sentido das falas e continuidade; não é necessária para ajustes puramente técnicos. | Não |
| Motion graphics | `skill-motion-graphics` | `skill_motion_graphics` | Títulos, identificações, chamadas, elementos na tela, legendas estilizadas ou inserções de produto. | Confirmar suporte do executor antes de propor animações ou efeitos; não cobrir informação importante. | Sim |
| Shortform | `skill-shortform` | `skill_shortform` | Entrega curta para Reels, Shorts, TikTok ou outros formatos móveis; condensar e adaptar ritmo/enquadramento. | Usar quando o produto final for curto, não apenas porque a fonte é curta. Não prometer efeitos sem suporte. | Sim |
| Comercial | `skill-commercial` | `skill_commercial` | Anúncios, demonstrações de produto/serviço, benefícios, evidências, ofertas ou chamada para ação. | Vincular afirmações a material verificado e informações aprovadas; não aplicar a conteúdo sem objetivo comercial. | Não |
| Longform documental | `skill-longform-doc` | `skill_longform_doc` | Entrevistas, documentários, episódios ou narrativas longas com montagem por blocos e imagens de apoio. | Preservar autoria, contexto e continuidade; não selecionar somente pela duração elevada do bruto. | Sim |
| Cor e VFX | `skill-color-vfx` | `skill_color_vfx` | Correção de luminosidade, contraste, saturação, gama, continuidade visual ou avaliação de efeitos. | Planejar somente operações suportadas; LUTs, estabilização, chroma key, HDR e composição exigem implementação e teste específicos. | Sim |
| Cortes virais | `skill-viral-cuts` | `skill_viral_cuts` | Quando se pede abrir no momento decisivo, voltar ao início da ação e reconstruir até o desfecho. | Exige um clímax real e contexto suficiente; nunca inventar nem distorcer a sequência. Integração editorial comum: storytelling e shortform. | Não |
| Decupagem e continuidade | `skill-decupagem-continuidade` | `skill_decupagem_continuidade` | Selecionar tomadas ou conferir emendas com evidência de fala, áudio ou imagem. | Referência transversal para revisar candidatos, preservar falas e ações e registrar incertezas antes de propor uma montagem. | Não |

## Seleção recomendada

1. Identifique a necessidade editorial no pedido e no material; não selecione por associação de palavras ou pelo nome da plataforma.
2. Ative apenas as Skills pertinentes. Uma edição pode combinar mais de uma.
3. Para as cinco Skills marcadas como carregáveis, use o identificador da coluna **Pasta / identificador do executor** e leia o manual completo antes de aplicar recomendações.
4. As Skills sem registro em `MANUALS` servem como referência editorial pelos arquivos existentes; não invoque `load-skill` para elas nem trate sua presença como suporte implementado no motor.
5. Se uma recomendação não tiver suporte, explique a limitação e proponha alternativa compatível antes de prometer o resultado.

## Skills fora do catálogo ativo

O diretório `agent/skills/skill_news/` não possui um manual `SKILL.md` preenchido e a Skill permanece fora do MVP. Não a anuncie nem tente carregá-la.
