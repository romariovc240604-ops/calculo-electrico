import streamlit as st
import pandas as pd
import numpy as np
from datetime import date

st.set_page_config(
    page_title="Sistema Integral Eléctrico y Luminotecnia - Ingeniería Mecánica Eléctrica",
    page_icon="⚡",
    layout="wide"
)

# --- INICIALIZACIÓN DE MEMORIA DE SESIÓN ---
if "pot_alumbrado_w" not in st.session_state:
    st.session_state.pot_alumbrado_w = 1200.0
if "md_total_kw" not in st.session_state:
    st.session_state.md_total_kw = 15.63
if "md_depto_kw" not in st.session_state:
    st.session_state.md_depto_kw = 5.0
if "pot_terraza_w" not in st.session_state:
    st.session_state.pot_terraza_w = 2500.0
if "presupuesto_tramos" not in st.session_state:
    st.session_state.presupuesto_tramos = {}
if "memoria_datos" not in st.session_state:
    st.session_state.memoria_datos = {
        "lum": {},
        "md": {},
        "alim": {},
        "c1": {},
        "c2": {},
        "especiales": []
    }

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
    '.stTabs [data-baseweb="tab-list"] { gap: 6px; flex-wrap: wrap; }'
    '.stTabs [data-baseweb="tab"] { background-color: #161F33; border-radius: 10px 10px 0 0; padding: 10px 14px; color: #CBD5E1; font-weight: 600; border: 1px solid #334155; }'
    '.stTabs [aria-selected="true"] { background-color: #F59E0B !important; color: #0F172A !important; font-weight: 800 !important; }'
    '</style>'
    '<div class="hero-banner">'
    '<p class="hero-title">⚡ Sistema Integral de Diseño Eléctrico y Luminotecnia</p>'
    '<p class="hero-sub">CNE-Utilización • Norma EM.010 • Cuadro de Demanda Máxima • Cálculo por Tramos, Protecciones y Memoria Descriptiva</p>'
    '<span class="hero-badge">⚙️ Ingeniería Mecánica Eléctrica</span>'
    '</div>',
    unsafe_allow_html=True
)

# --- BARRA LATERAL ---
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
    st.info(
        "🧭 **Pasos recomendados:**\n"
        "1. Calcula la luz en **1. Luminotecnia**.\n"
        "2. Suma tus cargas en **2. Máxima Demanda**.\n"
        "3. Revisa **3. Alimentador**, **4. Luminarias** y **5. Tomacorrientes**.\n"
        "4. Configura **8. Cargas Especiales**.\n"
        "5. Descarga tu informe en **9. Memoria Descriptiva**."
    )
    st.success("✅ **Verificaciones activas:** Ampacidad, Caída de Tensión (ΔV), Poder de Corte (Icc), Diferenciales, Contactores y Relés.")

# --- DIAGRAMA UNIFILAR ESTILO AUTOCAD ---
with st.expander("📐 Ver Diagrama Unifilar (Estilo AutoCAD - CNE / IEC)", expanded=True):
    st.caption("Esquema general del tablero: muestra cómo llega la energía desde el medidor, pasa por el ITM General y se reparte en circuitos independientes con su protección diferencial (ID) y puesta a tierra.")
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
        '<text x="355" y="235" fill="#9CA3AF" font-size="9.5" text-anchor="middle">3P / 2P - Curva C</text>'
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
        '<text x="500" y="353" fill="#9CA3AF" font-size="9" text-anchor="middle">ITM ESP</text>'
        '<rect x="710" y="351" width="285" height="48" fill="#000000" stroke="#F59E0B" stroke-width="1.4" stroke-dasharray="5,4"/>'
        '<text x="722" y="371" fill="#FBBF24" font-size="11" font-weight="bold">CARGAS ESPECIALES (DUCHA / BOMBA)</text>'
        '<text x="722" y="388" fill="#9CA3AF" font-size="9.5">ITM + ID 30mA / Guardamotor + Contactor</text>'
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

# --- FUNCIONES DE CÁLCULO ---
def calcular_tramo(pot_w, volt, es_3f, long_m, aisl, dv_lim, sec_minima, fp=0.90, ef=1.0):
    rho = 0.0175
    In = pot_w / (np.sqrt(3) * volt * fp * ef) if es_3f else pot_w / (volt * fp * ef)
    Id = 1.25 * In
    calibres = (10, 16, 20, 25, 30, 32, 40, 50, 60, 63, 80, 100, 125)
    itm = next((c for c in calibres if c >= Id), 125)
    col_iz = "Iz_THW" if "THW" in aisl else "Iz_TW"
    col_p = "P_THW" if "THW" in aisl else "P_TW"
    k_val = np.sqrt(3) if es_3f else 2.0

    sec_amp = None
    for _, row in df_cables.iterrows():
        if row["Seccion"] >= sec_minima and row[col_iz] >= itm:
            sec_amp = row["Seccion"]
            break

    if sec_amp is None:
        return None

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

def mostrar_desglose(res, pot_w, volt, es_3f, long_m, dv_lim, fp=0.90, ef=1.0):
    st.markdown("### 🔍 Explicación paso a paso: ¿Cómo se eligió este cable?")
    d1, d2, d3 = st.columns(3)
    d1.info(
        f"**1. Por Corriente (Ampacidad):**\n"
        f"Verifica que el cable **no se caliente ni se derrita**.\n"
        f"- Corriente de diseño ($I_d$): **{res['Id']:.2f} A**\n"
        f"- Llave ITM elegida: **{int(res['itm'])} A**\n"
        f"- Cable mínimo necesario: **{res['sec_amp']} mm²**"
    )
    d2.warning(
        f"**2. Por Caída de Tensión (ΔV):**\n"
        f"Evita que el voltaje llegue **débil** al final del recorrido.\n"
        f"- Distancia: **{long_m} m** (Límite: {dv_lim}%)\n"
        f"- Pérdida calculada: **{res['dv_v']:.2f} V ({res['dv_p']:.2f}%)**\n"
        f"- Cable mínimo necesario: **{res['sec_dv']} mm²**"
    )
    d3.success(
        f"**3. Decisión Final (Siempre el mayor):**\n"
        f"Se elige el cable más grueso entre los dos criterios.\n"
        f"- Criterio que mandó: **{res['criterio']}**\n"
        f"- Sección final elegida: **{res['Seccion']} mm² ({res['AWG']})**"
    )

    with st.expander("📐 Ver fórmulas matemáticas paso a paso"):
        ef_txt = f" × {ef}" if ef < 1.0 else ""
        st.latex(rf"1.\ I_n = \frac{{{pot_w:.0f}}}{{{'1.732 × ' if es_3f else ''}{volt} × {fp}{ef_txt}}} = \mathbf{{{res['In']:.2f}\text{{ A}}}} \quad \rightarrow \quad I_d = 1.25 \times {res['In']:.2f} = \mathbf{{{res['Id']:.2f}\text{{ A}}}}")
        st.latex(rf"2.\ \Delta V = \frac{{{'1.732' if es_3f else '2'} \times {res['Id']:.2f} \times 0.0175 \times {long_m}}}{{{res['Seccion']}}} = \mathbf{{{res['dv_v']:.2f}\text{{ V}} ({res['dv_p']:.2f}\%)}} \le {dv_lim}\% \checkmark")

