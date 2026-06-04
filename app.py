"""
app.py  –  Cross-Docking Optimizer  |  LogiFast CR
Streamlit application – Universidad de Costa Rica, IE
"""

import streamlit as st
import pandas as pd
import json
from math import factorial

from data_parser import parse_ts_file, validate_balance
from solver import solve, get_gantt_data

# ──────────────────────────────────────────────────────────────
#  Configuración de página
# ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Cross-Docking Optimizer | LogiFast CR",
    page_icon="🚛",
    layout="wide",
)

# ──────────────────────────────────────────────────────────────
#  Datos fijos TS5
# ──────────────────────────────────────────────────────────────
TS5_CONTENT = """i\t5\to\t3\tn\t8
r\t1\t1\t170
r\t2\t1\t6
r\t2\t2\t6
r\t2\t3\t19
r\t2\t4\t50
r\t2\t5\t38
r\t2\t6\t6
r\t2\t7\t19
r\t2\t8\t56
r\t3\t1\t49
r\t3\t2\t31
r\t3\t3\t60
r\t3\t6\t12
r\t3\t7\t37
r\t3\t8\t31
r\t4\t5\t143
r\t4\t7\t47
r\t5\t4\t58
r\t5\t5\t36
r\t5\t7\t72
r\t5\t8\t14
s\t1\t1\t75
s\t1\t2\t12
s\t1\t3\t59
s\t1\t6\t9
s\t1\t7\t98
s\t1\t8\t40
s\t2\t1\t150
s\t2\t5\t217
s\t3\t2\t25
s\t3\t3\t20
s\t3\t4\t108
s\t3\t6\t9
s\t3\t7\t77
s\t3\t8\t61"""

