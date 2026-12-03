# Memória do projeto

Registre aqui aprendizados duráveis de problemas reproduzidos, corrigidos e validados.

Para cada registro, descreva brevemente:

- Sintoma e causa confirmada.
- Prevenção ou regra a seguir.
- Comportamento/intenção que deve permanecer preservado.
- Teste que protege contra a regressão.

Não registre hipóteses como fatos, segredos ou estado transitório. Consulte somente os itens pertinentes à tarefa e confirme-os contra o pedido, o código e os testes atuais.

## Contexto do repositório

- **Causa confirmada:** o workspace pode conter um repositório Git aninhado com arquivos/branches diferentes dos da raiz solicitada; executar testes no diretório errado não valida a branch-alvo.
- **Prevenção:** antes de revisar ou testar, confirme a raiz Git, branch, status e localização dos arquivos; compare a árvore efetiva com o escopo solicitado. Não consolide cópias nem remova histórico sem identificar a fonte oficial e preservar as alterações locais.
- **Preservar:** não confundir código presente em um subdiretório com código já integrado à branch da raiz.
- **Verificação:** executar a suíte a partir da raiz Git oficial e confirmar que os módulos testados estão nela.

## Confiança da evidência multimodal

- **Causa confirmada:** uma frase transcrita coincidente no tempo com uma mudança visual era tratada como corroboração sonora e podia elevar a confiança do candidato.
- **Prevenção:** fala sobreposta é evidência de contexto/conflito, não confirmação independente de uma borda visual; elevar confiança somente por sinais sonoros específicos considerados pelo código.
- **Preservar:** candidatos continuam consultivos e exigem revisão humana; fala e sentido não devem ser inferidos de movimento ou coincidência temporal.
- **Verificação:** `test_scene_in_speech_exposes_conflict_without_suggesting_a_boundary` exige confiança baixa quando a mudança visual coincide apenas com fala.