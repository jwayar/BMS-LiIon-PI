# create-git-project.py
"""
Crea o sincroniza de forma idempotente los Labels, Milestones e Issues del
proyecto BMS-LiIon-PI en GitHub, alineados con docs/memoria/sat/Planning.xlsx
y Wayar_SAT-V1.2.

Se puede volver a ejecutar de forma segura:
- Labels: crea los faltantes y actualiza color/descripción de los existentes.
- Milestones: busca por título (o prefijo 'M1 —'..'M6 —') y actualiza en vez de duplicar.
- Issues: busca por título exacto; si ya existe actualiza cuerpo, milestone y labels
  (preservando su estado open/closed actual) en lugar de crear duplicados.
"""
import os
import sys
import requests
from datetime import datetime
from dotenv import load_dotenv

script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.join(script_dir, "..")

env_path = os.path.join(project_root, ".env")
load_dotenv(env_path)

# ================= CONFIGURACIÓN DESDE .env =================
TOKEN = os.getenv("GITHUB_TOKEN")
REPO_OWNER = os.getenv("GITHUB_OWNER")
REPO_NAME = os.getenv("GITHUB_REPO")

if not all([TOKEN, REPO_OWNER, REPO_NAME]):
    print("❌ Error: Faltan variables en .env")
    print("Asegúrate de tener GITHUB_TOKEN, GITHUB_OWNER y GITHUB_REPO")
    sys.exit(1)

HEADERS = {
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github+json",
}

BASE_URL = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}"

# ================= MILESTONES (M1 a M6 — Gantt SAT v1.2) =================
milestones_data = [
    (
        "M1 — SOA y documentación inicial",
        "Mes 1 (08/12/2026 – 08/01/2027) — Tareas 1.1 e inicio de 6.1 según Planning.xlsx (SAT v1.2).",
        datetime(2027, 1, 8, 23, 59, 59),
    ),
    (
        "M2 — Diseño de hardware y simulación",
        "Mes 2 (09/01/2027 – 08/02/2027) — Tareas 2.1, 2.2, inicio de 2.3 y cierre de 6.1.",
        datetime(2027, 2, 8, 23, 59, 59),
    ),
    (
        "M3 — Diseño de PCBs e inicio firmware",
        "Mes 3 (09/02/2027 – 08/03/2027) — Cierre de 2.3, tarea 2.4 e inicio de 3.1 y 3.2.",
        datetime(2027, 3, 8, 23, 59, 59),
    ),
    (
        "M4 — Firmware (PIC/CPLD) y comunicación",
        "Mes 4 (09/03/2027 – 08/04/2027) — Cierre de 3.1 y 3.2, y tarea 3.3 (comunicación UART–PC).",
        datetime(2027, 4, 8, 23, 59, 59),
    ),
    (
        "M5 — Fabricación, ensamble e informe",
        "Mes 5 (09/04/2027 – 08/05/2027) — Tareas 4.1, 4.2 e inicio de 6.2.",
        datetime(2027, 5, 8, 23, 59, 59),
    ),
    (
        "M6 — Pruebas, ensayos y entrega final",
        "Mes 6 (09/05/2027 – 08/06/2027) — Tareas 5.1, 5.2 y cierre de 6.2.",
        datetime(2027, 6, 8, 23, 59, 59),
    ),
]

# ================= LABELS POR ETAPA =================
labels_data = [
    ("task", "EDEDED", "Tarea del cronograma del Proyecto Integrador"),
    ("1-soa", "1D76DB", "Etapa 1: Límites SOA y Topologías"),
    ("2-hardware", "0E8A16", "Etapa 2: Cálculo, Esquemático, Simulación y PCBs"),
    ("3-firmware", "5319E7", "Etapa 3: Lógica PIC, CPLD y Comunicación UART-PC"),
    ("4-fabricacion", "D93F0B", "Etapa 4: Fabricación de PCBs, Acopio y Ensamble"),
    ("5-pruebas", "FBCA04", "Etapa 5: Testeo Eléctrico y Ensayos Carga/Descarga"),
    ("6-documentacion", "0075CA", "Etapa 6: SAT, Memoria e Informe Final"),
]