# ──────────────────────────────────────────────────────────────
#  Estilos CSS
# ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a3a5c 0%, #2e7d9e 100%);
        padding: 1.5rem 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .main-header h1 { margin: 0; font-size: 1.8rem; }
    .main-header p  { margin: 0.3rem 0 0 0; opacity: 0.85; font-size: 0.95rem; }

    .metric-card {
        background: #f0f7ff;
        border-left: 4px solid #2e7d9e;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
    }
    .metric-card h3 { margin: 0; color: #1a3a5c; font-size: 0.85rem; font-weight: 600; }
    .metric-card .val { font-size: 1.8rem; font-weight: 700; color: #2e7d9e; }

    .seq-box {
        background: #e8f4e8;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        font-size: 1rem;
        font-weight: 600;
        color: #1b5e20;
        margin-bottom: 0.5rem;
    }
    .seq-box-out {
        background: #fff3e0;
        color: #e65100;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .section-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #1a3a5c;
        border-bottom: 2px solid #2e7d9e;
        padding-bottom: 0.3rem;
        margin: 1rem 0 0.8rem 0;
    }
    .warn-box {
        background: #fff8e1;
        border-left: 4px solid #f9a825;
        border-radius: 6px;
        padding: 0.8rem 1rem;
        margin: 0.5rem 0;
        font-size: 0.9rem;
    }
    .ok-box {
        background: #e8f5e9;
        border-left: 4px solid #43a047;
        border-radius: 6px;
        padding: 0.8rem 1rem;
        margin: 0.5rem 0;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────
#  Header
# ──────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
  <h1>🚛 Cross-Docking Optimizer — LogiFast CR</h1>
  <p>Universidad de Costa Rica &nbsp;|&nbsp; Ingeniería Industrial &nbsp;|&nbsp;
     Programación Entera Mixta (MIP) – I Semestre 2026</p>
</div>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────
#  Tabs principales
# ──────────────────────────────────────────────────────────────
tab_fixed, tab_param, tab_model = st.tabs([
    "📦 Instancia Fija (TS5)",
    "⚙️ Instancia Paramétrica",
    "📐 Modelo MIP"
])


# ══════════════════════════════════════════════════════════════
#  Función auxiliar: mostrar resultados
# ══════════════════════════════════════════════════════════════
def show_results(result, parsed, D, V):
    R, S, N = parsed['R'], parsed['S'], parsed['N']
    r_data, s_data = parsed['r'], parsed['s']

    # ── Métricas principales ──
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
          <h3>⏱️ MAKESPAN ÓPTIMO</h3>
          <div class="val">{result['makespan']} min</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
          <h3>🚛 Camiones Entrada</h3>
          <div class="val">{R}</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
          <h3>🏪 Camiones Salida</h3>
          <div class="val">{S}</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        combos = factorial(R) * factorial(S)
        method_icon = "✅" if result.get('optimal', True) else "🔧"
        st.markdown(f"""
        <div class="metric-card">
          <h3>{method_icon} Método</h3>
          <div style="font-size:0.95rem; font-weight:600; color:#2e7d9e; margin-top:0.3rem">
            {result['method']}<br>
            <span style="font-size:0.8rem; color:#666">{combos:,} combinaciones evaluadas</span>
          </div>
        </div>""", unsafe_allow_html=True)

    # ── Secuencias óptimas ──
    st.markdown('<div class="section-title">🗂️ Secuencia Óptima de Camiones</div>', unsafe_allow_html=True)
    col_r, col_s = st.columns(2)
    with col_r:
        seq_str = " → ".join([f"Entrada {i}" for i in result['r_sequence']])
        st.markdown(f'<div class="seq-box">🟢 Entrada: {seq_str}</div>', unsafe_allow_html=True)
    with col_s:
        seq_str = " → ".join([f"Salida {j}" for j in result['s_sequence']])
        st.markdown(f'<div class="seq-box-out">🟠 Salida: {seq_str}</div>', unsafe_allow_html=True)

    # ── Tabla de tiempos ──
    st.markdown('<div class="section-title">📊 Tiempos de Operación</div>', unsafe_allow_html=True)

    rows_in = []
    for i in range(1, R + 1):
        units = sum(r_data.get(i, {}).get(k, 0) for k in range(1, N + 1))
        rows_in.append({
            'Camión': f'Entrada {i}',
            'Inicio (min)': round(result['c'][i]),
            'Fin (min)': round(result['F'][i]),
            'Duración (min)': round(result['F'][i] - result['c'][i]),
            'Unidades': units,
            'Tipo': 'Entrada'
        })
    rows_out = []
    for j in range(1, S + 1):
        units = sum(s_data.get(j, {}).get(k, 0) for k in range(1, N + 1))
        rows_out.append({
            'Camión': f'Salida {j}',
            'Inicio (min)': round(result['d'][j]),
            'Fin (min)': round(result['L'][j]),
            'Duración (min)': round(result['L'][j] - result['d'][j]),
            'Unidades': units,
            'Tipo': 'Salida'
        })

    df_times = pd.DataFrame(rows_in + rows_out)
    st.dataframe(df_times, use_container_width=True, hide_index=True)

    # ── Diagrama de Gantt HTML ──
    st.markdown('<div class="section-title">📅 Diagrama de Gantt</div>', unsafe_allow_html=True)
    gantt_data = get_gantt_data(result, parsed, D, V)
    _render_gantt(gantt_data, result['makespan'])

    # ── Detalle por producto ──
    with st.expander("📦 Detalle de productos por camión"):
        st.markdown("**Camiones de Entrada:**")
        in_rows = []
        for i in range(1, R + 1):
            for k in range(1, N + 1):
                qty = r_data.get(i, {}).get(k, 0)
                if qty > 0:
                    in_rows.append({'Camión': f'Entrada {i}', 'Producto': k, 'Cantidad': qty})
        st.dataframe(pd.DataFrame(in_rows), use_container_width=True, hide_index=True)

        st.markdown("**Camiones de Salida:**")
        out_rows = []
        for j in range(1, S + 1):
            for k in range(1, N + 1):
                qty = s_data.get(j, {}).get(k, 0)
                if qty > 0:
                    out_rows.append({'Camión': f'Salida {j}', 'Producto': k, 'Cantidad': qty})
        st.dataframe(pd.DataFrame(out_rows), use_container_width=True, hide_index=True)


def _render_gantt(gantt_data, makespan):
    """Renderiza un Gantt con HTML/CSS."""
    scale = max(makespan, 1)
    bars_html = ""
    colors = {'Inbound': '#2e7d9e', 'Outbound': '#e65100'}
    labels = {'Inbound': 'Entrada', 'Outbound': 'Salida'}

    for bar in sorted(gantt_data, key=lambda b: (b['type'], b['start'])):
        left_pct = bar['start'] / scale * 100
        width_pct = max((bar['finish'] - bar['start']) / scale * 100, 0.5)
        color = colors[bar['type']]
        label = bar['name']
        tooltip = f"{label}: {bar['start']}–{bar['finish']} min ({bar['units']} uds)"
        bars_html += f"""
        <div style="display:flex; align-items:center; margin:4px 0;">
          <div style="width:90px; font-size:0.8rem; text-align:right; padding-right:8px;
                      color:#333; font-weight:600;">{label}</div>
          <div style="flex:1; position:relative; height:28px; background:#f0f0f0; border-radius:4px;">
            <div title="{tooltip}" style="
              position:absolute;
              left:{left_pct:.1f}%;
              width:{width_pct:.1f}%;
              height:100%;
              background:{color};
              border-radius:4px;
              display:flex; align-items:center; justify-content:center;
              color:white; font-size:0.7rem; font-weight:600;
              min-width:2px; overflow:hidden; white-space:nowrap;">
              {bar['start']}–{bar['finish']}
            </div>
          </div>
        </div>"""

    # Eje de tiempo
    ticks = ""
    for t in range(0, int(scale) + 1, max(int(scale) // 8, 1)):
        pct = t / scale * 100
        ticks += f"""<span style="position:absolute; left:{pct:.1f}%;
                     font-size:0.7rem; color:#888; transform:translateX(-50%);">{t}</span>"""

    st.markdown(f"""
    <div style="background:white; border:1px solid #ddd; border-radius:8px;
                padding:1rem; margin-top:0.5rem;">
      {bars_html}
      <div style="margin-left:98px; position:relative; height:18px; margin-top:4px;">
        {ticks}
      </div>
      <div style="margin-left:98px; text-align:center; font-size:0.75rem; color:#888; margin-top:4px;">
        Tiempo (minutos)  |  Makespan = {makespan} min
      </div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  TAB 1: Instancia Fija TS5
# ══════════════════════════════════════════════════════════════
with tab_fixed:
    st.markdown("### Instancia TS5 — Datos Fijos")
    st.info(
        "Esta pestaña resuelve el problema con los datos del archivo **TS5**: "
        "5 camiones de entrada, 3 de salida, 8 tipos de producto. "
        "Se usa **enumeración completa** (720 combinaciones) para garantizar la solución óptima."
    )

    col_ts, col_params = st.columns([2, 1])
    with col_ts:
        with st.expander("Ver contenido del archivo TS5", expanded=False):
            st.code(TS5_CONTENT, language="text")

    with col_params:
        st.markdown("**Parámetros operativos (TS5)**")
        D_fixed = st.number_input("Tiempo cambio de camión (min)", value=10, min_value=0, key="D_fixed")
        V_fixed = st.number_input("Tiempo traslado interno (min)", value=5, min_value=0, key="V_fixed")

    if st.button("🚀 Resolver Instancia TS5", type="primary", key="btn_fixed"):
        with st.spinner("Resolviendo por enumeración completa..."):
            try:
                parsed = parse_ts_file(TS5_CONTENT)
                warnings = validate_balance(parsed)
                if warnings:
                    for w in warnings:
                        st.markdown(f'<div class="warn-box">⚠️ {w}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="ok-box">✅ Balance de productos verificado correctamente.</div>',
                                unsafe_allow_html=True)

                result = solve(parsed, D=D_fixed, V=V_fixed)
                st.session_state['fixed_result'] = result
                st.session_state['fixed_parsed'] = parsed
                st.session_state['fixed_D'] = D_fixed
                st.session_state['fixed_V'] = V_fixed
            except Exception as e:
                st.error(f"Error al resolver: {e}")

    if 'fixed_result' in st.session_state:
        show_results(
            st.session_state['fixed_result'],
            st.session_state['fixed_parsed'],
            st.session_state['fixed_D'],
            st.session_state['fixed_V'],
        )


# ══════════════════════════════════════════════════════════════
#  TAB 2: Instancia Paramétrica
# ══════════════════════════════════════════════════════════════
with tab_param:
    st.markdown("### Instancia Paramétrica — Carga tu Archivo TS")
    st.info(
        "Sube cualquier archivo en **formato TS** (mismo que TS5). "
        "El sistema detecta automáticamente i, o, n y resuelve con "
        "enumeración completa (si R!·S! ≤ 40 320) o heurística RS1-SS1."
    )

    col_up, col_par = st.columns([2, 1])

    with col_up:
        uploaded = st.file_uploader(
            "Archivo .txt en formato TS",
            type=["txt"],
            key="uploader_param"
        )
        if uploaded:
            content = uploaded.read().decode("utf-8", errors="replace")
            with st.expander("Vista previa del archivo", expanded=False):
                st.code(content[:800], language="text")

    with col_par:
        st.markdown("**Parámetros operativos**")
        D_param = st.number_input("Tiempo cambio de camión (min)", value=10, min_value=0, key="D_param")
        V_param = st.number_input("Tiempo traslado interno (min)", value=5, min_value=0, key="V_param")

    # Formulario manual si no hay archivo
    with st.expander("✏️ O ingresa los datos manualmente (JSON)", expanded=False):
        st.markdown("""
        Ingresa los datos en formato JSON. Ejemplo:
        ```json
        {
          "R": 3, "S": 2, "N": 4,
          "r": {"1": {"1": 50, "2": 30}, "2": {"3": 40}, "3": {"4": 20}},
          "s": {"1": {"1": 50, "3": 20}, "2": {"2": 30, "4": 20}}
        }
        ```
        """)
        json_input = st.text_area("Datos JSON:", height=150, key="json_input")

    if st.button("🚀 Resolver Instancia Paramétrica", type="primary", key="btn_param"):
        content_to_parse = None

        if uploaded:
            content_to_parse = content
        elif json_input.strip():
            # Convertir JSON a formato TS
            try:
                data = json.loads(json_input)
                R_j = data['R']; S_j = data['S']; N_j = data['N']
                lines = [f"i\t{R_j}", f"o\t{S_j}", f"n\t{N_j}"]
                for i, prods in data['r'].items():
                    for k, q in prods.items():
                        lines.append(f"r\t{i}\t{k}\t{q}")
                for j, prods in data['s'].items():
                    for k, q in prods.items():
                        lines.append(f"s\t{j}\t{k}\t{q}")
                content_to_parse = "\n".join(lines)
            except Exception as e:
                st.error(f"Error en JSON: {e}")
        else:
            st.warning("Sube un archivo o ingresa datos JSON para continuar.")

        if content_to_parse:
            with st.spinner("Resolviendo..."):
                try:
                    parsed = parse_ts_file(content_to_parse)
                    warnings = validate_balance(parsed)
                    if warnings:
                        for w in warnings:
                            st.markdown(f'<div class="warn-box">⚠️ {w}</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="ok-box">✅ Balance de productos verificado.</div>',
                                    unsafe_allow_html=True)

                    R_p, S_p = parsed['R'], parsed['S']
                    combos = factorial(R_p) * factorial(S_p)
                    if combos <= 40320:
                        st.info(f"R={R_p}, S={S_p} → {combos:,} combinaciones. Usando **enumeración completa**.")
                    else:
                        st.warning(f"R={R_p}, S={S_p} → {combos:,} combinaciones. Usando **heurística RS1-SS1**.")

                    result = solve(parsed, D=D_param, V=V_param)
                    st.session_state['param_result'] = result
                    st.session_state['param_parsed'] = parsed
                    st.session_state['param_D'] = D_param
                    st.session_state['param_V'] = V_param
                except Exception as e:
                    st.error(f"Error al resolver: {e}")

    if 'param_result' in st.session_state:
        show_results(
            st.session_state['param_result'],
            st.session_state['param_parsed'],
            st.session_state['param_D'],
            st.session_state['param_V'],
        )


# ══════════════════════════════════════════════════════════════
#  TAB 3: Modelo MIP
# ══════════════════════════════════════════════════════════════
with tab_model:
    st.markdown("### Modelo de Programación Entera Mixta (MIP)")
    st.markdown("""
    El modelo minimiza el **makespan** (tiempo total de operación) del sistema cross-docking
    con almacenamiento temporal. Basado en Yu & Egbelu (2008), *European Journal of Operational Research*.
    """)

    # Notación
    with st.expander("📖 Notación y Variables de Decisión", expanded=True):
        col_sets, col_vars = st.columns(2)
        with col_sets:
            st.markdown("**Conjuntos y Parámetros**")
            st.markdown("""
| Símbolo | Descripción |
|---------|-------------|
| R | Número de camiones de entrada |
| S | Número de camiones de salida |
| N | Número de tipos de producto |
| r_{ik} | Unidades del producto k en camión entrada i |
| s_{jk} | Unidades del producto k requeridas por camión salida j |
| D | Tiempo de cambio entre camiones |
| V | Tiempo de traslado del muelle de recepción al muelle de despacho |
| M | Número grande (Big-M) |
""")
        with col_vars:
            st.markdown("**Variables de Decisión**")
            st.markdown("""
| Variable | Tipo | Descripción |
|----------|------|-------------|
| T | Continua | Makespan (tiempo total) |
| c_i | Continua | Tiempo en que camión entrada i llega al muelle |
| F_i | Continua | Tiempo en que camión entrada i sale del muelle |
| d_j | Continua | Tiempo en que camión salida j llega al muelle |
| L_j | Continua | Tiempo en que camión salida j sale del muelle |
| x_{ijk} | Entera ≥ 0 | Unidades del producto k de camión i al camión j |
| v_{ij} | Binaria | 1 si hay transferencia del camión i al camión j |
| p_{ij} | Binaria | 1 si camión entrada i precede al camión entrada j |
| q_{ij} | Binaria | 1 si camión salida i precede al camión salida j |
""")

    # Función objetivo
    st.markdown("---")
    st.markdown("#### 🎯 Función Objetivo")
    st.latex(r"\min \quad T")
    st.markdown("*Minimizar el tiempo total de operación (makespan).*")

    # Restricciones
    st.markdown("---")
    st.markdown("#### 📋 Restricciones del Modelo")

    restricciones = [
        {
            "num": "R1",
            "nombre": "Makespan ≥ salida último camión de despacho",
            "latex": r"T \geq L_j \quad \forall j",
            "descripcion": "El makespan debe ser mayor o igual al tiempo en que sale el último camión de salida."
        },
        {
            "num": "R2",
            "nombre": "Balance de salida por producto (camión entrada)",
            "latex": r"\sum_{j=1}^{S} x_{ijk} = r_{ik} \quad \forall i, k",
            "descripcion": "Todos los productos de un camión de entrada deben ser enviados a algún camión de salida."
        },
        {
            "num": "R3",
            "nombre": "Balance de entrada por producto (camión salida)",
            "latex": r"\sum_{i=1}^{R} x_{ijk} = s_{jk} \quad \forall j, k",
            "descripcion": "Cada camión de salida debe recibir exactamente la cantidad requerida de cada producto."
        },
        {
            "num": "R4",
            "nombre": "Relación entre x_{ijk} y v_{ij}",
            "latex": r"x_{ijk} \leq M \cdot v_{ij} \quad \forall i, j, k",
            "descripcion": "Si hay transferencia de productos del camión i al j, entonces v_{ij} debe ser 1."
        },
        {
            "num": "R5",
            "nombre": "Tiempo mínimo de descarga (camión entrada)",
            "latex": r"F_i \geq c_i + \sum_{k=1}^{N} r_{ik} \quad \forall i",
            "descripcion": "Un camión de entrada no puede salir hasta haber descargado todos sus productos."
        },
        {
            "num": "R6",
            "nombre": "Secuencia de llegada — camión j después de i",
            "latex": r"c_j \geq F_i + D - M(1 - p_{ij}) \quad \forall i \neq j",
            "descripcion": "Si camión entrada i precede a j, entonces j no puede llegar antes de que i salga (más el tiempo de cambio)."
        },
        {
            "num": "R7",
            "nombre": "Secuencia de llegada — camión i después de j",
            "latex": r"c_i \geq F_j + D - M \cdot p_{ij} \quad \forall i \neq j",
            "descripcion": "Complemento de R6: garantiza que solo una relación de precedencia sea activa."
        },
        {
            "num": "R8",
            "nombre": "Un camión no puede precederse a sí mismo",
            "latex": r"p_{ii} = 0 \quad \forall i",
            "descripcion": "Restricción de coherencia: ningún camión de entrada puede preceder a sí mismo."
        },
        {
            "num": "R9",
            "nombre": "Tiempo mínimo de carga (camión salida)",
            "latex": r"L_j \geq d_j + \sum_{k=1}^{N} s_{jk} \quad \forall j",
            "descripcion": "Un camión de salida no puede irse hasta haber cargado todos los productos requeridos."
        },
        {
            "num": "R10",
            "nombre": "Secuencia de despacho — camión j después de i",
            "latex": r"d_j \geq L_i + D - M(1 - q_{ij}) \quad \forall i \neq j",
            "descripcion": "Si camión salida i precede a j, j no puede llegar antes de que i salga (más el tiempo de cambio)."
        },
        {
            "num": "R11",
            "nombre": "Secuencia de despacho — camión i después de j",
            "latex": r"d_i \geq L_j + D - M \cdot q_{ij} \quad \forall i \neq j",
            "descripcion": "Complemento de R10."
        },
        {
            "num": "R12",
            "nombre": "Un camión de salida no puede precederse a sí mismo",
            "latex": r"q_{ii} = 0 \quad \forall i",
            "descripcion": "Restricción de coherencia para camiones de salida."
        },
        {
            "num": "R13",
            "nombre": "Tiempo de salida vinculado a llegada de productos",
            "latex": r"L_j \geq c_i + V + \sum_{k=1}^{N} x_{ijk} - M(1 - v_{ij}) \quad \forall i, j",
            "descripcion": "Un camión de salida no puede salir antes de recibir todos los productos del camión de entrada i (considerando el tiempo de traslado V)."
        },
    ]

    for r in restricciones:
        with st.expander(f"**{r['num']}** — {r['nombre']}"):
            st.latex(r["latex"])
            st.markdown(r["descripcion"])

    # Tamaño del modelo
    st.markdown("---")
    st.markdown("#### 📐 Tamaño del Modelo")
    st.markdown("""
| Componente | Cantidad |
|------------|---------|
| Variables continuas | 2(R + S) + 1 |
| Variables enteras no binarias | RSN |
| Variables binarias | 3RS |
| **Total variables** | **RS(N+3) + 2(R+S) + 1** |
| Restricciones de igualdad | (R+S)(N+1) + RSN |
| Restricciones de desigualdad | 2(R²+S²) + R(S−1) |
| **Total restricciones** | **2(R²+S²) + R(S+N) + S(RN+N+1)** |
""")

    # Para TS5
    R5, S5, N5 = 5, 3, 8
    total_vars = R5*S5*(N5+3) + 2*(R5+S5) + 1
    total_cons = 2*(R5**2 + S5**2) + R5*(S5+N5) + S5*(R5*N5+N5+1)
    st.markdown(f"""
    <div class="ok-box">
    📊 <strong>Para la instancia TS5</strong> (R=5, S=3, N=8):
    Variables totales = {total_vars} | Restricciones totales = {total_cons}
    </div>
    """, unsafe_allow_html=True)
