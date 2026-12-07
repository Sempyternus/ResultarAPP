# TODO — tablero único
Una sola lista, dividida en fases chicas. Marcar `[x]` al terminar; no borrar ítems hechos. Un frente (backend **o** Android) por sesión.

## Fase 0 — Preparación (Sesión 1)
- [x] Settings de Claude, CLAUDE.md, docs base, archivos open source, skill handoff-pm
- [x] `LICENSE` con texto oficial AGPLv3 (descargado de gnu.org con OK del PM)
- [ ] Configurar Git local (alias + noreply) y crear repo público — **espera OK del PM**
- [x] Elegir stack Android (ADR-001): Kotlin + Jetpack Compose

## Fase 1 — Backend esqueleto (Sesión 2)
- [x] `backend/pyproject.toml` (FastAPI, Pydantic v2, pytest, ruff; SQLModel se suma en Fase 2)
- [x] Entorno virtual aislado + `GET /health` en puerto 8010 + tests
- [x] Modelos de dominio base: Draw, Game, Shift, Centavos, trazabilidad (`source_url`, `fetched_at`, estado, hash)
- [ ] Modelar jurisdicciones como entidad (hoy es un string libre)

## Fase 2 — Base de datos
- [x] `docker-compose.yml` solo PostgreSQL en 5435 (volumen propio)
- [x] Migraciones (Alembic) y repositorio de sorteos
- [ ] Limpiar `DATABASE_URL` obsoleta de `.env.example`

## Fase 3 — Adaptadores (vertical slice)
- [x] Interfaz de adaptador + registro de plugins (+ `ingest()` y guardia anti-red en tests)
- [ ] Adaptador Quini 6 automático con fixtures + tests offline (diferido: falta fuente oficial en regla)
- [ ] Adaptador Quiniela (1 jurisdicción) con fixtures + tests offline
- [x] Carga manual validada (`manual` → `verified`) por CLI, Quini 6 y Quiniela
- [ ] API de escritura para carga manual (requiere autenticación; hoy solo CLI)

## Fase 4 — Motor de verificación
- [x] Verificación Quini 6 (tradicional y modalidades)
- [x] Verificación Quiniela (cifras y rangos; sin monto hasta tener tabla oficial)
- [x] Endpoint `POST /checks`
- [ ] Revisión adversarial formal de dinero/verificación (a pedido del PM)
- [x] Confirmar reglas de Quini 6 (00–45, premios por modalidad)
- [ ] Confirmar reglamento y tabla de pagos de Quiniela con fuente oficial (PM/lotería)
- [ ] Definir Premio Extra de Quini 6 con el reglamento vigente

## Fase 5 — App Android (sesión aparte)
- [ ] Esqueleto según ADR-001
- [ ] Pantallas: resultados, cargar jugada, resultado de verificación, descargo visible

## Fase 6 — Ampliación
- [ ] Loto Plus, Brinco, Telekino, más provincias
- [ ] Escaneo QR/foto
- [ ] Publicación Play Store
