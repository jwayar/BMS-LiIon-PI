# Documentación SAT y Cronograma

## Regla de versionado

Los documentos del SAT en esta carpeta siguen el esquema **`Vy.z`** antes de la revisión de la cátedra y **`Vrev-x.y.z`** a partir de la primera revisión de la cátedra:

| Componente | Cuándo se incrementa | Ejemplo |
|------------|----------------------|---------|
| `z` | En cada cambio propio del autor | `Wayar_SAT-V1.2` → `Wayar_SAT-V1.3` |
| `y` | En cada revisión del codirector / director (reinicia `z` a `0`) | `Wayar_SAT-V1.2` → `Wayar_SAT-V2.0` |
| `rev-x` | En cada revisión formal de la cátedra (`r` = revisada; reinicia `y` y `z` a `0`) | `Wayar_SAT-Vrev-1.0.0` → `Wayar_SAT-Vrev-2.0.0` |

- Mantener siempre el par `.docx` y `.pdf` con el mismo nombre de versión.
- Versión vigente actual: **`V1.2`** (`Wayar_SAT-V1.2.docx` / `Wayar_SAT-V1.2.pdf`).

---

## Sincronización con Google Drive

La edición se realiza en Google Docs / Google Sheets desde la carpeta compartida del Proyecto Integrador (en modo lectura):

- **Carpeta Drive del PI:** `1mX8gSeTQVnHGIZKC2BCbzNo5IP_uauzk` ([abrir en Drive](https://drive.google.com/drive/folders/1mX8gSeTQVnHGIZKC2BCbzNo5IP_uauzk))
- **SAT (Google Doc nativo):** `1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0`
- **Planning (Google Sheet nativo):** `1xf5rbMZhGM9UFdj8Oc2D5JRoU1tApbPxgulEOvpcnDk`

### Comandos de exportación (`gdrive` CLI)

```bash
# Exportar SAT (DOCX y PDF) — reemplazar <VERSION> por Vy.z o Vrev-x.y.z
gdrive readonly export 1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0 docs/memoria/sat/Wayar_SAT-<VERSION>.docx --format docx
gdrive readonly export 1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0 docs/memoria/sat/Wayar_SAT-<VERSION>.pdf --format pdf

# Exportar Planning (XLSX)
gdrive readonly export 1xf5rbMZhGM9UFdj8Oc2D5JRoU1tApbPxgulEOvpcnDk docs/memoria/sat/Planning.xlsx --format xlsx
```

> Esta convención también está configurada como regla automática para el agente en [AGENTS.md](../../../AGENTS.md).