def id_comercial(itm_val):
    for c in (25, 40, 63, 80, 100):
        if c >= itm_val:
            return c
    return 100

def rango_termico(i_nom):
    rangos = [
        (0.63, 1.0), (1.0, 1.6), (1.6, 2.5), (2.5, 4.0),
        (4.0, 6.3), (6.0, 10.0), (9.0, 14.0), (13.0, 18.0),
        (17.0, 23.0), (20.0, 25.0), (24.0, 32.0)
    ]
    for r_min, r_max in rangos:
        if r_min <= i_nom <= r_max:
            return f"{r_min} – {r_max} A"
    return f"Ajustable a {i_nom:.2f} A"

def contactor_ac3(i_nom):
    for c in [9, 12, 18, 25, 32, 40, 50, 65, 80, 95]:
        if c >= i_nom * 1.25:
            return f"{c} A (AC-3)"
    return "95 A (AC-3)"

def poder_corte_min(icc_ka):
    for ka in [6, 10, 15, 25, 36, 50]:
        if ka >= icc_ka:
            return f"{ka} kA"
    return "50 kA o superior"

# --- PESTAÑAS ---
t_lum_calc, t_md, t_tramo1, t_tramo2, t_tramo3, t_resumen, t_equipos, t_especiales, t_memoria = st.tabs((
    "💡 1. Luminotecnia",
    "📊 2. Máxima Demanda",
    "🔌 3. Alimentador",
    "🔦 4. Luminarias",
    "🔋 5. Tomacorrientes",
    "💰 6. Presupuesto",
    "🧰 7. Equipos",
    "⚡ 8. Cargas Especiales",
    "📄 9. Memoria Descriptiva"
))

# ==================== PESTAÑA 1: LUMINOTECNIA ====================
with t_lum_calc:
    st.subheader("💡 Cálculo de Iluminación Interior — Método de los Lúmenes (Norma EM.010)")
    st.info("💡 **¿Para qué sirve este cálculo?** Determina **cuántas luminarias necesitas** para que un ambiente quede bien iluminado (sin sombras ni exceso de luz), cumpliendo los niveles de **Lux** exigidos por la norma EM.010.")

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

    st.session_state.memoria_datos["lum"] = {
        "ambiente": preset_lum,
        "dimensiones": f"{ancho_a} m × {largo_b} m × {altura_H} m (Área: {S_area:.1f} m²)",
        "E_req": E_req,
        "E_real": round(E_real, 1),
        "N_instalado": N_instalado,
        "distribucion": f"{n_ancho} × {n_largo}",
        "pot_total_w": round(pot_total_lum_w, 0),
        "flujo_total_lm": round(flujo_total_lm, 0),
        "L_luminancia": round(L_luminancia, 1)
    }

    st.divider()
    m_l1, m_l2, m_l3, m_l4, m_l5 = st.columns(5)
    m_l1.metric("Altura útil h / Índice K", f"h = {h_util:.2f} m", f"Índice K = {K_indice:.2f}")
    m_l2.metric("Flujo Total Requerido ΦT", f"{flujo_total_lm:,.0f} lm", f"N exacto = {N_exacto:.2f}")
    m_l3.metric("Luminarias a Instalar", f"{N_instalado} und", f"Distribución: {n_ancho} × {n_largo}")
    m_l4.metric("Iluminancia / Luminancia", f"{E_real:.0f} Lux", f"Luminancia: {L_luminancia:.1f} cd/m²")
    m_l5.metric("Potencia Total Alumbrado", f"{pot_total_lum_w:.0f} W", f"{pot_total_lum_w/1000:.2f} kW")

    with st.expander("📐 Ver memoria matemática paso a paso"):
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

# ==================== PESTAÑA 2: MÁXIMA DEMANDA ====================
with t_md:
    st.subheader("📊 Cálculo de Potencia Instalada, Máxima Demanda y Potencia a Contratar")
    st.info("💡 **¿Para qué sirve?** Suma todos tus equipos eléctricos. La **Potencia Instalada** es si prendieras *todo a la vez*; la **Máxima Demanda (M.D.)** es la carga real probable aplicando factores de demanda según el CNE-Utilización.")

    op1 = "1. Cuadro de Cargas: Considerando las cargas realmente a instalarse"
    op2 = "2. Cuadro de Cargas: Vivienda Unifamiliar por Área Techada (Regla 050-200)"
    op3 = "3. Edificio / Vivienda Multifamiliar + Terraza (Regla 050-202)"
    met_md = st.radio("Selecciona el método del Cuadro de Cargas:", (op1, op2, op3), index=0, horizontal=False)

    if "1. Cuadro" in met_md:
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
            filas_ed.append({"Concepto": "Servicios Generales (Electrobomba + Pasadizos)", "Cant.": 1, "Pot. Unitaria (W)": w_sg, "Pot. Instalada (W)": w_sg, "Factor Demanda": 1.00, "Máx. Demanda (W)": w_sg})

        df_ed = pd.DataFrame(filas_ed)
        st.dataframe(df_ed, use_container_width=True, hide_index=True)

        pi_tot = df_ed["Pot. Instalada (W)"].sum()
        md_tot_w = df_ed["Máx. Demanda (W)"].sum()
        md_tot_kw = md_tot_w / 1000.0

        c1_k, c2_k, c3_k, c4_k = st.columns(4)
        c1_k.metric("TOTAL Potencia Instalada", f"{pi_tot:,.0f} W", f"{pi_tot/1000:.3f} kW")
        c2_k.metric("TOTAL Máxima Demanda (M.D.)", f"{md_tot_w:,.0f} W", f"{md_tot_kw:.3f} kW")
        fs_val = c3_k.number_input("Factor de Simultaneidad (F.S.)", 0.50, 1.00, 0.90, 0.05)
        pot_contratar = round(md_tot_kw * fs_val, 2)
        c4_k.metric("POTENCIA A CONTRATAR", f"{pot_contratar:.2f} kW", f"M.D. ({md_tot_kw:.3f}) × F.S. ({fs_val})")

    st.session_state.memoria_datos["md"] = {
        "metodo": met_md,
        "pi_kw": round(pi_tot / 1000.0, 2),
        "md_kw": round(md_tot_kw, 2),
        "fs": fs_val,
        "pot_contratar_kw": pot_contratar
    }

    if st.button("➡️ Enviar Máxima Demanda al Tramo 3 (Alimentador)", type="primary"):
        st.session_state.md_total_kw = float(md_tot_kw)
        st.toast(f"Máxima Demanda ({md_tot_kw:.2f} kW) enviada al Alimentador.", icon="📊")

