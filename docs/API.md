# alfadoro API — endpoints, idempotency, swagger

Base URL from `~/.config/alfadoro/.env` (`ALFADORO_HOST:ALFADORO_PORT`,
default `127.0.0.1:8137`). Interactive docs: `/docs`. Schema: `/openapi.json`.

## Idempotency contract

Every mutating call is safe to retry: same input, same state, no duplicates.

| Method + path | Body / params | Result |
|---|---|---|
| `GET /health` | — | `{"ok": true}` |
| `PUT /v1/session` | `{key, minutes, label, phase}` | create (200, `created: true`) or replay the stored session (200, `created: false`, original values kept) |
| `GET /v1/session?key=K` | — | `200` snapshot, `404` unknown key |
| `POST /v1/session/pause?key=K` | — | `200` paused; already-paused is a no-op success; `404` unknown |
| `POST /v1/session/resume?key=K` | — | `200` running; already-running is a no-op success; `404` unknown |
| `POST /v1/session/quit?key=K` | — | `200` quit; finished sessions keep `done`; `404` unknown |
| `DELETE /v1/session?key=K` | — | `200 {closed: true}`; `404` unknown |

Session view: `{key, phase, total_sec, remaining_sec, paused, label, created}`.
`minutes` is clamped to 1–180 by validation.

## Examples

```bash
curl -s -X PUT 127.0.0.1:8137/v1/session \
  -H 'Content-Type: application/json' \
  -d '{"key":"tb-255","minutes":25,"label":"deep work"}'
curl -s '127.0.0.1:8137/v1/session?key=tb-255'
curl -s -X POST '127.0.0.1:8137/v1/session/pause?key=tb-255'
```
