import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Sistema Integral Eléctrico y Luminotecnia - Ingeniería Mecánica Eléctrica",
    page_icon="⚡",
    layout="wide"
)

if "pot_alumbrado_w" not in st.session_state:
    st.session_state.pot_alumbrado_w = 1200.0
if "md_total_kw" not in st.session_state:
    st.session_state.md_total_kw = 15.63
if "md_depto_kw" not in st.session_state:
    st.session_state.md_depto_kw = 5.0
if "pot_terraza_w" not in st.session_state:
    st.session_state.pot_terraza_w = 2500.0

# --- ESTILOS ELEGANTES Y VISIBLES ---
st.markdown(
    '<style>'
    '.stApp { background-color: #0B1120; }'
    '.hero-banner { background: linear-gradient(135deg, #0F172A 0%, #1E293B 55%, #92400E 100%); padding: 30px 34px; border-radius: 18px; border: 1px solid #F59E0B66; margin-bottom: 22px; box-shadow: 0 12px 32px rgba(0,0,0,0.45); }'
    '.hero-title { color: #FFFFFF; font-size: 2.25rem; font-weight: 800; margin: 0; letter-spacing: -0.5px; line-height: 1.2; }'
    '.hero-sub { color: #E2E8F0; font-size: 1.05rem; margin-top: 8px; margin-bottom: 14px; }'
    '.hero-badge { display: inline-block; background: linear-gradient(90deg, #F59E0B, #FBBF24); color: #0F172A; font-weight: 800; padding: 6px 16px; border-radius: 999px; font-size: 0.9rem; box-shadow: 0 4px 12px rgba(245,158,11,0.35); }'
    'div[data-testid="metric-container"] { background: linear-gradient(180deg, #161F33 0%, #111827 100%); border: 1px solid #334155; padding: 16px 18px; border-radius: 14px; border-left: 5px solid #F59E0B; box-shadow: 0 6px 16px rgba(0,0,0,0.28); }'
    'div[data-testid="metric-container"] label { color: #CBD5E1 !important; font-weight: 600 !important; font-size: 0.92rem !important; }'
    'div[data-testid="metric-container"] div[data-testid="stMetricValue"] { color: #F8FAFC !important; font-size: 1.55rem !important; font-weight: 800 !important; }'
    '.stTabs [data-baseweb="tab-list"] { gap: 8px; }'
    '.stTabs [data-baseweb="tab"] { background-color: #161F33; border-radius: 10px 10px 0 0; padding: 10px 16px; color: #CBD5E1; font-weight: 600; border: 1px solid #334155; }'
    '.stTabs [aria-selected="true"] { background-color: #F59E0B !important; color: #0F172A !important; font-weight: 800 !important; }'
    '</style>'
    '<div class="hero-banner">'
    '<p class="hero-title">⚡ Sistema Integral de Diseño Eléctrico y Luminotecnia</p>'
    '<p class="hero-sub">CNE-Utilización • Norma EM.010 • Cuadro de Demanda Máxima • Cálculo por Tramos Independientes y Presupuesto</p>'
    '<span class="hero-badge">⚙️ Ingeniería Mecánica Eléctrica</span>'
    '</div>',
    unsafe_allow_html=True
)