# ==================== PESTAÑA 3: ALIMENTADOR ====================
with t_tramo1:
    st.subheader("🔌 Cálculo del Alimentador Principal (Medidor → Tablero General)")
    st.info("💡 **¿Qué se calcula aquí?** El grosor del cable principal que trae toda la energía desde el medidor hasta tu Tablero General (TG), su tubería y la llave **ITM General**. *Nota: en el alimentador principal NO se coloca diferencial de 30 mA para evitar que se apague todo el edificio por una pequeña fuga.*")

    fa1, fa2, fa3, fa4 = st.columns(4)
    pot_alim_kw = fa1.number_input("Máxima Demanda (kW)", 1.0, 200.0, float(st.session_state.md_total_kw), 0.5, key="alim_kw")
    sis_alim = fa2.selectbox("Sistema", ("Monofásico 220V", "Trifásico 220V", "Trifásico 380V"), key="alim_sis")
    long_alim = fa3.number_input("Longitud (m)", 1.0, 200.0, 15.0, 1.0, key="alim_long")
    aisl_alim = fa4.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="alim_aisl")

    es_3f_a = "Trifásico" in sis_alim
    volt_a = 380 if "380" in sis_alim else 220
    res_alim = calcular_tramo(pot_alim_kw * 1000.0, volt_a, es_3f_a, long_alim, aisl_alim, 1.5, 4.0)

    if res_alim is not None:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Conductor Seleccionado", f"{res_alim['Seccion']} mm²", f"{res_alim['AWG']} | {aisl_alim.split(' ')[0]}")
        m2.metric("ITM General", f"{'3x' if es_3f_a else '2x'}{int(res_alim['itm'])} A", "Curva C")
        m3.metric("Ducto PVC-P", res_alim["Tubo3F"] if es_3f_a else res_alim["Tubo1F"])
        m4.metric("Caída de Tensión (ΔV)", f"{res_alim['dv_p']:.2f}%", f"{res_alim['dv_v']:.2f} V (Lím: 1.5%)")
        mostrar_desglose(res_alim, pot_alim_kw * 1000.0, volt_a, es_3f_a, long_alim, 1.5)
        n_cond = 4 if es_3f_a else 3
        costo_a = long_alim * (n_cond * res_alim[res_alim["col_p"]] + res_alim["P_Tubo"])
        st.session_state.presupuesto_tramos["Alimentador Principal"] = {"Sección (mm²)": res_alim["Seccion"], "Longitud (m)": long_alim, "Cond.": n_cond, "Costo Est. (S/)": round(costo_a, 2)}
        st.session_state.memoria_datos["alim"] = {
            "sistema": sis_alim,
            "pot_kw": pot_alim_kw,
            "long_m": long_alim,
            "aisl": aisl_alim,
            "seccion": f"{res_alim['Seccion']} mm² ({res_alim['AWG']})",
            "itm": f"{'3x' if es_3f_a else '2x'}{int(res_alim['itm'])} A (Curva C)",
            "ducto": res_alim["Tubo3F"] if es_3f_a else res_alim["Tubo1F"],
            "dv": f"{res_alim['dv_p']:.2f}% ({res_alim['dv_v']:.2f} V)"
        }
    else:
        st.error("La carga o distancia excede la tabla disponible de conductores (hasta 35 mm²).")

# ==================== PESTAÑA 4: LUMINARIAS ====================
with t_tramo2:
    st.subheader("🔦 Cálculo del Circuito de Alumbrado / Luminarias (C-1)")
    st.info("💡 **¿Qué se calcula aquí?** El cable, la llave ITM (que protege el cable) y el Interruptor Diferencial de 30 mA (que protege a las personas) solo para el circuito de luces.")

    fl1, fl2, fl3, fl4 = st.columns(4)
    pot_lum_w = fl1.number_input("Potencia Alumbrado (W)", 50.0, 20000.0, float(st.session_state.pot_alumbrado_w), 50.0, key="lum_w")
    volt_lum = fl2.selectbox("Tensión (V)", (220, 380), index=0, key="lum_v")
    long_lum = fl3.number_input("Longitud del circuito (m)", 1.0, 150.0, 20.0, 1.0, key="lum_long")
    aisl_lum = fl4.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="lum_aisl")

    res_lum = calcular_tramo(pot_lum_w, volt_lum, False, long_lum, aisl_lum, 2.5, 2.5)
    if res_lum is not None:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Conductor Seleccionado", f"{res_lum['Seccion']} mm²", res_lum["AWG"])
        m2.metric("ITM C-1", f"2x{int(res_lum['itm'])} A", "Curva C")
        m3.metric("Diferencial (ID)", f"2x{id_comercial(res_lum['itm'])} A / 30 mA", "Clase AC o A")
        m4.metric("Caída de Tensión (ΔV)", f"{res_lum['dv_p']:.2f}%", f"{res_lum['dv_v']:.2f} V (Lím: 2.5%)")
        mostrar_desglose(res_lum, pot_lum_w, volt_lum, False, long_lum, 2.5)
        costo_l = long_lum * (2 * res_lum[res_lum["col_p"]] + res_lum["P_Tubo"])
        st.session_state.presupuesto_tramos["C-1 Alumbrado"] = {"Sección (mm²)": res_lum["Seccion"], "Longitud (m)": long_lum, "Cond.": 2, "Costo Est. (S/)": round(costo_l, 2)}
        st.session_state.memoria_datos["c1"] = {
            "pot_w": pot_lum_w,
            "volt": volt_lum,
            "long_m": long_lum,
            "seccion": f"{res_lum['Seccion']} mm² ({res_lum['AWG']})",
            "itm": f"2x{int(res_lum['itm'])} A (Curva C)",
            "id": f"2x{id_comercial(res_lum['itm'])} A / 30 mA",
            "dv": f"{res_lum['dv_p']:.2f}% ({res_lum['dv_v']:.2f} V)"
        }

