# BMS Custom de Topología Modular para Celdas de Ión-Litio

Proyecto Integrador — Ingeniería Electrónica
FCEFyN, Universidad Nacional de Córdoba
**Autor:** Joel Wayar | **Director:** Ing. Adrián Claudio Agüero

---

## Descripción

Diseño, implementación y evaluación de un Sistema de Gestión de Baterías (BMS) a medida de topología modular modificada para celdas de Ión-Litio 18650 (pack de hasta 10 celdas en serie). El sistema garantiza la operación dentro del Área de Operación Segura (SOA), monitorizando tensiones individuales, corriente y temperatura, ejecutando balanceo pasivo y estimando el estado de carga (SOC).

---

## Arquitectura

- **Control:** Microcontrolador familia PIC + CPLD (expansión de puertos I/O y lógica de balanceo)
- **Medición de celdas:** Multiplexores analógicos + amplificadores diferenciales + aislamiento galvánico → ADC externo de precisión
- **Balanceo:** Pasivo por derivación (~100 mA por celda) mediante Photo-MOSFETs independientes
- **Potencia:** Interruptores bidireccionales con MOSFETs canal N en antiserie (CH/DCH) + medición de corriente por sensor de efecto Hall (y/o shunt)
- **Comunicación:** Bus de datos maestro/esclavo + enlace UART → USB hacia aplicación de prueba en PC

---

## Estado del proyecto

**En curso** — Milestone actual: *M1 — SOA y documentación inicial* (ver [Planning.xlsx](docs/memoria/sat/Planning.xlsx) y [Wayar_SAT-V1.2.pdf](docs/memoria/sat/Wayar_SAT-V1.2.pdf))

**Planning interactiva (GitHub Pages):** https://jwayar.github.io/BMS-LiIon-PI/

---

## Estructura del repositorio

```
BMS-LiIon-PI/
│
├── README.md                  # Descripción general del proyecto
├── docs/
│   ├── planning.html          # Gantt interactivo con links a cada issue en GitHub
│   ├── investigacion/         # Notas técnicas y preguntas/respuestas de estudio
│   ├── bibliografia/          # Catálogo de referencias y PDFs externos (≤ 5 MB)
│   ├── memoria/               # SAT y capítulos de la memoria final
│   ├── datasheets/            # PDFs de componentes clave
│   └── imagenes/              # Diagramas, fotos del prototipo
│
├── hardware/
│   ├── esquematicos/          # Archivos KiCad o Eagle + PDFs exportados
│   ├── pcb/                   # Archivos de PCB
│   └── BOM.md                 # Lista de materiales con precios ARS
│
├── firmware/
│   ├── src/                   # Código fuente PIC (MPLAB)
│   ├── include/               # Headers
│   └── build/                 # Archivos compilados (.hex)
│
├── software-pc/               # App Python para monitoreo
│
└── pruebas/
    ├── resultados/            # CSVs y gráficos de ensayos
    └── protocolos/            # Procedimientos de prueba documentados
```

---

## Setup del proyecto

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/BMS-LiIon-PI.git
cd BMS-LiIon-PI
```

### 2. Crear estructura de archivos y carpetas

Ejecuta el script de creación de estructura (genera carpetas y archivos vacíos):

```bash
python scripts/create-files.py
```

**Este script crea:**
- 📁 Toda la jerarquía de directorios
- 📄 Archivos base vacíos (`main.c`, `bms_config.h`, `BOM.md`, etc.)

### 3. Configurar entorno virtual e instalar dependencias

```bash
# Crear entorno virtual
python -m venv venv

# Activar en Windows
venv\Scripts\activate

# Activar en Linux/Mac
source venv/bin/activate

# Instalar dependencias necesarias
pip install requests python-dotenv
```

### 4. Configurar GitHub token (para milestones e issues)

Crear un archivo `.env` en la raíz del proyecto:

```bash
# .env
GITHUB_TOKEN=github_pat_tu_token_aqui
GITHUB_OWNER=tu_usuario
GITHUB_REPO=BMS-LiIon-PI
```

> **Importante:** El `.env` debe estar incluido en `.gitignore`.

**Cómo obtener el token:**
1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generar un token con permisos: `repo` (todos) y `issues`

### 5. Crear Milestones e Issues en GitHub

Ejecutar el script de automatización:

```bash
python scripts/create-git-project.py
```

**Este script crea automáticamente:**
- 6 Milestones mensuales (`M1` a `M6`, alineados al Gantt del SAT)
- 6 Labels por etapa (`1-soa` a `6-documentacion`) + etiqueta `task`
- 42 Issues granulares prefijadas según la planificación (`1.1` a `6.2`)

### 6. Verificar en GitHub

Revisa que todo se haya creado correctamente:

```bash
https://github.com/tu-usuario/BMS-LiIon-PI/milestones
```

---

## Scripts disponibles

| Script | Ubicación | Función |
|--------|-----------|---------|
| `create-files.py` | `/scripts/` | Crea estructura de carpetas y archivos vacíos |
| `create-git-project.py` | `/scripts/` | Sincroniza labels, milestones e issues en GitHub según el Gantt del SAT |
| `build-planning.py` | `/scripts/` | Genera `docs/planning.html` con el Gantt interactivo conectado a GitHub Issues |

---

## Tecnologías utilizadas

- **Hardware:** OrCAD Academic / Altium Designer / KiCad, PIC (Microchip), CPLD (Altera), MUX analógicos, ADC externo aislado, Photo-MOSFETs, MOSFETs canal N, Sensor de efecto Hall
- **Firmware:** MPLAB (C) y herramientas HDL para CPLD
- **Software PC:** Python (`pyserial`, `matplotlib`)
- **Gestión:** GitHub (milestones, labels e issues alineados al Gantt)

---

## Cronograma (Milestones y Planning)

| Milestone | Ventana | Tareas de planning (`Planning.xlsx`) |
|-----------|---------|--------------------------------------|
| **M1 — SOA y documentación inicial** | Mes 1 (dic 2026 – ene 2027) | `1.1` Límites SOA y Topologías · inicio `6.1` Memoria y documentación inicial |
| **M2 — Diseño de hardware y simulación** | Mes 2 (ene – feb 2027) | `2.1` Cálculo y selección · `2.2` Esquemático · inicio `2.3` Simulación · cierre `6.1` |
| **M3 — Diseño de PCBs e inicio firmware** | Mes 3 (feb – mar 2027) | cierre `2.3` · `2.4` Diseño de los PCBs · inicio `3.1` PIC y `3.2` CPLD |
| **M4 — Firmware (PIC/CPLD) y comunicación** | Mes 4 (mar – abr 2027) | cierre `3.1` PIC y `3.2` CPLD · `3.3` Desarrollo de comunicación UART–PC |
| **M5 — Fabricación, ensamble e informe** | Mes 5 (abr – may 2027) | `4.1` Fabricación de PCBs y acopio · `4.2` Montaje y ensamble · inicio `6.2` Informe final |
| **M6 — Pruebas, ensayos y entrega final** | Mes 6 (may – jun 2027) | `5.1` Testeo eléctrico individual · `5.2` Ensayo Carga/Descarga · cierre `6.2` |

---

## Autor

**Joel Wayar**
Estudiante de Ingeniería Electrónica
FCEFyN, Universidad Nacional de Córdoba

**Director:** Ing. Adrián Claudio Agüero

---

## Licencia

Proyecto es de uso académico.
