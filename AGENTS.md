---
description: Reglas del proyecto BMS-LiIon-PI — versionado de documentos (SAT/memoria) y sincronización desde Google Drive.
---

# Reglas del proyecto BMS-LiIon-PI

## 1. Versionado de documentos formales (`SAT` y memoria)

Los archivos del SAT en `docs/memoria/sat/` siguen el esquema de versionado **`Vy.z`** hasta la revisión de la cátedra, y luego **`Vrev-x.y.z`**:

### Etapa previa a revisión de cátedra: `Vy.z`
- Ejemplo actual: `Wayar_SAT-V1.2.docx` y `Wayar_SAT-V1.2.pdf`.
- **`y`**: incrementar en cada **revisión del codirector / director** (al incrementar `y`, reiniciar `z` a `0`, ej.: `V1.2` → `V2.0`).
- **`z`**: incrementar en cada **cambio propio del autor** (ej.: `V1.2` → `V1.3`).

### Etapa con revisión de cátedra: `Vrev-x.y.z`
- **`rev-x`** (`r` = *revisada por la cátedra*): se agrega al recibir la primera revisión de la cátedra (`Vrev-1.0.0`) y `x` se incrementa en cada nueva revisión de la cátedra (reiniciando `y` y `z` a `0`).
- **`y`**: se incrementa en cada **revisión del codirector / director** dentro de esa iteración (reiniciando `z` a `0`).
- **`z`**: se incrementa en cada **cambio propio del autor**.

### Comportamiento obligatorio al sincronizar
1. Antes de guardar una nueva exportación del SAT en `docs/memoria/sat/`, confirmar con el usuario qué dígito corresponde incrementar (`z`, `y`, o `rev-x`) o si se sobrescribe la versión actual.
2. Mantener siempre sincronizados ambos formatos (`.docx` y `.pdf`) con el mismo identificador de versión.
3. Si cambia el nombre de la versión vigente del SAT, actualizar también la referencia en `README.md`.

---

## 2. Sincronización desde Google Drive (solo lectura)

La carpeta compartida del Proyecto Integrador en Google Drive está vinculada en modo lectura con la cuenta conectada al plugin `gdrive`:

- **Carpeta del PI:** `1mX8gSeTQVnHGIZKC2BCbzNo5IP_uauzk`
- **SAT (Google Doc nativo):** `1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0` (`Wayar_SAT-V1.1`)
- **Planning (Google Sheet nativo):** `1xf5rbMZhGM9UFdj8Oc2D5JRoU1tApbPxgulEOvpcnDk` (`Planning`)

Cuando el usuario pida sincronizar el SAT o el Planning desde Drive:
1. Usar `gdrive readonly export` (nunca `mutate`, la carpeta es solo lectura):
   - SAT `.docx`: `gdrive readonly export 1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0 <destino>.docx --format docx`
   - SAT `.pdf`: `gdrive readonly export 1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0 <destino>.pdf --format pdf`
   - Planning `.xlsx`: `gdrive readonly export 1xf5rbMZhGM9UFdj8Oc2D5JRoU1tApbPxgulEOvpcnDk <destino>/Planning.xlsx --format xlsx`
2. Si `gdrive` corre en sandbox y el repo está fuera del workspace, exportar primero a un directorio temporal permitido y luego copiar a `docs/memoria/sat/`.
3. Aplicar la regla de versionado de la sección 1 antes de hacer `git commit` y `git push`.

---

## 3. Bibliografía e investigación

- **Notas de estudio / preguntas y respuestas:** guardar en `docs/investigacion/` (prefijo numérico `NN-tema.md`, enlazadas a sus issues y registradas en `docs/investigacion/README.md`).
- **Referencias en PDF (`docs/bibliografia/`):**
  - PDFs abiertos de **≤ 5 MB** (criterio práctico `< 4–5 MB`): guardar en `docs/bibliografia/externas/` y catalogar en `docs/bibliografia/README.md`.
  - PDFs **> 5 MB** o con copyright/privados: subir a Google Drive en `Bibliografias encontradas` (`1nsRDjMNblYPKTNdag0sagnw-EdR8EQ5R`) o `Bibliografia del Director` (`1apP0E4ghH-myuPienlSyI0VoLsd_XWTi`) y agregar solo la referencia y enlace en `docs/bibliografia/README.md`.
- **Tablero HTML (`docs/planning.html`):** regenerar con `python scripts/build-planning.py` cuando cambie el estado de las issues en GitHub.
