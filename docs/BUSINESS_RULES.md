# BUSINESS_RULES — reglas de los juegos
Reglas funcionales vigentes, numeradas, usadas por el motor de verificación. Historia inmutable: si una regla cambia, se marca `Reemplazada por BR-NNN` y se agrega la nueva.

> **⚠️ Estado: PARCIALMENTE VERIFICADO (2026-12-06 sesión 6).** Quini 6 (BR-010 a BR-014) se confirmó con la página de Lotería de Río Negro que resume el reglamento oficial de Lotería de Santa Fe ([fuente](https://rionegro.gov.ar/?contID=71446)); no se pudo leer el PDF original. Lo marcado 🔎 sigue sin confirmar con fuente oficial. ResultarAPP es solo informativa y no reemplaza el extracto oficial.

## Reglas transversales
- **BR-001** Importes en **centavos enteros ARS**; nunca floats.
- **BR-002** Fecha/hora de sorteo en `America/Argentina/Buenos_Aires` (UTC-3); se guarda en UTC.
- **BR-003** Todo sorteo guarda `source_url`, `fetched_at`, estado (`raw`/`verified`/`manual`) y hash del payload crudo.
- **BR-004** El premio calculado es **estimado**; siempre se muestra el aviso de que vale el extracto oficial.
- **BR-005** Una carga `manual` requiere validación (dos controles o fuente enlazada) antes de pasar a `verified`.

## Quini 6
- **BR-010** ✅ Se sortean 6 números **del 00 al 45** (46 números) por modalidad; se juega con 6 números elegidos (el orden no importa). Sorteos: miércoles y domingo. *(Corrección: antes decía 1 a 46.)*
- **BR-011** ✅ **Tradicional:** 1.º premio con 6 aciertos, 2.º con 5 y 3.º con 4. Con 4 aciertos se cobra como mínimo el valor de la apuesta. Sin ganadores del 1.º premio, el pozo queda vacante y se acumula al concurso siguiente.
- **BR-012** ✅ **La Segunda:** sorteo independiente con los mismos premios que Tradicional (6, 5 y 4 aciertos), con la misma apuesta.
- **BR-013** ✅ **Revancha:** adicional (pago extra) con la misma apuesta de Tradicional; sale un nuevo sorteo de 6 números y solo gana quien acierta los 6; el premio se divide en partes iguales.
- **BR-014** ✅ **Siempre Sale:** adicional que exige jugar Tradicional y Revancha; nuevo sorteo de 6 números. El premio se reparte entre las apuestas con la **mayor cantidad de aciertos** (si nadie tiene 6, las de 5; si no, las de 4; y así hasta que haya ganadores).
- **BR-015** 🔎 **Premio Extra:** la página de Río Negro NO lo lista entre las variantes (solo Tradicional, La Segunda, Revancha y Siempre Sale); las notas periodísticas se contradicen sobre cómo funciona. Queda fuera del sistema hasta tener el reglamento vigente.
- **BR-016** Verificación: por cada modalidad, aciertos = |números jugados ∩ números sorteados|; se compara contra la tabla de premios de esa modalidad y se informa el nivel; el monto es el premio por ganador publicado en el sorteo (`<modalidad>_<aciertos>`), nunca un cálculo propio. Implementado: premian Tradicional/La Segunda con 4, 5, 6 y Revancha con 6 (BR-011 a BR-013); Siempre Sale con <6 queda indeterminado (depende de otros ganadores).

## Quiniela 🔎
- **BR-020** Cada sorteo da **20 premios** (posiciones 1 a 20), cada uno un número de 4 cifras (0000–9999). El primero es la **cabeza**. 🔎
- **BR-021** Turnos: **Previa, Primera, Matutina, Vespertina, Nocturna**. La disponibilidad por jurisdicción varía. 🔎
- **BR-022** Jurisdicciones iniciales: Nacional (Ciudad), Provincia de Buenos Aires, Santa Fe, Córdoba, Río Negro; el resto, extensible.
- **BR-023** Apuesta de 1 a 4 cifras, **a la cabeza** (posición 1) o **a los 5, 10, 20 premios** (posiciones 1..N). 🔎
- **BR-024** Acierto: las últimas N cifras del número jugado coinciden con las últimas N cifras del número sorteado en una posición dentro del rango apostado. 🔎
- **BR-025** El premio = importe apostado × multiplicador oficial (depende de cifras, rango y jurisdicción; se modela como tabla configurable, en centavos). 🔎 *Las fuentes no oficiales se contradicen (ej. 3 cifras a la cabeza: 600× según un sitio, 500× según una tabla de Mendoza); sin tabla oficial no se informa monto. El prorrateo por rango (premio a la cabeza ÷ cantidad de posiciones) aparece en la tabla de Mendoza, también sin confirmar.*
- **BR-026** Redoblona: **fuera del MVP**.
- **BR-028** Sin tabla oficial de multiplicadores no se informa monto estimado (solo aciertos); con tabla, el premio es entero (centavos, redondeo hacia abajo).
- **BR-027** Verificación: dado turno + jurisdicción + fecha, se compara la jugada contra los 20 números del sorteo guardado.
