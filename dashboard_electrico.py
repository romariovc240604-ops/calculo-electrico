import streamlit as st
import pandas as pd
import numpy as np
import json
import io
from datetime import date
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

st.set_page_config(
    page_title="Sistema Integral Eléctrico PRO - Domiciliario, Industrial y Diagnóstico",
    page_icon="⚡",
    layout="wide"
)

# --- INICIALIZACIÓN DE MEMORIA DE SESIÓN ---
if "pagina" not in st.session_state:
    st.session_state.pagina = "Inicio"
if "pot_alumbrado_w" not in st.session_state:
    st.session_state.pot_alumbrado_w = 1200.0
if "md_total_kw" not in st.session_state:
    st.session_state.md_total_kw = 15.63
if "tipo_edificacion" not in st.session_state:
    st.session_state.tipo_edificacion = "Unifamiliar"
if "n_pisos_edif" not in st.session_state:
    st.session_state.n_pisos_edif = 1
if "md_depto_kw_sel" not in st.session_state:
    st.session_state.md_depto_kw_sel = 6.0
if "md_pisos_dict" not in st.session_state:
    st.session_state.md_pisos_dict = {}
if "presupuesto_tramos" not in st.session_state:
    st.session_state.presupuesto_tramos = {}
if "memoria_datos" not in st.session_state:
    st.session_state.memoria_datos = {
        "lum": {}, "md": {}, "cuadro_cargas": [], "alim": {}, "c1": {}, "c2": {},
        "especiales": [], "spat": {}, "motores": []
    }

def ir_a(nombre_pagina):
    st.session_state.pagina = nombre_pagina

# --- FUNCIÓN PARA GENERAR ARCHIVO WORD (.DOCX) DEL PROYECTO ---
def generar_word_bytes(nombre_proy="Proyecto Eléctrico", propietario="Cliente", ubicacion="Perú", responsable="Ing. Mecánico Electricista", cip="CIP N° 000000"):
    doc = Document()
    titulo = doc.add_heading(f"MEMORIA DESCRIPTIVA — {nombre_proy}", level=1)
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p_meta = doc.add_paragraph()
    p_meta.add_run("Propietario: ").bold = True
    p_meta.add_run(f"{propietario}   |   ")
    p_meta.add_run("Ubicación: ").bold = True
    p_meta.add_run(f"{ubicacion}   |   ")
    p_meta.add_run("Fecha: ").bold = True
    p_meta.add_run(f"{date.today()}\n")
    p_meta.add_run("Responsable: ").bold = True
    p_meta.add_run(f"{responsable} ({cip})")

    mem = st.session_state.memoria_datos

    doc.add_heading("1. Iluminación (Método de los Lúmenes)", level=2)
    lum = mem.get("lum", {})
    if lum:
        for k, v in lum.items():
            doc.add_paragraph(f"{k}: {v}", style="List Bullet")
    else:
        doc.add_paragraph("Pendiente de calcular en la pestaña de Iluminación.")

    doc.add_heading("2. Máxima Demanda", level=2)
    md = mem.get("md", {})
    if md:
        for k, v in md.items():
            doc.add_paragraph(f"{k}: {v}", style="List Bullet")
    else:
        doc.add_paragraph("Pendiente de calcular en la pestaña de Máxima Demanda.")

    # --- CUADRO DE CARGAS EN WORD ---
    cuadro_cargas = mem.get("cuadro_cargas", [])
    if cuadro_cargas:
        doc.add_heading("Cuadro de Cargas", level=3)
        df_cc_doc = pd.DataFrame(cuadro_cargas)
        tabla_cc = doc.add_table(rows=1, cols=len(df_cc_doc.columns))
        tabla_cc.style = "Table Grid"
        for j, col_name in enumerate(df_cc_doc.columns):
            tabla_cc.rows[0].cells[j].text = str(col_name)
        for _, row in df_cc_doc.iterrows():
            fila_cc = tabla_cc.add_row().cells
            for j, val in enumerate(row):
                fila_cc[j].text = str(val)

    doc.add_heading("3. Conductores Principales", level=2)
    doc.add_paragraph(f"Alimentador(es): {mem.get('alim', 'Pendiente')}", style="List Bullet")
    doc.add_paragraph(f"C-1 Alumbrado: {mem.get('c1', 'Pendiente')}", style="List Bullet")
    doc.add_paragraph(f"C-2 Tomacorrientes: {mem.get('c2', 'Pendiente')}", style="List Bullet")

    doc.add_heading("4. Esquema de Tableros, Diferenciales y Cargas Especiales", level=2)
    if st.session_state.tipo_edificacion == "Edificio":
        doc.add_paragraph(
            f"Edificio / Multifamiliar de {st.session_state.n_pisos_edif} pisos/departamentos: "
            f"{st.session_state.n_pisos_edif} medidores kWh, {st.session_state.n_pisos_edif} subtableros (TD-1 a TD-{st.session_state.n_pisos_edif}) "
            f"+ 1 Tablero de Servicios Generales (TG-SG), cada uno con su respectivo diferencial de 30 mA y protecciones internas."
        )
    else:
        doc.add_paragraph("Vivienda Unifamiliar: 1 medidor kWh, 1 Tablero General (TG) y 1 Interruptor Diferencial (ID) general de 30 mA.")

    esp = mem.get("especiales", [])
    if esp:
        for item in esp:
            doc.add_paragraph(
                f"{item.get('Equipo', '')}: {item.get('ITM', '')} | Cable {item.get('Cable', '')} | ΔV {item.get('ΔV', '')} | {item.get('Extra', '')}",
                style="List Bullet"
            )
    else:
        doc.add_paragraph("No hay cargas especiales registradas.")

    doc.add_heading("5. Puesta a Tierra (SPAT)", level=2)
    spat = mem.get("spat", {})
    if spat:
        for k, v in spat.items():
            doc.add_paragraph(f"{k}: {v}", style="List Bullet")
    else:
        doc.add_paragraph("Pendiente de calcular en la pestaña SPAT.")

    doc.add_heading("6. Presupuesto Estimado (Cables + Ductos)", level=2)
    pres = st.session_state.presupuesto_tramos
    if pres:
        total = sum(v["Costo (S/)"] for v in pres.values())
        tabla = doc.add_table(rows=1, cols=4)
        tabla.style = "Table Grid"
        hdr = tabla.rows[0].cells
        hdr[0].text, hdr[1].text, hdr[2].text, hdr[3].text = "Circuito", "Sección (mm²)", "Long. (m)", "Costo (S/)"
        for k, v in pres.items():
            fila = tabla.add_row().cells
            fila[0].text = str(k)
            fila[1].text = str(v["Sección (mm²)"])
            fila[2].text = str(v["Long. (m)"])
            fila[3].text = f"S/ {v['Costo (S/)']:.2f}"
        p_tot = doc.add_paragraph()
        p_tot.add_run(f"\nPresupuesto Total Estimado: S/ {total:,.2f}").bold = True
    else:
        doc.add_paragraph("Sin tramos calculados.")

    p_firma = doc.add_paragraph("\n\n________________________________________\n")
    p_firma.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_f = p_firma.add_run(f"{responsable}  •  {cip}")
    r_f.bold = True

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

# --- FUNCIÓN PARA GENERAR INFORME DE AUDITORÍA EN WORD (.DOCX) ---
def generar_informe_auditoria_docx(proyecto, items_evaluados):
    doc = Document()
    t = doc.add_heading("INFORME DE INSPECCIÓN Y AUDITORÍA ELÉCTRICA", level=1)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(f"Proyecto / Lugar: {proyecto}   |   Fecha: {date.today()}")
    doc.add_heading("Resultados de la Verificación en Campo", level=2)

    tabla = doc.add_table(rows=1, cols=3)
    tabla.style = "Table Grid"
    h = tabla.rows[0].cells
    h[0].text, h[1].text, h[2].text = "Ítem de Inspección", "Estado", "Nivel de Riesgo / Acción"
    no_cumple = 0
    for item in items_evaluados:
        fila = tabla.add_row().cells
        fila[0].text = item["item"]
        fila[1].text = item["estado"]
        fila[2].text = item["riesgo"] if item["estado"] == "NO CUMPLE" else "Conforme"
        if item["estado"] == "NO CUMPLE":
            no_cumple += 1

    doc.add_paragraph("")
    p_res = doc.add_paragraph()
    p_res.add_run(f"Resumen: {len(items_evaluados) - no_cumple} conformes  |  {no_cumple} observaciones por levantar.").bold = True
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