# ==================== PESTAÑA 5: TOMACORRIENTES ====================
with t_tramo3:
    st.subheader("🔋 Cálculo del Circuito de Tomacorrientes Generales (C-2)")
    st.info("💡 **¿Qué se calcula aquí?** El cable (con línea a tierra obligatoria), la llave ITM y el Diferencial de 30 mA independiente para los enchufes generales de la edificación.")

    ft1, ft2, ft3, ft4 = st.columns(4)
    n_tomas = ft1.number_input("N° de Salidas de Tomacorrientes", 1, 50, 10, 1, key="tom_n")
    w_toma = ft2.number_input("Carga por Tomacorriente (W)", 100.0, 500.0, 150.0, 50.0, key="tom_w")
    long_tom = ft3.number_input("Longitud del circuito (m)", 1.0, 150.0, 18.0, 1.0, key="tom_long")
    aisl_tom = ft4.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="tom_aisl")

    pot_tom_tot = n_tomas * w_toma
    res_tom = calcular_tramo(pot_tom_tot, 220, False, long_tom, aisl_tom, 2.5, 2.5)
    if res_tom is not None:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Conductor Seleccionado", f"{res_tom['Seccion']} mm²", res_tom["AWG"])
        m2.metric("ITM C-2", f"2x{int(res_tom['itm'])} A", "Curva C")
        m3.metric("Diferencial (ID)", f"2x{id_comercial(res_tom['itm'])} A / 30 mA", "Obligatorio")
        m4.metric("Caída de Tensión (ΔV)", f"{res_tom['dv_p']:.2f}%", f"{res_tom['dv_v']:.2f} V (Lím: 2.5%)")
        mostrar_desglose(res_tom, pot_tom_tot, 220, False, long_tom, 2.5)
        costo_t = long_tom * (3 * res_tom[res_tom["col_p"]] + res_tom["P_Tubo"])
        st.session_state.presupuesto_tramos["C-2 Tomacorrientes"] = {"Sección (mm²)": res_tom["Seccion"], "Longitud (m)": long_tom, "Cond.": 3, "Costo Est. (S/)": round(costo_t, 2)}
        st.session_state.memoria_datos["c2"] = {
            "n_tomas": n_tomas,
            "pot_w": pot_tom_tot,
            "long_m": long_tom,
            "seccion": f"{res_tom['Seccion']} mm² ({res_tom['AWG']})",
            "itm": f"2x{int(res_tom['itm'])} A (Curva C)",
            "id": f"2x{id_comercial(res_tom['itm'])} A / 30 mA",
            "dv": f"{res_tom['dv_p']:.2f}% ({res_tom['dv_v']:.2f} V)"
        }

# ==================== PESTAÑA 6: PRESUPUESTO ====================
with t_resumen:
    st.subheader("💰 Presupuesto Referencial de Conductores y Ductos (Soles - S/)")
    st.info("💡 Este cuadro suma automáticamente el costo estimado de los cables y tuberías PVC-P de todos los tramos que hayas calculado.")
    if st.session_state.presupuesto_tramos:
        filas_p = []
        for nom_tr, datos in st.session_state.presupuesto_tramos.items():
            filas_p.append({"Circuito / Tramo": nom_tr, **datos})
        df_pres = pd.DataFrame(filas_p)
        st.dataframe(df_pres, use_container_width=True, hide_index=True)
        total_p = df_pres["Costo Est. (S/)"].sum()
        st.metric("Presupuesto Total Estimado (Solo Cables + Ductos)", f"S/ {total_p:,.2f}", "Precios unitarios referenciales")
    else:
        st.info("Calcula los tramos en las pestañas 3, 4, 5 u 8 para ver el presupuesto consolidado.")

# ==================== PESTAÑA 7: EQUIPOS ====================
with t_equipos:
    st.subheader("🧰 Tabla Base de Conductores y Precios Unitarios (Referencial)")
    st.caption("Valores de capacidad de corriente (Ampacidad) en amperios para conductores TW-80 y THW-90 / NH-80, equivalencia en AWG, tubería PVC-P recomendada y precios referenciales por metro.")
    st.dataframe(df_cables, use_container_width=True, hide_index=True)