# ================= ISSUES GRANULARES (42 tareas: #1 a #42) =================
# Formato: (titulo, milestone_idx (1..6), etapa_label, gantt, tarea_planning, descripcion)
issues_data = [
    # --- #1 SAT (Etapa 6.1) ---
    (
        "Confirmar director y completar datos del SAT",
        1,
        "6-documentacion",
        "M1 – M2 S2",
        "6.1 — Memoria y documentación inicial",
        "Completar la Solicitud de Aprobación de Tema (SAT), confirmar director (Ing. Adrián Claudio Agüero) y obtener la aprobación formal de la cátedra.\n\n- Rama `1-sat` ya integrada en `main` (`Wayar_SAT-V1.2`, `Planning.xlsx`, `sat_figura1`).\n- Mantener abierta hasta confirmación de aprobación por parte de la cátedra.",
    ),
    # --- 1.1 Límites SOA y Topologías ---
    (
        "[1.1] Estudiar material del director y definir límites SOA (V, I, T)",
        1,
        "1-soa",
        "M1",
        "1.1 — Límites SOA y Topologías",
        "Analizar el material bibliográfico del director (*Aplicaciones de las Baterías Li-Ion* y *Baterías Li-Ion - Introducción*) y documentar el Área de Operación Segura (SOA): límites de tensión máxima/mínima por celda, corriente de carga/descarga y rango seguro de temperatura.",
    ),
    (
        "[1.1] Analizar topologías de BMS y definir arquitectura modular modificada",
        1,
        "1-soa",
        "M1",
        "1.1 — Límites SOA y Topologías",
        "Comparar topologías (centralizada, modular, maestro-esclavo, distribuida) y consolidar el diseño de la topología modular modificada: tarjeta única configurable como maestra o esclava según los componentes montados, comunicada por bus de datos.",
    ),
    (
        "[1.1] Definir especificaciones del pack (celdas 18650, serie y corrientes máx.)",
        1,
        "1-soa",
        "M1",
        "1.1 — Límites SOA y Topologías",
        "Definir características eléctricas del pack de ensayo: tipo y química de celdas 18650 (nuevas vs. recicladas), cantidad de celdas en serie (1–10S), tensión nominal y corrientes máximas de carga y descarga.",
    ),
    # --- 2.1 Cálculo y selección componentes ---
    (
        "[2.1] Seleccionar microcontrolador PIC, CPLD (expansión I/O) y ADC externo",
        2,
        "2-hardware",
        "M2 S1–S3",
        "2.1 — Cálculo y selección componentes",
        "Evaluar y seleccionar el microcontrolador de familia PIC, la CPLD de Altera (para expansión de puertos I/O y lógica de balanceo) y el ADC externo de precisión acorde a la resolución requerida para medir tensiones de celdas Li-ion.",
    ),
    (
        "[2.1] Seleccionar MUX analógicos, amplificadores diferenciales y aislamiento galvánico",
        2,
        "2-hardware",
        "M2 S1–S3",
        "2.1 — Cálculo y selección componentes",
        "Calcular y seleccionar los multiplexores analógicos de alta tensión/baja resistencia, la etapa diferencial de acondicionamiento de señal y los componentes de aislamiento galvánico hacia el ADC externo.",
    ),
    (
        "[2.1] Calcular y seleccionar circuito de balanceo pasivo (~100 mA con Photo-MOSFETs)",
        2,
        "2-hardware",
        "M2 S1–S3",
        "2.1 — Cálculo y selección componentes",
        "Dimensionar la derivación pasiva de corriente (~100 mA por celda): selección de Photo-MOSFETs independientes en paralelo con cada celda, cálculo de resistencias de disipación y verificación térmica.",
    ),
    (
        "[2.1] Seleccionar MOSFETs canal N en antiserie (CH/DCH) y sensor de corriente Hall/shunt",
        2,
        "2-hardware",
        "M2 S1–S3",
        "2.1 — Cálculo y selección componentes",
        "Dimensionar los interruptores bidireccionales de potencia con MOSFETs canal N en antiserie (corte de carga/descarga) junto con su driver, y seleccionar la sonda/sensor de efecto Hall (y resistencia shunt si aplica) para medir corrientes de carga y descarga.",
    ),
    (
        "[2.1] Seleccionar sensores de temperatura y arquitectura de alimentación del módulo",
        2,
        "2-hardware",
        "M2 S1–S3",
        "2.1 — Cálculo y selección componentes",
        "Definir sensores de temperatura de celdas y su ubicación, así como la etapa de alimentación regulada y aislada para la tarjeta de control (PIC, CPLD, ADC y periféricos).",
    ),
    (
        "[2.1] Relevar disponibilidad y precios de componentes y armar BOM preliminar",
        2,
        "2-hardware",
        "M2 S1–S3",
        "2.1 — Cálculo y selección componentes",
        "Relevar disponibilidad y costos (Córdoba, proveedores nacionales/internacionales) y documentar la lista de materiales preliminar en `hardware/BOM.md` manteniendo coherencia con el presupuesto estimado del SAT.",
    ),
    # --- 2.2 Esquemático (Control/Potencia) ---
    (
        "[2.2] Diseñar esquemático de medición diferencial multiplexada, acondicionamiento y aislamiento",
        2,
        "2-hardware",
        "M2 S2–S4",
        "2.2 — Esquemático (Control/Potencia)",
        "Dibujar el bloque esquemático completo de sensado de celdas: red de multiplexación analógica, amplificador diferencial, acondicionamiento de señal y barrera de aislamiento galvánico hasta el ADC externo.",
    ),
    (
        "[2.2] Diseñar esquemático de tarjeta de control (PIC, CPLD, ADC, balanceo y alimentación)",
        2,
        "2-hardware",
        "M2 S2–S4",
        "2.2 — Esquemático (Control/Potencia)",
        "Completar el esquemático de la tarjeta de control (configurable como maestra o esclava): PIC, CPLD, ADC, etapa de balanceo con Photo-MOSFETs, entradas/salidas digitales, interfaz de comunicación, display/telemetría y fuentes.",
    ),
    (
        "[2.2] Diseñar esquemático de tarjeta de potencia (MOSFETs en antiserie, drivers y sensado I)",
        2,
        "2-hardware",
        "M2 S2–S4",
        "2.2 — Esquemático (Control/Potencia)",
        "Dibujar el esquemático de la tarjeta de potencia: etapa de corte bidireccional con MOSFETs canal N en antiserie, circuitos de disparo/protección, medición de corriente por efecto Hall/shunt y conectores de potencia.",
    ),
    # --- 2.3 Simulación de circuitos ---
    (
        "[2.3] Simular medición diferencial, acondicionamiento de señal y aislamiento galvánico",
        2,
        "2-hardware",
        "M2 S4 – M3 S1",
        "2.3 — Simulación de circuitos",
        "Simular el circuito de lectura de tensiones de celdas (linealidad, rechazo en modo común, error de offset/ganancia y respuesta frente a conmutación del MUX) y validar rangos de entrada al ADC.",
    ),
    (
        "[2.3] Simular circuito de balanceo pasivo (~100 mA) y conmutación de potencia",
        3,
        "2-hardware",
        "M2 S4 – M3 S1",
        "2.3 — Simulación de circuitos",
        "Simular el lazo de balanceo pasivo con Photo-MOSFETs (corriente de derivación y disipación) y la conmutación de los MOSFETs en antiserie ante cargas nominales y eventos de corte por fallo.",
    ),
    # --- 2.4 Diseño de los PCBs ---
    (
        "[2.4] Diseñar layout PCB de tarjeta de control (modular maestro/esclavo)",
        3,
        "2-hardware",
        "M3 S1–S3",
        "2.4 — Diseño de los PCBs",
        "Realizar el ruteo y ubicación de componentes de la PCB de control respetando separación analógica/digital, planos de masa, barrera de aislamiento y opciones de montaje maestro/esclavo.",
    ),
    (
        "[2.4] Diseñar layout PCB de tarjeta de potencia (pistas de alta corriente y aislación)",
        3,
        "2-hardware",
        "M3 S1–S3",
        "2.4 — Diseño de los PCBs",
        "Diseñar la PCB de potencia dimensionando ancho de pistas/polígonos de cobre para la corriente máxima, disipación térmica de MOSFETs y distancias de seguridad respecto a la etapa de control.",
    ),
    (
        "[2.4] Verificar DRC, footprints, distancias de aislación y generar Gerbers / BOM final",
        3,
        "2-hardware",
        "M3 S1–S3",
        "2.4 — Diseño de los PCBs",
        "Ejecutar chequeos DRC/ERC, verificar footprints contra datasheets físicos, exportar archivos Gerber y taladrado, y congelar la BOM final lista para compra.",
    ),
    # --- 3.1 Lógica y programación PIC ---
    (
        "[3.1] Configurar proyecto MPLAB y máquina de estados del BMS en PIC",
        3,
        "3-firmware",
        "M3 S1–S2 y M4 S1–S2",
        "3.1 — Lógica y programación PIC",
        "Crear la estructura del proyecto en MPLAB e implementar la máquina de estados principal definida en el SAT: `apagado`, `inicialización`, `espera`, `carga`, `descarga` y `fallo`.",
    ),
    (
        "[3.1] Implementar lectura de tensiones (MUX + ADC externo), corriente (Hall) y temperatura",
        3,
        "3-firmware",
        "M3 S1–S2 y M4 S1–S2",
        "3.1 — Lógica y programación PIC",
        "Desarrollar los drivers y rutinas de adquisición periódica de las tensiones individuales de celdas, medición de corriente desde el sensor de efecto Hall y lectura de sensores de temperatura.",
    ),
    (
        "[3.1] Implementar protecciones SOA (OVP, UVP, OCP, OTP) y disparo de corte de seguridad",
        4,
        "3-firmware",
        "M3 S1–S2 y M4 S1–S2",
        "3.1 — Lógica y programación PIC",
        "Implementar la supervisión continua contra los límites SOA definidos (sobretensión, subtensión, sobrecorriente y sobretemperatura) con histéresis, temporización de fallo y actuación del corte bidireccional.",
    ),
    (
        "[3.1] Implementar algoritmo de balanceo pasivo y estimación de estado de carga (SOC)",
        4,
        "3-firmware",
        "M3 S1–S2 y M4 S1–S2",
        "3.1 — Lógica y programación PIC",
        "Programar la estrategia de ecualización pasiva de celdas (activación coordinada con la CPLD sin perturbar las mediciones) y el algoritmo de estimación del estado de carga (SOC).",
    ),
    # --- 3.2 Lógica y programación CPLD ---
    (
        "[3.2] Definir asignación de pines e interfaz de control PIC ↔ CPLD",
        3,
        "3-firmware",
        "M3 S1 y M4 S1–S2",
        "3.2 — Lógica y programación CPLD",
        "Especificar el pinout de la CPLD de Altera, las señales de control/dirección intercambiadas con el PIC y las tablas de verdad para conmutación de MUX y canales de balanceo.",
    ),
    (
        "[3.2] Implementar y simular lógica de expansión de I/O y control de balanceo/MUX en CPLD",
        4,
        "3-firmware",
        "M3 S1 y M4 S1–S2",
        "3.2 — Lógica y programación CPLD",
        "Describir en HDL (VHDL/Verilog) la lógica digital de expansión de I/O, control de Photo-MOSFETs de balanceo y enclavamientos de seguridad; validar mediante simulación funcional y temporal.",
    ),
    # --- 3.3 Desarrollo de comunicación UART - PC ---
    (
        "[3.3] Definir protocolo de tramas y bus de datos (maestro/esclavo y UART → USB)",
        4,
        "3-firmware",
        "M4 S2–S4",
        "3.3 — Desarrollo de comunicación UART - PC",
        "Definir el formato de paquetes (cabecera, datos de tensiones/corriente/temperatura/SOC/estado/alarmas, checksum) tanto para el bus maestro-esclavo como para la telemetría UART hacia PC.",
    ),
    (
        "[3.3] Implementar comunicación UART en el PIC (telemetría y recepción de comandos)",
        4,
        "3-firmware",
        "M4 S2–S4",
        "3.3 — Desarrollo de comunicación UART - PC",
        "Programar el periférico UART del PIC para transmitir telemetría periódica a la PC y recibir comandos de prueba/configuración de forma no bloqueante.",
    ),
    (
        "[3.3] Desarrollar aplicación de prueba en PC (USB/UART y visualización de V, I, T y SOC)",
        4,
        "3-firmware",
        "M4 S2–S4",
        "3.3 — Desarrollo de comunicación UART - PC",
        "Implementar en `software-pc/` la aplicación de monitoreo y prueba comunicada vía USB/UART: recepción de tramas, gráficos en tiempo real de tensiones por celda, visualización de corriente, temperatura, SOC, estado del balanceo y registro en CSV.",
    ),
    # --- 4.1 Fabricación de PCBs y acopio ---
    (
        "[4.1] Encargar fabricación de PCBs (control y potencia) y controlar recepción",
        5,
        "4-fabricacion",
        "M5 S1–S2",
        "4.1 — Fabricación de PCBs y acopio",
        "Enviar archivos Gerber al fabricante elegido, hacer seguimiento del pedido e inspeccionar visual y eléctricamente las placas recibidas antes del montaje.",
    ),
    (
        "[4.1] Comprar componentes según BOM final y verificar stock/encapsulados",
        5,
        "4-fabricacion",
        "M5 S1–S2",
        "4.1 — Fabricación de PCBs y acopio",
        "Realizar la compra completa de componentes electrónicos, conectores, celdas 18650 e insumos según `hardware/BOM.md`, verificando encapsulados y valores al recibirlos.",
    ),
    # --- 4.2 Montaje y ensamble ---
    (
        "[4.2] Soldar tarjetas de control y potencia y verificar continuidad/aislación",
        5,
        "4-fabricacion",
        "M5 S3–S4",
        "4.2 — Montaje y ensamble",
        "Ejecutar el montaje y soldadura de ambas PCBs por etapas, comprobando ausencia de cortocircuitos, continuidad en pistas clave y correcta aislación galvánica.",
    ),
    (
        "[4.2] Ensamblar prototipo con pack de celdas Li-ion, sensores y cableado de potencia",
        5,
        "4-fabricacion",
        "M5 S3–S4",
        "4.2 — Montaje y ensamble",
        "Integrar mecánicamente y cablear las tarjetas de control y potencia con el pack de celdas 18650, sensores de temperatura, sensor Hall, interruptores de encendido/carga y conectores de ensayo.",
    ),
    # --- 5.1 Testeo eléctrico individual ---
    (
        "[5.1] Verificar alimentación, relojes y programación básica de PIC y CPLD en placa",
        6,
        "5-pruebas",
        "M6 S1–S2",
        "5.1 — Testeo eléctrico individual",
        "Encender el prototipo con fuente limitada en corriente, verificar tensiones reguladas/aisladas, osciladores y grabación/arranque básico del PIC y la CPLD.",
    ),
    (
        "[5.1] Calibrar y validar medición de tensiones por celda, corriente (Hall) y temperatura",
        6,
        "5-pruebas",
        "M6 S1–S2",
        "5.1 — Testeo eléctrico individual",
        "Contrastando con instrumental de laboratorio/multímetro, calibrar offset y ganancia de la cadena de sensado (MUX + diferencial + ADC), sensor de corriente Hall y sensores térmicos, documentando errores en `pruebas/`.",
    ),
    (
        "[5.1] Probar balanceo pasivo (~100 mA), corte de potencia y comunicación UART–PC",
        6,
        "5-pruebas",
        "M6 S1–S2",
        "5.1 — Testeo eléctrico individual",
        "Verificar en banco el encendido individual de cada canal de balanceo (~100 mA y temperatura de resistencias), la conmutación bidireccional de los MOSFETs de potencia y la telemetría estable con la app de PC.",
    ),
    # --- 5.2 Ensayo Carga/Descarga ---
    (
        "[5.2] Ensayo de carga completa del pack y registro de tensiones y balanceo",
        6,
        "5-pruebas",
        "M6 S1–S3",
        "5.2 — Ensayo Carga/Descarga",
        "Ejecutar ciclos de carga controlados del pack de celdas Li-ion registrando la evolución temporal de tensiones por celda, corriente, temperatura y convergencia del balanceo pasivo (`pruebas/resultados/`).",
    ),
    (
        "[5.2] Ensayo de descarga completa del pack y validación de estimación SOC",
        6,
        "5-pruebas",
        "M6 S1–S3",
        "5.2 — Ensayo Carga/Descarga",
        "Realizar ensayos de descarga controlada sobre carga conocida, registrar curvas de tensión/corriente y evaluar la precisión de la estimación del estado de carga (SOC).",
    ),
    (
        "[5.2] Verificar actuación de protecciones SOA ante fallos y procesar resultados",
        6,
        "5-pruebas",
        "M6 S1–S3",
        "5.2 — Ensayo Carga/Descarga",
        "Inducir de forma controlada condiciones de OVP, UVP, OCP y OTP para validar los tiempos de respuesta y el paso a estado de fallo con corte seguro; generar gráficos y tablas finales de ensayos.",
    ),
    # --- 6.1 Memoria y documentación inicial ---
    (
        "[6.1] Redactar capítulo 1: introducción, problemática SOA y estado del arte",
        1,
        "6-documentacion",
        "M1 – M2 S2",
        "6.1 — Memoria y documentación inicial",
        "Redactar en `docs/memoria/` el capítulo inicial de la memoria: motivación, química Li-ion, problemática de seguridad y SOA, revisión de soluciones comerciales vs. custom y topologías de BMS.",
    ),
    (
        "[6.1] Redactar capítulo 2: especificaciones y arquitectura modular del BMS",
        2,
        "6-documentacion",
        "M1 – M2 S2",
        "6.1 — Memoria y documentación inicial",
        "Documentar los requerimientos eléctricos/funcionales del proyecto, el diagrama de bloques general y la arquitectura modular modificada (tarjeta de control, balanceo y tarjeta de potencia).",
    ),
    # --- 6.2 Ajustes del informe final ---
    (
        "[6.2] Redactar capítulos 3 y 4: hardware, simulaciones, PCBs y firmware (PIC/CPLD)",
        5,
        "6-documentacion",
        "M5 S1 – M6 S4",
        "6.2 — Ajustes del informe final",
        "Documentar todos los cálculos, selección de componentes, esquemáticos, resultados de simulación, diseño de PCBs, máquina de estados del PIC, lógica de la CPLD y protocolo de comunicación UART–PC.",
    ),
    (
        "[6.2] Redactar capítulo 5 y conclusiones: resultados de ensayos y trabajo futuro",
        6,
        "6-documentacion",
        "M5 S1 – M6 S4",
        "6.2 — Ajustes del informe final",
        "Incorporar protocolos de prueba, curvas de carga/descarga, desempeño del balanceo y protecciones, análisis crítico de resultados, conclusiones finales y posibles mejoras futuras.",
    ),
    (
        "[6.2] Revisión final del informe con el director, presentación de defensa y publicación",
        6,
        "6-documentacion",
        "M5 S1 – M6 S4",
        "6.2 — Ajustes del informe final",
        "Aplicar correcciones del director al informe final, preparar la presentación para la defensa del Proyecto Integrador y dejar el repositorio limpio y listo para publicación.",
    ),
]