# --- ESTILOS ELEGANTES + SIMETRÍA PERFECTA ---
st.markdown(
    '<style>'
    '.stApp { background-color: #0B1120; }'
    '.hero-banner { display:flex; align-items:center; justify-content:space-between; gap:20px; background: linear-gradient(135deg, #0F172A 0%, #1E293B 55%, #92400E 100%); padding: 22px 30px; border-radius: 18px; border: 1px solid #F59E0B66; margin-bottom: 20px; box-shadow: 0 12px 32px rgba(0,0,0,0.45); flex-wrap:wrap; }'
    '.hero-title { color: #FFFFFF; font-size: 2.0rem; font-weight: 800; margin: 0; letter-spacing: -0.5px; line-height: 1.2; }'
    '.hero-sub { color: #E2E8F0; font-size: 0.96rem; margin-top: 8px; margin-bottom: 12px; }'
    '.hero-badge { display: inline-block; background: linear-gradient(90deg, #F59E0B, #FBBF24); color: #0F172A; font-weight: 800; padding: 5px 14px; border-radius: 999px; font-size: 0.85rem; }'
    '.sector-card { background: linear-gradient(180deg, #161F33 0%, #0F172A 100%); border: 1px solid #334155; border-top: 5px solid #F59E0B; border-radius: 16px; padding: 22px; margin-bottom: 12px; min-height: 340px; box-shadow: 0 8px 24px rgba(0,0,0,0.35); }'
    '.sector-card-ind { background: linear-gradient(180deg, #161F33 0%, #0F172A 100%); border: 1px solid #334155; border-top: 5px solid #38BDF8; border-radius: 16px; padding: 22px; margin-bottom: 12px; min-height: 340px; box-shadow: 0 8px 24px rgba(0,0,0,0.35); }'
    '.sector-card-help { background: linear-gradient(180deg, #161F33 0%, #0F172A 100%); border: 1px solid #334155; border-top: 5px solid #22C55E; border-radius: 16px; padding: 22px; margin-bottom: 12px; min-height: 340px; box-shadow: 0 8px 24px rgba(0,0,0,0.35); }'
    '.sector-card h3 { color: #FBBF24; margin: 8px 0 10px 0; font-size: 1.25rem; font-weight: 800; min-height: 44px; }'
    '.sector-card-ind h3 { color: #38BDF8; margin: 8px 0 10px 0; font-size: 1.25rem; font-weight: 800; min-height: 44px; }'
    '.sector-card-help h3 { color: #4ADE80; margin: 8px 0 10px 0; font-size: 1.25rem; font-weight: 800; min-height: 44px; }'
    '.sector-card p, .sector-card-ind p, .sector-card-help p { color: #CBD5E1; margin: 0; font-size: 0.90rem; line-height: 1.55; }'
    'div[data-testid="metric-container"] { background: linear-gradient(180deg, #161F33 0%, #111827 100%); border: 1px solid #334155; padding: 14px 16px; border-radius: 14px; border-left: 5px solid #F59E0B; }'
    'div[data-testid="metric-container"] label { color: #CBD5E1 !important; font-weight: 600 !important; font-size: 0.88rem !important; }'
    'div[data-testid="metric-container"] div[data-testid="stMetricValue"] { color: #F8FAFC !important; font-size: 1.4rem !important; font-weight: 800 !important; }'
    '.stTabs [data-baseweb="tab-list"] { gap: 6px; flex-wrap: wrap; }'
    '.stTabs [data-baseweb="tab"] { background-color: #161F33; border-radius: 10px 10px 0 0; padding: 9px 14px; color: #CBD5E1; font-weight: 600; border: 1px solid #334155; }'
    '.stTabs [aria-selected="true"] { background-color: #F59E0B !important; color: #0F172A !important; font-weight: 800 !important; }'
    '</style>'
    '<div class="hero-banner">'
    '<div style="flex:1; min-width:260px;">'
    '<p class="hero-title">⚡ Sistema Integral de Diseño Eléctrico PRO</p>'
    '<p class="hero-sub">CNE-Utilización • EM.010 • Cálculo, Fórmulas Abiertas Paso a Paso, Diagnóstico y Auditoría</p>'
    '<span class="hero-badge">⚙️ Ingeniería Mecánica Eléctrica</span>'
    '</div>'
    '<div>'
    '<svg width="150" height="100" viewBox="0 0 160 105" xmlns="http://www.w3.org/2000/svg">'
    '<circle cx="58" cy="52" r="34" fill="none" stroke="#F59E0B" stroke-width="5" stroke-dasharray="10,7"/>'
    '<circle cx="58" cy="52" r="24" fill="#0F172A" stroke="#38BDF8" stroke-width="2.5"/>'
    '<polygon points="62,32 45,55 57,55 53,73 72,49 60,49" fill="#FACC15" stroke="#FFFFFF" stroke-width="1"/>'
    '<circle cx="112" cy="34" r="18" fill="none" stroke="#38BDF8" stroke-width="4" stroke-dasharray="7,5"/>'
    '<circle cx="112" cy="34" r="8" fill="#1E293B" stroke="#F59E0B" stroke-width="2"/>'
    '<path d="M 94 78 Q 104 60, 114 78 T 134 78 T 154 78" fill="none" stroke="#22C55E" stroke-width="2.8" stroke-linecap="round"/>'
    '</svg>'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

# --- BARRA LATERAL ---
with st.sidebar:
    st.markdown(
        '<div style="text-align:center; padding:16px; background:linear-gradient(180deg,#161F33,#0F172A); border-radius:16px; border:1px solid #334155;">'
        '<svg width="78" height="78" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">'
        '<circle cx="50" cy="50" r="38" fill="none" stroke="#F59E0B" stroke-width="7" stroke-dasharray="11,8"/>'
        '<circle cx="50" cy="50" r="28" fill="#0F172A" stroke="#38BDF8" stroke-width="2.5"/>'
        '<polygon points="54,28 36,52 49,52 45,72 65,46 52,46" fill="#FACC15" stroke="#FFFFFF" stroke-width="1.2"/>'
        '</svg>'
        '<h3 style="margin:6px 0 2px 0; color:#FBBF24; font-weight:800;">Ing. Mecánica Eléctrica</h3>'
        '<p style="font-size:0.82rem; color:#CBD5E1; margin:0;">CNE-Utilización • EM.010</p>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown("")
    opciones_nav = ["Inicio", "Domiciliario", "Industrial", "Ayuda"]
    etiquetas_nav = {
        "Inicio": "🏠 Pantalla Principal",
        "Domiciliario": "🏡 Área Domiciliaria (Vivienda)",
        "Industrial": "🏭 Área Industrial (Motores)",
        "Ayuda": "🧭 Centro de Ayuda y Diagnóstico"
    }
    sel = st.radio(
        "Ir a módulo:",
        opciones_nav,
        index=opciones_nav.index(st.session_state.pagina),
        format_func=lambda x: etiquetas_nav[x]
    )
    if sel != st.session_state.pagina:
        st.session_state.pagina = sel
        st.rerun()

    st.divider()
    st.markdown("**💾 Gestión de Proyecto**")
    st.download_button(
        "📝 Descargar Proyecto en Word (.docx)",
        data=generar_word_bytes(),
        file_name=f"Proyecto_Electrico_{date.today()}.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        type="primary",
        use_container_width=True
    )
    estado_json = json.dumps({
        "pot_alumbrado_w": st.session_state.pot_alumbrado_w,
        "md_total_kw": st.session_state.md_total_kw,
        "tipo_edificacion": st.session_state.tipo_edificacion,
        "n_pisos_edif": st.session_state.n_pisos_edif,
        "md_depto_kw_sel": st.session_state.md_depto_kw_sel,
        "md_pisos_dict": st.session_state.md_pisos_dict,
        "presupuesto_tramos": st.session_state.presupuesto_tramos,
        "memoria_datos": st.session_state.memoria_datos
    }, ensure_ascii=False, indent=2)
    st.download_button(
        "⬇️ Guardar Proyecto (.json)",
        data=estado_json.encode("utf-8"),
        file_name=f"proyecto_electrico_{date.today()}.json",
        mime="application/json",
        use_container_width=True
    )
    archivo_subido = st.file_uploader("⬆️ Cargar Proyecto (.json)", type=["json"])
    if archivo_subido is not None:
        try:
            datos_cargados = json.load(archivo_subido)
            st.session_state.pot_alumbrado_w = float(datos_cargados.get("pot_alumbrado_w", 1200.0))
            st.session_state.md_total_kw = float(datos_cargados.get("md_total_kw", 15.63))
            st.session_state.tipo_edificacion = datos_cargados.get("tipo_edificacion", "Unifamiliar")
            st.session_state.n_pisos_edif = int(datos_cargados.get("n_pisos_edif", 1))
            st.session_state.md_depto_kw_sel = float(datos_cargados.get("md_depto_kw_sel", 6.0))
            raw_dict = datos_cargados.get("md_pisos_dict", {})
            st.session_state.md_pisos_dict = {int(k): float(v) for k, v in raw_dict.items()}
            st.session_state.presupuesto_tramos = datos_cargados.get("presupuesto_tramos", {})
            st.session_state.memoria_datos = datos_cargados.get("memoria_datos", st.session_state.memoria_datos)
            st.success("Proyecto cargado correctamente.")
        except Exception as e:
            st.error(f"Error al leer JSON: {e}")

# --- BASES DE DATOS Y TABLAS NORMATIVAS ---
df_cables = pd.DataFrame([
    {"Seccion": 1.5,  "AWG": "16 AWG", "Iz_TW": 15,  "Iz_THW": 18,  "Tubo1F": "15 mm (1/2\")", "Tubo3F": "20 mm (3/4\")", "P_TW": 1.40,  "P_THW": 1.70,  "P_Tubo": 6.50},
    {"Seccion": 2.5,  "AWG": "14 AWG", "Iz_TW": 18,  "Iz_THW": 20,  "Tubo1F": "20 mm (3/4\")", "Tubo3F": "20 mm (3/4\")", "P_TW": 2.10,  "P_THW": 2.40,  "P_Tubo": 6.50},
    {"Seccion": 4.0,  "AWG": "12 AWG", "Iz_TW": 25,  "Iz_THW": 27,  "Tubo1F": "20 mm (3/4\")", "Tubo3F": "20 mm (3/4\")", "P_TW": 3.30,  "P_THW": 3.70,  "P_Tubo": 8.50},
    {"Seccion": 6.0,  "AWG": "10 AWG", "Iz_TW": 35,  "Iz_THW": 38,  "Tubo1F": "20 mm (3/4\")", "Tubo3F": "25 mm (1\")",   "P_TW": 4.90,  "P_THW": 5.40,  "P_Tubo": 8.50},
    {"Seccion": 10.0, "AWG": "8 AWG",  "Iz_TW": 46,  "Iz_THW": 50,  "Tubo1F": "20 mm (3/4\")", "Tubo3F": "25 mm (1\")",   "P_TW": 8.20,  "P_THW": 9.00,  "P_Tubo": 12.00},
    {"Seccion": 16.0, "AWG": "6 AWG",  "Iz_TW": 62,  "Iz_THW": 75,  "Tubo1F": "25 mm (1\")",   "Tubo3F": "35 mm (1 1/4\")","P_TW": 13.00, "P_THW": 14.20, "P_Tubo": 18.00},
    {"Seccion": 25.0, "AWG": "4 AWG",  "Iz_TW": 80,  "Iz_THW": 95,  "Tubo1F": "35 mm (1 1/4\")","Tubo3F": "40 mm (1 1/2\")","P_TW": 20.50, "P_THW": 22.00, "P_Tubo": 24.00},
    {"Seccion": 35.0, "AWG": "2 AWG",  "Iz_TW": 100, "Iz_THW": 120, "Tubo1F": "40 mm (1 1/2\")","Tubo3F": "40 mm (1 1/2\")","P_TW": 28.50, "P_THW": 31.00, "P_Tubo": 24.00}
])

df_lim_dv = pd.DataFrame([
    {"Tramo / Circuito": "Alimentador Principal (Medidor → TG / TD)", "Límite Máx. ΔV (%)": "1.5% – 2.5%", "Sección Mín. CNE": "4.0 mm²"},
    {"Tramo / Circuito": "Circuitos Derivados (Alumbrado / Tomas)", "Límite Máx. ΔV (%)": "2.5%", "Sección Mín. CNE": "2.5 mm²"},
    {"Tramo / Circuito": "Total Acumulado (Alimentador + Derivado)", "Límite Máx. ΔV (%)": "4.0%", "Sección Mín. CNE": "Según tramo"}
])

df_curvas_itm = pd.DataFrame([
    {"Curva": "Curva B", "Disparo Magnético": "3 a 5 × In", "Aplicación Típica": "Cargas resistivas puras, cables muy largos"},
    {"Curva": "Curva C", "Disparo Magnético": "5 a 10 × In", "Aplicación Típica": "Uso general en viviendas (alumbrado, tomas, duchas)"},
    {"Curva": "Curva D", "Disparo Magnético": "10 a 20 × In", "Aplicación Típica": "Motores con alto pico de arranque, transformadores"}
])

df_diferenciales = pd.DataFrame([
    {"Clase": "Clase AC", "Detecta": "Corriente alterna senoidal", "Aplicación": "Alumbrado, duchas, termas, cargas resistivas"},
    {"Clase": "Clase A", "Detecta": "AC + continua pulsante", "Aplicación": "Cocinas inducción, lavadoras inverter, PC, TV"},
    {"Sensibilidad": "30 mA", "Detecta": "Protección a personas", "Aplicación": "Obligatorio en viviendas y zonas húmedas"}
])

df_contactores = pd.DataFrame([
    {"Contactor Comercial (AC-3)": "9 A",  "Máx. Motor 220V (3Ø)": "3.0 HP",  "Máx. Motor 380V (3Ø)": "5.5 HP",  "Ejemplo": "LC1D09"},
    {"Contactor Comercial (AC-3)": "12 A", "Máx. Motor 220V (3Ø)": "4.0 HP",  "Máx. Motor 380V (3Ø)": "7.5 HP",  "Ejemplo": "LC1D12"},
    {"Contactor Comercial (AC-3)": "18 A", "Máx. Motor 220V (3Ø)": "5.5 HP",  "Máx. Motor 380V (3Ø)": "10.0 HP", "Ejemplo": "LC1D18"},
    {"Contactor Comercial (AC-3)": "25 A", "Máx. Motor 220V (3Ø)": "7.5 HP",  "Máx. Motor 380V (3Ø)": "15.0 HP", "Ejemplo": "LC1D25"},
    {"Contactor Comercial (AC-3)": "32 A", "Máx. Motor 220V (3Ø)": "10.0 HP", "Máx. Motor 380V (3Ø)": "20.0 HP", "Ejemplo": "LC1D32"},
    {"Contactor Comercial (AC-3)": "40 A", "Máx. Motor 220V (3Ø)": "15.0 HP", "Máx. Motor 380V (3Ø)": "25.0 HP", "Ejemplo": "LC1D40"}
])

# --- FUNCIONES DE CÁLCULO ---
def id_comercial(itm_val):
    for c in (25, 40, 63, 80, 100):
        if c >= itm_val:
            return c
    return 100

def rango_termico(i_nom):
    rangos = [(0.63, 1.0), (1.0, 1.6), (1.6, 2.5), (2.5, 4.0), (4.0, 6.3), (6.0, 10.0), (9.0, 14.0), (13.0, 18.0), (17.0, 23.0), (20.0, 25.0), (24.0, 32.0)]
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
                res["In"] = In; res["Id"] = Id; res["itm"] = itm
                res["dv_v"] = dv_v; res["dv_p"] = dv_p
                res["col_iz"] = col_iz; res["col_p"] = col_p
                res["sec_amp"] = sec_amp; res["sec_dv"] = row["Seccion"]
                res["criterio"] = "Caída de Tensión (ΔV)" if row["Seccion"] > sec_amp else "Capacidad de Corriente (Ampacidad)"
                return res
    return None

def mostrar_desglose(res, pot_w, volt, es_3f, long_m, dv_lim, fp=0.90, ef=1.0, es_motor=False, abrir_formulas=False):
    d1, d2, d3 = st.columns(3)
    d1.info(f"**1. Por Ampacidad (Corriente):**\n- $I_d$: **{res['Id']:.2f} A**\n- ITM elegido: **{int(res['itm'])} A**\n- Calibre mín.: **{res['sec_amp']} mm²**")
    d2.warning(f"**2. Por Caída de Tensión (ΔV):**\n- Distancia: **{long_m} m** (Lím: {dv_lim}%)\n- Caída: **{res['dv_v']:.2f} V ({res['dv_p']:.2f}%)**\n- Calibre mín.: **{res['sec_dv']} mm²**")
    d3.success(f"**3. Criterio Ganador:**\n- Mandó: **{res['criterio']}**\n- Sección final: **{res['Seccion']} mm² ({res['AWG']})**")

    id_sel = id_comercial(res["itm"])
    polos_itm = "3x" if es_3f else "2x"
    polos_id = "4x" if es_3f else "2x"

    with st.expander("📐 Fórmulas Paso a Paso (Corriente, Cable, ITM, Diferencial" + (", Guardamotor y Contactor" if es_motor else "") + ")", expanded=abrir_formulas):
        k_txt = r"\sqrt{3}" if es_3f else "2"
        if es_3f:
            st.latex(rf"I_n = \frac{{P}}{{\sqrt{{3}} \cdot V \cdot \cos\phi \cdot \eta}} = \frac{{{pot_w:,.0f}}}{{\sqrt{{3}} \cdot {volt} \cdot {fp} \cdot {ef}}} = \mathbf{{{res['In']:.2f}\text{{ A}}}}")
        else:
            st.latex(rf"I_n = \frac{{P}}{{V \cdot \cos\phi \cdot \eta}} = \frac{{{pot_w:,.0f}}}{{{volt} \cdot {fp} \cdot {ef}}} = \mathbf{{{res['In']:.2f}\text{{ A}}}}")
        st.latex(rf"I_d = 1.25 \cdot I_n = 1.25 \cdot {res['In']:.2f} = \mathbf{{{res['Id']:.2f}\text{{ A}}}}")
        st.latex(rf"\text{{ITM comercial}} \ge I_d \rightarrow \mathbf{{{polos_itm}{int(res['itm'])}\text{{ A}}}} \quad | \quad \text{{Diferencial (ID)}} \ge \text{{ITM}} \rightarrow \mathbf{{{polos_id}{id_sel}\text{{ A / 30 mA}}}}")
        st.latex(rf"\Delta V = \frac{{{k_txt} \cdot I_d \cdot \rho \cdot L}}{{S}} = \frac{{{k_txt} \cdot {res['Id']:.2f} \cdot 0.0175 \cdot {long_m}}}{{{res['Seccion']}}} = \mathbf{{{res['dv_v']:.2f}\text{{ V ({res['dv_p']:.2f}\%)}}}}")

        if es_motor:
            i_cont_min = res["In"] * 1.25
            r_term = rango_termico(res["In"])
            cont_sel = contactor_ac3(res["In"])
            st.markdown("**⚙️ Cálculo de Protecciones para Motor / Electrobomba:**")
            st.latex(rf"\text{{Guardamotor / Relé Térmico: rango que contenga a }} I_n = {res['In']:.2f}\text{{ A}} \rightarrow \mathbf{{{r_term}}}")
            st.latex(rf"\text{{Contactor (AC-3)}} \ge 1.25 \cdot I_n = 1.25 \cdot {res['In']:.2f} = {i_cont_min:.2f}\text{{ A}} \rightarrow \mathbf{{{cont_sel}}}")

        st.caption("**¿Qué significa cada letra?** • **In**: Corriente normal que consume el equipo • **Id**: Corriente de diseño (25% de margen) • **ITM**: Llave termomagnética que protege al cable • **ID**: Diferencial salvavidas (30 mA) • **ρ = 0.0175**: Resistividad del cobre • **L**: Longitud (m) • **S**: Sección del cable (mm²) • **ΔV**: Voltaje perdido en el camino.")

def boton_volver():
    if st.button("⬅️ Volver a la Pantalla Principal"):
        st.session_state.pagina = "Inicio"
        st.rerun()

# ==================== PANTALLA PRINCIPAL ====================
if st.session_state.pagina == "Inicio":
    st.markdown("### ¿Qué necesitas hacer hoy?")
    st.caption("Elige un módulo de cálculo o entra al **Centro de Ayuda y Diagnóstico** si tienes un problema técnico y no sabes por dónde empezar.")
    st.markdown("")

    c_dom, c_ind, c_help = st.columns(3)
    with c_dom:
        st.markdown(
            '<div class="sector-card">'
            '<div style="text-align:center; margin-bottom:8px;">'
            '<svg width="95" height="62" viewBox="0 0 110 72" xmlns="http://www.w3.org/2000/svg">'
            '<polygon points="55,6 15,34 95,34" fill="#F59E0B33" stroke="#F59E0B" stroke-width="2.5"/>'
            '<rect x="26" y="34" width="58" height="32" fill="#0F172A" stroke="#FBBF24" stroke-width="2.5" rx="3"/>'
            '<polygon points="58,39 47,51 54,51 51,62 64,48 56,48" fill="#FACC15"/>'
            '</svg></div>'
            '<h3>🏡 Domiciliario (Vivienda)</h3>'
            '<p>Diseño interior bajo <b>CNE y EM.010</b>:<br>'
            '• 💡 Iluminación (Ambiente o <b>Edificio</b>)<br>'
            '• 📊 Máxima Demanda <b>por piso</b> o total<br>'
            '• 🔌 Conductores <b>por piso</b> o vivienda<br>'
            '• 🛡️ Unifilar y Cargas Especiales <b>por piso</b><br>'
            '• 🌍 Puesta a Tierra (SPAT) ≤ 25 Ω<br>'
            '• 📄 Memoria en <b>Word (.docx)</b></p>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Entrar a Domiciliario", key="btn_dom", type="primary", use_container_width=True):
            ir_a("Domiciliario"); st.rerun()

    with c_ind:
        st.markdown(
            '<div class="sector-card-ind">'
            '<div style="text-align:center; margin-bottom:8px;">'
            '<svg width="95" height="62" viewBox="0 0 110 72" xmlns="http://www.w3.org/2000/svg">'
            '<circle cx="46" cy="36" r="24" fill="#38BDF822" stroke="#38BDF8" stroke-width="4" stroke-dasharray="9,6"/>'
            '<circle cx="46" cy="36" r="14" fill="#0F172A" stroke="#F59E0B" stroke-width="2"/>'
            '<text x="46" y="41" fill="#FACC15" font-size="14" font-weight="bold" text-anchor="middle">M</text>'
            '<circle cx="80" cy="24" r="12" fill="none" stroke="#22C55E" stroke-width="3" stroke-dasharray="5,4"/>'
            '<path d="M 68 54 L 78 44 L 84 50 L 96 38" fill="none" stroke="#FACC15" stroke-width="2.5" stroke-linecap="round"/>'
            '</svg></div>'
            '<h3>🏭 Industrial (Motores)</h3>'
            '<p>Fuerza motriz y planta:<br>'
            '• ⚙️ Arranque <b>DOL</b> y <b>Y-Δ</b><br>'
            '• 🔌 Verificación de <b>ΔV en arranque</b><br>'
            '• 🛡️ Guardamotor, Icu ≥ Icc y AC-3<br>'
            '• 🔋 <b>Banco de Condensadores</b><br>'
            '• 🗂️ Tablero de Múltiples Motores (CCM)</p>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Entrar a Industrial", key="btn_ind", type="primary", use_container_width=True):
            ir_a("Industrial"); st.rerun()

    with c_help:
        st.markdown(
            '<div class="sector-card-help">'
            '<div style="text-align:center; margin-bottom:8px;">'
            '<svg width="95" height="62" viewBox="0 0 110 72" xmlns="http://www.w3.org/2000/svg">'
            '<circle cx="55" cy="36" r="24" fill="#22C55E22" stroke="#4ADE80" stroke-width="3"/>'
            '<polygon points="55,18 61,36 55,54 49,36" fill="#4ADE80"/>'
            '<circle cx="55" cy="36" r="4" fill="#0F172A"/>'
            '</svg></div>'
            '<h3>🧭 Ayuda y Diagnóstico</h3>'
            '<p>Para profesionales de otras áreas:<br>'
            '• 🩺 Diagnóstico por <b>síntomas</b><br>'
            '• 🛒 ¿Qué pedir en la <b>ferretería</b>?<br>'
            '• ✅ Checklist de <b>Inspección en Campo</b><br>'
            '• 📝 Informe de observaciones en <b>Word</b><br>'
            '• 📚 Glosario práctico explicado en fácil</p>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Abrir Asistente y Guía", key="btn_help", type="primary", use_container_width=True):
            ir_a("Ayuda"); st.rerun()

# ==================== MÓDULO 1: ÁREA DOMICILIARIA ====================
elif st.session_state.pagina == "Domiciliario":
    boton_volver()
    st.markdown("## 🏡 Instalaciones Eléctricas Domiciliarias (CNE-Utilización / EM.010)")

    t_ilum, t_md, t_cond, t_prot, t_spat, t_mem = st.tabs((
        "💡 1. Iluminación",
        "📊 2. Máxima Demanda",
        "🔌 3. Conductores",
        "🛡️ 4. Protecciones / Unifilar",
        "🌍 5. Puesta a Tierra (SPAT)",
        "📄 6. Memoria Descriptiva"
    ))

    # --- 1. ILUMINACIÓN (AMBIENTE ÚNICO O EDIFICIO COMPLETO) ---
    with t_ilum:
        modo_lum = st.radio(
            "¿Qué deseas calcular?",
            ("🏠 Un solo ambiente / cuarto", "🏢 Todo el edificio (varios pisos y ambientes)"),
            horizontal=True,
            key="modo_ilum_sel"
        )

        if "Un solo" in modo_lum:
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
                ancho_a = st.number_input("Ancho a (m)", 1.0, 50.0, def_a, 0.5)
                largo_b = st.number_input("Largo b (m)", 1.0, 50.0, def_b, 0.5)
                altura_H = st.number_input("Altura H (m)", 2.0, 10.0, def_H, 0.1)
            with cl2:
                alt_plano = st.number_input("Altura plano trabajo h' (m)", 0.0, 1.5, def_hp, 0.05)
                susp_d = st.number_input("Suspensión d (m)", 0.0, 2.0, def_d, 0.1)
                E_req = st.number_input("Iluminancia Em (Lux)", 50, 1000, def_E, 50)
            with cl3:
                flujo_lampara = st.number_input("Flujo por luminaria ΦL (lm)", 500.0, 20000.0, def_flujo, 100.0)
                pot_unidad_w = st.number_input("Potencia por luminaria (W)", 5.0, 200.0, def_pot, 1.0)
                cu_val = st.number_input("Factor de Utilización (Cu)", 0.20, 0.90, def_cu, 0.01)
                fm_val = st.selectbox("Factor de Mantenimiento (Fm)", (0.80, 0.60), index=0)

            h_util = max(0.5, altura_H - alt_plano - susp_d)
            S_area = ancho_a * largo_b
            K_indice = (ancho_a * largo_b) / (h_util * (ancho_a + largo_b))
            flujo_total_lm = (E_req * S_area) / (cu_val * fm_val)
            N_luminarias = int(np.ceil(flujo_total_lm / flujo_lampara))
            n_ancho = max(1, int(round(np.sqrt(N_luminarias * (ancho_a / largo_b)))))
            n_largo = int(np.ceil(N_luminarias / n_ancho))
            N_instalado = n_ancho * n_largo
            E_real = (N_instalado * flujo_lampara * cu_val * fm_val) / S_area
            pot_total_lum_w = N_instalado * pot_unidad_w

            st.session_state.memoria_datos["lum"] = {
                "modo": "Ambiente único",
                "ambiente": preset_lum, "dimensiones": f"{ancho_a}×{largo_b}×{altura_H} m ({S_area:.1f} m²)",
                "E_req": E_req, "E_real": round(E_real, 1), "N_instalado": N_instalado,
                "distribucion": f"{n_ancho}×{n_largo}", "pot_total_w": round(pot_total_lum_w, 0)
            }
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Índice K / Altura útil", f"K = {K_indice:.2f}", f"h = {h_util:.2f} m")
            m2.metric("Luminarias a Instalar", f"{N_instalado} und", f"Distribución: {n_ancho} × {n_largo}")
            m3.metric("Iluminancia Obtenida", f"{E_real:.0f} Lux", f"Req: {E_req} Lux")
            m4.metric("Potencia Total", f"{pot_total_lum_w:.0f} W", f"{pot_total_lum_w/1000:.2f} kW")

            with st.expander("📐 Fórmulas y Cálculos Paso a Paso (Método de los Lúmenes)", expanded=True):
                st.latex(rf"h = H - h' - d = {altura_H} - {alt_plano} - {susp_d} = \mathbf{{{h_util:.2f}\text{{ m}}}}")
                st.latex(rf"K = \frac{{a \cdot b}}{{h \cdot (a + b)}} = \frac{{{ancho_a} \cdot {largo_b}}}{{{h_util:.2f} \cdot ({ancho_a} + {largo_b})}} = \mathbf{{{K_indice:.2f}}}")
                st.latex(rf"\Phi_T = \frac{{E_m \cdot S}}{{C_u \cdot F_m}} = \frac{{{E_req} \cdot {S_area:.1f}}}{{{cu_val} \cdot {fm_val}}} = \mathbf{{{flujo_total_lm:,.0f}\text{{ lm}}}}")
                st.latex(rf"N = \left\lceil \frac{{\Phi_T}}{{\Phi_L}} \right\rceil = \left\lceil \frac{{{flujo_total_lm:,.0f}}}{{{flujo_lampara:,.0f}}} \right\rceil = \mathbf{{{N_luminarias}\text{{ und}}}} \rightarrow \text{{Instaladas: }}\mathbf{{{N_instalado}\text{{ und }}}} ({n_ancho} \times {n_largo})")
                st.latex(rf"E_{{real}} = \frac{{N_{{inst}} \cdot \Phi_L \cdot C_u \cdot F_m}}{{S}} = \mathbf{{{E_real:.1f}\text{{ Lux}}}}")

            puntos_svg = "".join(
                f'<circle cx="{(j+0.5)*(440/n_ancho):.1f}" cy="{(i+0.5)*(210/n_largo):.1f}" r="14" fill="#FACC1533"/>'
                f'<circle cx="{(j+0.5)*(440/n_ancho):.1f}" cy="{(i+0.5)*(210/n_largo):.1f}" r="8" fill="#FACC15" stroke="#FFFFFF" stroke-width="2"/>'
                for i in range(n_largo) for j in range(n_ancho)
            )
            st.markdown(
                f'<div style="text-align:center; background:#0F172A; padding:12px; border-radius:14px; border:1px solid #334155; margin:12px 0;">'
                f'<svg width="480" height="240" viewBox="-40 -18 520 255" xmlns="http://www.w3.org/2000/svg">'
                f'<rect x="0" y="0" width="440" height="210" fill="#1E293B" stroke="#38BDF8" stroke-width="3" rx="6"/>'
                f'{puntos_svg}'
                f'<text x="220" y="230" fill="#E2E8F0" font-size="12" font-weight="bold" text-anchor="middle">a = {ancho_a} m • {n_ancho}×{n_largo} ({N_instalado} lum.)</text>'
                f'<text x="-18" y="105" fill="#7DD3FC" font-size="12" font-weight="bold" text-anchor="middle" transform="rotate(-90 -18 105)">b = {largo_b} m</text>'
                f'</svg></div>', unsafe_allow_html=True
            )
            if st.button("➡️ Enviar Potencia de Alumbrado a Conductores", type="primary", key="btn_env_lum_uni"):
                st.session_state.pot_alumbrado_w = pot_total_lum_w
                st.toast(f"Potencia ({pot_total_lum_w:.0f} W) enviada a C-1 Luminarias.", icon="💡")

        else:
            st.info("🏢 **Iluminación de Todo el Edificio:** Configura el número de pisos y edita libremente la tabla de ambientes en cada piso (puedes agregar o borrar filas).")
            c_ed1, c_ed2 = st.columns([1, 2])
            n_pisos_lum = c_ed1.number_input("Número de pisos del edificio", 1, 20, max(2, int(st.session_state.n_pisos_edif)), 1, key="lum_n_pisos")
            cu_def_ed = c_ed2.slider("Factor de Utilización (Cu) por defecto", 0.30, 0.85, 0.60, 0.05, key="lum_cu_ed")

            ambientes_base = [
                {"Ambiente": "Sala / Comedor", "Ancho (m)": 4.0, "Largo (m)": 5.0, "Altura H (m)": 2.8, "Lux req.": 150, "ΦL (lm)": 1800.0, "Pot. c/u (W)": 18.0},
                {"Ambiente": "Dormitorio 1",   "Ancho (m)": 3.5, "Largo (m)": 4.0, "Altura H (m)": 2.8, "Lux req.": 100, "ΦL (lm)": 1500.0, "Pot. c/u (W)": 15.0},
                {"Ambiente": "Cocina",         "Ancho (m)": 3.0, "Largo (m)": 4.0, "Altura H (m)": 2.8, "Lux req.": 300, "ΦL (lm)": 2400.0, "Pot. c/u (W)": 24.0},
                {"Ambiente": "Baño",           "Ancho (m)": 2.0, "Largo (m)": 2.5, "Altura H (m)": 2.8, "Lux req.": 150, "ΦL (lm)": 1200.0, "Pot. c/u (W)": 12.0},
                {"Ambiente": "Pasadizo",       "Ancho (m)": 1.5, "Largo (m)": 6.0, "Altura H (m)": 2.8, "Lux req.": 100, "ΦL (lm)": 1200.0, "Pot. c/u (W)": 12.0},
            ]

            resumen_edif_lum = []
            detalle_edif_lum = []
            total_lum_edif = 0
            total_w_edif = 0.0

            for p in range(1, int(n_pisos_lum) + 1):
                with st.expander(f"🏢 Piso {p} — Ambientes y Cálculo de Iluminación", expanded=(p == 1)):
                    df_amb_p = st.data_editor(
                        pd.DataFrame(ambientes_base),
                        num_rows="dynamic",
                        use_container_width=True,
                        hide_index=True,
                        key=f"lum_df_p{p}"
                    )
                    filas_calc = []
                    w_piso = 0.0
                    n_lum_piso = 0

                    for _, row in df_amb_p.iterrows():
                        amb = str(row.get("Ambiente", "Ambiente"))
                        a = max(0.5, float(row.get("Ancho (m)", 3.0)))
                        b = max(0.5, float(row.get("Largo (m)", 3.0)))
                        H = max(2.0, float(row.get("Altura H (m)", 2.8)))
                        E_r = max(50.0, float(row.get("Lux req.", 150.0)))
                        fl_l = max(100.0, float(row.get("ΦL (lm)", 1800.0)))
                        pot_u = max(1.0, float(row.get("Pot. c/u (W)", 18.0)))

                        h_u = max(0.5, H - 0.80)
                        area_u = a * b
                        k_u = (a * b) / (h_u * (a + b))
                        fl_t = (E_r * area_u) / (cu_def_ed * 0.80)
                        n_calc = int(np.ceil(fl_t / fl_l))
                        n_a = max(1, int(round(np.sqrt(n_calc * (a / b)))))
                        n_b = int(np.ceil(n_calc / n_a))
                        n_inst = n_a * n_b
                        e_ob = (n_inst * fl_l * cu_def_ed * 0.80) / area_u
                        p_tot_u = n_inst * pot_u

                        w_piso += p_tot_u
                        n_lum_piso += n_inst

                        fila_res = {
                            "Piso": f"Piso {p}",
                            "Ambiente": amb,
                            "Área (m²)": round(area_u, 1),
                            "Índice K": round(k_u, 2),
                            "Luminarias": n_inst,
                            "Distribución": f"{n_a} × {n_b}",
                            "Lux Obtenido": round(e_ob, 0),
                            "Pot. Total (W)": round(p_tot_u, 0)
                        }
                        filas_calc.append(fila_res)
                        detalle_edif_lum.append(fila_res)

                    if filas_calc:
                        st.dataframe(pd.DataFrame(filas_calc), use_container_width=True, hide_index=True)
                        st.success(f"**Subtotal Piso {p}:** **{n_lum_piso} luminarias**  |  **{w_piso:,.0f} W ({w_piso/1000:.2f} kW)**")

                    total_lum_edif += n_lum_piso
                    total_w_edif += w_piso
                    resumen_edif_lum.append({
                        "Piso": f"Piso {p}",
                        "Total Luminarias": n_lum_piso,
                        "Potencia Total (W)": round(w_piso, 0),
                        "Potencia (kW)": round(w_piso / 1000.0, 2)
                    })

            st.markdown("### 📊 Resumen de Iluminación — Todo el Edificio")
            col_t1, col_t2, col_t3 = st.columns(3)
            col_t1.metric("Pisos Calculados", f"{int(n_pisos_lum)} pisos")
            col_t2.metric("Total Luminarias Edificio", f"{total_lum_edif} und")
            col_t3.metric("Potencia Total Alumbrado", f"{total_w_edif:,.0f} W", f"{total_w_edif/1000:.2f} kW")

            df_res_lum_ed = pd.DataFrame(resumen_edif_lum)
            st.dataframe(df_res_lum_ed, use_container_width=True, hide_index=True)

            # --- FÓRMULAS PASO A PASO (EJEMPLO CON EL PRIMER AMBIENTE DEL EDIFICIO) ---
            with st.expander("📐 Fórmulas y Cálculos Paso a Paso (Método de los Lúmenes)", expanded=True):
                st.markdown("Para cada ambiente de la tabla se aplican las siguientes fórmulas (mostrando el **primer ambiente** como ejemplo de verificación):")
                if detalle_edif_lum:
                    ej = detalle_edif_lum[0]
                    st.latex(rf"h = H - h' = \text{{Altura útil (por defecto }} h' = 0.80\text{{ m)}}")
                    st.latex(rf"S = a \cdot b = \mathbf{{{ej['Área (m²)']}\text{{ m}}^2}} \qquad | \qquad K = \frac{{a \cdot b}}{{h \cdot (a + b)}} = \mathbf{{{ej['Índice K']}}}")
                    st.latex(rf"\Phi_T = \frac{{E_m \cdot S}}{{C_u \cdot F_m}} \qquad \text{{con }} C_u = {cu_def_ed:.2f}\text{{ y }} F_m = 0.80")
                    st.latex(rf"N = \left\lceil \frac{{\Phi_T}}{{\Phi_L}} \right\rceil \rightarrow \text{{Instaladas: }} \mathbf{{{ej['Luminarias']}\text{{ und}}}} \ ({ej['Distribución']})")
                    st.latex(rf"E_{{real}} = \frac{{N_{{inst}} \cdot \Phi_L \cdot C_u \cdot F_m}}{{S}} = \mathbf{{{ej['Lux Obtenido']:.0f}\text{{ Lux}}}} \qquad | \qquad P_{{total}} = N_{{inst}} \cdot P_{{c/u}} = \mathbf{{{ej['Pot. Total (W)']:.0f}\text{{ W}}}}")
                else:
                    st.latex(r"h = H - h' - d")
                    st.latex(r"K = \frac{a \cdot b}{h \cdot (a + b)}")
                    st.latex(r"\Phi_T = \frac{E_m \cdot S}{C_u \cdot F_m}")
                    st.latex(r"N = \left\lceil \frac{\Phi_T}{\Phi_L} \right\rceil")
                    st.latex(r"E_{real} = \frac{N_{inst} \cdot \Phi_L \cdot C_u \cdot F_m}{S}")

            # --- TABLAS NORMATIVAS DE REFERENCIA (EM.010 / MÉTODO DE LOS LÚMENES) ---
            with st.expander("📋 Tablas Normativas de Referencia (EM.010 • Cu • Fm)", expanded=False):
                st.markdown("**1. Niveles de Iluminancia Recomendados ($E_m$ en Lux — Norma EM.010 / RNE)**")
                df_em010 = pd.DataFrame([
                    {"Ambiente": "Dormitorios / Pasadizos / Escaleras", "Lux Mínimo (Em)": 100, "Tipo de Uso": "Circulación y descanso"},
                    {"Ambiente": "Sala / Comedor / Baño", "Lux Mínimo (Em)": 150, "Tipo de Uso": "Vivienda general"},
                    {"Ambiente": "Cocina / Lavandería / Área de servicio", "Lux Mínimo (Em)": 300, "Tipo de Uso": "Trabajo doméstico"},
                    {"Ambiente": "Estudio / Oficina / Aula de clases", "Lux Mínimo (Em)": 500, "Tipo de Uso": "Lectura y trabajo visual"},
                    {"Ambiente": "Talleres / Laboratorios", "Lux Mínimo (Em)": 500, "Tipo de Uso": "Trabajo de precisión"},
                ])
                st.dataframe(df_em010, use_container_width=True, hide_index=True)

                tc1, tc2 = st.columns(2)
                with tc1:
                    st.markdown("**2. Factor de Mantenimiento ($F_m$)**")
                    df_fm = pd.DataFrame([
                        {"Ambiente / Limpieza": "Limpio (Vivienda, oficina)", "Fm": 0.80},
                        {"Ambiente / Limpieza": "Normal (Comercio, aula)", "Fm": 0.70},
                        {"Ambiente / Limpieza": "Sucio (Taller, industria)", "Fm": 0.60},
                    ])
                    st.dataframe(df_fm, use_container_width=True, hide_index=True)
                with tc2:
                    st.markdown("**3. Factor de Utilización ($C_u$ referencial)**")
                    df_cu = pd.DataFrame([
                        {"Índice del Local (K)": "K < 1.0 (Local estrecho/alto)", "Cu (Techo 70% / Pared 50%)": "0.45 – 0.55"},
                        {"Índice del Local (K)": "1.0 ≤ K ≤ 2.0 (Vivienda típica)", "Cu (Techo 70% / Pared 50%)": "0.55 – 0.65"},
                        {"Índice del Local (K)": "K > 2.0 (Local amplio/bajo)", "Cu (Techo 70% / Pared 50%)": "0.65 – 0.75"},
                    ])
                    st.dataframe(df_cu, use_container_width=True, hide_index=True)

            st.session_state.memoria_datos["lum"] = {
                "modo": f"Edificio completo ({int(n_pisos_lum)} pisos)",
                "total_luminarias": total_lum_edif,
                "pot_total_w": round(total_w_edif, 0),
                "resumen_por_piso": resumen_edif_lum
            }

            if st.button("➡️ Enviar Potencia Total de Alumbrado a Conductores", type="primary", key="btn_env_lum_edif"):
                st.session_state.pot_alumbrado_w = float(total_w_edif)
                st.toast(f"Potencia total ({total_w_edif:,.0f} W) enviada a C-1 Luminarias.", icon="🏢")

    # --- 2. MÁXIMA DEMANDA (CUADRO DE CARGAS POR PISO EN EDIFICIO) ---
    with t_md:
        op1 = "1. Cuadro de Cargas: Cargas realmente a instalarse"
        op2 = "2. Vivienda Unifamiliar por Área Techada (Regla 050-200)"
        op3 = "3. Edificio / Multifamiliar + Terraza (Regla 050-202)"
        met_md = st.radio("Método (define automáticamente los Medidores, Tableros y Diferenciales):", (op1, op2, op3), index=0)
        df_grafico = None

        if "1. Cuadro" in met_md:
            st.session_state.tipo_edificacion = "Unifamiliar"
            st.session_state.n_pisos_edif = 1
            df_m1_base = pd.DataFrame([
                {"Circuito": "C1", "Descripción": "Alumbrado 1er piso", "Cantidad": 6, "Carga Unitaria (W)": 50.0, "Factor de Demanda": 1.0},
                {"Circuito": "C2", "Descripción": "Tomacorrientes 1er piso", "Cantidad": 4, "Carga Unitaria (W)": 150.0, "Factor de Demanda": 1.0},
                {"Circuito": "C3", "Descripción": "Cocina Eléctrica", "Cantidad": 1, "Carga Unitaria (W)": 5600.0, "Factor de Demanda": 1.0},
                {"Circuito": "C4", "Descripción": "Calentador de Agua", "Cantidad": 1, "Carga Unitaria (W)": 1180.0, "Factor de Demanda": 1.0},
                {"Circuito": "C5", "Descripción": "Lavadora", "Cantidad": 1, "Carga Unitaria (W)": 1000.0, "Factor de Demanda": 1.0},
                {"Circuito": "C6", "Descripción": "Electrobomba", "Cantidad": 1, "Carga Unitaria (W)": 373.0, "Factor de Demanda": 1.0},
                {"Circuito": "C7", "Descripción": "Reserva", "Cantidad": 1, "Carga Unitaria (W)": 1500.0, "Factor de Demanda": 1.0}
            ])
            df_m1 = st.data_editor(df_m1_base, num_rows="dynamic", use_container_width=True, hide_index=True)
            df_m1["Pot. Instalada (W)"] = df_m1["Cantidad"] * df_m1["Carga Unitaria (W)"]
            df_m1["Máx. Demanda (W)"] = df_m1["Pot. Instalada (W)"] * df_m1["Factor de Demanda"]
            st.session_state.memoria_datos["cuadro_cargas"] = df_m1.to_dict(orient="records")
            pi_tot, md_tot_w, fs_def = df_m1["Pot. Instalada (W)"].sum(), df_m1["Máx. Demanda (W)"].sum(), 0.80
            df_grafico = df_m1[["Circuito", "Máx. Demanda (W)"]].set_index("Circuito")

        elif "2. Vivienda" in met_md:
            st.session_state.tipo_edificacion = "Unifamiliar"
            st.session_state.n_pisos_edif = 1
            ca1, ca2, ca3, ca4 = st.columns(4)
            area_tot = ca1.number_input("Área Techada (m²)", 30.0, 1000.0, 250.0, 10.0)
            base_90 = ca2.selectbox("Primeros 90 m² (W)", (2500.0, 1500.0), index=0)
            w_lav = ca3.number_input("Lavadora (W)", 0.0, 5000.0, 1000.0, 100.0)
            w_cal = ca4.number_input("Calentador (W)", 0.0, 6000.0, 1500.0, 100.0)
            area_extra = int(np.ceil(max(0.0, area_tot - 90.0) / 90.0)) * 1000.0
            pi_tot = base_90 + area_extra + w_lav + w_cal
            md_tot_w, fs_def = pi_tot, 0.85
            df_cc_uni = pd.DataFrame([
                {"Carga": "Primeros 90 m² (Base)", "Pot. Instalada (W)": base_90, "Factor de Demanda": 1.0, "Máx. Demanda (W)": base_90},
                {"Carga": f"Área Extra ({max(0.0, area_tot-90.0):.0f} m²)", "Pot. Instalada (W)": area_extra, "Factor de Demanda": 1.0, "Máx. Demanda (W)": area_extra},
                {"Carga": "Lavadora", "Pot. Instalada (W)": w_lav, "Factor de Demanda": 1.0, "Máx. Demanda (W)": w_lav},
                {"Carga": "Calentador de Agua", "Pot. Instalada (W)": w_cal, "Factor de Demanda": 1.0, "Máx. Demanda (W)": w_cal},
            ])
            st.session_state.memoria_datos["cuadro_cargas"] = df_cc_uni.to_dict(orient="records")
            df_grafico = df_cc_uni[["Carga", "Máx. Demanda (W)"]].set_index("Carga")

        else:
            st.session_state.tipo_edificacion = "Edificio"
            ce1, ce2, ce3 = st.columns(3)
            n_deptos = ce1.number_input("N° Pisos / Deptos", 2, 50, 3, 1)
            w_terraza = ce2.number_input("Terraza / Azotea (W)", 0.0, 15000.0, 3000.0, 250.0)
            w_sg = ce3.number_input("Servicios Generales (W)", 0.0, 20000.0, 1500.0, 250.0)
            st.session_state.n_pisos_edif = int(n_deptos)

            st.markdown("#### 📋 Cuadro de Cargas Independiente por Piso (Formato CNE / Regla 050-200)")
            st.caption("Abre cada piso para editar su área techada, lavadora, calentador, cocina y F.S. Se genera el cuadro de cargas exacto para cada uno.")

            md_pisos_dict = {}
            resumen_edif = []
            todos_cuadros = []
            pi_tot = 0.0
            md_tot_w = 0.0

            for p in range(1, int(n_deptos) + 1):
                with st.expander(f"🏢 Piso / Depto {p} — Cuadro de Cargas", expanded=(p == 1)):
                    cp1, cp2, cp3, cp4, cp5 = st.columns(5)
                    area_p = cp1.number_input("Área (m²)", 30.0, 1000.0, 250.0 if p == 1 else 120.0, 10.0, key=f"edif_area_{p}")
                    lav_p = cp2.number_input("Lavadora (W)", 0.0, 5000.0, 1000.0, 100.0, key=f"edif_lav_{p}")
                    cal_p = cp3.number_input("Calentador (W)", 0.0, 6000.0, 1500.0, 100.0, key=f"edif_cal_{p}")
                    coc_p = cp4.number_input("Cocina / Otros (W)", 0.0, 15000.0, 0.0, 500.0, key=f"edif_coc_{p}")
                    fs_p = cp5.number_input("F.S.", 0.50, 1.00, 0.80, 0.05, key=f"edif_fs_{p}")

                    filas_piso = []
                    c_num = 1
                    restante = area_p
                    primeros = min(90.0, restante)
                    filas_piso.append({
                        "CIRCUITO": f"C{c_num}", "DESCRIPCION": "Alumbrado y tomacorrientes",
                        "CANTIDAD": f"Primeros {primeros:.0f} m²", "CARGA UNITARIA (W)": 2500.0,
                        "POTENCIA INSTALADA (W)": 2500.0, "FACTOR DE DEMANDA": 1.0, "MAXIMA DEMANDA (W)": 2500.0
                    })
                    restante -= primeros
                    c_num += 1

                    while restante > 0:
                        tramo = min(90.0, restante)
                        filas_piso.append({
                            "CIRCUITO": f"C{c_num}", "DESCRIPCION": "Alumbrado y tomacorrientes",
                            "CANTIDAD": f"Siguientes {tramo:.0f} m²", "CARGA UNITARIA (W)": 1000.0,
                            "POTENCIA INSTALADA (W)": 1000.0, "FACTOR DE DEMANDA": 1.0, "MAXIMA DEMANDA (W)": 1000.0
                        })
                        restante -= tramo
                        c_num += 1

                    if lav_p > 0:
                        filas_piso.append({
                            "CIRCUITO": f"C{c_num}", "DESCRIPCION": "Lavadora",
                            "CANTIDAD": "1", "CARGA UNITARIA (W)": lav_p,
                            "POTENCIA INSTALADA (W)": lav_p, "FACTOR DE DEMANDA": 1.0, "MAXIMA DEMANDA (W)": lav_p
                        })
                        c_num += 1
                    if cal_p > 0:
                        filas_piso.append({
                            "CIRCUITO": f"C{c_num}", "DESCRIPCION": "Calentador",
                            "CANTIDAD": "1", "CARGA UNITARIA (W)": cal_p,
                            "POTENCIA INSTALADA (W)": cal_p, "FACTOR DE DEMANDA": 1.0, "MAXIMA DEMANDA (W)": cal_p
                        })
                        c_num += 1
                    if coc_p > 0:
                        filas_piso.append({
                            "CIRCUITO": f"C{c_num}", "DESCRIPCION": "Cocina / Otros",
                            "CANTIDAD": "1", "CARGA UNITARIA (W)": coc_p,
                            "POTENCIA INSTALADA (W)": coc_p, "FACTOR DE DEMANDA": 1.0, "MAXIMA DEMANDA (W)": coc_p
                        })

                    df_p = pd.DataFrame(filas_piso)
                    pi_p = df_p["POTENCIA INSTALADA (W)"].sum()
                    md_p_w = df_p["MAXIMA DEMANDA (W)"].sum()
                    md_p_kw = round(md_p_w / 1000.0, 2)
                    pot_cont_p = round(md_p_kw * fs_p, 2)

                    fila_total = pd.DataFrame([{
                        "CIRCUITO": "TOTAL", "DESCRIPCION": "", "CANTIDAD": "",
                        "CARGA UNITARIA (W)": None, "POTENCIA INSTALADA (W)": pi_p,
                        "FACTOR DE DEMANDA": None, "MAXIMA DEMANDA (W)": md_p_w
                    }])
                    df_p_ver = pd.concat([df_p, fila_total], ignore_index=True)
                    st.dataframe(df_p_ver, use_container_width=True, hide_index=True)

                    df_res_p = pd.DataFrame([{
                        " ": "Potencia a contratar =",
                        "M.D (kW)": md_p_kw,
                        "F.S": fs_p,
                        "Total (kW)": pot_cont_p
                    }])
                    st.dataframe(df_res_p, use_container_width=True, hide_index=True)

                    md_pisos_dict[p] = md_p_kw
                    pi_tot += pi_p
                    md_tot_w += md_p_w
                    resumen_edif.append({
                        "Piso / Depto": f"Piso {p}", "Área (m²)": area_p,
                        "Pot. Instalada (W)": pi_p, "M.D. Piso (kW)": md_p_kw,
                        "F.S.": fs_p, "Pot. Contratar (kW)": pot_cont_p
                    })
                    for row in filas_piso:
                        todos_cuadros.append({"Piso": f"Piso {p}", **row})

            st.session_state.md_pisos_dict = md_pisos_dict
            st.session_state.md_depto_kw_sel = list(md_pisos_dict.values())[0]
            md_sg_tot_w = (w_terraza * 0.75) + w_sg
            pi_tot += w_terraza + w_sg
            md_tot_w += md_sg_tot_w
            fs_def = 1.0

            st.markdown("#### ✅ Resumen General de Pisos")
            df_res_edif = pd.DataFrame(resumen_edif)
            st.dataframe(df_res_edif, use_container_width=True, hide_index=True)

            st.session_state.memoria_datos["cuadro_cargas"] = todos_cuadros
            df_grafico = df_res_edif[["Piso / Depto", "M.D. Piso (kW)"]].set_index("Piso / Depto")

        md_tot_kw = md_tot_w / 1000.0
        if st.session_state.tipo_edificacion == "Unifamiliar":
            c1k, c2k, c3k, c4k = st.columns(4)
            c1k.metric("Potencia Instalada", f"{pi_tot:,.0f} W", f"{pi_tot/1000:.2f} kW")
            c2k.metric("Máxima Demanda (M.D.)", f"{md_tot_w:,.0f} W", f"{md_tot_kw:.2f} kW")
            fs_val = c3k.number_input("Factor Simultaneidad (F.S.)", 0.50, 1.00, fs_def, 0.05)
            pot_contratar = round(md_tot_kw * fs_val, 2)
            c4k.metric("POTENCIA A CONTRATAR", f"{pot_contratar:.2f} kW", f"M.D. × F.S. ({fs_val})")
            st.session_state.memoria_datos["md"] = {"metodo": met_md, "pi_kw": round(pi_tot/1000.0, 2), "md_kw": round(md_tot_kw, 2), "fs": fs_val, "pot_contratar_kw": pot_contratar}
            st.info("🏠 Seleccionaste **Vivienda Unifamiliar**: en la pestaña **4. Protecciones / Unifilar** se configurará **1 solo Medidor, 1 Tablero General (TG) y 1 solo Interruptor Diferencial (ID) general** para toda la casa.")
        else:
            st.session_state.memoria_datos["md"] = {
                "metodo": met_md,
                "n_pisos": st.session_state.n_pisos_edif,
                "md_por_piso_kw": st.session_state.md_pisos_dict,
                "servicios_generales_w": round(md_sg_tot_w, 0)
            }
            st.info(f"🏢 Seleccionaste **Edificio / Multifamiliar de {st.session_state.n_pisos_edif} pisos**: cada piso tiene su propia **M.D. independiente**. En **3. Conductores** y **4. Protecciones / Unifilar** cada piso jalará automáticamente **su propia M.D.**, su medidor, su alimentador, su tablero y sus cargas especiales.")

        if "1. Cuadro" not in met_md and "3. Edificio" not in met_md and st.session_state.memoria_datos.get("cuadro_cargas"):
            st.markdown("**📋 Cuadro de Cargas Generado**")
            st.dataframe(pd.DataFrame(st.session_state.memoria_datos["cuadro_cargas"]), use_container_width=True, hide_index=True)

        if df_grafico is not None:
            st.markdown("**📊 Distribución Gráfica de Cargas**")
            st.bar_chart(df_grafico, color="#F59E0B")

        if st.button("➡️ Enviar Máxima Demanda a Conductores", type="primary"):
            st.session_state.md_total_kw = float(md_tot_kw)
            st.toast("Datos actualizados en la pestaña 3. Conductores.", icon="📊")

    # --- 3. CONDUCTORES (TODO POR PISO SI ES EDIFICIO, FÓRMULAS ABIERTAS EN PISO 1) ---
    with t_cond:
        sa, sl, stc, stab = st.tabs(("Alimentador Principal", "C-1 Luminarias", "C-2 Tomacorrientes", "📋 Tablas Normativas"))
        with sa:
            if st.session_state.tipo_edificacion == "Edificio":
                n_pisos_c = st.session_state.n_pisos_edif
                st.info(f"🏢 **Edificio / Multifamiliar ({n_pisos_c} pisos):** El cálculo del alimentador se hace **por cada piso/departamento con su propia M.D. independiente**. En el **Piso 1** se muestran las fórmulas abiertas como ejemplo.")

                fc1, fc2, fc3 = st.columns(3)
                sis_edif = fc1.selectbox("Sistema por Piso", ("Monofásico 220V", "Trifásico 220V", "Trifásico 380V"), key="edif_sis")
                aisl_edif = fc2.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="edif_aisl")
                long_base_p1 = fc3.number_input("Long. base Piso 1 (m)", 1.0, 100.0, 10.0, 1.0, key="edif_l1")
                es_3f_e, volt_e = "Trifásico" in sis_edif, 380 if "380" in sis_edif else 220

                resumen_pisos_cond = []
                for p in range(1, n_pisos_c + 1):
                    md_piso_ind = st.session_state.md_pisos_dict.get(p, float(st.session_state.md_depto_kw_sel))
                    long_p_def = long_base_p1 + (p - 1) * 3.0
                    es_ej = (p == 1)
                    with st.expander(f"📍 Piso / Depto {p} — Alimentador kWh-{p:02d} → TD-{p} ({md_piso_ind:.2f} kW)" + (" (Ejemplo de cálculo)" if es_ej else ""), expanded=es_ej):
                        cp1, cp2 = st.columns(2)
                        md_p_val = cp1.number_input(f"M.D. Piso {p} (kW)", 1.0, 50.0, float(md_piso_ind), 0.5, key=f"md_p_{p}")
                        long_p_val = cp2.number_input(f"Longitud kWh-{p:02d} → TD-{p} (m)", 1.0, 150.0, float(long_p_def), 1.0, key=f"long_p_{p}")
                        res_p = calcular_tramo(md_p_val * 1000.0, volt_e, es_3f_e, long_p_val, aisl_edif, 1.5, 4.0)
                        if res_p is not None:
                            m1, m2, m3, m4 = st.columns(4)
                            m1.metric("Conductor", f"{res_p['Seccion']} mm²", res_p["AWG"])
                            m2.metric("ITM Piso", f"{'3x' if es_3f_e else '2x'}{int(res_p['itm'])} A", "Curva C")
                            m3.metric("Ducto PVC-P", res_p["Tubo3F"] if es_3f_e else res_p["Tubo1F"])
                            m4.metric("Caída de Tensión", f"{res_p['dv_p']:.2f}%", f"{res_p['dv_v']:.2f} V (Lím: 1.5%)")
                            mostrar_desglose(res_p, md_p_val * 1000.0, volt_e, es_3f_e, long_p_val, 1.5, abrir_formulas=es_ej)
                            n_c_p = 4 if es_3f_e else 3
                            st.session_state.presupuesto_tramos[f"Alim. Piso {p}"] = {
                                "Sección (mm²)": res_p["Seccion"], "Long. (m)": long_p_val, "Cond.": n_c_p,
                                "Costo (S/)": round(long_p_val * (n_c_p * res_p[res_p["col_p"]] + res_p["P_Tubo"]), 2)
                            }
                            resumen_pisos_cond.append({
                                "Piso": f"Piso {p} (TD-{p})", "M.D. (kW)": md_p_val, "Long. (m)": long_p_val,
                                "Conductor": f"{res_p['Seccion']} mm²", "ITM": f"{'3x' if es_3f_e else '2x'}{int(res_p['itm'])} A",
                                "ΔV (%)": f"{res_p['dv_p']:.2f}%"
                            })

                if resumen_pisos_cond:
                    st.markdown("### 📋 Resumen de Alimentadores por Piso")
                    st.dataframe(pd.DataFrame(resumen_pisos_cond), use_container_width=True, hide_index=True)
                    st.session_state.memoria_datos["alim"] = resumen_pisos_cond

            else:
                fa1, fa2, fa3, fa4 = st.columns(4)
                pot_alim_kw = fa1.number_input("Máxima Demanda (kW)", 1.0, 200.0, float(st.session_state.md_total_kw), 0.5, key="alim_kw")
                sis_alim = fa2.selectbox("Sistema", ("Monofásico 220V", "Trifásico 220V", "Trifásico 380V"), key="alim_sis")
                long_alim = fa3.number_input("Longitud (m)", 1.0, 200.0, 15.0, 1.0, key="alim_long")
                aisl_alim = fa4.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="alim_aisl")
                es_3f_a, volt_a = "Trifásico" in sis_alim, 380 if "380" in sis_alim else 220
                res_a = calcular_tramo(pot_alim_kw * 1000.0, volt_a, es_3f_a, long_alim, aisl_alim, 1.5, 4.0)
                if res_a is not None:
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Conductor", f"{res_a['Seccion']} mm²", res_a["AWG"])
                    m2.metric("ITM General", f"{'3x' if es_3f_a else '2x'}{int(res_a['itm'])} A", "Curva C")
                    m3.metric("Ducto PVC-P", res_a["Tubo3F"] if es_3f_a else res_a["Tubo1F"])
                    m4.metric("Caída de Tensión", f"{res_a['dv_p']:.2f}%", f"{res_a['dv_v']:.2f} V (Lím: 1.5%)")
                    mostrar_desglose(res_a, pot_alim_kw * 1000.0, volt_a, es_3f_a, long_alim, 1.5, abrir_formulas=True)
                    n_c = 4 if es_3f_a else 3
                    st.session_state.presupuesto_tramos["Alimentador"] = {"Sección (mm²)": res_a["Seccion"], "Long. (m)": long_alim, "Cond.": n_c, "Costo (S/)": round(long_alim * (n_c * res_a[res_a["col_p"]] + res_a["P_Tubo"]), 2)}
                    st.session_state.memoria_datos["alim"] = {"seccion": f"{res_a['Seccion']} mm² ({res_a['AWG']})", "itm": f"{'3x' if es_3f_a else '2x'}{int(res_a['itm'])} A", "dv": f"{res_a['dv_p']:.2f}%"}
                    st.info(f"🛒 **¿Qué pedir en la ferretería?** Pide **{n_c} tramos de {long_alim:.0f} m** de cable de cobre **{res_a['Seccion']} mm² ({res_a['AWG']}) {aisl_alim.split()[0]}**, tubo PVC-P de **{res_a['Tubo3F'] if es_3f_a else res_a['Tubo1F']}** y una llave termomagnética **{'3x' if es_3f_a else '2x'}{int(res_a['itm'])} A Curva C**.")

        with sl:
            if st.session_state.tipo_edificacion == "Edificio":
                n_pisos_l = st.session_state.n_pisos_edif
                st.info(f"🏢 **Edificio ({n_pisos_l} pisos):** Cálculo independiente de **C-1 Luminarias** por piso. En el **Piso 1** se muestran las fórmulas abiertas como ejemplo.")
                res_c1_pisos = []
                for p in range(1, n_pisos_l + 1):
                    es_ej = (p == 1)
                    with st.expander(f"💡 Piso {p} — C-1 Luminarias" + (" (Ejemplo de cálculo)" if es_ej else ""), expanded=es_ej):
                        fl1, fl2, fl3, fl4 = st.columns(4)
                        pot_lum_w = fl1.number_input(f"Potencia Alum. P{p} (W)", 50.0, 20000.0, float(st.session_state.pot_alumbrado_w), 50.0, key=f"lum_w_p{p}")
                        volt_lum = fl2.selectbox("Tensión (V)", (220, 380), index=0, key=f"lum_v_p{p}")
                        long_lum = fl3.number_input(f"Longitud P{p} (m)", 1.0, 150.0, 20.0, 1.0, key=f"lum_l_p{p}")
                        aisl_lum = fl4.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key=f"lum_a_p{p}")
                        res_l = calcular_tramo(pot_lum_w, volt_lum, False, long_lum, aisl_lum, 2.5, 2.5)
                        if res_l is not None:
                            m1, m2, m3, m4 = st.columns(4)
                            m1.metric("Conductor", f"{res_l['Seccion']} mm²", res_l["AWG"])
                            m2.metric("ITM C-1", f"2x{int(res_l['itm'])} A", "Curva C")
                            m3.metric("Diferencial (ID)", f"2x{id_comercial(res_l['itm'])} A / 30 mA", f"TD-{p}")
                            m4.metric("Caída de Tensión", f"{res_l['dv_p']:.2f}%", f"{res_l['dv_v']:.2f} V")
                            if es_ej:
                                mostrar_desglose(res_l, pot_lum_w, volt_lum, False, long_lum, 2.5, abrir_formulas=True)
                            st.session_state.presupuesto_tramos[f"C-1 Alum. Piso {p}"] = {
                                "Sección (mm²)": res_l["Seccion"], "Long. (m)": long_lum, "Cond.": 2,
                                "Costo (S/)": round(long_lum * (2 * res_l[res_l["col_p"]] + res_l["P_Tubo"]), 2)
                            }
                            res_c1_pisos.append({"Piso": f"Piso {p}", "Pot. (W)": pot_lum_w, "Cable": f"{res_l['Seccion']} mm²", "ITM": f"2x{int(res_l['itm'])} A", "ΔV (%)": f"{res_l['dv_p']:.2f}%"})
                if res_c1_pisos:
                    st.dataframe(pd.DataFrame(res_c1_pisos), use_container_width=True, hide_index=True)
                    st.session_state.memoria_datos["c1"] = res_c1_pisos
            else:
                fl1, fl2, fl3, fl4 = st.columns(4)
                pot_lum_w = fl1.number_input("Potencia Alumbrado (W)", 50.0, 20000.0, float(st.session_state.pot_alumbrado_w), 50.0, key="lum_w")
                volt_lum = fl2.selectbox("Tensión (V)", (220, 380), index=0, key="lum_v")
                long_lum = fl3.number_input("Longitud (m)", 1.0, 150.0, 20.0, 1.0, key="lum_long")
                aisl_lum = fl4.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="lum_aisl")
                res_l = calcular_tramo(pot_lum_w, volt_lum, False, long_lum, aisl_lum, 2.5, 2.5)
                if res_l is not None:
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Conductor", f"{res_l['Seccion']} mm²", res_l["AWG"])
                    m2.metric("ITM C-1", f"2x{int(res_l['itm'])} A", "Curva C")
                    m3.metric("Diferencial (ID)", f"2x{id_comercial(res_l['itm'])} A / 30 mA", "O usa ID general (Pest. 4)")
                    m4.metric("Caída de Tensión", f"{res_l['dv_p']:.2f}%", f"{res_l['dv_v']:.2f} V (Lím: 2.5%)")
                    mostrar_desglose(res_l, pot_lum_w, volt_lum, False, long_lum, 2.5, abrir_formulas=True)
                    st.session_state.presupuesto_tramos["C-1 Alumbrado"] = {"Sección (mm²)": res_l["Seccion"], "Long. (m)": long_lum, "Cond.": 2, "Costo (S/)": round(long_lum * (2 * res_l[res_l["col_p"]] + res_l["P_Tubo"]), 2)}
                    st.session_state.memoria_datos["c1"] = {"seccion": f"{res_l['Seccion']} mm²", "itm": f"2x{int(res_l['itm'])} A", "id": f"2x{id_comercial(res_l['itm'])} A / 30 mA", "dv": f"{res_l['dv_p']:.2f}%"}

        with stc:
            if st.session_state.tipo_edificacion == "Edificio":
                n_pisos_t = st.session_state.n_pisos_edif
                st.info(f"🏢 **Edificio ({n_pisos_t} pisos):** Cálculo independiente de **C-2 Tomacorrientes** por piso. En el **Piso 1** se muestran las fórmulas abiertas como ejemplo.")
                res_c2_pisos = []
                for p in range(1, n_pisos_t + 1):
                    es_ej = (p == 1)
                    with st.expander(f"🔌 Piso {p} — C-2 Tomacorrientes" + (" (Ejemplo de cálculo)" if es_ej else ""), expanded=es_ej):
                        ft1, ft2, ft3, ft4 = st.columns(4)
                        n_tomas = ft1.number_input(f"N° Salidas P{p}", 1, 50, 10, 1, key=f"tom_n_p{p}")
                        w_toma = ft2.number_input(f"Carga c/u P{p} (W)", 100.0, 500.0, 150.0, 50.0, key=f"tom_w_p{p}")
                        long_tom = ft3.number_input(f"Longitud P{p} (m)", 1.0, 150.0, 18.0, 1.0, key=f"tom_l_p{p}")
                        aisl_tom = ft4.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key=f"tom_a_p{p}")
                        res_t = calcular_tramo(n_tomas * w_toma, 220, False, long_tom, aisl_tom, 2.5, 2.5)
                        if res_t is not None:
                            m1, m2, m3, m4 = st.columns(4)
                            m1.metric("Conductor", f"{res_t['Seccion']} mm²", res_t["AWG"])
                            m2.metric("ITM C-2", f"2x{int(res_t['itm'])} A", "Curva C")
                            m3.metric("Diferencial (ID)", f"2x{id_comercial(res_t['itm'])} A / 30 mA", f"TD-{p}")
                            m4.metric("Caída de Tensión", f"{res_t['dv_p']:.2f}%", f"{res_t['dv_v']:.2f} V")
                            if es_ej:
                                mostrar_desglose(res_t, n_tomas * w_toma, 220, False, long_tom, 2.5, abrir_formulas=True)
                            st.session_state.presupuesto_tramos[f"C-2 Tomas Piso {p}"] = {
                                "Sección (mm²)": res_t["Seccion"], "Long. (m)": long_tom, "Cond.": 3,
                                "Costo (S/)": round(long_tom * (3 * res_t[res_t["col_p"]] + res_t["P_Tubo"]), 2)
                            }
                            res_c2_pisos.append({"Piso": f"Piso {p}", "Salidas": n_tomas, "Pot. (W)": n_tomas * w_toma, "Cable": f"{res_t['Seccion']} mm²", "ITM": f"2x{int(res_t['itm'])} A", "ΔV (%)": f"{res_t['dv_p']:.2f}%"})
                if res_c2_pisos:
                    st.dataframe(pd.DataFrame(res_c2_pisos), use_container_width=True, hide_index=True)
                    st.session_state.memoria_datos["c2"] = res_c2_pisos
            else:
                ft1, ft2, ft3, ft4 = st.columns(4)
                n_tomas = ft1.number_input("N° Salidas", 1, 50, 10, 1, key="tom_n")
                w_toma = ft2.number_input("Carga c/u (W)", 100.0, 500.0, 150.0, 50.0, key="tom_w")
                long_tom = ft3.number_input("Longitud (m)", 1.0, 150.0, 18.0, 1.0, key="tom_long")
                aisl_tom = ft4.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="tom_aisl")
                res_t = calcular_tramo(n_tomas * w_toma, 220, False, long_tom, aisl_tom, 2.5, 2.5)
                if res_t is not None:
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Conductor", f"{res_t['Seccion']} mm²", res_t["AWG"])
                    m2.metric("ITM C-2", f"2x{int(res_t['itm'])} A", "Curva C")
                    m3.metric("Diferencial (ID)", f"2x{id_comercial(res_t['itm'])} A / 30 mA", "O usa ID general (Pest. 4)")
                    m4.metric("Caída de Tensión", f"{res_t['dv_p']:.2f}%", f"{res_t['dv_v']:.2f} V (Lím: 2.5%)")
                    mostrar_desglose(res_t, n_tomas * w_toma, 220, False, long_tom, 2.5, abrir_formulas=True)
                    st.session_state.presupuesto_tramos["C-2 Tomacorrientes"] = {"Sección (mm²)": res_t["Seccion"], "Long. (m)": long_tom, "Cond.": 3, "Costo (S/)": round(long_tom * (3 * res_t[res_t["col_p"]] + res_t["P_Tubo"]), 2)}
                    st.session_state.memoria_datos["c2"] = {"seccion": f"{res_t['Seccion']} mm²", "itm": f"2x{int(res_t['itm'])} A", "id": f"2x{id_comercial(res_t['itm'])} A / 30 mA", "dv": f"{res_t['dv_p']:.2f}%"}

        with stab:
            st.markdown("**Tabla de Conductores de Cobre (Ampacidad, Ducto PVC-P y Precios)**")
            st.dataframe(df_cables, use_container_width=True, hide_index=True)
            st.markdown("**Límites Máximos de Caída de Tensión (CNE-Utilización)**")
            st.dataframe(df_lim_dv, use_container_width=True, hide_index=True)

    # --- 4. PROTECCIONES, MEDIDORES, TABLEROS, CARGAS ESPECIALES POR PISO Y UNIFILAR DINÁMICO ---
    with t_prot:
        es_edif = st.session_state.tipo_edificacion == "Edificio"
        n_pisos = st.session_state.n_pisos_edif if es_edif else 1
        alim_info = st.session_state.memoria_datos.get("alim", {})
        c1_info = st.session_state.memoria_datos.get("c1", {})
        c2_info = st.session_state.memoria_datos.get("c2", {})

        if not es_edif:
            st.success(
                "🏠 **Modo Activo: VIVIENDA UNIFAMILIAR** *(seleccionado en 2. Máxima Demanda)*\n\n"
                "- **1 solo Medidor (`kWh`)** → **1 Tablero General (`TG`)**\n"
                "- **1 solo Interruptor Diferencial (ID) general** (`2x40 A / 30 mA` o superior según tu ITM general) que protege a **todos los circuitos**."
            )
        else:
            st.info(
                f"🏢 **Modo Activo: EDIFICIO / MULTIFAMILIAR de {n_pisos} pisos/departamentos** *(sincronizado desde 2. Máxima Demanda)*\n\n"
                f"Configura primero las **Cargas Especiales de cada piso** abajo y verás cómo la tabla de **Tableros por Piso (`TD-1` a `TD-{n_pisos}`)** se actualiza automáticamente con `C-3`, `C-4`, `C-5`... y sus **secciones de cable e ITM reales**."
            )

        def calc_esp(nombre, pot_w, volt, es_3f, fp, ef, tipo_carga, long_m, aisl_sel, icu_sel, sec_min=2.5, abrir_formulas=False):
            res = calcular_tramo(pot_w, volt, es_3f, long_m, aisl_sel, 2.5, sec_min, fp=fp, ef=ef)
            if res is None:
                st.error(f"**{nombre}** excede la tabla (hasta 35 mm²).")
                return None
            curva = "Curva C o D" if tipo_carga == "Motor" else "Curva C"
            polos_itm, n_c = ("3x" if es_3f else "2x"), (4 if es_3f else 3)
            st.session_state.presupuesto_tramos[f"Esp: {nombre}"] = {
                "Sección (mm²)": res["Seccion"], "Long. (m)": long_m, "Cond.": n_c,
                "Costo (S/)": round(long_m * (n_c * res[res["col_p"]] + res["P_Tubo"]), 2)
            }
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Cable", f"{res['Seccion']} mm²", res["AWG"])
            m2.metric("ITM Independiente", f"{polos_itm}{int(res['itm'])} A ({icu_sel})", curva)
            m3.metric("Diferencial (ID)", f"2x{id_comercial(res['itm'])} A / 30 mA", "O usa ID general")
            m4.metric("ΔV", f"{res['dv_p']:.2f}%", f"{res['dv_v']:.2f} V")
            mostrar_desglose(res, pot_w, volt, es_3f, long_m, 2.5, fp=fp, ef=ef, es_motor=(tipo_carga == "Motor"), abrir_formulas=abrir_formulas)
            extra_txt = f"ID 30 mA | Icu ≥ {icu_sel}"
            if tipo_carga == "Motor":
                r_term, cont_sel = rango_termico(res["In"]), contactor_ac3(res["In"])
                st.success(f"**Electrobomba ({nombre}):** Guardamotor **`{r_term}`** (ajustar a **{res['In']:.2f} A**, **{icu_sel}**) + Contactor **`{cont_sel}`**")
                extra_txt = f"Guardamotor {r_term} + Contactor {cont_sel}"
            return {
                "Equipo": nombre, "Pot. (W)": round(pot_w, 0), "In (A)": round(res["In"], 2),
                "ITM": f"{polos_itm}{int(res['itm'])} A", "Icu": icu_sel,
                "Cable": f"{res['Seccion']} mm²", "ΔV": f"{res['dv_p']:.2f}%", "Extra": extra_txt
            }

        st.markdown("### ⚡ Cargas Especiales / Equipos Independientes")
        lista_esp = []
        esp_por_piso = {p: [] for p in range(1, n_pisos + 1)}
        icu_rec = "6 kA"

        if es_edif:
            for p in range(1, n_pisos + 1):
                es_ej = (p == 1)
                with st.expander(f"🏢 Piso / Depto {p} — Cargas Especiales Independientes" + (" (Incluye ejemplo de cálculo)" if es_ej else ""), expanded=es_ej):
                    p1c, p2c, p3c = st.columns(3)
                    with p1c:
                        inc_ducha_p = st.checkbox("🚿 Ducha eléctrica / Rapiducha", value=True, key=f"chk_ducha_p{p}")
                        inc_bomba_p = st.checkbox("💧 Bomba de agua / Electrobomba", value=(p == 1), key=f"chk_bomba_p{p}")
                    with p2c:
                        inc_terma_p = st.checkbox("🔥 Terma eléctrica", value=False, key=f"chk_terma_p{p}")
                        inc_cocina_p = st.checkbox("🍳 Cocina eléctrica / Inducción", value=False, key=f"chk_cocina_p{p}")
                    with p3c:
                        inc_aa_p = st.checkbox("❄️ Aire acondicionado", value=False, key=f"chk_aa_p{p}")
                        aisl_p = st.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key=f"prot_aisl_p{p}")
                    icc_p = st.number_input(f"Icc estimada en TD-{p} (kA)", 1.0, 50.0, 6.0, 1.0, key=f"prot_icc_p{p}")
                    icu_p = poder_corte_min(icc_p)
                    if p == 1:
                        icu_rec = icu_p

                    if inc_ducha_p:
                        with st.expander(f"🚿 Piso {p} — Ducha eléctrica / Rapiducha", expanded=es_ej):
                            c1d, c2d, c3d = st.columns(3)
                            r = calc_esp(
                                f"P{p} - Ducha eléctrica",
                                c1d.number_input("Potencia (W)", 1500.0, 12000.0, 4500.0, 500.0, key=f"pd_p{p}"),
                                c2d.selectbox("Tensión (V)", (220, 380), key=f"vd_p{p}"),
                                False, 1.0, 1.0, "Resistiva",
                                c3d.number_input("Long. (m)", 1.0, 100.0, 12.0, 1.0, key=f"ld_p{p}"),
                                aisl_p, icu_p, 4.0, abrir_formulas=es_ej
                            )
                            if r:
                                lista_esp.append(r)
                                esp_por_piso[p].append(r)

                    if inc_bomba_p:
                        with st.expander(f"💧 Piso {p} — Bomba de agua / Electrobomba", expanded=False):
                            c1b, c2b, c3b, c4b = st.columns(4)
                            r = calc_esp(
                                f"P{p} - Bomba de agua",
                                c1b.number_input("Potencia (HP)", 0.25, 10.0, 1.0, 0.25, key=f"pb_hp_p{p}") * 746.0,
                                c2b.selectbox("Tensión (V)", (220, 380), key=f"vb_p{p}"),
                                c3b.selectbox("Sistema", ("Monofásico", "Trifásico"), key=f"sb_p{p}") == "Trifásico",
                                0.80, 0.75, "Motor",
                                c4b.number_input("Long. (m)", 1.0, 100.0, 15.0, 1.0, key=f"lb_p{p}"),
                                aisl_p, icu_p, 2.5, abrir_formulas=es_ej
                            )
                            if r:
                                lista_esp.append(r)
                                esp_por_piso[p].append(r)

                    if inc_terma_p:
                        with st.expander(f"🔥 Piso {p} — Terma eléctrica", expanded=False):
                            c1t, c2t, c3t = st.columns(3)
                            r = calc_esp(
                                f"P{p} - Terma eléctrica",
                                c1t.number_input("Potencia (W)", 500.0, 6000.0, 1500.0, 250.0, key=f"pt_p{p}"),
                                c2t.selectbox("Tensión (V)", (220, 380), key=f"vt_p{p}"),
                                False, 1.0, 1.0, "Resistiva",
                                c3t.number_input("Long. (m)", 1.0, 100.0, 10.0, 1.0, key=f"lt_p{p}"),
                                aisl_p, icu_p, 2.5, abrir_formulas=es_ej
                            )
                            if r:
                                lista_esp.append(r)
                                esp_por_piso[p].append(r)

                    if inc_cocina_p:
                        with st.expander(f"🍳 Piso {p} — Cocina eléctrica / Inducción", expanded=False):
                            c1c, c2c, c3c = st.columns(3)
                            r = calc_esp(
                                f"P{p} - Cocina eléctrica",
                                c1c.number_input("Potencia (W)", 2000.0, 15000.0, 6000.0, 500.0, key=f"pc_p{p}"),
                                c2c.selectbox("Tensión (V)", (220, 380), key=f"vc_p{p}"),
                                False, 0.95, 1.0, "Resistiva",
                                c3c.number_input("Long. (m)", 1.0, 100.0, 12.0, 1.0, key=f"lc_p{p}"),
                                aisl_p, icu_p, 4.0, abrir_formulas=es_ej
                            )
                            if r:
                                lista_esp.append(r)
                                esp_por_piso[p].append(r)

                    if inc_aa_p:
                        with st.expander(f"❄️ Piso {p} — Aire acondicionado", expanded=False):
                            c1a, c2a, c3a = st.columns(3)
                            r = calc_esp(
                                f"P{p} - Aire acondicionado",
                                c1a.number_input("Potencia (W)", 800.0, 10000.0, 1800.0, 100.0, key=f"pa_p{p}"),
                                c2a.selectbox("Tensión (V)", (220, 380), key=f"va_p{p}"),
                                False, 0.85, 0.90, "Motor",
                                c3a.number_input("Long. (m)", 1.0, 100.0, 12.0, 1.0, key=f"la_p{p}"),
                                aisl_p, icu_p, 2.5, abrir_formulas=es_ej
                            )
                            if r:
                                lista_esp.append(r)
                                esp_por_piso[p].append(r)

            st.divider()
            st.markdown("### 🏢 Medidores, Tableros de Distribución y Circuitos Reales por Piso")
            for i in range(1, n_pisos + 1):
                md_piso_i_kw = st.session_state.md_pisos_dict.get(i, st.session_state.md_depto_kw_sel)
                res_piso = calcular_tramo(md_piso_i_kw * 1000.0, 220, False, 15.0, "THW-90 / NH-80 (90°C)", 2.5, 4.0)
                itm_piso = int(res_piso["itm"]) if res_piso is not None else 32
                id_piso = id_comercial(itm_piso)
                cable_piso = f"{res_piso['Seccion']} mm²" if res_piso is not None else "6.0 mm²"

                with st.expander(f"📍 Piso / Depto {i} — Medidor kWh-{i:02d} → Tablero TD-{i} ({md_piso_i_kw:.2f} kW)", expanded=(i == 1)):
                    mp1, mp2, mp3, mp4 = st.columns(4)
                    mp1.metric("Medidor", f"kWh-{i:02d}", "Independiente")
                    mp2.metric("Tablero", f"TD-{i}", f"M.D.: {md_piso_i_kw:.2f} kW")
                    mp3.metric("ITM General Piso", f"2x{itm_piso} A", f"Cable: {cable_piso}")
                    mp4.metric("Diferencial (ID)", f"2x{id_piso} A / 30 mA", "Protección personas")

                    filas_td = [
                        {"Circuito": "Alimentador", "Descripción": f"kWh-{i:02d} → TD-{i}", "Cable": cable_piso, "ITM": f"2x{itm_piso} A", "Diferencial": f"2x{id_piso} A / 30 mA"},
                        {"Circuito": "C-1", "Descripción": "Alumbrado", "Cable": "2.5 mm²", "ITM": "2x10 A o 2x16 A", "Diferencial": f"ID TD-{i} (30 mA)"},
                        {"Circuito": "C-2", "Descripción": "Tomacorrientes", "Cable": "2.5 mm²", "ITM": "2x16 A o 2x20 A", "Diferencial": f"ID TD-{i} (30 mA)"},
                    ]
                    c_idx = 3
                    for eq in esp_por_piso[i]:
                        filas_td.append({
                            "Circuito": f"C-{c_idx}",
                            "Descripción": eq["Equipo"],
                            "Cable": eq["Cable"],
                            "ITM": eq["ITM"],
                            "Diferencial": f"ID TD-{i} (30 mA)"
                        })
                        c_idx += 1

                    st.dataframe(pd.DataFrame(filas_td), use_container_width=True, hide_index=True)

            with st.expander("⚙️ Servicios Generales — Medidor kWh-SG → Tablero TG-SG", expanded=False):
                sg1, sg2, sg3, sg4 = st.columns(4)
                sg1.metric("Medidor", "kWh-SG", "Áreas comunes")
                sg2.metric("Tablero", "TG-SG", "Bomba / Escaleras")
                sg3.metric("ITM General SG", "2x20 A", "Cable: 4.0 mm²")
                sg4.metric("Diferencial (ID)", "2x25 A / 30 mA", "Protección personas")
                st.dataframe(pd.DataFrame([
                    {"Circuito": "SG-1", "Descripción": "Iluminación escaleras / pasadizos", "Cable": "2.5 mm²", "ITM": "2x10 A", "Diferencial": "ID TG-SG (30 mA)"},
                    {"Circuito": "SG-2", "Descripción": "Electrobomba / Cisterna", "Cable": "2.5 mm²", "ITM": "2x16 A", "Diferencial": "ID TG-SG (30 mA)"}
                ]), use_container_width=True, hide_index=True)

        else:
            p1c, p2c, p3c = st.columns(3)
            with p1c:
                inc_ducha = st.checkbox("🚿 Ducha eléctrica / Rapiducha", value=True)
                inc_bomba = st.checkbox("💧 Bomba de agua / Electrobomba", value=True)
            with p2c:
                inc_terma = st.checkbox("🔥 Terma eléctrica", value=False)
                inc_cocina = st.checkbox("🍳 Cocina eléctrica / Inducción", value=False)
            with p3c:
                inc_aa = st.checkbox("❄️ Aire acondicionado", value=False)
                aisl_esp = st.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="prot_aisl")
            icc_red = st.number_input("Icc estimada en el tablero (kA)", 1.0, 50.0, 6.0, 1.0, key="prot_icc")
            icu_rec = poder_corte_min(icc_red)

            if inc_ducha:
                with st.expander("🚿 Ducha eléctrica / Rapiducha", expanded=True):
                    c1d, c2d, c3d = st.columns(3)
                    r = calc_esp("Ducha eléctrica", c1d.number_input("Potencia (W)", 1500.0, 12000.0, 4500.0, 500.0, key="pd"), c2d.selectbox("Tensión (V)", (220, 380), key="vd"), False, 1.0, 1.0, "Resistiva", c3d.number_input("Long. (m)", 1.0, 100.0, 12.0, 1.0, key="ld"), aisl_esp, icu_rec, 4.0, abrir_formulas=True)
                    if r: lista_esp.append(r)
            if inc_bomba:
                with st.expander("💧 Bomba de agua / Electrobomba", expanded=False):
                    c1b, c2b, c3b, c4b = st.columns(4)
                    r = calc_esp("Bomba de agua", c1b.number_input("Potencia (HP)", 0.25, 10.0, 1.0, 0.25, key="pb_hp") * 746.0, c2b.selectbox("Tensión (V)", (220, 380), key="vb"), c3b.selectbox("Sistema", ("Monofásico", "Trifásico"), key="sb") == "Trifásico", 0.80, 0.75, "Motor", c4b.number_input("Long. (m)", 1.0, 100.0, 15.0, 1.0, key="lb"), aisl_esp, icu_rec, 2.5)
                    if r: lista_esp.append(r)
            if inc_terma:
                with st.expander("🔥 Terma eléctrica", expanded=False):
                    c1t, c2t, c3t = st.columns(3)
                    r = calc_esp("Terma eléctrica", c1t.number_input("Potencia (W)", 500.0, 6000.0, 1500.0, 250.0, key="pt"), c2t.selectbox("Tensión (V)", (220, 380), key="vt"), False, 1.0, 1.0, "Resistiva", c3t.number_input("Long. (m)", 1.0, 100.0, 10.0, 1.0, key="lt"), aisl_esp, icu_rec, 2.5)
                    if r: lista_esp.append(r)
            if inc_cocina:
                with st.expander("🍳 Cocina eléctrica / Inducción", expanded=False):
                    c1c, c2c, c3c = st.columns(3)
                    r = calc_esp("Cocina eléctrica", c1c.number_input("Potencia (W)", 2000.0, 15000.0, 6000.0, 500.0, key="pc"), c2c.selectbox("Tensión (V)", (220, 380), key="vc"), False, 0.95, 1.0, "Resistiva", c3c.number_input("Long. (m)", 1.0, 100.0, 12.0, 1.0, key="lc"), aisl_esp, icu_rec, 4.0)
                    if r: lista_esp.append(r)
            if inc_aa:
                with st.expander("❄️ Aire acondicionado", expanded=False):
                    c1a, c2a, c3a = st.columns(3)
                    r = calc_esp("Aire acondicionado", c1a.number_input("Potencia (W)", 800.0, 10000.0, 1800.0, 100.0, key="pa"), c2a.selectbox("Tensión (V)", (220, 380), key="va"), False, 0.85, 0.90, "Motor", c3a.number_input("Long. (m)", 1.0, 100.0, 12.0, 1.0, key="la"), aisl_esp, icu_rec, 2.5)
                    if r: lista_esp.append(r)

        st.session_state.memoria_datos["especiales"] = lista_esp

        if lista_esp:
            st.markdown("### 📋 Tabla Resumen General de Cargas Especiales")
            st.dataframe(pd.DataFrame(lista_esp), use_container_width=True, hide_index=True)

        # --- UNIFILAR DINÁMICO ADAPTADO A UNIFAMILIAR O EDIFICIO ---
        lbl_alim = f"ALIM: {alim_info.get('seccion', 'calc.')} | ITM {alim_info.get('itm', '-')}" if isinstance(alim_info, dict) else "ALIM: Por piso"
        lbl_c1 = f"C-1 ALUMBRADO: {c1_info.get('itm', '2x16 A')} | {c1_info.get('seccion', '2.5 mm²')}" if isinstance(c1_info, dict) else "C-1 ALUMBRADO: Por piso"
        lbl_c2 = f"C-2 TOMAS: {c2_info.get('itm', '2x20 A')} | {c2_info.get('seccion', '2.5 mm²')}" if isinstance(c2_info, dict) else "C-2 TOMAS: Por piso"

        if not es_edif:
            filas_esp_svg = ""
            y_pos = 210
            for item in lista_esp[:4]:
                filas_esp_svg += (
                    f'<line x1="430" y1="{y_pos+22}" x2="700" y2="{y_pos+22}" stroke="#FACC15" stroke-width="2"/>'
                    f'<rect x="700" y="{y_pos}" width="350" height="44" fill="#000" stroke="#FACC15" stroke-width="1.4"/>'
                    f'<text x="712" y="{y_pos+26}" fill="#FACC15" font-size="10.5" font-weight="bold">{item["Equipo"].upper()}: {item["ITM"]} | {item["Cable"]}</text>'
                )
                y_pos += 54
            svg_unifilar = (
                f'<svg width="100%" viewBox="0 0 1100 {max(400, y_pos+40)}" xmlns="http://www.w3.org/2000/svg" style="font-family:Consolas,monospace; background:#000;">'
                f'<rect x="14" y="14" width="1072" height="{max(372, y_pos+12)}" fill="none" stroke="#E5E7EB" stroke-width="2"/>'
                f'<text x="40" y="175" fill="#FACC15" font-size="11" font-weight="bold">MEDIDOR kWh</text>'
                f'<rect x="65" y="190" width="70" height="70" fill="#000" stroke="#00FFFF" stroke-width="1.8"/>'
                f'<circle cx="100" cy="225" r="24" fill="none" stroke="#00FFFF" stroke-width="1.5"/>'
                f'<text x="100" y="230" fill="#FFF" font-size="14" font-weight="bold" text-anchor="middle">kWh</text>'
                f'<line x1="135" y1="225" x2="290" y2="225" stroke="#FACC15" stroke-width="2"/>'
                f'<text x="145" y="216" fill="#7DD3FC" font-size="9.5">{lbl_alim}</text>'
                f'<rect x="290" y="50" width="380" height="{max(290, y_pos-30)}" fill="none" stroke="#00FFFF" stroke-width="1.5" stroke-dasharray="10,6"/>'
                f'<text x="302" y="42" fill="#00FFFF" font-size="12" font-weight="bold">TG UNIFAMILIAR (1 SOLO ID GENERAL 30 mA) - Icu ≥ {icu_rec}</text>'
                f'<line x1="430" y1="80" x2="430" y2="{max(310, y_pos)}" stroke="#EF4444" stroke-width="5"/>'
                f'<line x1="430" y1="102" x2="700" y2="102" stroke="#22C55E" stroke-width="2"/>'
                f'<rect x="700" y="80" width="350" height="44" fill="#000" stroke="#22C55E" stroke-width="1.4"/>'
                f'<text x="712" y="106" fill="#22C55E" font-size="10.5" font-weight="bold">{lbl_c1}</text>'
                f'<line x1="430" y1="167" x2="700" y2="167" stroke="#38BDF8" stroke-width="2"/>'
                f'<rect x="700" y="145" width="350" height="44" fill="#000" stroke="#38BDF8" stroke-width="1.4"/>'
                f'<text x="712" y="171" fill="#38BDF8" font-size="10.5" font-weight="bold">{lbl_c2}</text>'
                f'{filas_esp_svg}'
                f'</svg>'
            )
        else:
            filas_svg = ""
            y_pos = 70
            for idx in range(1, min(n_pisos, 8) + 1):
                md_idx = st.session_state.md_pisos_dict.get(idx, st.session_state.md_depto_kw_sel)
                filas_svg += (
                    f'<rect x="65" y="{y_pos}" width="64" height="44" fill="#000" stroke="#00FFFF" stroke-width="1.5"/>'
                    f'<text x="97" y="{y_pos+26}" fill="#FFF" font-size="11" font-weight="bold" text-anchor="middle">kWh-{idx:02d}</text>'
                    f'<line x1="129" y1="{y_pos+22}" x2="360" y2="{y_pos+22}" stroke="#FACC15" stroke-width="2"/>'
                    f'<rect x="360" y="{y_pos}" width="640" height="44" fill="#000" stroke="#22C55E" stroke-width="1.5"/>'
                    f'<text x="380" y="{y_pos+26}" fill="#22C55E" font-size="11" font-weight="bold">TD-{idx} (PISO/DEPTO {idx}) • ITM + ID 30 mA propio ({md_idx:.2f} kW)</text>'
                )
                y_pos += 58
            filas_svg += (
                f'<rect x="65" y="{y_pos}" width="64" height="44" fill="#000" stroke="#F59E0B" stroke-width="1.5"/>'
                f'<text x="97" y="{y_pos+26}" fill="#FBBF24" font-size="10" font-weight="bold" text-anchor="middle">kWh-SG</text>'
                f'<line x1="129" y1="{y_pos+22}" x2="360" y2="{y_pos+22}" stroke="#F59E0B" stroke-width="2"/>'
                f'<rect x="360" y="{y_pos}" width="640" height="44" fill="#000" stroke="#F59E0B" stroke-width="1.5"/>'
                f'<text x="380" y="{y_pos+26}" fill="#FBBF24" font-size="11" font-weight="bold">TG-SG (SERVICIOS GENERALES / BOMBA / ESCALERAS) • ITM + ID 30 mA</text>'
            )
            y_pos += 65
            svg_unifilar = (
                f'<svg width="100%" viewBox="0 0 1100 {max(360, y_pos+20)}" xmlns="http://www.w3.org/2000/svg" style="font-family:Consolas,monospace; background:#000;">'
                f'<rect x="14" y="14" width="1072" height="{max(332, y_pos-8)}" fill="none" stroke="#E5E7EB" stroke-width="2"/>'
                f'<text x="40" y="45" fill="#00FFFF" font-size="12" font-weight="bold">BANCO DE MEDIDORES Y SUBTABLEROS POR PISO — EDIFICIO ({n_pisos} PISOS/DEPTOS)</text>'
                f'{filas_svg}'
                f'</svg>'
            )

        with st.expander("📐 Diagrama Unifilar Dinámico (Estilo AutoCAD)", expanded=True):
            st.markdown(f'<div style="background:#000; padding:12px; border-radius:8px; border:1px solid #334155;">{svg_unifilar}</div>', unsafe_allow_html=True)

        with st.expander("⚖️ Balance de Fases Automático (Tableros Trifásicos R - S - T)", expanded=False):
            cargas_bf = [("C-1 Alumbrado", float(st.session_state.pot_alumbrado_w)), ("C-2 Tomacorrientes", 1500.0)]
            for it in lista_esp:
                cargas_bf.append((it["Equipo"], float(it["Pot. (W)"])))
            cargas_bf.sort(key=lambda x: x[1], reverse=True)
            fases = {"R": 0.0, "S": 0.0, "T": 0.0}
            asignacion = []
            for nom, pot in cargas_bf:
                fase_min = min(fases, key=fases.get)
                fases[fase_min] += pot
                asignacion.append({"Circuito / Equipo": nom, "Potencia (W)": round(pot, 0), "Fase Asignada": fase_min})
            st.dataframe(pd.DataFrame(asignacion), use_container_width=True, hide_index=True)
            p_max, p_min, p_prom = max(fases.values()), min(fases.values()), sum(fases.values()) / 3.0
            desbal = ((p_max - p_min) / p_prom * 100.0) if p_prom > 0 else 0.0
            fb1, fb2, fb3, fb4 = st.columns(4)
            fb1.metric("Fase R", f"{fases['R']:,.0f} W")
            fb2.metric("Fase S", f"{fases['S']:,.0f} W")
            fb3.metric("Fase T", f"{fases['T']:,.0f} W")
            fb4.metric("Desbalance", f"{desbal:.1f}%", "OK (≤ 10%)" if desbal <= 10 else "Revisar")

        with st.expander("📋 Tablas Normativas: Curvas de ITM y Diferenciales"):
            ct1, ct2 = st.columns(2)
            ct1.dataframe(df_curvas_itm, use_container_width=True, hide_index=True)
            ct2.dataframe(df_diferenciales, use_container_width=True, hide_index=True)

    # --- 5. PUESTA A TIERRA (SPAT) ---
    with t_spat:
        st.subheader("🌍 Cálculo de Sistema de Puesta a Tierra (SPAT — CNE)")
        st.caption("Fórmula de Dwight para electrodo vertical (varilla Copperweld): $R_p = \\frac{\\rho}{2\\pi L}\\left(\\ln\\left(\\frac{4L}{r}\\right) - 1\\right)$")
        sp1, sp2, sp3, sp4 = st.columns(4)
        tipo_terreno = sp1.selectbox("Tipo de Suelo Referencial", (
            "Húmedo / Limo / Arcilla (50 Ω·m)",
            "Tierra de cultivo (100 Ω·m)",
            "Arena húmeda (200 Ω·m)",
            "Terreno rocoso / gravoso (600 Ω·m)",
            "Personalizado"
        ))
        rho_def = 50.0 if "50" in tipo_terreno else 100.0 if "100" in tipo_terreno else 200.0 if "200" in tipo_terreno else 600.0 if "600" in tipo_terreno else 150.0
        rho_suelo = sp2.number_input("Resistividad ρ (Ω·m)", 10.0, 3000.0, rho_def, 10.0)
        long_var = sp3.number_input("Longitud varilla L (m)", 1.5, 4.0, 2.4, 0.1)
        diam_pulg = sp4.selectbox("Diámetro varilla Copperweld", ("5/8\" (15.88 mm)", "3/4\" (19.05 mm)"), index=0)
        radio_m = (0.01588 / 2) if "5/8" in diam_pulg else (0.01905 / 2)
        n_varillas = st.slider("Número de varillas en paralelo", 1, 4, 1)

        r_una = (rho_suelo / (2 * np.pi * long_var)) * (np.log((4 * long_var) / radio_m) - 1)
        r_total = r_una / n_varillas
        cumple_spat = r_total <= 25.0
        st.session_state.memoria_datos["spat"] = {"suelo": tipo_terreno, "rho": rho_suelo, "L": long_var, "n_varillas": n_varillas, "R_ohm": round(r_total, 2)}

        sm1, sm2, sm3 = st.columns(3)
        sm1.metric("Resistencia 1 Varilla", f"{r_una:.2f} Ω", f"ρ = {rho_suelo:.0f} Ω·m")
        sm2.metric(f"Resistencia Total ({n_varillas} var.)", f"{r_total:.2f} Ω", "Límite CNE: ≤ 25 Ω")
        if cumple_spat:
            sm3.success("✅ **CUMPLE CNE**\n($R_p \\le 25\\ \\Omega$)")
        else:
            sm3.error("⚠️ **NO CUMPLE CNE**\nAgrega más varillas o usa tratamiento químico (Thor-Gel / bentonita).")

        with st.expander("📐 Fórmula de Dwight Paso a Paso", expanded=True):
            st.latex(rf"R_1 = \frac{{\rho}}{{2\pi L}}\left(\ln\left(\frac{{4L}}{{r}}\right) - 1\right) = \frac{{{rho_suelo}}}{{2\pi \cdot {long_var}}}\left(\ln\left(\frac{{4 \cdot {long_var}}}{{{radio_m:.5f}}}\right) - 1\right) = \mathbf{{{r_una:.2f}\ \Omega}}")
            st.latex(rf"R_{{total}} = \frac{{R_1}}{{n}} = \frac{{{r_una:.2f}}}{{{n_varillas}}} = \mathbf{{{r_total:.2f}\ \Omega}}")

    # --- 6. MEMORIA DESCRIPTIVA + CUADRO DE CARGAS + WORD (.DOCX) ---
    with t_mem:
        mp1, mp2, mp3 = st.columns(3)
        proy_nombre = mp1.text_input("Nombre del Proyecto", "Instalaciones Eléctricas Domiciliarias")
        proy_prop = mp1.text_input("Propietario", "Cliente")
        proy_ubic = mp2.text_input("Ubicación", "Lima, Perú")
        proy_fecha = mp2.text_input("Fecha", str(date.today()))
        proy_resp = mp3.text_input("Responsable", "Ing. Mecánico Electricista")
        proy_cip = mp3.text_input("CIP / Código", "CIP N° 000000")

        st.markdown("### 📋 Cuadro de Cargas del Proyecto")
        cuadro_cargas = st.session_state.memoria_datos.get("cuadro_cargas", [])
        if cuadro_cargas:
            st.dataframe(pd.DataFrame(cuadro_cargas), use_container_width=True, hide_index=True)
        else:
            st.info("Calcula o revisa el Cuadro de Cargas en la pestaña **2. Máxima Demanda** para que aparezca aquí.")

        pres_d = st.session_state.presupuesto_tramos
        df_pres = pd.DataFrame([{"Circuito": k, **v} for k, v in pres_d.items()]) if pres_d else pd.DataFrame()
        total_pres = sum(v["Costo (S/)"] for v in pres_d.values()) if pres_d else 0.0
        if not df_pres.empty:
            st.markdown("### 💰 Presupuesto Estimado (Cables + Ductos)")
            st.dataframe(df_pres, use_container_width=True, hide_index=True)
            st.metric("Presupuesto Total Estimado", f"S/ {total_pres:,.2f}")

        lum_d, md_d, alim_d, c1_d, c2_d, esp_d, spat_d = (
            st.session_state.memoria_datos.get("lum", {}), st.session_state.memoria_datos.get("md", {}),
            st.session_state.memoria_datos.get("alim", {}), st.session_state.memoria_datos.get("c1", {}),
            st.session_state.memoria_datos.get("c2", {}), st.session_state.memoria_datos.get("especiales", []),
            st.session_state.memoria_datos.get("spat", {})
        )
        memoria_txt = f"MEMORIA DESCRIPTIVA - {proy_nombre}\nPropietario: {proy_prop}\nUbicación: {proy_ubic}\nFecha: {proy_fecha}\nResponsable: {proy_resp} ({proy_cip})\n\n1. ILUMINACIÓN: {lum_d}\n2. MÁXIMA DEMANDA: {md_d}\n3. CUADRO DE CARGAS: {cuadro_cargas}\n4. ALIMENTADOR(ES): {alim_d}\n5. C-1 ALUMBRADO: {c1_d}\n6. C-2 TOMACORRIENTES: {c2_d}\n7. CARGAS ESPECIALES / BOMBA: {esp_d}\n8. PUESTA A TIERRA (SPAT): {spat_d}\n9. PRESUPUESTO TOTAL: S/ {total_pres:,.2f}\n"

        cd1, cd2, cd3 = st.columns(3)
        cd1.download_button(
            "📥 Word (.docx)",
            data=generar_word_bytes(proy_nombre, proy_prop, proy_ubic, proy_resp, proy_cip),
            file_name="Memoria_Domiciliaria.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            type="primary",
            use_container_width=True
        )
        cd2.download_button("📄 Texto (.txt)", data=memoria_txt.encode("utf-8"), file_name="Memoria_Domiciliaria.txt", mime="text/plain", use_container_width=True)
        csv_bytes = df_pres.to_csv(index=False).encode("utf-8-sig") if not df_pres.empty else b"Sin datos"
        cd3.download_button("📊 Presupuesto Excel/CSV", data=csv_bytes, file_name="Presupuesto_Electrico.csv", mime="text/csv", use_container_width=True)