# --- BARRA LATERAL ELEGANTE ---
with st.sidebar:
    st.markdown(
        '<div style="text-align:center; padding:18px; background:linear-gradient(180deg,#161F33,#0F172A); border-radius:16px; border:1px solid #334155; box-shadow:0 6px 18px rgba(0,0,0,0.3);">'
        '<div style="font-size:3.2rem; margin-bottom:4px;">⚡⚙️</div>'
        '<h3 style="margin:6px 0 4px 0; color:#FBBF24; font-weight:800;">Ingeniería Mecánica Eléctrica</h3>'
        '<p style="font-size:0.9rem; color:#CBD5E1; margin:0;">Diseño Eléctrico &amp; Proyectos</p>'
        '<hr style="border-color:#334155; margin:12px 0;">'
        '<p style="font-size:0.84rem; color:#E2E8F0; margin:0; line-height:1.5;"><b>Normativas activas:</b><br>📘 CNE - Utilización<br>📗 RNE Norma EM.010</p>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown("")
    st.info("💡 **Guía rápida:** Elige el método en **Máxima Demanda** (por Cargas, Unifamiliar o Multifamiliar/Edificio) y envía la potencia al **Alimentador**.")
    st.success("✅ **Estado:** Cálculos verificados por Ampacidad y Caída de Tensión (ΔV).")

# --- DIAGRAMA UNIFILAR ESTILO AUTOCAD (SVG VECTORIAL IEC/CNE) ---
with st.expander("📐 Ver Diagrama Unifilar (Estilo AutoCAD - CNE / IEC)", expanded=True):
    svg_autocad = (
        '<div style="background:#000000; padding:12px; border-radius:8px; border:1px solid #334155; overflow-x:auto;">'
        '<svg width="100%" viewBox="0 0 1100 560" xmlns="http://www.w3.org/2000/svg" style="font-family:Consolas,Courier New,monospace; background:#000000;">'
        '<defs>'
        '<pattern id="cadGridSmall" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M 20 0 L 0 0 0 20" fill="none" stroke="#111827" stroke-width="0.6"/></pattern>'
        '<pattern id="cadGrid" width="100" height="100" patternUnits="userSpaceOnUse"><rect width="100" height="100" fill="url(#cadGridSmall)"/><path d="M 100 0 L 0 0 0 100" fill="none" stroke="#1F2937" stroke-width="1"/></pattern>'
        '</defs>'
        '<rect width="1100" height="560" fill="url(#cadGrid)"/>'
        '<rect x="14" y="14" width="1072" height="532" fill="none" stroke="#E5E7EB" stroke-width="2"/>'
        '<rect x="20" y="20" width="1060" height="520" fill="none" stroke="#9CA3AF" stroke-width="0.8"/>'
        '<text x="55" y="110" fill="#FACC15" font-size="11" font-weight="bold">RED PÚBLICA 220V / 380V</text>'
        '<text x="55" y="125" fill="#9CA3AF" font-size="10">3Ø + N + PE • 60 Hz</text>'
        '<line x1="120" y1="138" x2="120" y2="180" stroke="#EF4444" stroke-width="2"/>'
        '<line x1="114" y1="152" x2="126" y2="146" stroke="#EF4444" stroke-width="1.3"/>'
        '<line x1="114" y1="159" x2="126" y2="153" stroke="#EF4444" stroke-width="1.3"/>'
        '<line x1="114" y1="166" x2="126" y2="160" stroke="#EF4444" stroke-width="1.3"/>'
        '<rect x="85" y="180" width="70" height="70" fill="#000000" stroke="#00FFFF" stroke-width="1.8"/>'
        '<circle cx="120" cy="215" r="24" fill="none" stroke="#00FFFF" stroke-width="1.5"/>'
        '<text x="120" y="220" fill="#FFFFFF" font-size="14" font-weight="bold" text-anchor="middle">kWh</text>'
        '<text x="72" y="210" fill="#00FFFF" font-size="10" text-anchor="end">M</text>'
        '<text x="72" y="224" fill="#9CA3AF" font-size="9" text-anchor="end">MEDIDOR</text>'
        '<line x1="155" y1="215" x2="290" y2="215" stroke="#FACC15" stroke-width="2"/>'
        '<line x1="210" y1="208" x2="218" y2="222" stroke="#FACC15" stroke-width="1.2"/>'
        '<line x1="218" y1="208" x2="226" y2="222" stroke="#FACC15" stroke-width="1.2"/>'
        '<line x1="226" y1="208" x2="234" y2="222" stroke="#FACC15" stroke-width="1.2"/>'
        '<text x="222" y="196" fill="#FACC15" font-size="10" font-weight="bold" text-anchor="middle">ALIMENTADOR (ΔV ≤ 1.5%)</text>'
        '<text x="222" y="236" fill="#D1D5DB" font-size="9.5" text-anchor="middle">THW • Ducto PVC-P</text>'
        '<rect x="290" y="62" width="380" height="415" fill="none" stroke="#00FFFF" stroke-width="1.5" stroke-dasharray="10,6"/>'
        '<rect x="290" y="42" width="215" height="20" fill="#00FFFF"/>'
        '<text x="298" y="56" fill="#000000" font-size="11" font-weight="bold">TABLERO GENERAL (TG) - IP40</text>'
        '<line x1="290" y1="215" x2="335" y2="215" stroke="#FFFFFF" stroke-width="1.8"/>'
        '<line x1="335" y1="215" x2="375" y2="195" stroke="#FFFFFF" stroke-width="2"/>'
        '<polyline points="347,204 353,195 360,198" fill="none" stroke="#FACC15" stroke-width="1.2"/>'
        '<circle cx="378" cy="215" r="2.5" fill="#FFFFFF"/>'
        '<text x="355" y="182" fill="#FFFFFF" font-size="10" font-weight="bold" text-anchor="middle">ITM GENERAL</text>'
        '<text x="355" y="235" fill="#9CA3AF" font-size="9.5" text-anchor="middle">3P - Curva C</text>'
        '<line x1="378" y1="215" x2="430" y2="215" stroke="#FFFFFF" stroke-width="1.8"/>'
        '<line x1="430" y1="95" x2="430" y2="410" stroke="#EF4444" stroke-width="5"/>'
        '<text x="418" y="265" fill="#EF4444" font-size="9.5" font-weight="bold" transform="rotate(-90 418 265)" text-anchor="middle">BARRA Cu (L1-L2-L3)</text>'
        '<line x1="320" y1="435" x2="465" y2="435" stroke="#22C55E" stroke-width="2.5"/>'
        '<text x="392" y="427" fill="#22C55E" font-size="9.5" font-weight="bold" text-anchor="middle">BARRA TIERRA (PE)</text>'
        '<line x1="320" y1="435" x2="320" y2="495" stroke="#22C55E" stroke-width="1.8"/>'
        '<line x1="302" y1="495" x2="338" y2="495" stroke="#22C55E" stroke-width="2"/>'
        '<line x1="308" y1="502" x2="332" y2="502" stroke="#22C55E" stroke-width="1.8"/>'
        '<line x1="314" y1="509" x2="326" y2="509" stroke="#22C55E" stroke-width="1.5"/>'
        '<text x="348" y="505" fill="#22C55E" font-size="10" font-weight="bold">POZO A TIERRA (R ≤ 25 Ω)</text>'
        '<line x1="430" y1="120" x2="485" y2="120" stroke="#FFFFFF" stroke-width="1.5"/>'
        '<line x1="485" y1="120" x2="515" y2="106" stroke="#FFFFFF" stroke-width="1.8"/>'
        '<circle cx="517" cy="120" r="2.2" fill="#FFFFFF"/>'
        '<line x1="517" y1="120" x2="560" y2="120" stroke="#FFFFFF" stroke-width="1.5"/>'
        '<rect x="560" y="106" width="28" height="28" fill="#000000" stroke="#00FFFF" stroke-width="1.4"/>'
        '<text x="574" y="124" fill="#00FFFF" font-size="10" font-weight="bold" text-anchor="middle">ID</text>'
        '<text x="500" y="98" fill="#D1D5DB" font-size="9" text-anchor="middle">ITM C1</text>'
        '<text x="574" y="98" fill="#00FFFF" font-size="8.5" text-anchor="middle">30mA</text>'
        '<line x1="588" y1="120" x2="710" y2="120" stroke="#22C55E" stroke-width="1.8"/>'
        '<rect x="710" y="96" width="285" height="48" fill="#000000" stroke="#22C55E" stroke-width="1.4"/>'
        '<text x="722" y="116" fill="#22C55E" font-size="11" font-weight="bold">C-1 : ALUMBRADO / LUMINARIAS</text>'
        '<text x="722" y="133" fill="#D1D5DB" font-size="9.5">Mín. 1.5 / 2.5 mm² • ΔV ≤ 2.5% • PVC-P</text>'
        '<line x1="430" y1="205" x2="485" y2="205" stroke="#FFFFFF" stroke-width="1.5"/>'
        '<line x1="485" y1="205" x2="515" y2="191" stroke="#FFFFFF" stroke-width="1.8"/>'
        '<circle cx="517" cy="205" r="2.2" fill="#FFFFFF"/>'
        '<line x1="517" y1="205" x2="560" y2="205" stroke="#FFFFFF" stroke-width="1.5"/>'
        '<rect x="560" y="191" width="28" height="28" fill="#000000" stroke="#00FFFF" stroke-width="1.4"/>'
        '<text x="574" y="209" fill="#00FFFF" font-size="10" font-weight="bold" text-anchor="middle">ID</text>'
        '<text x="500" y="183" fill="#D1D5DB" font-size="9" text-anchor="middle">ITM C2</text>'
        '<text x="574" y="183" fill="#00FFFF" font-size="8.5" text-anchor="middle">Tipo A</text>'
        '<line x1="588" y1="205" x2="710" y2="205" stroke="#38BDF8" stroke-width="1.8"/>'
        '<rect x="710" y="181" width="285" height="48" fill="#000000" stroke="#38BDF8" stroke-width="1.4"/>'
        '<text x="722" y="201" fill="#38BDF8" font-size="11" font-weight="bold">C-2 : TOMACORRIENTES GENERALES</text>'
        '<text x="722" y="218" fill="#D1D5DB" font-size="9.5">Mín. 2.5 mm² • ID 30mA • ΔV ≤ 2.5%</text>'
        '<line x1="430" y1="290" x2="485" y2="290" stroke="#FFFFFF" stroke-width="1.5"/>'
        '<line x1="485" y1="290" x2="515" y2="276" stroke="#FFFFFF" stroke-width="1.8"/>'
        '<circle cx="517" cy="290" r="2.2" fill="#FFFFFF"/>'
        '<line x1="517" y1="290" x2="710" y2="290" stroke="#FACC15" stroke-width="1.8"/>'
        '<text x="500" y="268" fill="#D1D5DB" font-size="9" text-anchor="middle">ITM ST</text>'
        '<rect x="710" y="266" width="285" height="48" fill="#000000" stroke="#FACC15" stroke-width="1.4"/>'
        '<text x="722" y="286" fill="#FACC15" font-size="11" font-weight="bold">SUB-TABLEROS (PISOS / DEPTOS)</text>'
        '<text x="722" y="303" fill="#D1D5DB" font-size="9.5">ST-1 / ST-2 / ST-3 • Mín. 4.0 mm² THW</text>'
        '<line x1="430" y1="375" x2="485" y2="375" stroke="#9CA3AF" stroke-width="1.5" stroke-dasharray="5,4"/>'
        '<line x1="485" y1="375" x2="515" y2="361" stroke="#9CA3AF" stroke-width="1.6"/>'
        '<circle cx="517" cy="375" r="2.2" fill="#9CA3AF"/>'
        '<line x1="517" y1="375" x2="710" y2="375" stroke="#9CA3AF" stroke-width="1.5" stroke-dasharray="6,4"/>'
        '<text x="500" y="353" fill="#9CA3AF" font-size="9" text-anchor="middle">ITM RES</text>'
        '<rect x="710" y="351" width="285" height="48" fill="#000000" stroke="#9CA3AF" stroke-width="1.2" stroke-dasharray="5,4"/>'
        '<text x="722" y="371" fill="#E5E7EB" font-size="11" font-weight="bold">RESERVA / TERRAZA / ELECTROBOMBA</text>'
        '<text x="722" y="388" fill="#9CA3AF" font-size="9.5">Cargas especiales / futura ampliación</text>'
        '<rect x="690" y="452" width="390" height="88" fill="#000000" stroke="#E5E7EB" stroke-width="1.6"/>'
        '<line x1="690" y1="478" x2="1080" y2="478" stroke="#E5E7EB" stroke-width="1"/>'
        '<line x1="690" y1="508" x2="1080" y2="508" stroke="#E5E7EB" stroke-width="1"/>'
        '<line x1="935" y1="478" x2="935" y2="540" stroke="#E5E7EB" stroke-width="1"/>'
        '<line x1="1010" y1="508" x2="1010" y2="540" stroke="#E5E7EB" stroke-width="1"/>'
        '<text x="702" y="470" fill="#FACC15" font-size="11.5" font-weight="bold">PLANO: DIAGRAMA UNIFILAR GENERAL</text>'
        '<text x="702" y="497" fill="#FFFFFF" font-size="10">INGENIERÍA MECÁNICA ELÉCTRICA</text>'
        '<text x="945" y="497" fill="#00FFFF" font-size="10" font-weight="bold">NORMA: CNE-UTIL.</text>'
        '<text x="702" y="528" fill="#9CA3AF" font-size="9.5">SIMBOLOGÍA: IEC 60617 / CNE</text>'
        '<text x="945" y="528" fill="#FFFFFF" font-size="9.5">ESC: S/E</text>'
        '<text x="1020" y="528" fill="#22C55E" font-size="10" font-weight="bold">IE-01</text>'
        '</svg>'
        '</div>'
    )
    st.markdown(svg_autocad, unsafe_allow_html=True)

# --- BASE DE DATOS DE CONDUCTORES ---
c1 = {"Seccion": 1.5,  "AWG": "16 AWG", "Iz_TW": 15,  "Iz_THW": 18,  "Tubo1F": "15 mm (1/2\")", "Tubo3F": "20 mm (3/4\")", "P_TW": 1.40,  "P_THW": 1.70,  "P_Tubo": 6.50}
c2 = {"Seccion": 2.5,  "AWG": "14 AWG", "Iz_TW": 18,  "Iz_THW": 20,  "Tubo1F": "20 mm (3/4\")", "Tubo3F": "20 mm (3/4\")", "P_TW": 2.10,  "P_THW": 2.40,  "P_Tubo": 6.50}
c3 = {"Seccion": 4.0,  "AWG": "12 AWG", "Iz_TW": 25,  "Iz_THW": 27,  "Tubo1F": "20 mm (3/4\")", "Tubo3F": "20 mm (3/4\")", "P_TW": 3.30,  "P_THW": 3.70,  "P_Tubo": 8.50}
c4 = {"Seccion": 6.0,  "AWG": "10 AWG", "Iz_TW": 35,  "Iz_THW": 38,  "Tubo1F": "20 mm (3/4\")", "Tubo3F": "25 mm (1\")",   "P_TW": 4.90,  "P_THW": 5.40,  "P_Tubo": 8.50}
c5 = {"Seccion": 10.0, "AWG": "8 AWG",  "Iz_TW": 46,  "Iz_THW": 50,  "Tubo1F": "20 mm (3/4\")", "Tubo3F": "25 mm (1\")",   "P_TW": 8.20,  "P_THW": 9.00,  "P_Tubo": 12.00}
c6 = {"Seccion": 16.0, "AWG": "6 AWG",  "Iz_TW": 62,  "Iz_THW": 75,  "Tubo1F": "25 mm (1\")",   "Tubo3F": "35 mm (1 1/4\")","P_TW": 13.00, "P_THW": 14.20, "P_Tubo": 18.00}
c7 = {"Seccion": 25.0, "AWG": "4 AWG",  "Iz_TW": 80,  "Iz_THW": 95,  "Tubo1F": "35 mm (1 1/4\")","Tubo3F": "40 mm (1 1/2\")","P_TW": 20.50, "P_THW": 22.00, "P_Tubo": 24.00}
c8 = {"Seccion": 35.0, "AWG": "2 AWG",  "Iz_TW": 100, "Iz_THW": 120, "Tubo1F": "40 mm (1 1/2\")","Tubo3F": "40 mm (1 1/2\")","P_TW": 28.50, "P_THW": 31.00, "P_Tubo": 24.00}
df_cables = pd.DataFrame((c1, c2, c3, c4, c5, c6, c7, c8))

def calcular_tramo(pot_w, volt, es_3f, long_m, aisl, dv_lim, sec_minima, fp=0.90):
    rho = 0.0175
    In = pot_w / (np.sqrt(3) * volt * fp) if es_3f else pot_w / (volt * fp)
    Id = 1.25 * In
    calibres = (10, 16, 20, 25, 30, 32, 40, 50, 60, 63, 80, 100, 125)
    itm = next((c for c in calibres if c >= Id), 100)
    col_iz = "Iz_THW" if "THW" in aisl else "Iz_TW"
    col_p = "P_THW" if "THW" in aisl else "P_TW"
    k_val = np.sqrt(3) if es_3f else 2.0

    sec_amp = None
    for _, row in df_cables.iterrows():
        if row["Seccion"] >= sec_minima and row[col_iz] >= itm:
            sec_amp = row["Seccion"]
            break

    for _, row in df_cables.iterrows():
        if row["Seccion"] < sec_minima:
            continue
        if row[col_iz] >= itm:
            dv_v = (k_val * Id * rho * long_m) / row["Seccion"]
            dv_p = (dv_v / volt) * 100
            if dv_p <= dv_lim:
                res = row.copy()
                res["In"] = In
                res["Id"] = Id
                res["itm"] = itm
                res["dv_v"] = dv_v
                res["dv_p"] = dv_p
                res["col_iz"] = col_iz
                res["col_p"] = col_p
                res["sec_amp"] = sec_amp
                res["sec_dv"] = row["Seccion"]
                res["criterio"] = "Caída de Tensión (ΔV)" if row["Seccion"] > sec_amp else "Capacidad de Corriente (Ampacidad)"
                return res
    return None

def mostrar_desglose(res, pot_w, volt, es_3f, long_m, dv_lim):
    st.markdown("### 🔍 Desglose del Cálculo: Ampacidad vs. Caída de Tensión")
    d1, d2, d3 = st.columns(3)
    d1.info(f"**1. Por Ampacidad (Corriente):**\n- Corriente diseño ($I_d$): **{res['Id']:.2f} A**\n- Llave ITM elegida: **{int(res['itm'])} A**\n- Calibre mínimo requerido: **{res['sec_amp']} mm²**")
    d2.warning(f"**2. Por Caída de Tensión (ΔV):**\n- Distancia: **{long_m} m** (Lím: {dv_lim}%)\n- Caída obtenida: **{res['dv_v']:.2f} V ({res['dv_p']:.2f}%)**\n- Calibre mínimo requerido: **{res['sec_dv']} mm²**")
    d3.success(f"**3. Criterio Ganador (Se elige el mayor):**\n- Mandó: **{res['criterio']}**\n- Sección final instalada: **{res['Seccion']} mm²**")

    with st.expander("📐 Ver fórmulas matemáticas paso a paso de este tramo"):
        st.latex(rf"I = \frac{{{pot_w:.0f}}}{{{'1.732 × ' if es_3f else ''}{volt} × 0.90}} = {res['In']:.2f}\text{{ A}} \quad \rightarrow \quad I_d = 1.25 \times {res['In']:.2f} = \mathbf{{{res['Id']:.2f}\text{{ A}}}}")
        st.latex(rf"\Delta V = \frac{{{'1.732' if es_3f else '2'} \times {res['Id']:.2f} \times 0.0175 \times {long_m}}}{{{res['Seccion']}}} = \mathbf{{{res['dv_v']:.2f}\text{{ V}} ({res['dv_p']:.2f}\%)}} \le {dv_lim}\%")

# --- PESTAÑAS ---
t_lum_calc, t_md, t_tramo1, t_tramo2, t_tramo3, t_resumen, t_equipos = st.tabs((
    "💡 1. Luminotecnia",
    "📊 2. Máxima Demanda",
    "🔌 3. Alimentador",
    "🔦 4. Luminarias",
    "🔋 5. Tomacorrientes",
    "💰 6. Presupuesto",
    "🧰 7. Equipos"
))

with t_lum_calc:
    st.subheader("Cálculo de Iluminación Interior — Método de los Lúmenes (EM.010 / Guía UP)")
    op_lum1 = "Ejemplo Guía UP: Aula de Clases (10m × 6m × 3.5m | 500 Lux)"
    op_lum2 = "Sala / Comedor Vivienda (5m × 4m × 2.8m | 150 Lux)"
    op_lum3 = "Dormitorio (4m × 3.5m × 2.8m | 100 Lux)"
    op_lum4 = "Cocina / Lavandería (4m × 3m × 2.8m | 300 Lux)"
    op_lum5 = "Oficina / Estudio (6m × 5m × 3.0m | 500 Lux)"
    preset_lum = st.selectbox("Cargar ambiente preconfigurado:", (op_lum1, op_lum2, op_lum3, op_lum4, op_lum5))

    if "Aula" in preset_lum:
        def_a, def_b, def_H, def_hp, def_d, def_E, def_flujo, def_pot, def_cu, def_fm = 6.0, 10.0, 3.5, 0.85, 0.0, 500, 6200.0, 55.0, 0.69, 0.80
    elif "Sala" in preset_lum:
        def_a, def_b, def_H, def_hp, def_d, def_E, def_flujo, def_pot, def_cu, def_fm = 4.0, 5.0, 2.8, 0.80, 0.0, 150, 1800.0, 18.0, 0.55, 0.80
    elif "Dormitorio" in preset_lum:
        def_a, def_b, def_H, def_hp, def_d, def_E, def_flujo, def_pot, def_cu, def_fm = 3.5, 4.0, 2.8, 0.80, 0.0, 100, 1500.0, 15.0, 0.55, 0.80
    elif "Cocina" in preset_lum:
        def_a, def_b, def_H, def_hp, def_d, def_E, def_flujo, def_pot, def_cu, def_fm = 3.0, 4.0, 2.8, 0.80, 0.0, 300, 2400.0, 24.0, 0.60, 0.80
    else:
        def_a, def_b, def_H, def_hp, def_d, def_E, def_flujo, def_pot, def_cu, def_fm = 5.0, 6.0, 3.0, 0.80, 0.0, 500, 4500.0, 40.0, 0.65, 0.80

    cl1, cl2, cl3 = st.columns(3)
    with cl1:
        st.markdown("**1. Dimensiones del Local**")
        ancho_a = st.number_input("Ancho del local a (m)", 1.0, 50.0, def_a, 0.5)
        largo_b = st.number_input("Largo del local b (m)", 1.0, 50.0, def_b, 0.5)
        altura_H = st.number_input("Altura total piso-techo H (m)", 2.0, 10.0, def_H, 0.1)
        alt_plano = st.number_input("Altura plano de trabajo h' (m)", 0.0, 1.5, def_hp, 0.05)
        susp_d = st.number_input("Suspensión luminaria desde techo d (m)", 0.0, 2.0, def_d, 0.1)

    with cl2:
        st.markdown("**2. Nivel de Iluminación y Luminaria**")
        E_req = st.number_input("Iluminancia media requerida Em (Lux)", 50, 1000, def_E, 50)
        flujo_lampara = st.number_input("Flujo luminoso por luminaria ΦL (lm)", 500.0, 20000.0, def_flujo, 100.0)
        pot_unidad_w = st.number_input("Potencia por luminaria (W)", 5.0, 200.0, def_pot, 1.0)
        st.selectbox("Reflexión Techo", ("0.7 (Blanco / Claro)", "0.5 (Medio)", "0.3 (Oscuro)"))
        st.selectbox("Reflexión Paredes", ("0.5 (Claro)", "0.3 (Medio)", "0.1 (Oscuro)"))

    with cl3:
        st.markdown("**3. Coeficientes de Cálculo**")
        cu_val = st.number_input("Factor de Utilización (Cu - Tabla fabricante)", 0.20, 0.90, def_cu, 0.01)
        fm_val = st.selectbox("Factor de Mantenimiento (Fm)", (0.80, 0.60), index=0)
        refl_suelo = st.slider("Reflectancia suelo/plano ρ (para Luminancia)", 0.10, 0.50, 0.30, 0.05)

    h_util = max(0.5, altura_H - alt_plano - susp_d)
    S_area = ancho_a * largo_b
    K_indice = (ancho_a * largo_b) / (h_util * (ancho_a + largo_b))
    flujo_total_lm = (E_req * S_area) / (cu_val * fm_val)
    N_exacto = flujo_total_lm / flujo_lampara
    N_luminarias = int(np.ceil(N_exacto))

    n_ancho = max(1, int(round(np.sqrt(N_luminarias * (ancho_a / largo_b)))))
    n_largo = int(np.ceil(N_luminarias / n_ancho))
    N_instalado = n_ancho * n_largo

    E_real = (N_instalado * flujo_lampara * cu_val * fm_val) / S_area
    L_luminancia = (E_real * refl_suelo) / np.pi
    pot_total_lum_w = N_instalado * pot_unidad_w

    st.divider()
    m_l1, m_l2, m_l3, m_l4, m_l5 = st.columns(5)
    m_l1.metric("Altura útil h / Índice K", f"h = {h_util:.2f} m", f"Índice K = {K_indice:.2f}")
    m_l2.metric("Flujo Total Requerido ΦT", f"{flujo_total_lm:,.0f} lm", f"N exacto = {N_exacto:.2f}")
    m_l3.metric("Luminarias a Instalar", f"{N_instalado} und", f"Distribución: {n_ancho} × {n_largo}")
    m_l4.metric("Iluminancia / Luminancia", f"{E_real:.0f} Lux", f"Luminancia: {L_luminancia:.1f} cd/m²")
    m_l5.metric("Potencia Total Alumbrado", f"{pot_total_lum_w:.0f} W", f"{pot_total_lum_w/1000:.2f} kW")

    with st.expander("📐 Ver memoria matemática paso a paso (Guía Luminotecnia)"):
        st.latex(rf"1.\ h = H - h' - d = {altura_H} - {alt_plano} - {susp_d} = \mathbf{{{h_util:.2f}\text{{ m}}}} \quad ; \quad K = \frac{{a \cdot b}}{{h(a+b)}} = \frac{{{ancho_a} \times {largo_b}}}{{{h_util:.2f}({ancho_a}+{largo_b})}} = \mathbf{{{K_indice:.2f}}}")
        st.latex(rf"2.\ \Phi_T = \frac{{E_m \cdot S}}{{C_u \cdot F_m}} = \frac{{{E_req} \times {S_area:.1f}}}{{{cu_val} \times {fm_val}}} = \mathbf{{{flujo_total_lm:,.1f}\text{{ lm}}}} \quad ; \quad N = \frac{{\Phi_T}}{{\Phi_L}} = \frac{{{flujo_total_lm:,.1f}}}{{{flujo_lampara}}} = \mathbf{{{N_exacto:.2f} \rightarrow {N_instalado}\text{{ lum.}}}}")
        st.latex(rf"3.\ E_{{real}} = \frac{{{N_instalado} \times {flujo_lampara} \times {cu_val} \times {fm_val}}}{{{S_area:.1f}}} = \mathbf{{{E_real:.1f}\text{{ Lux}}}} \ge {E_req}\text{{ Lux}} \checkmark \quad ; \quad L = \frac{{E_{{real}} \cdot \rho}}{{\pi}} = \mathbf{{{L_luminancia:.1f}\text{{ cd/m}}^2}}")

    st.markdown("**🗺️ Distribución referencial en planta (con cotas):**")
    puntos_svg = ""
    for i in range(n_largo):
        for j in range(n_ancho):
            cx = (j + 0.5) * (440 / n_ancho)
            cy = (i + 0.5) * (210 / n_largo)
            puntos_svg += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="14" fill="#FACC1533"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="#FACC15" stroke="#FFFFFF" stroke-width="2"/>'
    svg_planta = (
        '<div style="text-align:center; background:#0F172A; padding:14px; border-radius:14px; border:1px solid #334155; margin-bottom:14px;">'
        '<svg width="520" height="260" viewBox="-45 -22 530 265" xmlns="http://www.w3.org/2000/svg">'
        '<rect x="0" y="0" width="440" height="210" fill="#1E293B" stroke="#38BDF8" stroke-width="3.5" rx="6"/>'
        f'{puntos_svg}'
        f'<text x="220" y="232" fill="#E2E8F0" font-size="13" font-weight="bold" text-anchor="middle">Ancho a = {ancho_a} m  •  {n_ancho} × {n_largo} ({N_instalado} luminarias)</text>'
        f'<text x="-20" y="105" fill="#7DD3FC" font-size="13" font-weight="bold" text-anchor="middle" transform="rotate(-90 -20 105)">Largo b = {largo_b} m</text>'
        '</svg>'
        '</div>'
    )
    st.markdown(svg_planta, unsafe_allow_html=True)

    if st.button("➡️ Enviar Potencia de Alumbrado al Tramo 4 (Luminarias)", type="primary"):
        st.session_state.pot_alumbrado_w = pot_total_lum_w
        st.toast(f"Potencia ({pot_total_lum_w:.0f} W) enviada al circuito de Luminarias.", icon="💡")

with t_md:
    st.subheader("Cálculo de la Potencia Instalada, Máxima Demanda y Potencia a Contratar")
    op1 = "1. Cuadro de Cargas: Considerando las cargas realmente a instalarse"
    op2 = "2. Cuadro de Cargas: Vivienda Unifamiliar por Área Techada (Regla 050-200)"
    op3 = "3. Edificio / Vivienda Multifamiliar + Terraza (Regla 050-202)"
    met_md = st.radio("Selecciona el método del Cuadro de Cargas (Excel Oficial):", (op1, op2, op3), index=0, horizontal=False)

    if "1. Cuadro" in met_md:
        st.info("📋 **Método 1:** Edita la **Cantidad**, **Carga Unitaria (W)** o **Factor de Demanda** directamente en la tabla:")
        c1_m1 = {"Circuito": "C1", "Descripción": "Alumbrado 1er piso", "Cantidad": 6, "Carga Unitaria (W)": 50.0, "Factor de Demanda": 1.0}
        c2_m1 = {"Circuito": "C2", "Descripción": "Tomacorrientes 1er piso", "Cantidad": 4, "Carga Unitaria (W)": 150.0, "Factor de Demanda": 1.0}
        c3_m1 = {"Circuito": "C3", "Descripción": "Cocina Eléctrica", "Cantidad": 1, "Carga Unitaria (W)": 5600.0, "Factor de Demanda": 1.0}
        c4_m1 = {"Circuito": "C4", "Descripción": "Calentador de Agua", "Cantidad": 1, "Carga Unitaria (W)": 1180.0, "Factor de Demanda": 1.0}
        c5_m1 = {"Circuito": "C5", "Descripción": "Lavadora", "Cantidad": 1, "Carga Unitaria (W)": 1000.0, "Factor de Demanda": 1.0}
        c6_m1 = {"Circuito": "C6", "Descripción": "Electrobomba", "Cantidad": 1, "Carga Unitaria (W)": 373.0, "Factor de Demanda": 1.0}
        c7_m1 = {"Circuito": "C7", "Descripción": "Reserva", "Cantidad": 1, "Carga Unitaria (W)": 1500.0, "Factor de Demanda": 1.0}

        df_m1_base = pd.DataFrame((c1_m1, c2_m1, c3_m1, c4_m1, c5_m1, c6_m1, c7_m1))
        df_m1_base["Potencia Instalada (W)"] = df_m1_base["Cantidad"] * df_m1_base["Carga Unitaria (W)"]
        df_m1_base["Máxima Demanda (W)"] = df_m1_base["Potencia Instalada (W)"] * df_m1_base["Factor de Demanda"]

        df_m1 = st.data_editor(df_m1_base, num_rows="dynamic", use_container_width=True, hide_index=True, disabled=("Potencia Instalada (W)", "Máxima Demanda (W)"))
        df_m1["Potencia Instalada (W)"] = (df_m1["Cantidad"] * df_m1["Carga Unitaria (W)"]).round(2)
        df_m1["Máxima Demanda (W)"] = (df_m1["Potencia Instalada (W)"] * df_m1["Factor de Demanda"]).round(2)

        pi_tot = df_m1["Potencia Instalada (W)"].sum()
        md_tot_w = df_m1["Máxima Demanda (W)"].sum()
        md_tot_kw = md_tot_w / 1000.0

        c1_k, c2_k, c3_k, c4_k = st.columns(4)
        c1_k.metric("TOTAL Potencia Instalada", f"{pi_tot:,.0f} W", f"{pi_tot/1000:.3f} kW")
        c2_k.metric("TOTAL Máxima Demanda (M.D.)", f"{md_tot_w:,.0f} W", f"{md_tot_kw:.3f} kW")
        fs_val = c3_k.number_input("Factor de Simultaneidad (F.S.)", 0.50, 1.00, 0.80, 0.05)
        pot_contratar = round(md_tot_kw * fs_val, 2)
        c4_k.metric("POTENCIA A CONTRATAR", f"{pot_contratar:.2f} kW", f"M.D. ({md_tot_kw:.3f}) × F.S. ({fs_val})")

    elif "2. Cuadro" in met_md:
        st.info("📐 **Método 2 (Regla 050-200):** Desglose automático por tramos de 90 m² (Primeros 90 m² = 2,500 W; cada 90 m² o fracción adicional = 1,000 W).")
        ca1, ca2, ca3, ca4 = st.columns(4)
        area_tot = ca1.number_input("Área Techada Total (m²)", 30.0, 1000.0, 250.0, 10.0)
        base_90 = ca2.selectbox("Carga primeros 90 m² (W)", (2500.0, 1500.0), index=0)
        w_lav = ca3.number_input("Lavadora (W)", 0.0, 5000.0, 1000.0, 100.0)
        w_cal = ca4.number_input("Calentador de agua (W)", 0.0, 6000.0, 1500.0, 100.0)

        filas_m2 = list()
        filas_m2.append({"Circuito": "C1", "Descripción": "Alumbrado y tomacorrientes", "Cantidad / Tramo": "Primeros 90 m²", "Carga Unitaria (W)": base_90, "Potencia Instalada (W)": base_90, "Factor de Demanda": 1.0, "Máxima Demanda (W)": base_90})
        rest = max(0.0, area_tot - 90.0)
        idx = 2
        while rest > 0:
            tr = min(90.0, rest)
            filas_m2.append({"Circuito": f"C{idx}", "Descripción": "Alumbrado y tomacorrientes", "Cantidad / Tramo": f"Siguientes {tr:.0f} m²", "Carga Unitaria (W)": 1000.0, "Potencia Instalada (W)": 1000.0, "Factor de Demanda": 1.0, "Máxima Demanda (W)": 1000.0})
            rest -= tr
            idx += 1
        if w_lav > 0:
            filas_m2.append({"Circuito": f"C{idx}", "Descripción": "Lavadora", "Cantidad / Tramo": "1", "Carga Unitaria (W)": w_lav, "Potencia Instalada (W)": w_lav, "Factor de Demanda": 1.0, "Máxima Demanda (W)": w_lav})
            idx += 1
        if w_cal > 0:
            filas_m2.append({"Circuito": f"C{idx}", "Descripción": "Calentador de agua", "Cantidad / Tramo": "1", "Carga Unitaria (W)": w_cal, "Potencia Instalada (W)": w_cal, "Factor de Demanda": 1.0, "Máxima Demanda (W)": w_cal})
            idx += 1

        df_m2 = pd.DataFrame(filas_m2)
        st.dataframe(df_m2, use_container_width=True, hide_index=True)

        pi_tot = df_m2["Potencia Instalada (W)"].sum()
        md_tot_w = df_m2["Máxima Demanda (W)"].sum()
        md_tot_kw = md_tot_w / 1000.0

        c1_k, c2_k, c3_k, c4_k = st.columns(4)
        c1_k.metric("TOTAL Potencia Instalada", f"{pi_tot:,.0f} W", f"{pi_tot/1000:.3f} kW")
        c2_k.metric("TOTAL Máxima Demanda (M.D.)", f"{md_tot_w:,.0f} W", f"{md_tot_kw:.3f} kW")
        fs_val = c3_k.number_input("Factor de Simultaneidad (F.S.)", 0.50, 1.00, 0.85, 0.05)
        pot_contratar = round(md_tot_kw * fs_val, 2)
        c4_k.metric("POTENCIA A CONTRATAR", f"{pot_contratar:.2f} kW", f"M.D. ({md_tot_kw:.3f}) × F.S. ({fs_val})")

    else:
        st.info("🏢 **Método 3 (Edificio / Multifamiliar - Regla 050-202):** Calcula la demanda de cualquier cantidad de pisos o departamentos (escala 100%, 65%, 40%, 30%, 25%) más **Terraza / Azotea** y **Servicios Generales**.")
        ce1, ce2, ce3, ce4 = st.columns(4)
        n_deptos = ce1.number_input("N° de Pisos / Departamentos", 1, 50, 3, 1)
        md_depto_kw = ce2.number_input("M.D. por Piso / Depto (kW)", 1.0, 20.0, 5.0, 0.5)
        w_terraza = ce3.number_input("Terraza / Azotea (Luces + Tomas + Parrilla) (W)", 0.0, 15000.0, 2500.0, 250.0)
        w_sg = ce4.number_input("Servicios Generales (Electrobomba + Pasadizos) (W)", 0.0, 20000.0, 1500.0, 250.0)

        filas_ed = list()
        rest_d = int(n_deptos)
        md_u = md_depto_kw * 1000.0

        tramos_cne = (
            ("1er Piso / Depto (Mayor carga)", 1, 1.00),
            ("Siguientes 2 Pisos / Deptos", 2, 0.65),
            ("Siguientes 2 Pisos / Deptos", 2, 0.40),
            ("Siguientes 15 Pisos / Deptos", 15, 0.30),
            ("Resto de Pisos / Deptos", 999, 0.25)
        )
        for nombre_tr, cant_max, fd in tramos_cne:
            if rest_d <= 0:
                break
            toma = min(rest_d, cant_max)
            pi_tr = toma * md_u
            md_tr = pi_tr * fd
            filas_ed.append({"Concepto": nombre_tr, "Cant.": toma, "Pot. Unitaria (W)": md_u, "Pot. Instalada (W)": pi_tr, "Factor Demanda": fd, "Máx. Demanda (W)": md_tr})
            rest_d -= toma

        if w_terraza > 0:
            filas_ed.append({"Concepto": "Terraza / Azotea (Área social y lavandería)", "Cant.": 1, "Pot. Unitaria (W)": w_terraza, "Pot. Instalada (W)": w_terraza, "Factor Demanda": 0.75, "Máx. Demanda (W)": w_terraza * 0.75})
        if w_sg > 0:
            filas_ed.append({"Concepto": "Servicios Generales (Electrobomba + Pasadizos)", "Cant.": 1, "Pot. Unitaria (W)": w_sg, "Pot. Instalada (W)": w_sg, "Factor Demanda": 0.75, "Máx. Demanda (W)": w_sg * 0.75})

        df_ed = pd.DataFrame(filas_ed)
        st.dataframe(df_ed, use_container_width=True, hide_index=True)

        pi_tot = df_ed["Pot. Instalada (W)"].sum()
        md_tot_w = df_ed["Máx. Demanda (W)"].sum()
        md_tot_kw = md_tot_w / 1000.0

        c1_k, c2_k, c3_k, c4_k = st.columns(4)
        c1_k.metric("TOTAL Potencia Instalada", f"{pi_tot:,.0f} W", f"{pi_tot/1000:.2f} kW")
        c2_k.metric("TOTAL Máxima Demanda (M.D.)", f"{md_tot_w:,.0f} W", f"{md_tot_kw:.2f} kW")
        fs_val = c3_k.number_input("Factor de Simultaneidad (F.S.)", 0.50, 1.00, 1.00, 0.05)
        pot_contratar = round(md_tot_kw * fs_val, 2)
        c4_k.metric("POTENCIA A CONTRATAR", f"{pot_contratar:.2f} kW", f"{n_deptos} Pisos + Terraza")

        st.session_state.md_depto_kw = md_depto_kw
        st.session_state.pot_terraza_w = w_terraza

    if st.button("➡️ Enviar Potencia a Contratar al Tramo 3 (Alimentador)", type="primary"):
        st.session_state.md_total_kw = pot_contratar
        st.toast(f"Potencia ({pot_contratar:.2f} kW) enviada al Alimentador Principal.", icon="🔌")

with t_tramo1:
    st.subheader("🔌 Tramo 1: Alimentador Principal (Medidor → Tablero General TG)")
    st.info("📏 **Regla CNE 050-102:** Caída de tensión máxima **1.5%** en alimentador y sección mínima **4.0 mm²**.")

    a1, a2, a3, a4 = st.columns(4)
    pot_alim_kw = a1.number_input("Potencia a Contratar / MD Tablero (kW)", 0.5, 150.0, float(st.session_state.md_total_kw), 0.1)
    sist_alim = a2.selectbox("Acometida / Sistema", ("Monofásico (220 V)", "Trifásico (220 V)", "Trifásico (380 V)"), index=1)
    long_alim = a3.number_input("Distancia Medidor → Tablero (m)", 1.0, 200.0, 15.0, 1.0)
    aisl_alim = a4.selectbox("Cable Alimentador", ("THW (75°C - Recomendado)", "TW (60°C)"))

    es_3f_a = "Trifásico" in sist_alim
    V_a = 380 if "380" in sist_alim else 220
    res_alim = calcular_tramo(pot_alim_kw * 1000, V_a, es_3f_a, long_alim, aisl_alim, dv_lim=1.5, sec_minima=4.0)

    if res_alim is None:
        st.error("⚠️ Supera 35 mm². Cambia a sistema Trifásico 380V o reduce la distancia.")
    else:
        sec_a = res_alim["Seccion"]
        tubo_a = res_alim["Tubo3F"] if es_3f_a else res_alim["Tubo1F"]
        itm_a = int(res_alim["itm"])
        polos_a = "3P" if es_3f_a else "2P"
        hilos_a = 5 if es_3f_a else 3
        espec_a = f"3 x {sec_a} + 1 x {sec_a}(N) + 1 x {sec_a}(T) mm²" if es_3f_a else f"2 x {sec_a} + 1 x {sec_a}(T) mm²"

        ka1, ka2, ka3, ka4 = st.columns(4)
        ka1.metric("Sección Cable Alimentador", f"{sec_a} mm² ({res_alim['AWG']})", f"Soporta {res_alim[res_alim['col_iz']]} A")
        ka2.metric("Llave General Tablero (ITM)", f"{polos_a} {itm_a} A", f"Corriente diseño: {res_alim['Id']:.1f} A")
        ka3.metric("Tubo PVC-P Alimentador", f"Ø {tubo_a}", f"Tramo de {long_alim} m")
        ka4.metric("Caída de Voltaje (ΔV)", f"{res_alim['dv_p']:.2f} %", "Límite alimentador: 1.50%")

        st.success(f"**Especificación Tramo Medidor → TG:** {espec_a} en tubería PVC-P Ø {tubo_a}")
        mostrar_desglose(res_alim, pot_alim_kw * 1000, V_a, es_3f_a, long_alim, 1.5)

    st.divider()
    st.subheader("🏢 Conductores Sub-Alimentadores por Piso / Departamento + Terraza")
    st.caption("Cálculo independiente desde el Tablero General (TG) hacia el sub-tablero de cada nivel (ΔV máx. 2.5%, mín. 4.0 mm²).")

    sp1, sp2, sp3, sp4 = st.columns(4)
    l_piso1 = sp1.number_input("Distancia TG → Piso 1 (m)", 1.0, 100.0, 8.0, 1.0)
    l_piso2 = sp2.number_input("Distancia TG → Piso 2 (m)", 1.0, 100.0, 12.0, 1.0)
    l_piso3 = sp3.number_input("Distancia TG → Piso 3 (m)", 1.0, 100.0, 16.0, 1.0)
    l_terraza = sp4.number_input("Distancia TG → Terraza (m)", 1.0, 100.0, 20.0, 1.0)

    p_niveles = (
        ("Piso 1 / Depto 1", float(st.session_state.md_depto_kw) * 1000.0, l_piso1),
        ("Piso 2 / Depto 2", float(st.session_state.md_depto_kw) * 1000.0, l_piso2),
        ("Piso 3 / Depto 3", float(st.session_state.md_depto_kw) * 1000.0, l_piso3),
        ("Terraza / Azotea", float(st.session_state.pot_terraza_w), l_terraza),
    )

    filas_sub = list()
    for nom_n, pot_n, long_n in p_niveles:
        r_n = calcular_tramo(pot_n, 220, False, long_n, aisl_alim, dv_lim=2.5, sec_minima=4.0)
        if r_n is not None:
            filas_sub.append({
                "Nivel / Sub-Tablero": nom_n,
                "Potencia (W)": f"{pot_n:,.0f} W",
                "Dist. (m)": long_n,
                "Cable Monofásico 220V": f"2 x {r_n['Seccion']} + 1 x {r_n['Seccion']}(T) mm² ({r_n['AWG']})",
                "Tubo PVC-P": f"Ø {r_n['Tubo1F']}",
                "Llave ITM": f"2P {int(r_n['itm'])} A",
                "ΔV (%)": f"{r_n['dv_p']:.2f} %"
            })
    if filas_sub:
        st.dataframe(pd.DataFrame(filas_sub), use_container_width=True, hide_index=True)

with t_tramo2:
    st.subheader("🔦 Tramo 2: Circuito Derivado de Luminarias / Alumbrado")
    st.info("💡 **Regla CNE 030-002 y 050-102:** Sección mínima **1.5 mm² o 2.5 mm²**, caída de tensión máxima **2.5%** y protección Diferencial 30mA.")

    l1, l2, l3, l4 = st.columns(4)
    pot_lum_w = l1.number_input("Potencia total luminarias (W)", 50.0, 5000.0, float(st.session_state.pot_alumbrado_w), 50.0)
    long_lum = l2.number_input("Longitud circuito luces (m)", 1.0, 150.0, 22.0, 1.0)
    sec_min_l = l3.selectbox("Sección mínima exigida (mm²)", (1.5, 2.5), index=1)
    aisl_lum = l4.selectbox("Aislamiento cable luces", ("TW (60°C)", "THW (75°C)"))

    res_lum = calcular_tramo(pot_lum_w, 220, False, long_lum, aisl_lum, dv_lim=2.5, sec_minima=sec_min_l)

    if res_lum is None:
        st.error("⚠️ Divide las luminarias en 2 circuitos independientes.")
    else:
        sec_l = res_lum["Seccion"]
        tubo_l = res_lum["Tubo1F"]
        itm_l = int(res_lum["itm"])
        espec_l = f"2 x {sec_l} + 1 x {sec_l}(T) mm²"

        kl_1, kl_2, kl_3, kl_4 = st.columns(4)
        kl_1.metric("Sección Cable Luces", f"{sec_l} mm² ({res_lum['AWG']})", f"Soporta {res_lum[res_lum['col_iz']]} A")
        kl_2.metric("Llave ITM Luces", f"2P {itm_l} A", f"Curva B/C • In: {res_lum['In']:.2f} A")
        kl_3.metric("Diferencial Protección", "2P 25 A / 30 mA", "Obligatorio Regla 020-132")
        kl_4.metric("Caída de Voltaje (ΔV)", f"{res_lum['dv_p']:.2f} %", f"Tubo: Ø {tubo_l} (Lím 2.5%)")

        st.success(f"**Especificación Circuito Luminarias:** {espec_l} en tubería PVC-P Ø {tubo_l}")
        mostrar_desglose(res_lum, pot_lum_w, 220, False, long_lum, 2.5)

with t_tramo3:
    st.subheader("🔋 Tramo 3: Circuito Derivado de Tomacorrientes / Cargas Especiales")
    st.info("🔌 **Regla CNE 030-002:** En tomacorrientes la sección mínima obligatoria es **2.5 mm²**, caída máxima **2.5%** y diferencial **Tipo A de 30 mA**.")

    t1, t2, t3, t4 = st.columns(4)
    nom_toma = t1.text_input("Nombre del circuito", "C-2 Tomacorrientes Generales")
    pot_toma_w = t2.number_input("Potencia del circuito (W)", 200.0, 12000.0, 2500.0, 100.0)
    long_toma = t3.number_input("Longitud circuito tomacorrientes (m)", 1.0, 150.0, 25.0, 1.0)
    aisl_toma = t4.selectbox("Aislamiento cable tomacorrientes", ("TW (60°C)", "THW (75°C)"))

    res_toma = calcular_tramo(pot_toma_w, 220, False, long_toma, aisl_toma, dv_lim=2.5, sec_minima=2.5)

    if res_toma is None:
        st.error("⚠️ Carga muy alta para circuito derivado. Divide en dos circuitos.")
    else:
        sec_t = res_toma["Seccion"]
        tubo_t = res_toma["Tubo1F"]
        itm_t = int(res_toma["itm"])
        id_t = 40 if itm_t > 25 else 25
        espec_t = f"2 x {sec_t} + 1 x {sec_t}(T) mm²"

        kt_1, kt_2, kt_3, kt_4 = st.columns(4)
        kt_1.metric("Sección Cable Tomacorrientes", f"{sec_t} mm² ({res_toma['AWG']})", f"Soporta {res_toma[res_toma['col_iz']]} A")
        kt_2.metric("Llave ITM Tomacorrientes", f"2P {itm_t} A", f"Curva C • In: {res_toma['In']:.2f} A")
        kt_3.metric("Diferencial Tipo A", f"2P {id_t} A / 30 mA", "Protección contra fugas")
        kt_4.metric("Caída de Voltaje (ΔV)", f"{res_toma['dv_p']:.2f} %", f"Tubo: Ø {tubo_t} (Lím 2.5%)")

        st.success(f"**Especificación {nom_toma}:** {espec_t} en tubería PVC-P Ø {tubo_t}")
        mostrar_desglose(res_toma, pot_toma_w, 220, False, long_toma, 2.5)

with t_resumen:
    st.subheader("💰 Presupuesto Consolidado de Materiales (Todos los Tramos en Soles)")
    if res_alim is not None and res_lum is not None and res_toma is not None:
        m_alim = round(long_alim * hilos_a * 1.10, 1)
        t_alim = int(np.ceil((long_alim * 1.10) / 3.0))
        c_alim = round(m_alim * res_alim[res_alim["col_p"]] + t_alim * res_alim["P_Tubo"] + (45.0 * (1.6 if es_3f_a else 1.0)), 2)

        m_lum = round(long_lum * 3 * 1.10, 1)
        t_lum = int(np.ceil((long_lum * 1.10) / 3.0))
        c_lum = round(m_lum * res_lum[res_lum["col_p"]] + t_lum * res_lum["P_Tubo"] + 32.0 + 115.0, 2)

        m_toma = round(long_toma * 3 * 1.10, 1)
        t_toma = int(np.ceil((long_toma * 1.10) / 3.0))
        c_toma = round(m_toma * res_toma[res_toma["col_p"]] + t_toma * res_toma["P_Tubo"] + 35.0 + 125.0, 2)

        f1 = {"Tramo de Instalación": "1. Alimentador (Medidor → Tablero)", "Cable + Tierra": espec_a, "Metros Cable": f"{m_alim} m", "Tubos PVC (3m)": t_alim, "Protecciones": f"ITM {polos_a} {itm_a}A", "Costo Est. (S/)": c_alim}
        f2 = {"Tramo de Instalación": "2. Circuito Luminarias (Alumbrado)", "Cable + Tierra": espec_l, "Metros Cable": f"{m_lum} m", "Tubos PVC (3m)": t_lum, "Protecciones": f"ITM 2P {itm_l}A + ID 30mA", "Costo Est. (S/)": c_lum}
        f3 = {"Tramo de Instalación": f"3. {nom_toma}", "Cable + Tierra": espec_t, "Metros Cable": f"{m_toma} m", "Tubos PVC (3m)": t_toma, "Protecciones": f"ITM 2P {itm_t}A + ID Tipo A", "Costo Est. (S/)": c_toma}

        df_obra = pd.DataFrame((f1, f2, f3))
        st.dataframe(df_obra, use_container_width=True, hide_index=True)

        total_general_s = df_obra["Costo Est. (S/)"].sum()
        col_tot, col_chart = st.columns((1, 2))
        with col_tot:
            st.metric("PRESUPUESTO TOTAL DE MATERIALES", f"S/ {total_general_s:,.2f}", "Incluye 10% holgura en cables y tubos")
            st.download_button("📥 Descargar Resumen en Excel (CSV)", df_obra.to_csv(index=False).encode("utf-8-sig"), "Resumen_Obra_Tramos_CNE.csv", "text/csv", type="primary")
        with col_chart:
            st.markdown("**📊 Distribución de costos por tramo (S/):**")
            st.bar_chart(df_obra.set_index("Tramo de Instalación")["Costo Est. (S/)"])

        st.divider()
        st.subheader("🧠 ¿Por qué cada tramo lleva cables y llaves distintas?")
        j1, j2, j3 = st.columns(3)
        j1.info("**1. Medidor → Tablero:**\nTransporta toda la energía contratada. Exige cable grueso (mín. 4 mm²) y pérdida máxima de 1.5% para garantizar buen voltaje en toda la edificación.")
        j2.success("**2. Circuito Luminarias:**\nConsume poca corriente. Usa cable de 1.5 o 2.5 mm² y llave de 10A/16A para proteger portalámparas y drivers LED.")
        j3.warning("**3. Circuito Tomacorrientes:**\nSoporta electrodomésticos de alto consumo. Por norma CNE exige mínimo 2.5 mm² y diferencial Tipo A de 30 mA para proteger vidas.")

with t_equipos:
    st.subheader("🧰 Galería Técnica de Equipos de Protección y Maniobra")
    st.caption("Ilustraciones esquemáticas integradas (sin depender de internet ni archivos externos).")

    eq1, eq2, eq3, eq4 = st.columns(4)

    with eq1:
        svg_itm = (
            '<div style="text-align:center; background:#0F172A; padding:14px; border-radius:12px; border:1px solid #334155;">'
            '<svg width="160" height="210" viewBox="0 0 160 210" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="20" y="15" width="120" height="180" rx="10" fill="#E2E8F0" stroke="#64748B" stroke-width="3"/>'
            '<circle cx="50" cy="35" r="9" fill="#475569"/><circle cx="110" cy="35" r="9" fill="#475569"/>'
            '<circle cx="50" cy="175" r="9" fill="#475569"/><circle cx="110" cy="175" r="9" fill="#475569"/>'
            '<rect x="40" y="55" width="80" height="22" rx="4" fill="#1E293B"/>'
            '<text x="80" y="71" fill="#F8FAFC" font-size="12" font-weight="bold" text-anchor="middle">ITM 2P C20</text>'
            '<rect x="38" y="92" width="84" height="44" rx="6" fill="#0F172A"/>'
            '<rect x="52" y="100" width="56" height="22" rx="4" fill="#2563EB"/>'
            '<text x="80" y="116" fill="#FFFFFF" font-size="11" font-weight="bold" text-anchor="middle">I - ON</text>'
            '<text x="80" y="155" fill="#0F172A" font-size="11" font-weight="bold" text-anchor="middle">220V~ 6kA</text>'
            '</svg>'
            '<p style="color:#FBBF24; font-weight:bold; margin:8px 0 4px 0;">Interruptor Termomagnético</p>'
            '<p style="color:#CBD5E1; font-size:0.82rem; margin:0;">Protege los cables contra sobrecargas y cortocircuitos.</p>'
            '</div>'
        )
        st.markdown(svg_itm, unsafe_allow_html=True)

    with eq2:
        svg_id = (
            '<div style="text-align:center; background:#0F172A; padding:14px; border-radius:12px; border:1px solid #334155;">'
            '<svg width="160" height="210" viewBox="0 0 160 210" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="20" y="15" width="120" height="180" rx="10" fill="#F1F5F9" stroke="#64748B" stroke-width="3"/>'
            '<circle cx="50" cy="35" r="9" fill="#475569"/><circle cx="110" cy="35" r="9" fill="#475569"/>'
            '<circle cx="50" cy="175" r="9" fill="#475569"/><circle cx="110" cy="175" r="9" fill="#475569"/>'
            '<rect x="38" y="52" width="84" height="24" rx="4" fill="#0F172A"/>'
            '<text x="80" y="68" fill="#38BDF8" font-size="11" font-weight="bold" text-anchor="middle">ID 25A 30mA</text>'
            '<rect x="100" y="88" width="26" height="22" rx="4" fill="#EAB308"/>'
            '<text x="113" y="103" fill="#0F172A" font-size="11" font-weight="bold" text-anchor="middle">T</text>'
            '<rect x="36" y="88" width="54" height="44" rx="6" fill="#0F172A"/>'
            '<rect x="44" y="96" width="38" height="22" rx="4" fill="#22C55E"/>'
            '<text x="63" y="111" fill="#0F172A" font-size="10" font-weight="bold" text-anchor="middle">ON</text>'
            '<text x="80" y="155" fill="#0F172A" font-size="11" font-weight="bold" text-anchor="middle">Tipo A / AC</text>'
            '</svg>'
            '<p style="color:#4ADE80; font-weight:bold; margin:8px 0 4px 0;">Interruptor Diferencial</p>'
            '<p style="color:#CBD5E1; font-size:0.82rem; margin:0;">Protege la vida humana ante fugas a tierra (30 mA).</p>'
            '</div>'
        )
        st.markdown(svg_id, unsafe_allow_html=True)

    with eq3:
        svg_contactor = (
            '<div style="text-align:center; background:#0F172A; padding:14px; border-radius:12px; border:1px solid #334155;">'
            '<svg width="160" height="210" viewBox="0 0 160 210" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="15" y="18" width="130" height="174" rx="8" fill="#1E293B" stroke="#94A3B8" stroke-width="3"/>'
            '<text x="80" y="38" fill="#CBD5E1" font-size="9" font-weight="bold" text-anchor="middle">1/L1   3/L2   5/L3   A1</text>'
            '<circle cx="36" cy="52" r="7" fill="#64748B"/><circle cx="66" cy="52" r="7" fill="#64748B"/>'
            '<circle cx="96" cy="52" r="7" fill="#64748B"/><circle cx="126" cy="52" r="7" fill="#F59E0B"/>'
            '<rect x="30" y="74" width="100" height="62" rx="6" fill="#0F172A" stroke="#475569" stroke-width="2"/>'
            '<rect x="64" y="88" width="32" height="34" rx="4" fill="#334155" stroke="#94A3B8"/>'
            '<text x="80" y="109" fill="#F8FAFC" font-size="9" font-weight="bold" text-anchor="middle">KM1</text>'
            '<circle cx="36" cy="158" r="7" fill="#64748B"/><circle cx="66" cy="158" r="7" fill="#64748B"/>'
            '<circle cx="96" cy="158" r="7" fill="#64748B"/><circle cx="126" cy="158" r="7" fill="#F59E0B"/>'
            '<text x="80" y="179" fill="#CBD5E1" font-size="9" font-weight="bold" text-anchor="middle">2/T1   4/T2   6/T3   A2</text>'
            '</svg>'
            '<p style="color:#38BDF8; font-weight:bold; margin:8px 0 4px 0;">Contactor Magnético</p>'
            '<p style="color:#CBD5E1; font-size:0.82rem; margin:0;">Maniobra remota de motores y cargas de potencia.</p>'
            '</div>'
        )
        st.markdown(svg_contactor, unsafe_allow_html=True)

    with eq4:
        svg_rele = (
            '<div style="text-align:center; background:#0F172A; padding:14px; border-radius:12px; border:1px solid #334155;">'
            '<svg width="160" height="210" viewBox="0 0 160 210" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="20" y="20" width="120" height="170" rx="8" fill="#1E293B" stroke="#94A3B8" stroke-width="3"/>'
            '<line x1="45" y1="5" x2="45" y2="20" stroke="#F59E0B" stroke-width="5"/>'
            '<line x1="80" y1="5" x2="80" y2="20" stroke="#F59E0B" stroke-width="5"/>'
            '<line x1="115" y1="5" x2="115" y2="20" stroke="#F59E0B" stroke-width="5"/>'
            '<circle cx="58" cy="74" r="18" fill="#0F172A" stroke="#CBD5E1" stroke-width="2"/>'
            '<line x1="58" y1="74" x2="68" y2="62" stroke="#F59E0B" stroke-width="3"/>'
            '<text x="58" y="106" fill="#CBD5E1" font-size="9" text-anchor="middle">Ir (A)</text>'
            '<rect x="92" y="58" width="28" height="24" rx="4" fill="#EF4444"/>'
            '<text x="106" y="74" fill="#FFFFFF" font-size="8" font-weight="bold" text-anchor="middle">STOP</text>'
            '<rect x="92" y="92" width="28" height="24" rx="4" fill="#3B82F6"/>'
            '<text x="106" y="108" fill="#FFFFFF" font-size="8" font-weight="bold" text-anchor="middle">RST</text>'
            '<text x="80" y="148" fill="#CBD5E1" font-size="9" font-weight="bold" text-anchor="middle">95-96 (NC) | 97-98 (NO)</text>'
            '<text x="80" y="170" fill="#FBBF24" font-size="10" font-weight="bold" text-anchor="middle">2/T1   4/T2   6/T3</text>'
            '</svg>'
            '<p style="color:#C084FC; font-weight:bold; margin:8px 0 4px 0;">Relé Térmico</p>'
            '<p style="color:#CBD5E1; font-size:0.82rem; margin:0;">Protege motores eléctricos contra sobrecargas.</p>'
            '</div>'
        )
        st.markdown(svg_rele, unsafe_allow_html=True)