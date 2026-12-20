---
name: sync-sat
description: >-
  Synchronizes the SAT document (.docx and .pdf) and Planning.xlsx from the
  shared Google Drive folder into docs/memoria/sat/ following the project's
  Vy.z / Vrev-x.y.z versioning rule. Use when the user invokes /sync-sat or
  asks to sync, export, or update the SAT or Planning from Google Drive.
---

# Sync SAT from Google Drive

Exporta la versión vigente del SAT (en formato `.docx` y `.pdf`) y del cronograma (`Planning.xlsx`) desde la carpeta compartida de Google Drive hacia `docs/memoria/sat/`, aplicando la regla de versionado del proyecto.

## Drive IDs (solo lectura)

- **Carpeta del PI:** `1mX8gSeTQVnHGIZKC2BCbzNo5IP_uauzk`
- **SAT (Google Doc nativo):** `1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0`
- **Planning (Google Sheet nativo):** `1xf5rbMZhGM9UFdj8Oc2D5JRoU1tApbPxgulEOvpcnDk`

## Procedimiento

1. **Detectar versión actual y definir versión destino**
   - Inspeccionar `docs/memoria/sat/` para identificar la versión actual (`Wayar_SAT-<VERSION>.pdf`).
   - Si el usuario no indicó el tipo de cambio en su mensaje, preguntar qué corresponde aplicar según la regla de [AGENTS.md](../../../AGENTS.md):
     - **Sobrescribir** la versión actual (sin incrementar).
     - **Cambio propio (`z` + 1):** `Vy.z` → `Vy.(z+1)` (o `Vrev-x.y.(z+1)`).
     - **Revisión del codirector/director (`y` + 1, `z` = 0):** `Vy.z` → `V(y+1).0` (o `Vrev-x.(y+1).0`).
     - **Revisión de la cátedra (`rev-x`):** pasar a `Vrev-1.0.0` (o incrementar `x` reiniciando `y` y `z` a `0`).
   - Si cambia el número de versión, confirmar si se reemplazan (eliminan) los archivos de la versión anterior o si se conservan.

2. **Verificar cambios en Drive (opcional / rápido)**
   - Consultar `gdrive readonly info 1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0 --json` y `gdrive readonly info 1xf5rbMZhGM9UFdj8Oc2D5JRoU1tApbPxgulEOvpcnDk --json` para mostrar `modifiedTime` al usuario si hace falta.
   - Nunca usar comandos `gdrive mutate`: la carpeta compartida es solo lectura.

3. **Exportar desde Google Drive**
   - Ejecutar en sandbox (donde `gdrive` tiene acceso a OAuth):
     ```powershell
     gdrive readonly export 1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0 "<TMP>\Wayar_SAT-<VERSION>.docx" --format docx
     gdrive readonly export 1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0 "<TMP>\Wayar_SAT-<VERSION>.pdf" --format pdf
     gdrive readonly export 1xf5rbMZhGM9UFdj8Oc2D5JRoU1tApbPxgulEOvpcnDk "<TMP>\Planning.xlsx" --format xlsx
     ```
   - Si el repositorio es el workspace activo, exportar directo a `docs/memoria/sat/`. Si está fuera del sandbox, exportar al directorio `scratch/` y luego copiar a `docs/memoria/sat/`.

4. **Validar archivos exportados**
   - Verificar que `Wayar_SAT-<VERSION>.docx`, `Wayar_SAT-<VERSION>.pdf` y `Planning.xlsx` existan en `docs/memoria/sat/` con tamaño > 0 bytes y que el `.docx` y el `.pdf` compartan exactamente el mismo identificador `<VERSION>`.

5. **Actualizar referencias si cambió la versión**
   - Si `<VERSION>` cambió, actualizar el enlace en `README.md` y la versión vigente indicada en `docs/memoria/sat/README.md`.

6. **Git**
   - Revisar `git status -sb` y la rama actual.
   - Si el usuario pidió subir los cambios (o al confirmar), hacer `git add`, `git commit` con mensaje descriptivo (ej. `1-sat: Sincronizo SAT <VERSION> y Planning desde Drive`) y `git push` a la rama activa.
