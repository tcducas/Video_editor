# Agente Editor

Agente local de pós-produção para usar por um motor como base uma IA no VS Code. Foi ultilazado o  Codex para conduzir  briefing, escolhas criativas e revisão. O Python registra o estado e aplica as aprovações. FFmpeg e FFprobe montam e inspecionam o vídeo, Faster-Whisper transcreve a fala e OpenCV acrescenta amostras de movimento à análise visual.

## Começar no Windows

1. Abra a pasta `Agente_editor` no VS Code. Se você já criou a estrutura, copie o conteúdo para a raiz do projeto local, verificando eventuais arquivos que você já tenha preenchido.
2. Tenha Python 3.11 ou 3.12 e FFmpeg/FFprobe no `PATH`. Use uma compilação com libx264 e libass. Instale as dependências na sua `.venv`.

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe app.py doctor
   ```

   Aponte o interpretador do VS Code para `.venv\Scripts\python.exe`. Em Linux ou macOS use `python3 -m venv .venv` e `.venv/bin/python`. O primeiro uso do Whisper pode baixar o modelo multilíngue `small`. Para uso offline, passe a pasta de um modelo Faster-Whisper já presente com `--model`, ou ajuste `WHISPER_MODEL` no terminal.

3. Ponha seu vídeo bruto em `uploads/` ou `input/`. Abra um chat do Codex dentro do projeto. Exemplo de primeira mensagem:

   > Inicie o projeto depoimento-loja com uploads/depoimento.mp4. Quero um Reels 9:16 de até 30 segundos para novos clientes, ritmo direto, com legenda dinâmica. O vídeo final deve mostrar o resultado do serviço e preservar a fala sobre o prazo. Apresente as opções de estilo e o plano antes do render.

4. Aprove ou ajuste o plano apresentado. Depois, revise o MP4 de preview. A segunda aprovação libera o master.

## Onde ficam os arquivos

| Pasta | Conteúdo |
| --- | --- |
| `uploads/` e `input/` | Mídia original somente para leitura |
| `agent/` | Workflow, validação do plano e cinco manuais técnicos |
| `core/`, `transcription/`, `editor/` | Ingestão, Whisper, render e QA |
| `templates/` | Vertical direto, Documental e Editorial de marca |
| `temp/<projeto>/` | Estado, evidências, frames, estilos demonstrados e candidatos de render |
| `output/<projeto>/` | Briefing, EDL, previews aprovados na inspeção interna, master e relatórios de QA |

Sem `--project`, o projeto `principal` usa `output/` e entrega `output/final.mp4`. Projetos nomeados entregam `output/<projeto>/final.mp4`.

O Codex verifica novos arquivos quando você inicia ou retoma uma edição. O estado fica associado ao identificador do projeto entre sessões. Use `python app.py --project depoimento-loja status` para consultar. Mantenha `temp/<projeto>/` enquanto o projeto estiver em revisão.

## Cobertura do executor

Suporta cortes em frames, vídeo com ou sem áudio, fontes múltiplas, planos de cobertura com continuidade de áudio, recorte e letterbox, punch-in, cor básica SDR, legendas por frase ou palavra, títulos e lower thirds com fade, ganho de diálogo, limpeza vocal opcional, trilha licenciada com ducking e masterização. O relatório automatizado mede integridade, frames, duração dos streams, telas pretas e loudness. A conferência de sincronismo percebido, efeitos e texto exige ver e ouvir o preview. Transcrição automática e interpretação visual também exigem conferência em pontos críticos.

LUTs, estabilização, chroma key, transformação HDR para SDR, tracking e motion graphics complexos têm orientação nos manuais e exigem implementação e teste específicos antes de entrar no plano. Esta versão produz um MP4 e uma EDL JSON interna.

Com o plano aprovado, `python app.py --project <projeto> export-premiere --plan-id <plan_id>` produz
`premiere_v<N>.xml`, `premiere_v<N>.srt` e `premiere_v<N>.report.json`. O XML é a variante
Final Cut Pro XML 1.10/xmeml versão 5, montada para interoperabilidade com Adobe Premiere. A
importação editável no Premiere não é presumida: a Etapa 6 exige validação externa. O exportador
usa o plano schema 3 vigente, preserva os arquivos originais e rejeita IDs desatualizados.

Veja [a referência da EDL](docs/edit-plan.md) para executar ou adaptar o pipeline. Valide a instalação com `python -m unittest discover -s tests -v`, disponível com FFmpeg/FFprobe no PATH. Os testes usam mídia sintética e não baixam modelos.

Referências técnicas [Codex AGENTS.md](https://developers.openai.com/codex/guides/agents-md), [filtros do FFmpeg](https://ffmpeg.org/ffmpeg-filters.html) e [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper).
