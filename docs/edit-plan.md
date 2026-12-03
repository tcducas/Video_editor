# Briefing, timeline e execução

## Dados do briefing

Passe um JSON UTF-8 para `brief`. As palavras abaixo são um exemplo. O Codex deve capturar as decisões concretas do projeto e pode registrar preferências adicionais no briefing.

```json
{
  "objective": "Mostrar como o serviço foi feito",
  "deliverable": "MP4 vertical com depoimento e demonstração do resultado",
  "platform": "Instagram Reels",
  "audience": "Novos clientes",
  "pace": "Direto",
  "aspect": "9:16",
  "max_seconds": 30
}
```

As proporções aceitas são `9:16`, `16:9`, `1:1`, `4:5` e `custom`. Omita `max_seconds` quando não houver teto. O cadastro do briefing e a ingestão não iniciam o render.

## Intenção de edição

Antes de selecionar tomadas ou revisar uma emenda, consulte a decupagem das fontes já ingeridas.

```text
python app.py --project p decupagem --fps 30000/1001
python app.py --project p decupagem --source uploads/depoimento.mp4 --pause-seconds 1.5
```

O relatório no terminal reúne frases aproximadas, possíveis tomadas repetidas ou incompletas,
retomadas sinalizadas na fala, possíveis notas faladas e regiões com áudio sem palavras identificadas.
Compare as sugestões com o briefing, a escuta e os frames. Palavras de baixa confiança, cortes sem
margem segura e mudanças de sentido exigem revisão. A atividade de áudio pode ser fala, música ou ruído.
A duração mínima para sinalizar pausas é de 1,2 s por padrão. Ajuste com `--pause-seconds` conforme
o ritmo do briefing. Use `--suggest-opening` apenas se o objetivo justificar avaliar outra abertura.
A opção destaca uma possível frase, mantendo a ordem das fontes e do plano.

Para aproveitar um intervalo sugerido, use seus valores `start` e `end` com a fonte e o FPS
informados no relatório. Sem `--fps`, vale o FPS do plano vigente ou o FPS médio de cada fonte
antes do primeiro plano. Em uma montagem com várias fontes, passe o FPS comum da saída.
Confirme as emendas ouvindo a mídia. Leve as decisões escolhidas ao draft ou às operações de
`revise` por versão-base. Consultar a decupagem preserva o plano, as correções manuais e os gates.

O campo `candidates` reúne os trechos para revisão. Cada item registra o original, o intervalo em segundos da fonte, as observações com referências, o motivo editorial, a confiança qualitativa e o que deve ser conferido ouvindo e vendo a passagem. `source_interval` delimita a região observada e pode ter fim indeterminado em notas faladas incompletas. Use `suggested_interval` somente quando houver bordas de fala calculadas na grade de saída. Confira essas bordas no contexto da montagem antes de aplicá-las.

As observações reutilizam o que já foi coletado. As referências a frames apontam para JPEGs da ingestão e os tempos próximos de uma borda servem para orientar a inspeção. Uma mudança de cena ou amostra de movimento precisa ser conferida no original. O relatório é calculado na consulta e os candidatos entram no plano somente pela seleção no draft ou pela revisão existente.

```json
{
  "style": "shortform-clean",
  "proposal": "Abrir no resultado do serviço, voltar à fala e fechar na demonstração",
  "width": 1080,
  "height": 1920,
  "fps": "30000/1001",
  "captions": "dynamic",
  "caption_color": "#FF8A65",
  "voice_processing": "clean",
  "clips": [
    {
      "source": "uploads/depoimento.mp4",
      "start": 2,
      "end": 7,
      "fit": "cover",
      "anchor": 0.55,
      "zoom": 1.14,
      "color": {"brightness": 0.02, "contrast": 1.03, "saturation": 0.98, "gamma": 1.0}
    },
    {
      "source": "uploads/demonstracao.mp4",
      "start": 1,
      "end": 4,
      "fit": "cover",
      "audio": "uploads/depoimento.mp4",
      "audio_start": 7
    }
  ],
  "graphics": [
    {"start": 0.4, "end": 2.5, "text": "Resultado do serviço", "position": "top", "motion": "fade"}
  ],
  "music": {"source": "uploads/trilha.wav", "gain_db": -27, "rights": "Licença aprovada para este vídeo"}
}
```

- `source` usa o identificador retornado em `ingest`. `start` e `end` são segundos na fonte. Os índices calculados são semiabertos no FPS de saída. Em fontes VFR, o executor amostra os timestamps numa grade CFR explícita.
- O padrão de `fit` é `contain`. `cover` recorta, e `anchor` controla de 0 (esquerda) a 1 (direita). `zoom` amplia a imagem do trecho. Divida o trecho quando o punch-in começa ou acaba.
- `audio` é opcional e herda a fonte visual com áudio. Use `null` para mutar ou outra fonte de vídeo já analisada com `audio_start` em segundos. `audio_gain` atua em dB. Emendas sonoras descontínuas usam 3–4 frames de crossfade quando a margem sem palavras comporta. Sem margem, aplicam microfades. Áudio contínuo conserva a emenda.
- `captions` aceita `off`, `phrases` e `dynamic`. `caption_color` muda a cor das frases ou do realce da palavra ativa. `voice_processing: clean` aplica passa-altas leve e compressão moderada após montar o diálogo, antes da trilha.
- `graphics` usa segundos da saída, `top`, `middle` ou `lower`, e `fade` ou `none`. `music` exige uma fonte ingerida com `--role music`. A faixa repete se necessário e recebe ducking sob o diálogo. Registre a autorização em `rights`.
- `allow_black: true` aceita telas pretas somente quando fizerem parte do plano aprovado. O relatório ainda lista os intervalos.
- A EDL compilada em `edit_plan.json` inclui detalhes de mídia, fontes, aprovação por hash da versão e referências aos manuais. Use o JSON de intenção para propor mudanças. O executor usa o plano registrado no estado, com verificação dos originais antes e depois de renderizar.

