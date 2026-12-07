---
name: handoff-pm
description: Cierra la sesión actualizando solo docs/HANDOFF.md y docs/TODO.md y entrega el resumen al PM en 3 puntos (qué se hizo, cómo probarlo, qué puede fallar). Usar al terminar cada sesión de trabajo.
---

# handoff-pm — cierre de sesión

Objetivo: dejar el estado y el próximo paso escritos en el repo, gastando poco contexto.

## Pasos
1. **No leer archivos completos.** Del `HANDOFF.md` leer solo el bloque «PUNTO DE TRASPASO»; del `TODO.md`, la fase activa (usar Grep o lectura parcial).
2. **Actualizar `docs/HANDOFF.md`:**
   - Reescribir el bloque «PUNTO DE TRASPASO»: fecha, estado, decisiones pendientes del PM, advertencias ⚠, próximo paso concreto.
   - Agregar al historial (al final, nunca editando entradas viejas) una entrada de 2–4 líneas de la sesión.
3. **Actualizar `docs/TODO.md`:** marcar `[x]` lo terminado y agregar ítems nuevos en la fase que corresponda. No borrar ítems hechos.
4. **No tocar ningún otro archivo** (si surgió una decisión de arquitectura, avisar al PM para registrar un ADR en otra tarea).
5. **Verificar** que no se escribieron secretos, datos personales ni rutas privadas en los docs (el repo es público).
6. **No hacer commit ni push** salvo que el PM lo pida.

## Resumen final al PM (siempre 3 puntos, español rioplatense simple, sin jerga)
1. **Qué se hizo:** resultado en pocas líneas, conclusión primero.
2. **Cómo probarlo:** pasos concretos y copiables que pueda seguir.
3. **Qué puede fallar:** riesgos, cosas sin probar o pendientes, con la salida real si algo falló.

Cerrar con el próximo paso y, si corresponde, la decisión que le toca al PM.