# ==================== PESTAÑA 8: CARGAS ESPECIALES INDEPENDIENTES ====================
with t_especiales:
    st.subheader("⚡ Cálculo de Sección y Protecciones Independientes — Cargas Especiales")
    st.info(
        "💡 **¿Por qué van aparte?** Equipos de alto consumo o contacto con agua (**ducha eléctrica**, **bomba de agua**, **terma**, **cocina**, **aire acondicionado**) "
        "requieren su propio cable, su propia llave ITM y su propio Diferencial de 30 mA para evitar sobrecargas y proteger a las personas."
    )

    st.markdown("### 1. Selecciona las cargas especiales del proyecto")
    ce1, ce2, ce3 = st.columns(3)
    with ce1:
        inc_ducha = st.checkbox("🚿 Ducha eléctrica / Rapiducha", value=True)
        inc_bomba = st.checkbox("💧 Bomba de agua / Electrobomba", value=True)
    with ce2:
        inc_terma = st.checkbox("🔥 Terma eléctrica", value=False)
        inc_cocina = st.checkbox("🍳 Cocina eléctrica / Inducción", value=False)
    with ce3:
        inc_aa = st.checkbox("❄️ Aire acondicionado", value=False)
        inc_otro = st.checkbox("➕ Otro equipo especial", value=False)

    cfg1, cfg2 = st.columns(2)
    aisl_esp = cfg1.selectbox("Aislamiento de los circuitos especiales", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="esp_aisl")
    icc_red = cfg2.number_input("Corriente de cortocircuito estimada en el tablero Icc (kA)", 1.0, 50.0, 6.0, 1.0, key="esp_icc")
    icu_rec = poder_corte_min(icc_red)

    def evaluar_y_mostrar_especial(nombre, pot_w, volt, es_3f, fp, ef, tipo_carga, long_m, sec_min=2.5):
        res = calcular_tramo(pot_w, volt, es_3f, long_m, aisl_esp, 2.5, sec_min, fp=fp, ef=ef)
        if res is None:
            st.error(f"La carga **{nombre}** excede la tabla de conductores disponible (hasta 35 mm²).")
            return None

        curva = "Curva C o D" if tipo_carga == "Motor" else "Curva C"
        polos_itm = "3x" if es_3f else "2x"
        polos_id = "4x" if es_3f else "2x"
        n_cond = 4 if es_3f else 3
        id_amp = id_comercial(res["itm"])
        costo = long_m * (n_cond * res[res["col_p"]] + res["P_Tubo"])

        st.session_state.presupuesto_tramos[f"Esp: {nombre}"] = {
            "Sección (mm²)": res["Seccion"],
            "Longitud (m)": long_m,
            "Cond.": n_cond,
            "Costo Est. (S/)": round(costo, 2)
        }

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Conductor Seleccionado", f"{res['Seccion']} mm²", f"{res['AWG']} | {res['criterio']}")
        m2.metric("ITM Independiente", f"{polos_itm}{int(res['itm'])} A ({icu_rec})", curva)
        m3.metric("Diferencial (ID)", f"{polos_id}{id_amp} A / 30 mA", "Obligatorio" if tipo_carga != "Motor" else "Recomendado")
        m4.metric("Caída de Tensión (ΔV)", f"{res['dv_p']:.2f}%", f"{res['dv_v']:.2f} V (Lím: 2.5%)")

        k_txt = "1.732" if es_3f else "2"
        pref_3f = "1.732 × " if es_3f else ""
        ef_txt = f" × {ef}" if ef < 1.0 else ""

        st.markdown(f"**📐 Memoria de cálculo y fórmulas — {nombre}:**")
        st.latex(
            rf"1.\ I_n = \frac{{P}}{{{pref_3f}V \cdot \cos\phi{'' if ef==1.0 else ' \cdot \eta'}}} = "
            rf"\frac{{{pot_w:.0f}}}{{{pref_3f}{volt} \times {fp}{ef_txt}}} = \mathbf{{{res['In']:.2f}\text{{ A}}}}"
        )
        st.latex(
            rf"2.\ I_d = 1.25 \times I_n = 1.25 \times {res['In']:.2f} = \mathbf{{{res['Id']:.2f}\text{{ A}}}} "
            rf"\quad \rightarrow \quad \text{{ITM comercial}} = \mathbf{{{polos_itm}{int(res['itm'])}\text{{ A ({curva})}}}}"
        )
        st.latex(
            rf"3.\ \Delta V = \frac{{{k_txt} \cdot I_d \cdot \rho \cdot L}}{{S}} = "
            rf"\frac{{{k_txt} \times {res['Id']:.2f} \times 0.0175 \times {long_m}}}{{{res['Seccion']}}} = "
            rf"\mathbf{{{res['dv_v']:.2f}\text{{ V}} ({res['dv_p']:.2f}\%)}} \le 2.5\% \checkmark"
        )
        st.latex(
            rf"4.\ I_{{cu}} \ge I_{{cc}} = {icc_red:.1f}\text{{ kA}} \quad \rightarrow \quad \text{{Poder de corte mín.}} = \mathbf{{{icu_rec}}}"
        )
        st.caption(
            f"• **Por Ampacidad:** Sección mín. **{res['sec_amp']} mm²** | "
            f"**Por Caída de Tensión (ΔV):** Sección mín. **{res['sec_dv']} mm²** | "
            f"**Ducto PVC-P:** {res['Tubo3F'] if es_3f else res['Tubo1F']}"
        )

        if tipo_carga == "Motor":
            r_term = rango_termico(res["In"])
            cont_sel = contactor_ac3(res["In"])
            st.markdown("**⚙️ Memoria de cálculo — Contactor y Relé Térmico / Guardamotor:**")
            st.latex(
                rf"5.\ I_{{\text{{contactor}}}} \ge 1.25 \times I_n = 1.25 \times {res['In']:.2f} = \mathbf{{{res['Id']:.2f}\text{{ A}}}} "
                rf"\quad \rightarrow \quad \text{{Contactor comercial}} = \mathbf{{{cont_sel}}}"
            )
            st.latex(
                rf"6.\ I_{{\text{{relé / guardamotor}}}} = I_n = \mathbf{{{res['In']:.2f}\text{{ A}}}} "
                rf"\quad \rightarrow \quad \text{{Rango comercial}} = \mathbf{{{r_term}}}"
            )
            st.success(
                f"**Configuración de arranque directo (DOL):**  \n"
                f"• **Opción A (Moderna / Recomendada):** Guardamotor **`{r_term}`** (ajustado a **{res['In']:.2f} A**, mín. **{icu_rec}**) + Contactor **`{cont_sel}`**  \n"
                f"• **Opción B (Clásica):** ITM **`{polos_itm}{int(res['itm'])} A ({icu_rec})`** + Contactor **`{cont_sel}`** + Relé Térmico **`{r_term}`**"
            )
            prot_extra_tabla = f"Guardamotor {r_term} ({icu_rec}) + Contactor {cont_sel} (ó Relé Térmico {r_term})"
        else:
            prot_extra_tabla = f"ID 30 mA obligatorio | Icu ≥ {icu_rec}"

        return {
            "Equipo / Circuito": nombre,
            "Potencia (W)": round(pot_w, 0),
            "Tensión": f"{volt}V ({'3Ø' if es_3f else '1Ø'})",
            "In (A)": round(res["In"], 2),
            "Id 125% (A)": round(res["Id"], 2),
            "ITM Independiente": f"{polos_itm}{int(res['itm'])} A ({curva})",
            "Poder Corte (Icu)": icu_rec,
            "Diferencial (ID)": f"{polos_id}{id_amp} A / 30 mA",
            "Sección Final": f"{res['Seccion']} mm² ({res['AWG']})",
            "Ducto PVC-P": res["Tubo3F"] if es_3f else res["Tubo1F"],
            "ΔV (%)": f"{res['dv_p']:.2f}%",
            "Protección / Maniobra Adicional": prot_extra_tabla
        }

    resultados_esp = []

    if inc_ducha:
        with st.expander("🚿 Ducha eléctrica / Rapiducha (Carga resistiva continua)", expanded=True):
            c1d, c2d, c3d = st.columns(3)
            p_ducha = c1d.number_input("Potencia Ducha (W)", 1500.0, 12000.0, 4500.0, 500.0, key="esp_p_ducha")
            v_ducha = c2d.selectbox("Tensión (V)", (220, 380), index=0, key="esp_v_ducha")
            l_ducha = c3d.number_input("Longitud (m)", 1.0, 100.0, 12.0, 1.0, key="esp_l_ducha")
            r = evaluar_y_mostrar_especial("Ducha eléctrica", p_ducha, v_ducha, False, 1.0, 1.0, "Resistiva", l_ducha, sec_min=4.0)
            if r:
                resultados_esp.append(r)

    if inc_bomba:
        with st.expander("💧 Bomba de agua / Electrobomba (Carga inductiva / motor)", expanded=True):
            c1b, c2b, c3b, c4b = st.columns(4)
            hp_bomba = c1b.number_input("Potencia (HP)", 0.25, 15.0, 1.0, 0.25, key="esp_hp_bomba")
            v_bomba = c2b.selectbox("Tensión (V)", (220, 380), index=1, key="esp_v_bomba")
            f_bomba = c3b.selectbox("Sistema", ("Monofásico", "Trifásico"), index=1, key="esp_f_bomba")
            l_bomba = c4b.number_input("Longitud (m)", 1.0, 100.0, 15.0, 1.0, key="esp_l_bomba")
            r = evaluar_y_mostrar_especial("Bomba de agua", hp_bomba * 746.0, v_bomba, f_bomba == "Trifásico", 0.80, 0.75, "Motor", l_bomba, sec_min=2.5)
            if r:
                resultados_esp.append(r)

    if inc_terma:
        with st.expander("🔥 Terma eléctrica", expanded=True):
            c1t, c2t, c3t = st.columns(3)
            p_terma = c1t.number_input("Potencia Terma (W)", 500.0, 6000.0, 1500.0, 250.0, key="esp_p_terma")
            v_terma = c2t.selectbox("Tensión (V)", (220, 380), index=0, key="esp_v_terma")
            l_terma = c3t.number_input("Longitud (m)", 1.0, 100.0, 10.0, 1.0, key="esp_l_terma")
            r = evaluar_y_mostrar_especial("Terma eléctrica", p_terma, v_terma, False, 1.0, 1.0, "Resistiva", l_terma, sec_min=2.5)
            if r:
                resultados_esp.append(r)

    if inc_cocina:
        with st.expander("🍳 Cocina eléctrica / Inducción", expanded=True):
            c1c, c2c, c3c, c4c = st.columns(4)
            p_coc = c1c.number_input("Potencia Cocina (W)", 2000.0, 15000.0, 6000.0, 500.0, key="esp_p_coc")
            v_coc = c2c.selectbox("Tensión (V)", (220, 380), index=0, key="esp_v_coc")
            f_coc = c3c.selectbox("Sistema", ("Monofásico", "Trifásico"), index=0, key="esp_f_coc")
            l_coc = c4c.number_input("Longitud (m)", 1.0, 100.0, 12.0, 1.0, key="esp_l_coc")
            r = evaluar_y_mostrar_especial("Cocina eléctrica", p_coc, v_coc, f_coc == "Trifásico", 0.95, 1.0, "Resistiva", l_coc, sec_min=4.0)
            if r:
                resultados_esp.append(r)

    if inc_aa:
        with st.expander("❄️ Aire acondicionado", expanded=True):
            c1a, c2a, c3a = st.columns(3)
            p_aa = c1a.number_input("Potencia A/C (W)", 800.0, 10000.0, 1800.0, 100.0, key="esp_p_aa")
            v_aa = c2a.selectbox("Tensión (V)", (220, 380), index=0, key="esp_v_aa")
            l_aa = c3a.number_input("Longitud (m)", 1.0, 100.0, 12.0, 1.0, key="esp_l_aa")
            r = evaluar_y_mostrar_especial("Aire acondicionado", p_aa, v_aa, False, 0.85, 0.90, "Motor", l_aa, sec_min=2.5)
            if r:
                resultados_esp.append(r)

    if inc_otro:
        with st.expander("➕ Otro equipo especial", expanded=True):
            c1o, c2o, c3o, c4o = st.columns(4)
            nom_o = c1o.text_input("Nombre del equipo", "Secadora / Compresor", key="esp_nom_o")
            p_o = c2o.number_input("Potencia (W)", 100.0, 20000.0, 2000.0, 100.0, key="esp_p_o")
            v_o = c3o.selectbox("Tensión (V)", (220, 380), index=0, key="esp_v_o")
            l_o = c4o.number_input("Longitud (m)", 1.0, 100.0, 12.0, 1.0, key="esp_l_o")
            r = evaluar_y_mostrar_especial(nom_o, p_o, v_o, False, 0.85, 0.90, "Resistiva", l_o, sec_min=2.5)
            if r:
                resultados_esp.append(r)

    st.session_state.memoria_datos["especiales"] = resultados_esp

    st.divider()
    st.markdown("### 2. Tabla Resumen de Cálculos y Protecciones Independientes")
    if resultados_esp:
        st.dataframe(pd.DataFrame(resultados_esp), use_container_width=True, hide_index=True)
    else:
        st.warning("Marca al menos una carga especial para ver su cálculo y tabla resumen.")

    with st.expander("📘 Guía sencilla: ¿Para qué sirve cada dispositivo de protección?", expanded=True):
        st.markdown(
            """
            * **Interruptor Termomagnético (ITM):** Protege al **cable** contra sobrecalentamiento (sobrecarga) y cortocircuitos. Si pides más corriente de la que aguanta el cable, salta y evita incendios.
            * **Corriente de Cortocircuito ($I_{cc}$) y Poder de Corte ($I_{cu}$):** Indica qué tan fuerte es un cortocircuito en ese punto. La llave debe tener un $I_{cu} \\ge I_{cc}$ (por ejemplo 6 kA o 10 kA) para cortar la falla **sin dañarse ni quedarse pegada**.
            * **Interruptor Diferencial (ID de 30 mA):** Protege a las **personas** contra electrocución. Se instala uno por circuito (o grupo pequeño) para que, si hay una fuga en un equipo, no se apague toda la edificación.
            * **Contactor (AC-3):** Es un interruptor automático de potencia que enciende y apaga el motor de la bomba sin quemar la boya o el presostato.
            * **Relé Térmico / Guardamotor:** Protege el **motor** contra sobrecargas o rotor trabado. Se ajusta exactamente a la corriente nominal ($I_n$) del motor.
            """
        )

