# Revisão: Prêmio Escolas que Inspiram 2026 (vídeo de comemoração)

- **Formato:** 1920×1080, 30 fps, 60 s. Abertura com título → montagem das 13 fotos do Drive "ESCOLAS QUE INSPIRAM" → "Parabéns!" → assinatura final.
- **Decisões:** paleta azul-marinho e dourado e tipografia serifada no estilo do material do evento; cortes no tempo da música (cerca de 110 BPM); transições variadas (íris, desfoque, cortes secos, chicote, flash dourado); um cartão "Escola Ouro 2025" para a única foto vertical.
- **Áudio:** a trilha é um loop instrumental gerado pelo ElevenLabs (o endpoint de música exige plano pago, então usamos o gerador de efeitos), mais whooshes e aplausos. O áudio foi medido (−16,3 LUFS, pico −1,1 dBTP, sem clipping), mas **ninguém o ouviu**.
- **O que não foi verificado:** os nomes das pessoas e das escolas não foram citados, de propósito (não estão confirmados). As legendas são genéricas.
- **Avisos mantidos:** `timeline_track_too_dense` (a montagem tem 17 clipes em um só arquivo; foi mantido assim para ficar fácil de reordenar).
- **Ponto mais fraco:** a trilha em loop. Trocar por uma música licenciada é a melhoria mais importante.
- **Para regenerar:** `python3 build.py` reescreve `index.html` e `compositions/`; depois rode o render.