# ================= FUNCIONES IDEMPOTENTES =================
def obtener_todos(endpoint, params=None):
    """Obtiene todas las páginas de un endpoint paginado de GitHub."""
    resultados = []
    page = 1
    while True:
        query = {"per_page": 100, "page": page}
        if params:
            query.update(params)
        resp = requests.get(f"{BASE_URL}/{endpoint}", headers=HEADERS, params=query)
        resp.raise_for_status()
        lote = resp.json()
        if not lote:
            break
        resultados.extend(lote)
        if len(lote) < 100:
            break
        page += 1
    return resultados


def crear_o_actualizar_label(nombre, color, descripcion):
    data = {"name": nombre, "color": color, "description": descripcion}
    resp = requests.post(f"{BASE_URL}/labels", headers=HEADERS, json=data)
    if resp.status_code == 201:
        print(f"  ✅ Label creado: {nombre}")
    elif resp.status_code == 422:
        upd = requests.patch(f"{BASE_URL}/labels/{nombre}", headers=HEADERS, json=data)
        if upd.status_code == 200:
            print(f"  🔄 Label actualizado: {nombre}")
        else:
            print(f"  ❌ Error actualizando label {nombre}: {upd.status_code}")
    else:
        print(f"  ❌ Error creando label {nombre}: {resp.status_code}")


