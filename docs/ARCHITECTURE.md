# Arquitetura do Agente Editor

## 1. Propósito e estado atual

O Agente Editor é um fluxo local de pós-produção com o assistente como interface de linguagem natural e um executor Python como autoridade para validação, estado do projeto, aprovações e execução audiovisual.

O sistema separa três responsabilidades:

1. **Decisões editoriais e interação:** o assistente interpreta o pedido, inspeciona evidências, apresenta plano e prévia, recolhe aprovações e decide quando solicitar ajustes.
2. **Orquestração e garantias do workflow:** `app.py` expõe a CLI; `agent/workflow.py` implementa o estado persistente, valida gates e chama os módulos de análise, render e QA.
3. **Processamento de mídia:** FFmpeg/FFprobe, Faster-Whisper e, opcionalmente, OpenCV executam tarefas locais de mídia.

O processo é local e por comando; não há servidor HTTP nem integração remota obrigatória nesta arquitetura. Os arquivos `agent/conversation.py`, `agent/gemini_client.py`, `agent/briefing.py`, `agent/planner.py`, `agent/skill_router.py`, `core/orchestrator.py`, `core/schemas.py`, `core/validator.py` e alguns módulos de `editor/` estão vazios nesta versão. Seus nomes não representam funcionalidades disponíveis.

## 2. Visão de componentes

```mermaid
flowchart TD
    U[Usuário] <--> A[Assistente no VS Code]
    A -->|comandos e JSONs aprovados| CLI[app.py / CLI]
    CLI --> WF[agent.workflow / Project]
    WF --> DB[(temp/projeto/state.sqlite3)]
    WF --> PLAN[agent.planning]
    PLAN --> VALID[Validação de briefing e intenção]
    PLAN --> SKILLS[MANUALS + templates/styles.json]
    WF --> MEDIA[core.media]
    MEDIA --> PROBE[FFprobe]
    MEDIA --> FFMPEG[FFmpeg: análise e extração]
    MEDIA --> WHISPER[transcription.whisper]
    WHISPER --> FW[Faster-Whisper]
    WF --> RENDER[editor.render]
    RENDER --> TITLES[editor.titles / ASS]
    RENDER --> FFMPEG
    WF --> QA[editor.inspection]
    QA --> PROBE
    QA --> FFMPEG
    WF --> OUT[output/projeto]
    MEDIA --> TEMP[temp/projeto]
    RENDER --> TEMP
```

O diagrama representa chamadas do código atual. As caixas não significam que FFmpeg, o assistente ou as Skills sejam um único processo Python.

## 3. Módulos e limites de responsabilidade

| Componente | Responsabilidade atual |
|---|---|
| `app.py` | Define argumentos e comandos; abre a sessão do projeto; delega as ações e serializa o resultado em JSON. |
| `agent.workflow.Project` | Valida o identificador do projeto, restringe fontes a `input/` e `uploads/`, persiste estado SQLite, registra histórico, controla aprovações, cria versões e coordena as etapas. |
| `agent.planning` | Carrega estilos, valida briefing e JSON de intenção, converte tempos em frames, protege margens de fala, verifica os campos suportados, cria a EDL normalizada, lista manuais aplicáveis e aplica revisões JSON Pointer. |
| `core.common` | Centraliza execução de subprocessos, erros do executor, leitura/escrita JSON, validações e hashes. |
| `core.media` | Inspeciona streams via FFprobe; calcula duração, extrai frames; detecta candidatos de cena; analisa silêncios e picos; solicita transcrição para vídeo com áudio. OpenCV fornece amostras de movimento quando instalado. |
| `transcription.whisper` | Extrai áudio mono em 16 kHz, chama Faster-Whisper local com timestamps por palavra e remove o WAV temporário. |
| `editor.render` | Compõe filtros de vídeo/áudio, cortes, legendas e mixagem; codifica o vídeo, mede loudness e gera o MP4 AAC/H.264. |
| `editor.titles` | Mapeia palavras transcritas aos trechos da timeline e cria legendas/títulos em ASS. |
| `editor.inspection` | Verifica streams, perfil/codec, dimensões, FPS, frames, duração, decodificação, telas pretas, loudness, True Peak e frames para amostragem. |
| `templates/styles.json` | Fonte do catálogo de estilos visuais usado por `styles` e pelo planejador. |
| `agent/skills/*/SKILL.md` | Manuais editoriais. São arquivos de orientação, não módulos de execução de efeitos. O carregamento pelo executor limita-se aos nomes em `MANUALS`. |

O assistente não é uma dependência executável embutida em `app.py`. A conversa, as decisões criativas e a inspeção subjetiva são conduzidas pela interface de chat; o executor recebe dados estruturados e confirmações textuais.

## 4. Fluxo e máquina de estados

O caminho normal de uma edição é:

```text
ingestão → briefing → estilo/plano → aguarda_aprovacao_plano
         → plano_aprovado → inspeção do preview → aguarda_aprovacao_preview
         → preview_aprovado → entregue
```

