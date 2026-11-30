---
name: skill-audio-master
description: Executar engenharia, mixagem, tratamento de voz, ducking e auditoria técnica
  de áudio em projetos de vídeo (DX, AMB, MX, SFX), com parâmetros mensuráveis,
  validação pós-AAC, alvos de LUFS/True Peak e registro de exceções.
---
instructions: |
  1. ANÁLISE DE FONTE, TRIAGEM E EMENDAS (DX / AMB):
     - Inspecionar waveform, picos (dBFS), piso de ruído e janelas de silêncio/fala antes de cortar.
     - Classificar segmentos:
       * Pausa editorial: intenção expressiva ou respiração natural; manter ou encurtar com crossfade de 15–40 ms sem "engolir" consoantes iniciais/finais.
       * Ruído de ambiente/captura: piso contínuo (hum, ventilação, rua, sala); nunca tratar como silêncio absoluto.
       * Ausência de áudio / silêncio digital: queda abrupta ao piso zero ou trilha vazia/mutada; sinalizar como falha de captura ou lacuna a preencher.
     - Preservar integridade fonética (plosivas P/B/T/D, sibilância S/Z e respirações úteis) nas emendas; aplicar equal-power crossfade de 10–30 ms em cortes de fala quando necessário para eliminar estalos (clicks/pops).

  2. ROOM TONE E J/L-CUTS:
     - Priorizar room tone extraído da mesma cena/microfone/situação; só usar substituto externo se a fonte não tiver trecho limpo (mín. 500 ms–1000 ms sem fala nem ruído transitório) e declarar a substituição.
     - Posicionar room tone em trilha própria (AMB) com crossfades de 30–100 ms nas bordas para eliminar "vácuo digital" e mascarar cortes de DX.
     - Auditar J-cuts (áudio entra antes do vídeo) e L-cuts (áudio continua após o corte de vídeo) em fones fechados: verificar coerência espacial, ausência de ruídos transitórios cortados ao meio, ausência de mudança brusca de sala e inteligibilidade na transição.

  3. TRILHA LICENCIADA (MX), REFERÊNCIAS DE NÍVEL E SIDECHAIN:
     - Referência operacional de fala (DX): picos/transientes controlados entre -12 dBFS e -6 dBFS (com margem de segurança para não clipar).
     - Referência operacional de trilha sob voz (MX): manter entre -32 dBFS e -24 dBFS durante trechos com fala ativa, ajustando conforme densidade harmônica/percussiva para não mascarar formantes da voz (especialmente 1–4 kHz).
     - Entradas e saídas de MX: alinhar a frases/batidas ou aplicar fades suaves (ex.: 200–1000 ms) evitando cortes secos sem justificativa narrativa.
     - Sidechain / ducking (DX -> MX): configurar atenuação suave e controlada (referência inicial: reduction de 6–12 dB, attack rápido de 10–40 ms, hold de 100–250 ms para não bombear em pausas curtas, release de 300–800 ms). Escutar entradas e saídas de fala em trechos densos e densos-para-calmos para eliminar pumping e degraus audíveis.

  4. TRATAMENTO DE VOZ PROBLEMÁTICA (EQ E COMPRESSÃO):
     - Diagnosticar por escuta crítica e análise espectral/dinâmica antes de inserir qualquer processador.
     - EQ corretivo/cirúrgico:
       * High-pass filter (HPF) em 70–100 Hz (12–24 dB/oct, ajustado ao timbre) para remover sub-graves, rumble e pop de microfone.
       * Cortes estreitos (Q alto) em ressonâncias de sala/boxiness (ex.: 200–500 Hz) ou aspereza/sibilância excessiva (ex.: 4–8 kHz), evitando "escavar" excessivamente o corpo da voz.
     - Compressão:
       * Usar ratio moderada (ex.: 2:1 a 4:1), threshold ajustado para atuar nos picos/frases mais fortes (referência típica de redução de ganho de 3–6 dB em fala), attack de 10–30 ms (preservando transientes consonantais) e release de 80–200 ms.
     - Documentar obrigatoriamente antes de consolidar no plano: problema identificado (com timecode), hipótese de ajuste, parâmetros exatos aplicados (Hz, Q, gain, ratio, threshold, attack, release) e resultado antes/depois na escuta.

  5. LOUDNESS, TRUE PEAK, VALIDAÇÃO PÓS-AAC E EXCEÇÕES:
     - Normalizar/masterizar para meta web padrão: Integrated Loudness de -14.0 LUFS (tolerância típica de ±1.0 LU conforme fluxo) e True Peak <= -1.0 dBTP.
     - Devido ao ganho/overshoot de pico comum na codificação AAC (especialmente em bitrates baixos/médios), considerar margem de segurança pré-AAC (ex.: teto de -1.5 dBTP a -2.0 dBTP no master linear) e SEMPRE re-medir Integrated LUFS e True Peak no arquivo já codificado em AAC.
     - Se o True Peak pós-AAC ultrapassar -1.0 dBTP, reduzir o ganho/ceiling do master e repetir a medição pós-AAC até passar.
     - Registrar explicitamente no relatório quando o loudness do sinal não for mensurável (ex.: duração insuficiente para integração ITU-R BS.1770 / EBU R128, ausência de sinal/silêncio abaixo do gating threshold, ou canal/formato não suportado pelo medidor), informando a causa exata e o estado do arquivo.