def crear_o_actualizar_milestone(existentes, idx, titulo, descripcion, fecha_entrega):
    prefijo = f"M{idx} "
    existente = next(
        (m for m in existentes if m["title"] == titulo or m["title"].startswith(prefijo)),
        None,
    )
    data = {
        "title": titulo,
        "description": descripcion,
        "due_on": fecha_entrega.isoformat() + "Z",
    }
    if existente:
        num = existente["number"]
        resp = requests.patch(f"{BASE_URL}/milestones/{num}", headers=HEADERS, json=data)
        if resp.status_code == 200:
            print(f"  🔄 Milestone #{num} actualizado: {titulo}")
            return num
        print(f"  ❌ Error actualizando milestone #{num}: {resp.status_code} {resp.text}")
        return num

    data["state"] = "open"
    resp = requests.post(f"{BASE_URL}/milestones", headers=HEADERS, json=data)
    if resp.status_code == 201:
        num = resp.json()["number"]
        print(f"  ✅ Milestone #{num} creado: {titulo}")
        return num
    print(f"  ❌ Error creando milestone {titulo}: {resp.status_code} {resp.text}")
    return None


def crear_o_actualizar_issue(existentes_por_titulo, titulo, milestone_numero, etapa_label, gantt, tarea_planning, descripcion):
    body = (
        f"**Tarea de planning:** {tarea_planning}\n"
        f"**Gantt:** {gantt}\n\n"
        f"{descripcion}"
    )
    labels = ["task", etapa_label]
    existente = existentes_por_titulo.get(titulo)

    if existente:
        num = existente["number"]
        # Se preserva el estado actual (open/closed) para no reabrir tareas ya completadas
        data = {
            "title": titulo,
            "body": body,
            "milestone": milestone_numero,
            "labels": labels,
        }
        resp = requests.patch(f"{BASE_URL}/issues/{num}", headers=HEADERS, json=data)
        if resp.status_code == 200:
            print(f"  🔄 Issue #{num} actualizada ({existente['state']}): {titulo[:60]}")
            return True
        print(f"  ❌ Error actualizando issue #{num} ({resp.status_code}): {titulo}")
        return False

    data = {
        "title": titulo,
        "body": body,
        "milestone": milestone_numero,
        "labels": labels,
    }
    resp = requests.post(f"{BASE_URL}/issues", headers=HEADERS, json=data)
    if resp.status_code == 201:
        num = resp.json()["number"]
        print(f"  ✅ Issue #{num} creada: {titulo[:60]}")
        return True
    print(f"  ❌ Error creando issue ({resp.status_code}): {titulo}")
    return False


