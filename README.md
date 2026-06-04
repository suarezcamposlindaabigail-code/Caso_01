# 🚛 Cross-Docking Optimizer — LogiFast CR

**Universidad de Costa Rica | Ingeniería Industrial | MIP I Semestre 2026**

Aplicación Streamlit para resolver el problema de programación de camiones en sistemas de cross-docking con almacenamiento temporal, basado en Yu & Egbelu (2008).

---

## Estructura del proyecto

```
crossdock_app/
├── app.py            # Aplicación principal Streamlit
├── data_parser.py    # Parser para archivos en formato TS
├── solver.py         # Solucionador (enumeración completa + heurística RS1-SS1)
├── requirements.txt  # Dependencias Python
└── README.md
```

---

## Instalación y ejecución

```bash
# 1. Clonar el repositorio
git clone https://github.com/<usuario>/crossdock-optimizer.git
cd crossdock-optimizer

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar la aplicación
streamlit run app.py
```

---

## Formato del archivo TS

```
i   <num_camiones_entrada>
o   <num_camiones_salida>
n   <num_tipos_producto>
r   <camion>  <producto>  <cantidad>
s   <camion>  <producto>  <cantidad>
```

Ejemplo (`TS5.txt`):
```
i	5
o	3
n	8
r	1	1	170
r	2	1	6
...
s	1	1	75
...
```

---

## Funcionalidades

| Funcionalidad | Descripción |
|--------------|-------------|
| **Instancia Fija (TS5)** | Resuelve los datos del archivo TS5 con parámetros ajustables (D, V) |
| **Instancia Paramétrica** | Carga cualquier archivo `.txt` en formato TS o ingresa datos en JSON |
| **Modelo MIP** | Visualiza las 13 restricciones del modelo matemático con LaTeX |
| **Diagrama de Gantt** | Visualización temporal de la secuencia óptima |
| **Enumeración completa** | Garantiza óptimo para R!·S! ≤ 40,320 |
| **Heurística RS1-SS1** | Para instancias grandes (R!·S! > 40,320) |

---

## Parámetros operativos (LogiFast CR)

| Parámetro | Valor por defecto |
|-----------|------------------|
| Tiempo de carga/descarga por unidad | 1 min/unidad |
| Tiempo de traslado interno (V) | 5 minutos por lote |
| Tiempo de cambio entre camiones (D) | 10 minutos |

---

## Resultado para TS5

| Métrica | Valor |
|---------|-------|
| Makespan óptimo | **1,675 minutos** |
| Secuencia entrada | 2 → 3 → 5 → 1 → 4 |
| Secuencia salida | 3 → 1 → 2 |
| Método | Enumeración completa (720 combinaciones) |

---

## Modelo MIP — Referencia

> Yu, W., & Egbelu, P. J. (2008). Scheduling of inbound and outbound trucks in cross docking systems with temporary storage. *European Journal of Operational Research*, 184(1), 377–396.

### Variables de decisión

- **T** (continua): Makespan
- **c_i, F_i** (continuas): Tiempos de llegada/salida de camiones de entrada
- **d_j, L_j** (continuas): Tiempos de llegada/salida de camiones de salida
- **x_{ijk}** (entera ≥ 0): Unidades del producto k del camión i al camión j
- **v_{ij}** (binaria): 1 si hay transferencia del camión i al camión j
- **p_{ij}** (binaria): 1 si camión entrada i precede al j
- **q_{ij}** (binaria): 1 si camión salida i precede al j

### Restricciones (13 en total)

| # | Descripción |
|---|-------------|
| R1 | T ≥ L_j para todo j |
| R2 | Balance de salida: ∑_j x_{ijk} = r_{ik} |
| R3 | Balance de entrada: ∑_i x_{ijk} = s_{jk} |
| R4 | x_{ijk} ≤ M·v_{ij} |
| R5 | F_i ≥ c_i + ∑_k r_{ik} |
| R6 | c_j ≥ F_i + D − M(1−p_{ij}) |
| R7 | c_i ≥ F_j + D − M·p_{ij} |
| R8 | p_{ii} = 0 |
| R9 | L_j ≥ d_j + ∑_k s_{jk} |
| R10 | d_j ≥ L_i + D − M(1−q_{ij}) |
| R11 | d_i ≥ L_j + D − M·q_{ij} |
| R12 | q_{ii} = 0 |
| R13 | L_j ≥ c_i + V + ∑_k x_{ijk} − M(1−v_{ij}) |