# ==================== MÓDULO 2: ÁREA INDUSTRIAL ====================
elif st.session_state.pagina == "Industrial":
    boton_volver()
    st.markdown("## 🏭 Área Industrial — Motores, Arranque, Banco de Condensadores y CCM")

    ti_mot, ti_cap, ti_ccm = st.tabs((
        "⚙️ 1. Motor Individual (DOL / Y-Δ)",
        "🔋 2. Banco de Condensadores (cos φ)",
        "🗂️ 3. Múltiples Motores (CCM)"
    ))

    with ti_mot:
        tipo_arr = st.radio("Tipo de Arranque:", ("Arranque Directo (DOL)", "Arranque Estrella-Triángulo (Y-Δ)"), horizontal=True)
        cm1, cm2, cm3, cm4 = st.columns(4)
        mot_nombre = cm1.text_input("Nombre del Motor", "Motor Trifásico 1")
        mot_hp = cm2.number_input("Potencia (HP)", 0.25, 100.0, 10.0, 0.5, key="ind_hp")
        mot_v = cm3.selectbox("Tensión (V)", (220, 380, 440), index=1, key="ind_v")
        mot_sis = cm4.selectbox("Sistema", ("Trifásico", "Monofásico"), index=0, key="ind_sis")

        cm5, cm6, cm7, cm8 = st.columns(4)
        mot_long = cm5.number_input("Longitud (m)", 1.0, 200.0, 20.0, 1.0, key="ind_l")
        mot_fp = cm6.number_input("cos φ", 0.60, 0.95, 0.82, 0.01, key="ind_fp")
        mot_ef = cm7.number_input("Eficiencia (η)", 0.50, 0.98, 0.85, 0.01, key="ind_ef")
        mot_icc = cm8.number_input("Icc tablero (kA)", 1.0, 50.0, 10.0, 1.0, key="ind_icc")
        mot_aisl = st.selectbox("Aislamiento", ("THW-90 / NH-80 (90°C)", "TW-80 (60°C)"), key="ind_aisl")

        es_3f_m, pot_mot_w = (mot_sis == "Trifásico"), mot_hp * 746.0
        res_m = calcular_tramo(pot_mot_w, mot_v, es_3f_m, mot_long, mot_aisl, 2.5, 2.5, fp=mot_fp, ef=mot_ef)

        if res_m is not None:
            polos_itm, polos_id = ("3x" if es_3f_m else "2x"), ("4x" if es_3f_m else "2x")
            id_amp, icu_m, cont_m, r_term_m = id_comercial(res_m["itm"]), poder_corte_min(mot_icc), contactor_ac3(res_m["In"]), rango_termico(res_m["In"])

            factor_arr = 2.0 if "Estrella" in tipo_arr else 6.0
            i_arr = res_m["In"] * factor_arr
            k_v = np.sqrt(3) if es_3f_m else 2.0
            dv_arr_v = (k_v * i_arr * 0.0175 * mot_long) / res_m["Seccion"]
            dv_arr_p = (dv_arr_v / mot_v) * 100.0

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Cable Seleccionado", f"{res_m['Seccion']} mm²", f"{res_m['AWG']} | {res_m['Tubo3F'] if es_3f_m else res_m['Tubo1F']}")
            k2.metric("ITM / Poder de Corte", f"{polos_itm}{int(res_m['itm'])} A ({icu_m})", "Curva C o D")
            k3.metric("ΔV Régimen / Arranque", f"{res_m['dv_p']:.2f}% / {dv_arr_p:.1f}%", f"Iarr ≈ {i_arr:.1f} A")
            k4.metric("Relé / Guardamotor", r_term_m, f"Ajustar a In = {res_m['In']:.2f} A")

            mostrar_desglose(res_m, pot_mot_w, mot_v, es_3f_m, mot_long, 2.5, fp=mot_fp, ef=mot_ef, es_motor=True, abrir_formulas=True)

            if "Directo" in tipo_arr:
                st.success(f"**Arranque Directo (DOL) — {mot_nombre}:** Guardamotor **`{r_term_m}`** ({icu_m}) + Contactor **`{cont_m}`** + Diferencial **`{polos_id}{id_amp} A / 30 mA`**")
            else:
                k_linea = contactor_ac3(res_m["In"] * 0.58)
                k_triang = contactor_ac3(res_m["In"] * 0.58)
                k_estr = contactor_ac3(res_m["In"] * 0.33)
                r_yd = rango_termico(res_m["In"] * 0.58)
                st.success(
                    f"**Arranque Estrella-Triángulo (Y-Δ) — {mot_nombre}:**  \n"
                    f"• **KM1 (Línea):** `{k_linea}`  • **KM2 (Triángulo Δ):** `{k_triang}`  • **KM3 (Estrella Y):** `{k_estr}`  \n"
                    f"• **Relé Térmico (en línea de fase, 0.58 × In):** `{r_yd}` + **Temporizador Y-Δ** (ajuste 3–6 s)  \n"
                    f"• **Protección de cabecera:** ITM `{polos_itm}{int(res_m['itm'])} A ({icu_m})`"
                )
            if dv_arr_p > 15.0:
                st.warning(f"⚠️ La caída de tensión en el arranque es **{dv_arr_p:.1f}%** (> 15%). Considera aumentar la sección del cable o usar Estrella-Triángulo / Arrancador Suave.")
        else:
            st.error("La potencia o longitud del motor excede la tabla disponible (hasta 35 mm²).")

        with st.expander("📋 Tabla de Referencia de Contactores (Categoría AC-3)"):
            st.dataframe(df_contactores, use_container_width=True, hide_index=True)

    with ti_cap:
        st.subheader("🔋 Corrección del Factor de Potencia (Banco de Condensadores)")
        bc1, bc2, bc3, bc4 = st.columns(4)
        p_act_kw = bc1.number_input("Potencia Activa Total P (kW)", 1.0, 500.0, 50.0, 1.0)
        cos_1 = bc2.number_input("cos φ actual (medido)", 0.50, 0.95, 0.78, 0.01)
        cos_2 = bc3.number_input("cos φ objetivo (deseado)", 0.90, 0.99, 0.96, 0.01)
        v_cap = bc4.selectbox("Tensión de Red (V)", (220, 380, 440), index=1, key="cap_v")

        phi1, phi2 = np.arccos(cos_1), np.arccos(cos_2)
        q_kvar = max(0.0, p_act_kw * (np.tan(phi1) - np.tan(phi2)))
        i_cap = (q_kvar * 1000.0) / (np.sqrt(3) * v_cap)
        itm_cap = next((c for c in (10, 16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200) if c >= i_cap * 1.35), 200)

        mc1, mc2, mc3 = st.columns(3)
        mc1.metric("Potencia Reactiva Requerida", f"{q_kvar:.2f} kVAR", f"De {cos_1} → {cos_2}")
        mc2.metric("Corriente Nominal Banco", f"{i_cap:.2f} A", f"{v_cap} V (3Ø)")
        mc3.metric("ITM / Contactor Capacitivo", f"3x{itm_cap} A", "Factor seg. 1.35×")

        st.latex(rf"Q_c = P \cdot (\tan\phi_1 - \tan\phi_2) = {p_act_kw} \times ({np.tan(phi1):.3f} - {np.tan(phi2):.3f}) = \mathbf{{{q_kvar:.2f}\text{{ kVAR}}}}")
        st.latex(rf"I_c = \frac{{Q_c \cdot 1000}}{{\sqrt{{3}} \cdot V}} = \frac{{{q_kvar:.2f} \cdot 1000}}{{\sqrt{{3}} \cdot {v_cap}}} = \mathbf{{{i_cap:.2f}\text{{ A}}}}")

    with ti_ccm:
        st.subheader("🗂️ Tablero de Múltiples Motores (CCM — Alimentador General)")
        df_ccm_base = pd.DataFrame([
            {"Motor": "Motor 1 (Bomba)", "HP": 5.0, "cos φ": 0.82, "η": 0.84},
            {"Motor": "Motor 2 (Compresor)", "HP": 7.5, "cos φ": 0.84, "η": 0.86},
            {"Motor": "Motor 3 (Extractor)", "HP": 3.0, "cos φ": 0.80, "η": 0.80}
        ])
        df_ccm = st.data_editor(df_ccm_base, num_rows="dynamic", use_container_width=True, hide_index=True)
        v_ccm = st.selectbox("Tensión del Tablero CCM (3Ø)", (220, 380, 440), index=1)
        df_ccm["Pot. Elec. (W)"] = (df_ccm["HP"] * 746.0) / df_ccm["η"]
        df_ccm["In (A)"] = df_ccm["Pot. Elec. (W)"] / (np.sqrt(3) * v_ccm * df_ccm["cos φ"])
        i_max = df_ccm["In (A)"].max() if not df_ccm.empty else 0.0
        i_alim_ccm = df_ccm["In (A)"].sum() + (0.25 * i_max)
        itm_ccm = next((c for c in (16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200) if c >= i_alim_ccm), 200)

        cm_a, cm_b, cm_c = st.columns(3)
        cm_a.metric("Potencia Total CCM", f"{df_ccm['Pot. Elec. (W)'].sum()/1000:.2f} kW", f"{df_ccm['HP'].sum():.1f} HP")
        cm_b.metric("Corriente Alimentador (CNE)", f"{i_alim_ccm:.2f} A", "ΣIn + 25% In_mayor")
        cm_c.metric("ITM General CCM", f"3x{itm_ccm} A", "Cabecera 3Ø")
        st.bar_chart(df_ccm.set_index("Motor")["In (A)"], color="#38BDF8")