## Revisar cortes e legendas

O schema 3 grava `clip_id` por ocorrência, `audio_segments` com a fonte de áudio efetivamente usada e `caption_events` com o texto, as âncoras da transcrição e os tempos na saída. `status` mostra os IDs, a versão vigente e os avisos da timeline. O SQLite guarda a versão oficial. Uma publicação JSON interrompida é retomada na próxima abertura do projeto.

Para editar cortes ou legendas, passe a `revise` um objeto com `base_plan_id`, `base_version` e `operations`. Use os valores vigentes retornados por `status`.

```json
{
  "base_plan_id": "<plan_id vigente>",
  "base_version": 3,
  "operations": [
    {"op": "replace", "path": "/caption_events/<caption_id>/text", "value": "Olá, mundo!"},
    {"op": "replace", "path": "/caption_events/<caption_id>/start_offset", "value": -0.05},
    {"op": "replace", "path": "/caption_events/<caption_id>/suppressed", "value": false},
    {"op": "move", "path": "/clips/<clip_id>", "before_clip_id": null}
  ]
}
```

- Para cortes, use `/clips/<clip_id>/<campo>` para editar, `remove` em `/clips/<clip_id>` para excluir e `add` em `/clips/-` para acrescentar um trecho. `move` aceita o ID de destino em `before_clip_id`, ou `null` para mover ao fim. Ao enviar um novo draft completo via `plan`, inclua os IDs dos cortes que devem preservar a identidade.
- Para legendas, `start_offset` e `end_offset` são ajustes independentes, em segundos, em relação ao início e ao fim naturais da fala projetada. `suppressed: true` oculta o evento. Em `dynamic`, uma alteração com o mesmo número de termos reusa os tempos por posição. Se a quantidade mudar, o evento aparece como frase.
- Uma edição cuja fala permaneça inteira e na mesma ordem é remapeada. Se o trecho editado ficar incompleto, o evento é guardado com `status: needs_review` e a fala restante pode receber uma legenda automática. Se a fala sair da sequência, o evento fica `detached`. Ambos os estados ficam fora do render. Gráficos mantêm o tempo absoluto e recebem aviso se a imagem sob eles mudar. Se ultrapassarem a duração, ajuste ou remova o intervalo na mesma revisão.
- Os planos aprovados dos schemas 1 e 2 mantêm sua revisão e render legados. Uma revisão efetiva os recompila como schema 3 e reabre a aprovação. As listas legadas de operações continuam aceitas para outros campos, como gráficos.

## Comandos

Cada linha usa `p` como projeto de exemplo. Os identificadores completos estão no retorno dos comandos. Registre a confirmação real do usuário a partir da conversa.

Para ambos os gates, somente uma mensagem explícita do usuário depois de apresentar o plano ou preview correspondente autoriza a chamada. Passe a frase do usuário literalmente em `--confirmation`; não use texto criado pelo assistente, aprovação anterior ao artefato, silêncio ou resposta ambígua. A CLI valida o ID e que a confirmação não esteja vazia, mas não autentica o usuário nem comprova a origem do texto.

```text
python app.py --project p ingest uploads/depoimento.mp4
python app.py --project p ingest uploads/demonstracao.mp4
python app.py --project p ingest uploads/trilha.wav --role music
python app.py --project p brief temp/p/brief.json
python app.py --project p styles --source uploads/depoimento.mp4
python app.py load-skill skill_shortform
python app.py --project p plan temp/p/draft.json
python app.py --project p approve-plan PLAN_ID --confirmation "confirmação explícita do plano"
python app.py --project p render-preview
python app.py --project p release-preview PREVIEW_ID --visual "observação concreta de imagem" --sync "observação concreta de sincronismo" --effects "observação concreta dos efeitos"
python app.py --project p approve-preview PREVIEW_ID --confirmation "confirmação explícita do preview"
python app.py --project p render-final
python app.py --project p export-premiere --plan-id PLAN_ID
```

`render-preview` retorna um candidato e amostras para a inspeção interna. `release-preview` publica o arquivo inspecionado. A ferramenta registra a aprovação informada no terminal. Cabe ao Codex registrar apenas autorizações vindas do usuário. Um ajuste técnico de tamanho de texto pode ser executado com `render-preview --correction safe-text --finding "descrição do problema observado"`. Para ajustes editoriais use `revise temp/p/revisao.json --feedback "pedido do usuário"`. Exemplo de revisão pontual com caminhos JSON Pointer, que reabre a aprovação do plano e mantém as demais decisões:

```json
[
  {"op": "add", "path": "/caption_color", "value": "#FFFFFF"},
  {"op": "replace", "path": "/graphics/0/text", "value": "Veja o resultado"}
]
```
