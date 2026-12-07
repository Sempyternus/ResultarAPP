# BUSINESS_RULES — reglas de los juegos
Reglas funcionales vigentes, numeradas, usadas por el motor de verificación. Historia inmutable: si una regla cambia, se marca `Reemplazada por BR-NNN` y se agrega la nueva.

> **⚠️ Estado: BORRADOR.** Resumen de conocimiento general, **no verificado** contra los reglamentos vigentes. Cada regla marcada 🔎 debe confirmarse con el reglamento oficial de la lotería antes de implementarse. ResultarAPP es solo informativa y no reemplaza el extracto oficial.

## Reglas transversales
- **BR-001** Importes en **centavos enteros ARS**; nunca floats.
- **BR-002** Fecha/hora de sorteo en `America/Argentina/Buenos_Aires` (UTC-3); se guarda en UTC.
- **BR-003** Todo sorteo guarda `source_url`, `fetched_at`, estado (`raw`/`verified`/`manual`) y hash del payload crudo.
- **BR-004** El premio calculado es **estimado**; siempre se muestra el aviso de que vale el extracto oficial.
- **BR-005** Una carga `manual` requiere validación (dos controles o fuente enlazada) antes de pasar a `verified`.

## Quini 6 🔎
- **BR-010** Se sortean 6 números del 1 al 46 por modalidad; se juega con 6 números elegidos (el orden no importa). Sorteos habituales: miércoles y domingo. 🔎
- **BR-011** **Tradicional:** premios por 6, 5 y 4 aciertos. 🔎
- **BR-012** **La Segunda:** segundo sorteo independiente; premios por 6, 5 y 4 aciertos. 🔎
- **BR-013** **Revancha:** sorteo adicional; premio principal por 6 aciertos. 🔎
- **BR-014** **Siempre Sale:** premio que se reparte con el máximo de aciertos logrado aunque nadie llegue a 6. 🔎
- **BR-015** **Premio Extra:** pozo adicional bajo condiciones del reglamento. 🔎 (detallar antes de implementar)
- **BR-016** Verificación: por cada modalidad, aciertos = |números jugados ∩ números sorteados|; se compara contra la tabla de premios de esa modalidad y se informa el nivel; el monto es el premio por ganador publicado en el sorteo (`<modalidad>_<aciertos>`), nunca un cálculo propio. Implementado: premian Tradicional/La Segunda con 4, 5, 6 y Revancha con 6 🔎; Siempre Sale con <6 queda indeterminado (depende de otros ganadores).

## Quiniela 🔎
- **BR-020** Cada sorteo da **20 premios** (posiciones 1 a 20), cada uno un número de 4 cifras (0000–9999). El primero es la **cabeza**. 🔎
- **BR-021** Turnos: **Previa, Primera, Matutina, Vespertina, Nocturna**. La disponibilidad por jurisdicción varía. 🔎
- **BR-022** Jurisdicciones iniciales: Nacional (Ciudad), Provincia de Buenos Aires, Santa Fe, Córdoba, Río Negro; el resto, extensible.
- **BR-023** Apuesta de 1 a 4 cifras, **a la cabeza** (posición 1) o **a los 5, 10, 20 premios** (posiciones 1..N). 🔎
- **BR-024** Acierto: las últimas N cifras del número jugado coinciden con las últimas N cifras del número sorteado en una posición dentro del rango apostado. 🔎
- **BR-025** El premio = importe apostado × multiplicador oficial (depende de cifras, rango y jurisdicción; se modela como tabla configurable, en centavos). 🔎
- **BR-026** Redoblona: **fuera del MVP**.
- **BR-028** Sin tabla oficial de multiplicadores no se informa monto estimado (solo aciertos); con tabla, el premio es entero (centavos, redondeo hacia abajo).
- **BR-027** Verificación: dado turno + jurisdicción + fecha, se compara la jugada contra los 20 números del sorteo guardado.
