# HANDOFF — estado y próximo paso
Bloque superior = estado vigente (se reescribe en cada cierre). Debajo, historial por sesión: **historia inmutable**, solo se agregan entradas nuevas.

## PUNTO DE TRASPASO
- **Fecha:** 2026-12-07
- **Estado:** Sesión 3 completa (sin commitear; Sesión 2 ya está en GitHub). PostgreSQL 17 propio en Docker (contenedor `resultarapp_db`, puerto 5435, volumen `resultarapp_pgdata`), tabla `draws` migrada con Alembic (`0001`), repositorio de sorteos, 16 tests y ruff en verde (incluye uno contra Postgres real). `.env` local creado con contraseña aleatoria (no versionado).
- **Decisiones pendientes del PM:**
  (ninguna abierta). Decidido: stack Android = **Kotlin + Jetpack Compose** (ADR-001 cerrado). Git local y repo público: ver Sesión 1b.
- **Advertencias ⚠:** `docs/BUSINESS_RULES.md` es borrador sin verificar contra reglamentos oficiales. Antes de levantar Docker o instalar paquetes, pedir OK.
- **Próximo paso:** Sesión 4 (backend, Fase 3): interfaz de adaptador + registro de plugins y adaptador Quini 6 con fixtures offline. Antes, commitear la Sesión 3 si el PM lo pide.
- **Para retomar:** `docker compose up -d --wait` (desde la raíz) y `alembic upgrade head` (desde `backend/`). Falta quitar la línea obsoleta `DATABASE_URL` de `.env.example` (la regla de seguridad `.env*` bloquea editarlo con las herramientas).
- **Pendiente menor:** el modelo `Draw.results` (dict modalidad→números) es provisorio; se redefine con el adaptador de Quini 6.

## Historial
### Sesión 3 — 2026-12-07
Fase 2: `docker-compose.yml` (solo Postgres 5435), `config.py`, `db/tables.py` + `db/repository.py`, Alembic con migración 0001, tests (SQLite + Postgres real en transacción revertida). 16 tests OK.
### Sesión 2 — 2026-12-07
Backend: `pyproject.toml`, `/health`, modelo `Draw` (centavos enteros, UTC, trazabilidad), tests. Venv en `backend/.venv` con Python 3.14. 11 tests y ruff OK; `/health` verificado con uvicorn en 8010.
### Sesión 1 — 2026-12-07
Creados `.claude/settings.json`, `CLAUDE.md`, archivos open source, `docs/` (5 archivos), estructura `backend/` y `android/`, skill `handoff-pm`.
