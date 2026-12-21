# Radiografía del BMS: Diagnóstico, Salud y Ciclo de Vida de Baterías de Litio (Caso E05 Evo y Estándar Automotriz)

- **Issues relacionadas:** [#2](https://github.com/jwayar/BMS-LiIon-PI/issues/2) (`[1.1]` Límites SOA), [#3](https://github.com/jwayar/BMS-LiIon-PI/issues/3) (`[1.1]` Topologías BMS), [#38](https://github.com/jwayar/BMS-LiIon-PI/issues/38) (`[6.1]` Capítulo 1: estado del arte)
- **Fuente de referencia:** TFG *E05 Evo* (UPMRacing, 2024) — ver [docs/bibliografia/README.md](../bibliografia/README.md)
- **Nota de contraste para nuestro PI:** el *E05 Evo* utiliza celdas **LiFePO4** (`2.50 V – 3.65 V`, curva OCV plana), mientras que nuestro pack de ensayo utiliza celdas **Li-ion 18650** (típicamente NMC/LCO, rango SOA aproximado `2.7–3.0 V` a `4.20 V`).

> **Propósito del documento:** Guía técnica estructurada para análisis e integración en Trabajo Final de Grado (TFG). Combina la arquitectura específica del monoplaza **E05 Evo (UPMRacing, 2024)** documentada en el PDF de referencia con los fundamentos de la industria para sistemas de gestión de baterías (BMS) en vehículos eléctricos.

---

## 1. ¿Cómo se determina el SoC (State of Charge) y con qué sensores?

El **SoC (Estado de Carga)** representa el porcentaje de energía disponible respecto a la capacidad total actual de la batería (0% = descargada, 100% = completamente cargada). No es una magnitud física que un sensor mida directamente; es un **estado estimado** por el microcontrolador mediante software a partir de variables físicas medidas por hardware.

### Sensores utilizados
1. **Sensores de tensión (Voltaje):** Miden la diferencia de potencial de cada celda individual. En el TFG del *E05 Evo*, se emplea el circuito integrado **ADBMS6830B** (de Analog Devices), que mide hasta 16 celdas con un error menor a `2 mV`.
2. **Sensor de corriente:** Mide la corriente que entra o sale del pack en tiempo real (en amperios). En el *E05 Evo*, se seleccionó un **sensor de efecto Hall** (`ACS772LCB-100U-PFF-T` de Allegro), con capacidad de hasta `100 A`, sensibilidad de `40 mV/A` y aislamiento galvánico.
3. **Sensores de temperatura:** Termistores **NTC** (Negative Temperature Coefficient) de `100 kΩ` colocados en contacto con las pletinas de las celdas. La temperatura es indispensable porque la química de la batería varía su voltaje y resistencia interna según el calor.

### Métodos de determinación (Algoritmos)
* **Conteo de Culombios (Coulomb Counting):** Integra la corriente medida por el sensor Hall a lo largo del tiempo:
  $$\text{SoC}(t) = \text{SoC}(t_0) - \frac{1}{C_{\text{nom}}} \int_{t_0}^{t} I(t)\,dt$$
  *Ventaja:* Muy preciso en transitorios dinámicos (aceleraciones, frenadas). *Desventaja:* Acumula error por deriva (offset del sensor) si no se recalibra.
* **Tensión en Circuito Abierto (OCV - Open Circuit Voltage):** Relaciona el voltaje en reposo de la celda con una curva característica de la química. *Nota crítica en LiFePO4 (celdas del E05 Evo):* Estas celdas tienen una curva de descarga extremadamente plana (alrededor de `3.2 V - 3.3 V` durante casi toda la descarga), por lo que medir solo el voltaje es insuficiente para estimar el SoC con exactitud.
* **Fusión de sensores / Filtros de Kalman (EKF):** El estándar profesional combina *Coulomb Counting* + modelo eléctrico equivalente + lectura de voltaje y temperatura para corregir continuamente la deriva.

*(Nota sobre el E05 Evo: En la versión 1.0 del TFG, el autor implementa el hardware completo de medición de voltaje, corriente y temperatura, y deja la implementación de algoritmos avanzados de estimación de SoC como **Línea Futura** en el Capítulo 6).*

---

## 2. ¿Cómo se determina el SoH (State of Health) y con qué sensores?

El **SoH (Estado de Salud)** mide el grado de envejecimiento y degradación de la batería en comparación con una batería nueva (100%). Se expresa habitualmente de dos formas:
1. **Pérdida de capacidad:** $C_{\text{actual}} / C_{\text{nominal}} \times 100\%$
2. **Aumento de resistencia interna:** Incremento de la impedancia AC/DC ($R_{\text{int}}$), lo cual reduce la potencia máxima entregable y aumenta la generación de calor.

### Sensores utilizados
Utiliza exactamente los **mismos sensores** que el SoC (no requiere sensores adicionales):
* **Sensores de voltaje por celda** (`ADBMS6830B`).
* **Sensor de corriente** (`ACS772LCB-100U-PFF-T`).
* **Sensores de temperatura NTC** (para compensar variaciones térmicas en la resistencia interna).

### Métodos de determinación
* **Estimación por capacidad en ciclo completo:** Se integra la carga total (con *Coulomb Counting*) entre el 100% y el 0% (o entre dos puntos fijos de voltaje conocidos) y se divide por la capacidad de fábrica (`17.5 Ah` en las celdas del *E05 Evo*).
* **Medición de resistencia interna dinámica:** Ante un escalón brusco de corriente ($\Delta I$), se mide la caída instantánea de tensión ($\Delta V$):
  $$R_{\text{int}} = \frac{\Delta V}{\Delta I}$$
  A medida que la batería envejece, $R_{\text{int}}$ aumenta.
* **Seguimiento histórico / Modelos de degradación:** El BMS registra el número de ciclos, picos de corriente, temperaturas extremas y tiempo de almacenamiento para proyectar la vida útil restante (RUL - *Remaining Useful Life*).

*(Nota sobre el E05 Evo: Al igual que el SoC, la estimación de SoH está definida conceptualmente en el Estado del Arte y proyectada en las Líneas Futuras del TFG).*

---

## 3. ¿Las medidas se toman de todo el pack o de cada celda?

**De cada celda individual**, además del total del paquete.

| Variable | Alcance de la medición | Implementación en el E05 Evo |
| :--- | :--- | :--- |
| **Voltaje** | **Cada celda individual** + Total del pack | Array `voltage[9]` y `pack_voltage` vía `ADBMS6830B` (9 celdas en serie, arquitectura `9s1p`). |
| **Temperatura** | **Cada celda individual** (o puntos críticos) | Array `temperature[9]` mediante 9 termistores NTC ubicados en las pletinas de cada celda. |
| **Corriente** | **Todo el pack** (en serie) | Variable única `current` con el sensor Hall `ACS772`, ya que en una configuración en serie (`9s1p`) la misma corriente atraviesa todas las celdas. |

**¿Por qué es obligatorio medir cada celda por separado?**
En una conexión en serie, el pack es tan fuerte como su **eslabón más débil**. Una sola celda degradada puede alcanzar el límite de sobrevoltaje durante la carga o de subvoltaje durante la descarga mucho antes que las demás, mientras el voltaje total del pack sigue pareciendo "normal".

---

## 4. ¿Qué se hace cuando los parámetros bajan de un cierto umbral? ¿Cuál es ese umbral?

### Umbrales de operación (según hoja de datos LiFePO4 `LFP8996235` y normativa FSAE en el TFG)

| Parámetro | Umbral Mínimo | Umbral Máximo | Acción del BMS / Sistema |
| :--- | :--- | :--- | :--- |
| **Voltaje de celda (LiFePO4)** | `2.50 V` (*Cut-off*) | `3.65 V ± 0.03 V` | Activa `cell_voltage_error[i] = 1` y `pack_voltage_error = 1`. |
| **Temperatura en descarga** | `-20 °C` | `60 °C` (límite EV5.8.5 FSAE) | Activa `cell_temperature_error[i] = 1` y `pack_temperature_error = 1`. |
| **Temperatura en carga** | `0 °C` | `45 °C` | Impide o corta la carga para evitar *lithium plating*. |
| **Corriente continua** | — | `87.5 A` (5C) / Pico `140 A` (≤3 s) | Activa `pack_current_error = 1`. |
| **SoH (Fin de vida útil / EoL)** | **70% – 80%** (estándar industria) | 100% | No apaga el vehículo de emergencia, pero marca la batería/celda para **reemplazo o segunda vida**. |

### Acciones cuando se cruza un umbral crítico (Voltaje, Temperatura o Corriente)
1. **Protección de emergencia (Seguridad inmediata):** En el *E05 Evo*, la máquina de estados `fsm_errors` pone la variable `shutdown = 1`, envía la alerta vía **bus CAN** a la **ECU** cada `500 ms` y esta ordena la apertura del **SDC (Shutdown Circuit)**, desconectando la batería y apagando el monoplaza.
2. **Señalización visual:** La máquina `fsm_leds` enciende los indicadores físicos en la PCB (`LED C` para error de temperatura, `LED D` para error de voltaje, ambos para error de corriente o fallos múltiples).
3. **Derating (en sistemas comerciales):** Antes de llegar al corte total, muchos BMS limitan la potencia máxima disponible (*modo tortuga* o *limp home*) para proteger las celdas sin dejar el vehículo inmovilizado bruscamente.

---

## 5. ¿Se reemplazan todas las celdas o alguna en particular?

La respuesta depende del escenario y del grado de envejecimiento general del pack:

* **Reemplazo de una celda individual (o módulo):**
  * **Cuándo aplica:** Si la batería es relativamente nueva o tiene un uso moderado y **una sola celda** sufrió un fallo prematuro (defecto de fabricación, cortocircuito interno o desbalanceo severo).
  * **Requisito técnico crítico:** La celda nueva **debe ser del mismo modelo, química y preferiblemente con capacidad/resistencia interna similar** (a veces se pre-acondiciona o se iguala su SoC antes de instalarla). Si pones una celda 100% nueva junto a celdas al 82%, la celda nueva trabajará menos estresada, pero el resto seguirá limitando el rendimiento y generará desbalanceos continuos.
* **Reemplazo del pack completo (todas las celdas):**
  * **Cuándo aplica:** Cuando el pack en conjunto alcanzó el fin de vida útil (**SoH ≤ 70–80%**), o cuando varias celdas presentan una degradación avanzada y desbalanceo recurrente. En competición (como Formula Student) o en packs soldados por puntos / estructurales, suele reemplazarse el pack completo para garantizar fiabilidad, seguridad térmica y máxima autonomía.

---

## 6. Además de monitorear, proteger y balancear, ¿el BMS también indica cuándo reemplazar las celdas?

**Sí, en BMS completos o avanzados.** Esa función forma parte del diagnóstico de **SoH (State of Health)** y del registro de fallos.

El BMS cumple **cuatro grandes funciones**:
1. **Monitorización:** Mide voltaje, corriente y temperatura en tiempo real.
2. **Protección activa:** Abre relés o el circuito de seguridad (*SDC*) ante sobretensión, subtensión, sobrecorriente o sobretemperatura para evitar incendios, fugas térmicas (*thermal runaway*) o explosiones.
3. **Optimización (Balanceo):** Iguala el estado de carga entre celdas (en el *E05 Evo*, balanceo pasivo de hasta `300 mA` por hardware con el `ADBMS6830B`) para maximizar la capacidad útil y prolongar la vida útil.
4. **Diagnóstico y mantenimiento predictivo (SoH / EoL):** Al cuantificar la caída de capacidad y el aumento de resistencia interna, el BMS **reporta el estado de salud y alerta** cuando una celda o el pack entero han superado el umbral de degradación recomendado (por ejemplo, `SoH < 80%`) o presentan una tasa de autodescarga anormal, indicando que deben ser reemplazados o reubicados a aplicaciones de menor exigencia (segunda vida).

*Resumen respecto al E05 Evo:* El BMS diseñado en el TFG ya cubre las funciones **1 (Monitorización)** y **2 (Protección vía SDC/CAN)**; deja preparado el hardware para la **3 (Balanceo pasivo)** y propone la **4 (Estimación de SoC y SoH)** como la evolución natural en futuras temporadas.