1. **Ingestão:** `ingest` analisa mídia dentro de `uploads/` ou `input/`, registra metadados, frames, dados de áudio e, quando há fala em vídeo, palavras transcritas. O original é identificado por SHA-256 e não deve ser editado.
2. **Briefing:** `brief` exige pelo menos uma fonte de vídeo já analisada e valida objetivo, entregável, plataforma, público, ritmo e proporção. `max_seconds` é opcional.
3. **Estilo/plano:** `styles` fornece o catálogo ou gera stills de demonstração a partir de uma fonte ingerida. `plan` valida a intenção e grava `edit_plan.json`, versão e `plan_id`.
4. **Gate 1:** `approve-plan` só aceita o identificador do plano atual e uma confirmação não vazia. As fontes são revalidadas antes de registrar a aprovação. A origem/autorização é responsabilidade do assistente: somente uma mensagem explícita do usuário, posterior à apresentação desse plano, pode ser registrada.
5. **Preview:** `render-preview` exige Gate 1. O resultado é inicialmente um candidato interno, salvo em `temp/`; não é ainda um preview liberado ao usuário.
6. **QA e liberação:** o relatório automatizado verifica integridade técnica e produz frames amostrados. A inspeção editorial/visual humana é externa ao código. `release-preview` exige o ID e evidências textuais para visual, sincronismo e efeitos; então copia o MP4 para `output/`.
7. **Gate 2:** `approve-preview` exige o ID exato do preview liberado e a confirmação do usuário. Somente uma mensagem explícita do usuário, posterior à apresentação desse preview, pode ser registrada.
8. **Master:** `render-final` só pode ocorrer após Gate 2. O arquivo validado é publicado como `final.mp4`, com relatório de QA.

Uma revisão chama `revise <arquivo> --feedback ...`, aplica operações `add`, `replace` ou `remove` em caminhos JSON Pointer ao JSON de intenção, valida e cria uma nova versão do plano. A nova versão invalida aprovações e candidatos anteriores; ela precisa passar novamente pelo Gate 1 e pelo Gate 2.

Os nomes de estágios internos incluem `ingestao`, `briefing`, `estilo`, `planejamento`, `aguarda_aprovacao_plano`, `plano_aprovado`, `inspecao_preview`, `bloqueado_preview`, `aguarda_aprovacao_preview`, `preview_aprovado` e `entregue`. O estado persistente é a fonte de verdade; a saída de um comando não substitui a checagem de estado do próximo comando.

## 5. Persistência, identidade e artefatos

O argumento global `--project` seleciona um projeto; o padrão é `principal`. Para o projeto principal, os artefatos publicados ficam diretamente em `output/`; projetos nomeados usam `output/<projeto>/`.

| Local | Conteúdo e papel |
|---|---|
| `input/`, `uploads/` | Fontes originais. A resolução da fonte restringe o executor a estas pastas. |
| `temp/<projeto>/state.sqlite3` | Uma linha JSON de estado para o projeto, atualizada transacionalmente com SQLite. |
| `temp/<projeto>/source_<hash>/` | Análise por fonte e recursos de trabalho, incluindo `analysis.json` e frames extraídos. |
| `temp/<projeto>/preview_vN/` | Tentativas, logs, relatório de cada tentativa e candidato a preview da versão. |
| `temp/<projeto>/master_vN/` | Arquivos intermediários e QA usados na montagem do master. |
| `temp/<projeto>/references/` | Stills gerados pelo comando `styles --source`. |
| `output/<projeto>/briefing.json` | Briefing validado mais recentemente. |
| `output/<projeto>/edit_plan.json` e `edit_plan_vN.json` | EDL normalizada corrente e cópia versionada. |
| `output/<projeto>/preview_vN.mp4` e `preview_vN_qa.json` | Preview liberado após inspeção interna e evidências de QA. |
| `output/<projeto>/final.mp4` e `final_qa.json` | Master publicado e seu relatório técnico. |

O `plan_id` é um hash canônico dos dados normalizados do plano. A identidade de mídia é SHA-256 dos originais; alterações invalidam o plano durante aprovação/renderização. O ID do preview é o hash do arquivo renderizado, vinculando a aprovação ao artefato exato.

Manter `temp/<projeto>/` é necessário durante revisão; removê-lo remove também estado e evidências necessários para continuar o fluxo.

## 6. Contratos de dados e processamento

