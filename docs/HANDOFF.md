# HANDOFF — estado y próximo paso
Bloque superior = estado vigente (se reescribe en cada cierre). Debajo, historial por sesión: **historia inmutable**, solo se agregan entradas nuevas.

## PUNTO DE TRASPASO
- **Fecha:** 2026-12-07
- **Estado:** Sesión 5 completa (sin commitear; Sesión 4 ya está en GitHub). Motor de verificación: `resultarapp/verification/` (Quini 6 por modalidad; Quiniela por cifras y rango) y `POST /checks` (solo lectura, busca el sorteo por fecha de Buenos Aires). 70 tests y ruff en verde; probado de punta a punta contra Postgres y uvicorn (dato de prueba borrado). Sin autenticación porque no escribe nada.
- **Decisiones pendientes del PM:**
  (ninguna abierta). Decidido: stack Android = **Kotlin + Jetpack Compose** (ADR-001 cerrado). Git local y repo público: ver Sesión 1b.
- **Advertencias ⚠:** `docs/BUSINESS_RULES.md` es borrador sin verificar contra reglamentos oficiales. Antes de levantar Docker o instalar paquetes, pedir OK.
- **Hallazgo (2026-12-07):** `loteriasantafe.gov.ar/quini-6-2/` (WordPress) NO tiene API pública de resultados: `/wp-json/` existe pero los endpoints de contenido dan 401, y el HTML estático no trae números ni modalidades; solo un visor del «Extracto Quini 6 (PDF)». El PDF vive en `/uploads/`, que su `robots.txt` pide no rastrear. No se descargó nada.
- **Decisión pendiente del PM:** ninguna abierta. Fuente automática de Quini 6 sigue sin definirse (scraper diferido).
- **Próximo paso:** Sesión 6: revisión adversarial formal de dinero/verificación (solo si el PM la pide), confirmar reglas 🔎 con reglamentos oficiales y tabla de pagos de Quiniela; luego frente Android (sesión aparte).
- **Para retomar:** `docker compose up -d --wait` (desde la raíz) y `alembic upgrade head` (desde `backend/`). Falta quitar la línea obsoleta `DATABASE_URL` de `.env.example` (la regla de seguridad `.env*` bloquea editarlo con las herramientas).
- **Pendiente menor:** `Draw.results` sigue provisorio. Quiniela sin tabla de pagos oficial: la API devuelve aciertos pero no monto (`estimated_prize_cents` null) a propósito. Siempre Sale con <6 aciertos devuelve `wins: null` (depende de otros ganadores).

## Historial
### Sesión 5 — 2026-12-07
Paquetes `verification/` y `api/checks.py`; `repo.find_on_date`; números y montos con `StrictInt`. `POST /checks` por fecha local de Buenos Aires. Montos de Quini 6 = premio publicado en el sorteo, nunca calculado. 70 tests OK.
### Sesión 4 — 2026-12-07
Paquete `resultarapp/adapters/`: `LotteryAdapter` (fetch/parse), `RawCapture`, `ParseError`, registro por decorador, `ingest()`. `tests/conftest.py` bloquea red externa. Tests con adaptador ficticio. Se descartó el scraper de loteriasantafe.gov.ar (sin API; extracto en PDF bajo `/uploads/`, vedado por robots.txt). Se implementó carga manual validada (paquete `resultarapp/manual/`, `repo.set_status`). 38 tests OK.
### Sesión 3 — 2026-12-07
Fase 2: `docker-compose.yml` (solo Postgres 5435), `config.py`, `db/tables.py` + `db/repository.py`, Alembic con migración 0001, tests (SQLite + Postgres real en transacción revertida). 16 tests OK.
### Sesión 2 — 2026-12-07
Backend: `pyproject.toml`, `/health`, modelo `Draw` (centavos enteros, UTC, trazabilidad), tests. Venv en `backend/.venv` con Python 3.14. 11 tests y ruff OK; `/health` verificado con uvicorn en 8010.
### Sesión 1 — 2026-12-07
Creados `.claude/settings.json`, `CLAUDE.md`, archivos open source, `docs/` (5 archivos), estructura `backend/` y `android/`, skill `handoff-pm`.
