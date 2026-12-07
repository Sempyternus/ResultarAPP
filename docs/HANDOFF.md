# HANDOFF — estado y próximo paso
Bloque superior = estado vigente (se reescribe en cada cierre). Debajo, historial por sesión: **historia inmutable**, solo se agregan entradas nuevas.

## PUNTO DE TRASPASO
- **Fecha:** 2026-12-07
- **Estado:** Sesión 2 completa (sin commitear). Repo público creado (Sesión 1b). Backend: esqueleto FastAPI con `GET /health` en 8010, modelo `Draw` provisorio, 11 tests y ruff en verde, entorno en `backend/.venv` (Python 3.14). Sin Docker ni base de datos todavía.
- **Decisiones pendientes del PM:**
  (ninguna abierta). Decidido: stack Android = **Kotlin + Jetpack Compose** (ADR-001 cerrado). Git local y repo público: ver Sesión 1b.
- **Advertencias ⚠:** `docs/BUSINESS_RULES.md` es borrador sin verificar contra reglamentos oficiales. Antes de levantar Docker o instalar paquetes, pedir OK.
- **Próximo paso:** Sesión 3 (backend, Fase 2): PostgreSQL propio en 5435 con Docker (pedir OK para bajar imagen), SQLModel y Alembic. Antes, commitear la Sesión 2 si el PM lo pide.
- **Pendiente menor:** el modelo `Draw.results` (dict modalidad→números) es provisorio; se redefine con el adaptador de Quini 6.

## Historial
### Sesión 2 — 2026-12-07
Backend: `pyproject.toml`, `/health`, modelo `Draw` (centavos enteros, UTC, trazabilidad), tests. Venv en `backend/.venv` con Python 3.14. 11 tests y ruff OK; `/health` verificado con uvicorn en 8010.
### Sesión 1 — 2026-12-07
Creados `.claude/settings.json`, `CLAUDE.md`, archivos open source, `docs/` (5 archivos), estructura `backend/` y `android/`, skill `handoff-pm`.
