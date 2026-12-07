# Cómo contribuir a ResultarAPP

¡Gracias por sumar! Este proyecto es **informativo**: no se aceptan cambios que vendan boletas o intermedien apuestas.

## Reglas básicas
- **Nada personal ni secreto** en código, fixtures, issues o commits (sin nombres reales, CUIT, correos, IPs privadas, claves).
- Dinero en **centavos enteros (ARS)**, sin floats. Fechas de sorteo en `America/Argentina/Buenos_Aires`, almacenadas en UTC.
- Código técnico en inglés; documentación y reglas de negocio en español (ver `docs/DECISIONS.md`).
- Los tests **nunca** acceden a sitios reales de loterías.

## Cómo agregar un nuevo adaptador de lotería
1. **Abrí un issue** indicando juego, jurisdicción y fuente oficial (URL pública). Verificá que los términos de uso de la fuente permitan consultarla.
2. **Reglas del juego:** agregá o actualizá la sección en `docs/BUSINESS_RULES.md` (modalidades, premios, cómo se verifica una jugada).
3. **Creá el adaptador** en `backend/` bajo el paquete de adaptadores, con un módulo por lotería que implemente la interfaz común
   (`fetch` → payload crudo, `parse` → sorteo normalizado). El núcleo **no se modifica**; el adaptador se registra como plugin.
4. **Guardá fixtures** reales anonimizados (HTML/JSON de la fuente) en `backend/tests/fixtures/<loteria>/`, incluyendo al menos:
   un caso normal, un sorteo sin ganadores/pozo vacante y un caso con formato roto (para probar errores).
5. **Escribí tests con pytest** que parseen *solo* esos fixtures y comprueben: números, fecha/turno, montos en centavos,
   `source_url`, hash del payload y estado `raw`. Un test que haga red debe fallar la revisión.
6. **Calidad:** `ruff check .`, `ruff format .` y `pytest` deben pasar antes de abrir el PR.
7. **Pull request:** explicá la fuente, enlazá el issue y marcá que cumplís el descargo (solo informativo).

## Flujo
Fork → rama descriptiva → PR pequeño y enfocado (un adaptador o una corrección por PR) → revisión.

## Reportar problemas
Bugs y pedidos van por issues. **Vulnerabilidades: NO usar issues públicos**, ver [SECURITY.md](SECURITY.md).

Al contribuir aceptás que tu aporte se publica bajo la licencia [AGPLv3](LICENSE).