# ==================== MÓDULO 3: CENTRO DE AYUDA Y DIAGNÓSTICO ====================
elif st.session_state.pagina == "Ayuda":
    boton_volver()
    st.markdown("## 🧭 Centro de Ayuda, Diagnóstico y Auditoría en Campo")
    st.caption("Diseñado para guiar a **profesionales de otras áreas, supervisores, arquitectos o técnicos** en temas eléctricos desconocidos.")

    ta_diag, ta_check, ta_glos = st.tabs((
        "🩺 1. Diagnóstico por Síntomas",
        "✅ 2. Checklist de Inspección (Word)",
        "📚 3. Glosario Práctico"
    ))

    with ta_diag:
        sintoma = st.selectbox("¿Cuál es la situación o problema que estás enfrentando?", (
            "Se dispara la llave térmica (ITM) cuando enciendo varios equipos",
            "Se dispara el interruptor diferencial (ID) sin razón aparente",
            "Quiero instalar un motor y no sé si usar Arranque Directo o Estrella-Triángulo",
            "Me cobran penalidad por energía reactiva en el recibo de luz",
            "El cable o el enchufe se calienta demasiado",
            "No tengo pozo a tierra o no sé cómo verificar si cumple"
        ))

        if "llave térmica" in sintoma:
            st.warning("**Causa probable:** Sobrecarga en el circuito o llave mal dimensionada.")
            st.markdown(
                "1. Suma la potencia en Watts (W) de los equipos conectados al mismo circuito.\n"
                "2. Divide entre 220 V para hallar la corriente (A).\n"
                "3. Si supera el amperaje de tu llave, separa los equipos en circuitos independientes.\n"
                "4. **Nunca** pongas una llave más grande sin verificar que el cable la soporte."
            )
        elif "diferencial" in sintoma:
            st.warning("**Causa probable:** Fuga de corriente a tierra (humedad/aislamiento) o equipos inverter.")
            st.markdown(
                "1. Desconecta todos los equipos y sube el diferencial.\n"
                "2. Ve encendiendo uno por uno hasta hallar el equipo con fuga.\n"
                "3. Si usas equipos inverter o cocina de inducción, cambia a un diferencial **Clase A (30 mA)**."
            )
        elif "motor" in sintoma:
            st.info("**Regla práctica:** Hasta 5 HP usa **Arranque Directo (DOL)**; mayor a 7.5 HP usa **Estrella-Triángulo (Y-Δ)** o Arrancador Suave.")
        elif "reactiva" in sintoma:
            st.info("Cuando tu factor de potencia (`cos φ`) baja de **0.96**, la concesionaria aplica penalidad. Instala un **Banco de Condensadores** calculado en **🏭 Industrial**.")
        elif "calienta" in sintoma:
            st.error("⚠️ **Riesgo alto de incendio:** Cable muy delgado, borne flojo o empalme defectuoso. Apaga el circuito y revisa el calibre en **🏡 Domiciliario → Conductores**.")
        else:
            st.info("El CNE exige que el Pozo a Tierra (SPAT) tenga **$R_p \\le 25\\ \\Omega$**. Calcúlalo en **🏡 Domiciliario → Puesta a Tierra (SPAT)**.")

    with ta_check:
        st.subheader("✅ Lista de Verificación en Campo (Genera Informe en Word)")
        nom_aud = st.text_input("Nombre de la Obra / Tablero inspeccionado", "Tablero General TG - Vivienda / Local")
        criterios = [
            ("Cuenta con Interruptor Diferencial (ID) de 30 mA en circuitos de tomas y duchas", "Crítico — Riesgo de electrocución"),
            ("La resistencia de puesta a tierra (SPAT) es ≤ 25 Ω", "Crítico — Falla de protección a personas"),
            ("Los conductores cumplen calibre mínimo (2.5 mm² en alumbrado/tomas, 4 mm² en alimentador)", "Alto — Riesgo de sobrecalentamiento"),
            ("El tablero está rotulado identificando cada circuito (C-1, C-2, ducha, bomba, etc.)", "Medio — Dificulta mantenimiento"),
            ("No existen empalmes expuestos ni bornes flojos / quemados", "Crítico — Riesgo de incendio"),
            ("Se respeta el código de colores (verde/amarillo para tierra)", "Medio — Seguridad en maniobras")
        ]
        resultados_aud = []
        for idx, (texto, riesgo) in enumerate(criterios):
            col_a, col_b = st.columns([3, 1])
            col_a.markdown(f"**{idx+1}.** {texto}")
            est = col_b.radio(f"est_{idx}", ("CUMPLE", "NO CUMPLE"), horizontal=True, label_visibility="collapsed")
            resultados_aud.append({"item": texto, "estado": est, "riesgo": riesgo})

        st.download_button(
            "📝 Descargar Informe de Inspección en Word (.docx)",
            data=generar_informe_auditoria_docx(nom_aud, resultados_aud),
            file_name=f"Informe_Inspeccion_{date.today()}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            type="primary",
            use_container_width=True
        )

    with ta_glos:
        st.subheader("📚 Glosario Práctico Explicado en Fácil")
        busqueda = st.text_input("🔍 Buscar concepto (ej. kVA, diferencial, THW, guardamotor, cos φ):")
        glosario = [
            {"Término": "kW (Kilowatt)", "Explicación en fácil": "Es la potencia REAL que hace el trabajo útil (iluminar, mover un motor, calentar agua)."},
            {"Término": "kVAR (Kilovoltampere reactivo)", "Explicación en fácil": "Potencia 'imán' de motores y bobinas. Si es alta, genera penalidad."},
            {"Término": "kVA (Kilovoltampere)", "Explicación en fácil": "Potencia TOTAL (aparente) que debe soportar un transformador o grupo electrógeno."},
            {"Término": "ITM (Interruptor Termomagnético)", "Explicación en fácil": "La 'llave térmica'. Protege a los CABLES contra sobrecargas y cortocircuitos."},
            {"Término": "ID (Interruptor Diferencial)", "Explicación en fácil": "El 'salvavidas'. Protege a las PERSONAS contra electrocución (30 mA)."},
            {"Término": "Guardamotor", "Explicación en fácil": "Interruptor especial para motores regulable a la corriente exacta (In)."},
            {"Término": "Cable THW-90 / NH-80 vs TW-80", "Explicación en fácil": "THW-90 y NH-80 soportan 90°C; NH-80 es libre de halógenos. TW-80 soporta 60°C."},
            {"Término": "Factor de Potencia (cos φ)", "Explicación en fácil": "Qué tan bien aprovechas la electricidad (de 0 a 1). Ideal: 0.96 a 1.00."}
        ]
        df_glos = pd.DataFrame(glosario)
        if busqueda.strip():
            mask = df_glos["Término"].str.contains(busqueda, case=False, na=False) | df_glos["Explicación en fácil"].str.contains(busqueda, case=False, na=False)
            df_glos = df_glos[mask]
        st.dataframe(df_glos, use_container_width=True, hide_index=True)
