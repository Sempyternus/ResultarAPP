# DECISIONS — registro de decisiones (ADRs)
ADRs inmutables: contexto → decisión → alternativas → consecuencias. Lo obsoleto se marca `Reemplazada por ADR-NNN`, nunca se borra. Actualizar la tabla índice con cada ADR nuevo.

## Índice
| ADR | Título | Estado | Fecha |
|---|---|---|---|
| ADR-001 | Stack de la app Android: Kotlin + Jetpack Compose | **Aceptada (decisión cerrada por el PM)** | 2026-12-07 |
| ADR-002 | Idioma: docs en español, código en inglés | Aceptada | 2026-12-07 |
| ADR-003 | Dinero en centavos enteros y fechas en UTC | Aceptada | 2026-12-07 |
| ADR-004 | Licencia AGPLv3 | Aceptada | 2026-12-07 |
| ADR-005 | Backend FastAPI y puertos aislados | Aceptada | 2026-12-07 |

---

## ADR-001 — Stack de la app Android
**Estado:** Aceptada. El PM eligió **Kotlin + Jetpack Compose** (2026-12-07).

**Contexto.** App open-source, mantenida por una sola persona, con camino a Play Store. Pantallas simples (listas de resultados, formulario de jugada, resultado de verificación), consumo de la API propia, futuro escaneo de QR/foto. Solo Android por ahora.

**Opciones.**
| Criterio | Kotlin + Jetpack Compose | Flutter (Dart) |
|---|---|---|
| Encaje con Android/Play Store | Nativo, máximo soporte y menor riesgo de rechazos/incompatibilidades | Muy bueno; capa extra de motor propio |
| Escaneo QR/cámara | CameraX + ML Kit directos | Plugins de terceros (más piezas que mantener) |
| Curva para una persona | Android Studio, Gradle y ecosistema Android a aprender | Un solo lenguaje, hot reload, menos configuración nativa |
| iOS a futuro | No (habría que rehacer o usar KMP) | Sí, casi gratis |
| Mantenibilidad open-source | Estándar de la industria; contribuyentes Android lo conocen | Comunidad grande, pero menos contribuyentes lotería/Android puros |
| Tamaño/APK y rendimiento | Menor | Algo mayor |

**Recomendación (Claude): Kotlin + Jetpack Compose.** El alcance es solo Android, hay cámara/QR en el roadmap y el objetivo es Play Store; lo nativo reduce dependencias y problemas de compatibilidad. Elegir **Flutter** solo si hay chance real de iOS en 12 meses o si la persona prefiere evitar Gradle/Android Studio.

**Decisión:** **Kotlin + Jetpack Compose.** Flutter queda descartado salvo que cambie el alcance (iOS). Consecuencia: el frente Android usa Android Studio/Gradle, CameraX + ML Kit para el escaneo futuro, y vive en `android/`.

## ADR-002 — Idioma
**Contexto.** Dominio argentino, repo público. **Decisión:** documentación, reglas de negocio y comentarios de negocio en **español**; código técnico (variables, clases, funciones, endpoints, nombres de tests) en **inglés**. **Alternativas:** todo en español (mezcla con palabras reservadas, peor para contribuyentes externos). **Consecuencias:** glosario en `PROJECT_CONTEXT.md` para mapear términos (ej. `Draw` = sorteo, `Quiniela`/`Quini 6` se mantienen como nombres propios).

## ADR-003 — Dinero y fechas
**Contexto.** Los floats generan errores de redondeo en premios. **Decisión:** importes en **centavos enteros ARS** (`int`); zona horaria de sorteo `America/Argentina/Buenos_Aires` explícita, timestamps guardados en **UTC**. **Alternativas:** `Decimal` (válido pero más fácil de mezclar mal con floats al serializar). **Consecuencias:** conversión solo en la capa de presentación.

## ADR-004 — Licencia AGPLv3
**Contexto.** Proteger el proyecto abierto y conservar la posibilidad de licencia dual/monetización. **Decisión:** AGPLv3. **Alternativas:** MIT/Apache (permiten cerrar forks), GPLv3 (no cubre uso como servicio en red). **Consecuencias:** quien ofrezca una versión modificada como servicio debe publicar su código; para licencia dual hará falta que los aportes cedan derechos (evaluar CLA antes de aceptar PRs externos).

## ADR-005 — Backend y puertos aislados
**Contexto.** La PC tiene otros proyectos. **Decisión:** backend FastAPI (Python); puertos propios PostgreSQL **5435**, Redis **6381** (opcional), API **8010**; prohibido reutilizar 5432, 5433, 5434, 6380 y recursos de otros proyectos. **Alternativas:** Fastify (descartado: el stack es Python). **Consecuencias:** contenedores y volúmenes con nombre propio del proyecto.