# ================= EJECUCIÓN PRINCIPAL =================
def main():
    print(f"🚀 Sincronizando Labels, Milestones e Issues en {REPO_OWNER}/{REPO_NAME}...\n")

    print("🏷️  Labels:")
    for nombre, color, desc in labels_data:
        crear_o_actualizar_label(nombre, color, desc)

    print("\n📅 Milestones:")
    milestones_existentes = obtener_todos("milestones", {"state": "all"})
    milestone_numeros = {}
    for idx, (titulo, desc, fecha_entrega) in enumerate(milestones_data, start=1):
        numero = crear_o_actualizar_milestone(
            milestones_existentes, idx, titulo, desc, fecha_entrega
        )
        if numero:
            milestone_numeros[idx] = numero

    print(f"\n📋 Issues ({len(issues_data)} tareas):")
    todas_las_issues = [
        i for i in obtener_todos("issues", {"state": "all"}) if "pull_request" not in i
    ]
    # Prioriza issues abiertas sobre cerradas si existiera algún título repetido
    existentes_por_titulo = {}
    for iss in sorted(todas_las_issues, key=lambda x: (x["state"] != "open", x["number"])):
        existentes_por_titulo.setdefault(iss["title"], iss)

    for titulo, m_idx, etapa_label, gantt, tarea_planning, desc in issues_data:
        m_num = milestone_numeros.get(m_idx)
        crear_o_actualizar_issue(
            existentes_por_titulo, titulo, m_num, etapa_label, gantt, tarea_planning, desc
        )

    print("\n" + "=" * 55)
    print("🎉 ¡SINCRONIZACIÓN COMPLETADA!")
    print(f"📌 Revisa tu repositorio: https://github.com/{REPO_OWNER}/{REPO_NAME}/milestones")
    print("=" * 55)


if __name__ == "__main__":
    main()
