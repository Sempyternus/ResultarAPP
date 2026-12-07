# ResultarAPP

Plataforma abierta para **centralizar resultados de loterías de Argentina** y **verificar jugadas** de forma rápida.

> ## ⚠️ Descargo importante
> ResultarAPP es un proyecto **independiente, informativo y NO oficial**. **No vende boletas, no intermedia apuestas
> y no reemplaza el extracto oficial** de ninguna lotería. Ante cualquier diferencia, **vale siempre el resultado
> publicado por el organismo oficial** correspondiente. No está afiliado a ninguna lotería ni entidad oficial.
> El juego compulsivo causa daño: jugá con responsabilidad (solo mayores de 18 años).

## ¿Qué es?
Dos pilares integrados:

1. **Hub / API de resultados (Python):** obtiene, normaliza y guarda resultados mediante **adaptadores modulares**
   por lotería (API oficial si existe, parser liviano si no, y carga manual validada como respaldo).
2. **Verificador de jugadas (app Android + motor en el backend):** cargás tus números y te dice si hubo aciertos,
   en qué modalidad y el premio estimado. Entrada manual en el MVP; QR/foto más adelante.

## Juegos previstos
- **Poceados nacionales:** Quini 6 (Tradicional, La Segunda, Revancha, Siempre Sale, Premio Extra), Loto Plus, Brinco, Telekino.
- **Quinielas** (cabezal y 20 premios; Previa, Primera, Matutina, Vespertina, Nocturna): Nacional, Provincia de Buenos Aires,
  Santa Fe, Córdoba, Río Negro y el resto de las provincias.
- MVP: Quini 6 + 1 o 2 quinielas. El resto se suma como plugins sin tocar el núcleo.

## Arquitectura (alto nivel)
```
 Fuentes oficiales ──► Adaptador por lotería ──► Normalizador ──► PostgreSQL
 (API / HTML / manual)   (plugin + fixtures)      (Pydantic v2)        │
                                                                       ▼
                     App Android  ◄────────────  API FastAPI  ◄── Motor de verificación
```
- Dinero siempre en **centavos enteros (ARS)**; sorteos en `America/Argentina/Buenos_Aires`, guardados en UTC.
- Cada sorteo guarda fuente (`source_url`), fecha de captura (`fetched_at`), estado (`raw`/`verified`/`manual`) y hash del payload crudo.
- Los tests de adaptadores corren **offline** contra fixtures locales; nunca contra sitios reales.

## Estado
Fase 0 — preparación del proyecto (sin código de negocio todavía). Ver [docs/HANDOFF.md](docs/HANDOFF.md).

## Documentación
- [Contexto y arquitectura](docs/PROJECT_CONTEXT.md)
- [Reglas de negocio de cada juego](docs/BUSINESS_RULES.md)
- [Estado actual y próximo paso](docs/HANDOFF.md)
- [Tablero de tareas](docs/TODO.md)
- [Decisiones de arquitectura (ADRs)](docs/DECISIONS.md)
- [Cómo contribuir](CONTRIBUTING.md) · [Seguridad](SECURITY.md)

## Licencia
[GNU AGPLv3](LICENSE). Si ofrecés una versión modificada como servicio en red, debés publicar tu código fuente bajo la misma licencia.