# ==================== PESTAÑA 9: MEMORIA DESCRIPTIVA DESCARGABLE ====================
with t_memoria:
    st.subheader("📄 Generador y Descarga de Memoria Descriptiva del Proyecto")
    st.info("💡 Completa los datos generales de tu proyecto y descarga automáticamente la **Memoria Descriptiva completa** con todos los resultados calculados en las pestañas anteriores (en formato **Word `.doc`** o **Texto `.txt`**).")

    mp1, mp2, mp3 = st.columns(3)
    with mp1:
        proy_nombre = st.text_input("Nombre del Proyecto", "Instalaciones Eléctricas Interiores - Vivienda / Edificación")
        proy_prop = st.text_input("Propietario / Cliente", "Propietario")
    with mp2:
        proy_ubic = st.text_input("Ubicación", "Trujillo, La Libertad, Perú")
        proy_fecha = st.text_input("Fecha", str(date.today()))
    with mp3:
        proy_resp = st.text_input("Ingeniero / Proyectista", "Ing. Mecánico Electricista")
        proy_cip = st.text_input("Registro CIP / Código", "CIP N° 000000")

    lum_d = st.session_state.memoria_datos.get("lum", {})
    md_d = st.session_state.memoria_datos.get("md", {})
    alim_d = st.session_state.memoria_datos.get("alim", {})
    c1_d = st.session_state.memoria_datos.get("c1", {})
    c2_d = st.session_state.memoria_datos.get("c2", {})
    esp_d = st.session_state.memoria_datos.get("especiales", [])
    pres_d = st.session_state.presupuesto_tramos

    # Construir texto plano
    lineas_esp_txt = ""
    if esp_d:
        for e in esp_d:
            lineas_esp_txt += (
                f"  - {e['Equipo / Circuito']}: {e['Potencia (W)']} W | {e['Tensión']} | "
                f"In = {e['In (A)']} A | ITM = {e['ITM Independiente']} (Icu >= {e['Poder Corte (Icu)']}) | "
                f"ID = {e['Diferencial (ID)']} | Cable = {e['Sección Final']} | ΔV = {e['ΔV (%)']} | "
                f"{e['Protección / Maniobra Adicional']}\n"
            )
    else:
        lineas_esp_txt = "  (No se registraron cargas especiales)\n"

    total_pres = sum(v["Costo Est. (S/)"] for v in pres_d.values()) if pres_d else 0.0
    lineas_pres_txt = ""
    if pres_d:
        for k, v in pres_d.items():
            lineas_pres_txt += f"  - {k}: {v['Sección (mm²)']} mm², {v['Longitud (m)']} m, {v['Cond.']} cond. -> S/ {v['Costo Est. (S/)']:,.2f}\n"
    else:
        lineas_pres_txt = "  (Sin tramos calculados aún)\n"

    memoria_txt = f"""======================================================================
                        MEMORIA DESCRIPTIVA
                    INSTALACIONES ELÉCTRICAS
======================================================================

1. DATOS GENERALES DEL PROYECTO
----------------------------------------------------------------------
Proyecto      : {proy_nombre}
Propietario   : {proy_prop}
Ubicación     : {proy_ubic}
Responsable   : {proy_resp} ({proy_cip})
Fecha         : {proy_fecha}

2. OBJETO Y ALCANCE
----------------------------------------------------------------------
La presente Memoria Descriptiva tiene por objeto definir los criterios
técnicos, cálculos justificativos y especificaciones de los equipos,
conductores y dispositivos de protección correspondientes a las
instalaciones eléctricas interiores de baja tensión del proyecto.

3. BASE NORMATIVA
----------------------------------------------------------------------
- Código Nacional de Electricidad (CNE) - Utilización.
- Reglamento Nacional de Edificaciones (RNE) - Norma EM.010.
- Normas técnicas IEC aplicables (protecciones termomagnéticas,
  diferenciales, contactores AC-3 y puesta a tierra).

4. CÁLCULO LUMINOTÉCNICO (MÉTODO DE LOS LÚMENES)
----------------------------------------------------------------------
Ambiente evaluado     : {lum_d.get('ambiente', 'No calculado')}
Dimensiones           : {lum_d.get('dimensiones', '-')}
Iluminancia requerida : {lum_d.get('E_req', '-')} Lux
Iluminancia obtenida  : {lum_d.get('E_real', '-')} Lux
Flujo total requerido : {lum_d.get('flujo_total_lm', '-')} lm
Luminarias a instalar : {lum_d.get('N_instalado', '-')} und (Distribución: {lum_d.get('distribucion', '-')})
Luminancia media      : {lum_d.get('L_luminancia', '-')} cd/m²
Potencia de alumbrado : {lum_d.get('pot_total_w', '-')} W

5. CUADRO DE POTENCIA INSTALADA Y MÁXIMA DEMANDA
----------------------------------------------------------------------
Método aplicado       : {md_d.get('metodo', '-')}
Potencia Instalada    : {md_d.get('pi_kw', '-')} kW
Máxima Demanda (M.D.) : {md_d.get('md_kw', '-')} kW
Factor Simultaneidad  : {md_d.get('fs', '-')}
Potencia a Contratar  : {md_d.get('pot_contratar_kw', '-')} kW

6. ALIMENTADOR PRINCIPAL (MEDIDOR -> TABLERO GENERAL)
----------------------------------------------------------------------
Sistema / Tensión     : {alim_d.get('sistema', '-')}
Potencia (M.D.)       : {alim_d.get('pot_kw', '-')} kW
Longitud              : {alim_d.get('long_m', '-')} m
Aislamiento           : {alim_d.get('aisl', '-')}
Conductor seleccionado: {alim_d.get('seccion', '-')}
ITM General           : {alim_d.get('itm', '-')}
Ducto PVC-P           : {alim_d.get('ducto', '-')}
Caída de Tensión (ΔV) : {alim_d.get('dv', '-')} (Límite CNE: 1.5%)

7. CIRCUITOS DERIVADOS GENERALES
----------------------------------------------------------------------
C-1 Alumbrado:
  Potencia: {c1_d.get('pot_w', '-')} W | Longitud: {c1_d.get('long_m', '-')} m
  Cable: {c1_d.get('seccion', '-')} | ITM: {c1_d.get('itm', '-')} | ID: {c1_d.get('id', '-')} | ΔV: {c1_d.get('dv', '-')}

C-2 Tomacorrientes:
  Salidas: {c2_d.get('n_tomas', '-')} | Potencia: {c2_d.get('pot_w', '-')} W | Longitud: {c2_d.get('long_m', '-')} m
  Cable: {c2_d.get('seccion', '-')} | ITM: {c2_d.get('itm', '-')} | ID: {c2_d.get('id', '-')} | ΔV: {c2_d.get('dv', '-')}

8. CARGAS ESPECIALES INDEPENDIENTES
----------------------------------------------------------------------
{lineas_esp_txt}
9. SISTEMA DE PUESTA A TIERRA Y SEGURIDAD
----------------------------------------------------------------------
El Tablero General (TG) contará con barra de cobre para línea a tierra
(PE) conectada a pozo a tierra con resistencia menor o igual a 25 Ohm.
Los circuitos derivados y cargas especiales cuentan con Interruptores
Diferenciales (ID) de 30 mA independientes para garantizar la seguridad
de las personas y evitar disparos intempestivos.

10. PRESUPUESTO REFERENCIAL (SOLO CONDUCTORES Y DUCTOS PVC-P)
----------------------------------------------------------------------
{lineas_pres_txt}
TOTAL ESTIMADO: S/ {total_pres:,.2f} (Precios unitarios referenciales)

======================================================================
Firma: {proy_resp}  |  {proy_cip}
======================================================================
"""

    # Construir versión HTML compatible con Microsoft Word (.doc)
    filas_esp_html = ""
    for e in esp_d:
        filas_esp_html += (
            f"<tr><td>{e['Equipo / Circuito']}</td><td>{e['Potencia (W)']}</td>"
            f"<td>{e['Tensión']}</td><td>{e['In (A)']}</td><td>{e['ITM Independiente']}</td>"
            f"<td>{e['Poder Corte (Icu)']}</td><td>{e['Diferencial (ID)']}</td>"
            f"<td>{e['Sección Final']}</td><td>{e['ΔV (%)']}</td>"
            f"<td>{e['Protección / Maniobra Adicional']}</td></tr>"
        )
    if not filas_esp_html:
        filas_esp_html = "<tr><td colspan='10'>No se registraron cargas especiales.</td></tr>"

    filas_pres_html = ""
    for k, v in pres_d.items():
        filas_pres_html += f"<tr><td>{k}</td><td>{v['Sección (mm²)']} mm²</td><td>{v['Longitud (m)']} m</td><td>{v['Cond.']}</td><td>S/ {v['Costo Est. (S/)']:,.2f}</td></tr>"
    if not filas_pres_html:
        filas_pres_html = "<tr><td colspan='5'>Sin tramos calculados.</td></tr>"

    memoria_doc_html = f"""
    <html>
    <head><meta charset="utf-8"><title>Memoria Descriptiva</title>
    <style>
      body {{ font-family: Arial, sans-serif; color: #111; line-height: 1.5; margin: 30px; }}
      h1 {{ color: #0F172A; border-bottom: 3px solid #D97706; padding-bottom: 6px; }}
      h2 {{ color: #1E3A8A; margin-top: 22px; }}
      table {{ border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 11px; }}
      th, td {{ border: 1px solid #888; padding: 6px; text-align: left; }}
      th {{ background-color: #E2E8F0; }}
    </style>
    </head>
    <body>
      <h1>MEMORIA DESCRIPTIVA — INSTALACIONES ELÉCTRICAS</h1>
      <p><b>Proyecto:</b> {proy_nombre}<br>
         <b>Propietario:</b> {proy_prop}<br>
         <b>Ubicación:</b> {proy_ubic}<br>
         <b>Responsable:</b> {proy_resp} ({proy_cip})<br>
         <b>Fecha:</b> {proy_fecha}</p>

      <h2>1. Objeto y Base Normativa</h2>
      <p>La presente Memoria Descriptiva detalla los cálculos justificativos, dimensionamiento de conductores, tuberías y dispositivos de protección en baja tensión conforme al <b>Código Nacional de Electricidad (CNE-Utilización)</b>, la <b>Norma EM.010</b> del RNE y normas IEC aplicables.</p>

      <h2>2. Luminotecnia</h2>
      <ul>
        <li><b>Ambiente:</b> {lum_d.get('ambiente', '-')} ({lum_d.get('dimensiones', '-')})</li>
        <li><b>Iluminancia requerida / obtenida:</b> {lum_d.get('E_req', '-')} Lux / {lum_d.get('E_real', '-')} Lux</li>
        <li><b>Luminarias:</b> {lum_d.get('N_instalado', '-')} und (Distribución: {lum_d.get('distribucion', '-')}) — Potencia total: {lum_d.get('pot_total_w', '-')} W</li>
      </ul>

      <h2>3. Máxima Demanda</h2>
      <ul>
        <li><b>Método:</b> {md_d.get('metodo', '-')}</li>
        <li><b>Potencia Instalada:</b> {md_d.get('pi_kw', '-')} kW</li>
        <li><b>Máxima Demanda (M.D.):</b> {md_d.get('md_kw', '-')} kW</li>
        <li><b>Potencia a Contratar (F.S. {md_d.get('fs', '-')}):</b> {md_d.get('pot_contratar_kw', '-')} kW</li>
      </ul>

      <h2>4. Alimentador Principal y Circuitos Derivados</h2>
      <table>
        <tr><th>Circuito</th><th>Potencia</th><th>Longitud</th><th>Conductor</th><th>ITM</th><th>Diferencial (ID)</th><th>ΔV</th></tr>
        <tr><td>Alimentador Principal</td><td>{alim_d.get('pot_kw', '-')} kW</td><td>{alim_d.get('long_m', '-')} m</td><td>{alim_d.get('seccion', '-')}</td><td>{alim_d.get('itm', '-')}</td><td>No aplica (30 mA en derivados)</td><td>{alim_d.get('dv', '-')}</td></tr>
        <tr><td>C-1 Alumbrado</td><td>{c1_d.get('pot_w', '-')} W</td><td>{c1_d.get('long_m', '-')} m</td><td>{c1_d.get('seccion', '-')}</td><td>{c1_d.get('itm', '-')}</td><td>{c1_d.get('id', '-')}</td><td>{c1_d.get('dv', '-')}</td></tr>
        <tr><td>C-2 Tomacorrientes</td><td>{c2_d.get('pot_w', '-')} W</td><td>{c2_d.get('long_m', '-')} m</td><td>{c2_d.get('seccion', '-')}</td><td>{c2_d.get('itm', '-')}</td><td>{c2_d.get('id', '-')}</td><td>{c2_d.get('dv', '-')}</td></tr>
      </table>

      <h2>5. Cargas Especiales Independientes</h2>
      <table>
        <tr><th>Equipo</th><th>Pot. (W)</th><th>Tensión</th><th>In (A)</th><th>ITM</th><th>Icu mín.</th><th>Diferencial</th><th>Cable</th><th>ΔV</th><th>Protección Adicional</th></tr>
        {filas_esp_html}
      </table>

      <h2>6. Presupuesto Referencial (Cables y Ductos PVC-P)</h2>
      <table>
        <tr><th>Tramo</th><th>Sección</th><th>Longitud</th><th>Conductores</th><th>Costo Est. (S/)</th></tr>
        {filas_pres_html}
        <tr><th colspan="4">TOTAL ESTIMADO</th><th>S/ {total_pres:,.2f}</th></tr>
      </table>

      <p style="margin-top:40px;"><b>__________________________________</b><br>{proy_resp}<br>{proy_cip}</p>
    </body>
    </html>
    """

    col_d1, col_d2 = st.columns(2)
    col_d1.download_button(
        label="📥 Descargar Memoria Descriptiva en Word (.doc)",
        data=memoria_doc_html.encode("utf-8"),
        file_name="Memoria_Descriptiva_Electrica.doc",
        mime="application/msword",
        type="primary",
        use_container_width=True
    )
    col_d2.download_button(
        label="📄 Descargar Memoria Descriptiva en Texto (.txt)",
        data=memoria_txt.encode("utf-8"),
        file_name="Memoria_Descriptiva_Electrica.txt",
        mime="text/plain",
        use_container_width=True
    )

    with st.expander("👁️ Vista previa de la Memoria Descriptiva", expanded=True):
        st.text(memoria_txt)
