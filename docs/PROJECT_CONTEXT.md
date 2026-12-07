# PROJECT_CONTEXT — mapa maestro de ResultarAPP
Sirve para entender el proyecto en 2 minutos. Contiene visión y arquitectura; el estado vive en `HANDOFF.md`, las reglas de juegos en `BUSINESS_RULES.md`.
Regla: la historia es inmutable; los cambios de rumbo se registran como ADR en `DECISIONS.md`, no se reescriben aquí.

> **⚠️ Descargo:** ResultarAPP es **solo informativa y no oficial**. No vende boletas, no intermedia apuestas y no reemplaza el extracto oficial de cada lotería.

## Objetivo
Centralizar resultados oficiales de loterías argentinas y dar feedback rápido al usuario sobre sus jugadas.

## Pilares
1. **Hub/API de resultados (backend Python):** adaptadores modulares por lotería (API oficial → scraper/parser liviano → carga manual validada).
2. **Verificador de jugadas (app Android + motor en backend):** carga manual en el MVP; QR/foto más adelante (arquitectura lista).

## Alcance de juegos
- Poceados: Quini 6 (Tradicional, La Segunda, Revancha, Siempre Sale, Premio Extra), Loto Plus, Brinco, Telekino.
- Quinielas (cabezal y 20 premios; Previa/Primera/Matutina/Vespertina/Nocturna): Nacional, Prov. Buenos Aires, Santa Fe, Córdoba, Río Negro, y el resto como extensión.
- MVP: Quini 6 + 1 o 2 quinielas. Lo demás, plugins.

## Arquitectura (alto nivel)
- `backend/`: FastAPI + Pydantic v2 + SQLAlchemy/SQLModel + PostgreSQL (puerto 5435). API en puerto 8010. Redis (6381) solo si hace falta.
- Núcleo: modelo de sorteo normalizado, repositorio, motor de verificación de jugadas, registro de adaptadores.
- Adaptadores (plugins): `fetch` → payload crudo → `parse` → sorteo normalizado. Testeados offline con fixtures.
- `android/`: app cliente (stack pendiente, ADR-001).
- Trazabilidad por sorteo: `source_url`, `fetched_at`, estado `raw|verified|manual`, hash del payload crudo.
- Dinero en centavos enteros ARS; zona horaria de sorteos `America/Argentina/Buenos_Aires`, almacenado en UTC.

## Restricciones
Repo público AGPLv3 · cero datos personales/secretos · aislamiento total de otros proyectos de la PC (puertos propios) · un frente por sesión.

## Índice de la memoria
| Archivo | Contenido |
|---|---|
| `docs/PROJECT_CONTEXT.md` | Visión y arquitectura (este archivo) |
| `docs/BUSINESS_RULES.md` | Reglas de cada juego, modalidades, verificación |
| `docs/HANDOFF.md` | Estado actual y próximo paso |
| `docs/TODO.md` | Tablero único por fases |
| `docs/DECISIONS.md` | ADRs con tabla índice |

## Glosario
- **Poceado:** juego donde el premio es un pozo acumulado repartido entre ganadores.
- **Quiniela:** juego de 20 números (premios) sorteados por turno; el primero es la «cabeza».
- **Cabezal / a la cabeza:** apuesta al primer premio.
- **Adaptador:** módulo que sabe leer los resultados de una lotería concreta.
- **Fixture:** archivo local guardado (HTML/JSON) usado en tests en lugar de pegarle al sitio real.
