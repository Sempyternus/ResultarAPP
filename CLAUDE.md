# ResultarAPP — instrucciones para Claude

Plataforma **open-source (AGPLv3, repo PÚBLICO)** que centraliza resultados oficiales de loterías de Argentina
y verifica jugadas. **Solo informativa**: no vende boletas, no intermedia apuestas, no reemplaza el extracto oficial.
El usuario es PM con conocimientos básicos de código: toda entrega dice **qué hace / cómo probarlo / qué puede fallar**.

## Al iniciar sesión (ahorro de contexto)
1. Leer solo `docs/PROJECT_CONTEXT.md` y el bloque superior de `docs/HANDOFF.md`.
2. Nada más hasta que la tarea lo pida. Históricos largos (`DECISIONS.md`, `HANDOFF.md` abajo): usar Grep, no leer completos.
3. **1 dato = 1 archivo.** Solo existen 5 docs: `PROJECT_CONTEXT` (visión/arquitectura), `BUSINESS_RULES` (reglas de juegos),
   `HANDOFF` (estado + próximo paso), `TODO` (tablero único por fases), `DECISIONS` (ADRs con tabla índice).
   No crear docs nuevos ni duplicar información entre ellos.

## Stack
- Backend: Python, FastAPI, Pydantic v2, SQLAlchemy/SQLModel, PostgreSQL, pytest, ruff (carpeta `backend/`).
- Android: **Kotlin + Jetpack Compose** (ADR-001, cerrado). Carpeta `android/`.
- Adaptadores por lotería = plugins modulares; el núcleo no se toca al sumar un juego.

## Puertos propios (aislamiento total de otros proyectos)
- PostgreSQL **5435** · Redis **6381** (solo si hace falta) · API FastAPI **8010**.
- PROHIBIDO usar o tocar 5432, 5433, 5434, 6380 ni bases, contenedores o volúmenes de otros proyectos.
- Antes de bajar imágenes Docker, instalar dependencias o levantar servicios: **pedir OK al usuario**.

## Reglas de repo público
- Cero datos personales, nombres reales, CUIT, correos personales, IPs privadas o secretos en archivos/commits.
- Nunca imprimir ni leer `.env`, claves o certificados. Secretos: pedirlos con `read -s`, usar variable, `unset`.
  Nunca poner marcadores tipo `PONÉ-ACÁ-LA-CLAVE` dentro de comandos.
- Git: solo alias de GitHub y correo `noreply`, configurados **locales al repo** (sin `--global`).
  No hacer commit ni push sin pedido; nunca `push --force` ni `reset --hard` sin OK.
- El descargo "solo informativa / no oficial" va visible en README, PROJECT_CONTEXT y la UI.

## Reglas de dominio no negociables
- Dinero: **centavos enteros (ARS)**, nunca floats. Fechas: sorteo en `America/Argentina/Buenos_Aires`, guardado en UTC.
- Cada sorteo guarda `source_url`, `fetched_at`, estado `raw|verified|manual` y hash del payload crudo.
- Tests de adaptadores **siempre offline** contra fixtures locales (HTML/JSON). Jamás pegarle a sitios reales en CI.
- Idioma: docs y reglas de negocio en español; código técnico en inglés (ver ADR-002).

## Ritmo de trabajo
- **UN solo frente por sesión**: backend Python **o** Android, nunca ambos.
- **No lanzar subagentes** ni tareas paralelas pesadas salvo que el usuario pida expresamente una revisión adversarial.
- Features críticas (dinero, premios, verificación de jugadas): revisión adversarial + test que reproduzca cada hallazgo.
- Cierre de sesión: skill `handoff-pm` (actualiza solo `docs/HANDOFF.md` y `docs/TODO.md`).

## Comandos (se completan cuando exista el backend)
- Tests: `pytest` · Lint: `ruff check .` · Formato: `ruff format .` (desde `backend/`).
