# Contrato da API

Base: `/api`. Corpos e respostas usam JSON.

Toda resposta segue um envelope:

```json
{"ok": true, "data": {}, "error": null}
```

ou:

```json
{"ok": false, "data": null, "error": {"code": "VALIDATION_ERROR", "message": "..."}}
```

## GET `/api/health`

Informa estado da API, escopo do MVP e provedores de IA configurados.

## GET `/api/dashboard`

Retorna `weather`, `risk`, doença, projeto e aviso de uso. Use
`?refresh=true` para ignorar o cache.

Campos relevantes de `weather`: `temperature`, `humidity`,
`rainfall_mm`, `observed_at`, `source` e `demo_mode`.

Campos relevantes de `risk`: `level`, `score`, `max_score`,
`summary`, `factors`, `actions` e `methodology`.

## POST `/api/risk`

```json
{"temperature": 29, "humidity": 72, "rainfall_mm": 2.5}
```

Calcula uma simulação sem alterar a leitura climática principal.

## POST `/api/chat`

```json
{"message": "Por que o nível está médio?", "mode": "gemini", "history": []}
```

Modos: `ollama`, `groq` ou `gemini`. Falha da IA não afeta os demais
endpoints.
