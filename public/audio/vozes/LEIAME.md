Vozes dos personagens: um MP3 por fala, `<conversa>.<fala>.mp3`. São vozes criadas por computador; nenhuma imita uma pessoa real.
A lista fica em `src/game/audio/vozes.json`, com a legenda de cada gravação e a versão do arquivo. Não edite à mão: use
`tools/vozes/` (Chatterbox pt-BR, sem custo) ou `npm run game:voices` (ElevenLabs). Se a legenda de uma fala mudar, a gravação
antiga deixa de tocar e o teste `tests/unit/vozes.test.ts` avisa que ela precisa ser refeita.