- Briefing e intenção são JSON UTF-8. Os campos e limites autorizados são definidos em `agent/planning.py`; campos não implementados são rejeitados.
- A intenção contém ordem de trechos e tempos em segundos de fonte. O planejador os converte em frames usando o FPS de saída; os intervalos de frame são semiabertos.
- A EDL compilada inclui fontes efetivamente usadas, metadados, evidências e referências/hash dos manuais pertinentes. Ela não é um projeto de edição genérico e não deve ser confundida com um formato interoperável de NLE.
- Para fala, o planejador verifica limites de palavra, incluindo a margem padrão de 0,08 s antes e 0,12 s depois de palavras em cortes.
- O pipeline produz H.264 High em `yuv420p`; o master recebe AAC 320 kbps/48 kHz. Preview usa parâmetros mais rápidos/menor bitrate. Loudness e True Peak são medidos depois da codificação.
- A QA automática não reconhece intenção narrativa, clareza, boa composição, legibilidade em todas as telas ou sincronismo percebido. Estas verificações exigem inspeção humana real antes de `release-preview`.
- `release-preview` registra as evidências declaradas, mas não consegue confirmar que a pessoa as observou. A responsabilidade de não preencher evidências fictícias pertence ao agente que opera o fluxo.

## 7. Skills e roteamento

`agent.planning.MANUALS` é a lista de permissões de `load-skill` e também determina os manuais que podem ser anexados ao plano. Na versão atual, aceita somente:

| Chave interna | Pasta/identificador de carregamento |
|---|---|
| `shortform` | `skill_shortform` |
| `longform` | `skill_longform_doc` |
| `color` | `skill_color_vfx` |
| `audio` | `skill_audio_master` |
| `motion` | `skill_motion_graphics` |

No plano compilado, o estilo seleciona seu manual, `audio` é incluído como etapa padrão: cada corte de imagem também é uma decisão de áudio, alinhando o som original ao trecho e verificando a clareza da emenda. Continuidade de áudio sobre outra imagem deve ser intencional e planejada. `color` é incluído quando há correção de cor em trechos e `motion` quando há gráficos ou legendas dinâmicas. A avaliação sonora não implica processamento automático nem adição de música: limpeza, mixagem e trilha são condicionais. Os manuais de transcrição, storytelling, comercial e cortes virais não estão registrados em `MANUALS` nesta versão.

`docs/skills/SKILL_CATALOG.md` e `docs/skills/ROUTING_RULES.md` documentam as nove Skills com manuais. São documentação para seleção editorial, não um roteador executado automaticamente por `app.py`. A inclusão desses nomes nesses documentos não altera `MANUALS`, a EDL ou as capacidades disponíveis.

## 8. Segurança e integridade operacional

- Processar mídia localmente e não introduzir serviço externo obrigatório.
- Resolver e validar caminhos de fonte sob `input/` ou `uploads/`; preservar originais.
- Revalidar hashes das fontes antes/depois de renders relevantes e antes de aprovar plano/master.
- Não aceitar uma aprovação genérica: Gate 1 está vinculado ao plano; Gate 2, ao arquivo de preview.
- Não liberar candidato antes da inspeção, não executar master sem Gate 2 e não transformar mensagens do assistente em aprovação implícita.
- A CLI valida IDs e texto não vazio, mas não autentica a pessoa nem verifica a origem da confirmação. O assistente deve usar a conversa como fonte de autorização, registrar literalmente a mensagem explícita do usuário após apresentar o artefato correspondente e nunca tratar chamadas diretas à CLI como prova de identidade.
- Erros conhecidos do executor são apresentados como falha/estado bloqueado; um render bloqueado não é uma entrega.
- `doctor` verifica disponibilidade básica de FFmpeg, FFprobe, libx264 e filtro de legendas. Versões/builds diferentes podem ter diferenças de compatibilidade que só os testes de execução revelam.

## 9. Princípios para evolução

1. **Contrato antes de instrução:** toda capacidade adicionada deve ter validação, suporte no render e QA apropriado antes de ser anunciada em Skills ou documentação.
2. **Estado explícito:** novas operações devem respeitar a máquina de estados e invalidar aprovações quando alterarem conteúdo aprovado.
3. **Aprovação vinculada a artefato:** mudanças de plano produzem nova versão/ID; mudanças no preview produzem novo hash.
4. **Evidência reproduzível:** análise, plano e QA devem ser persistidos em arquivos locais, ligados ao projeto e às fontes por hash.
5. **Separar QA técnico e editorial:** automação pode aferir propriedades objetivas; afirmações sobre intenção/qualidade percebida exigem inspeção observável.
6. **Extensões locais e substituíveis:** preservar interfaces claras entre análise, planejamento, render e inspeção; evitar dependência obrigatória de serviço pago/remoto.
7. **Sem capacidades implícitas:** Skills são orientação. Um nome de arquivo, estilo ou manual não habilita automaticamente ferramenta, plugin ou efeito.
8. **Testabilidade:** mudanças no pipeline devem ser exercitadas com mídia sintética e sem aprovações de usuário simuladas fora dos testes.

## 10. Referências de implementação

- [README do projeto](../README.md) — instalação, diretórios e cobertura.
- [Contrato da EDL e comandos](./edit-plan.md) — briefing, intenção, limites e CLI.
- [Catálogo de Skills](./skills/SKILL_CATALOG.md) — identificadores, capacidades editoriais e disponibilidade.
- [Regras de roteamento](./skills/ROUTING_RULES.md) — seleção e combinações condicionais.