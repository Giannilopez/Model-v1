import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────
#  CONFIGURACIÓN DE LA PÁGINA
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Modelo Energético Puerto Valparaíso",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
#  ESTILOS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 1.6rem; font-weight: 700; color: #0d3b6e;
        border-bottom: 3px solid #1a7fc1; padding-bottom: 8px; margin-bottom: 4px;
    }
    .sub-header {
        font-size: 0.9rem; color: #555; margin-bottom: 20px;
    }
    .metric-card {
        background: #f0f6ff; border-left: 4px solid #1a7fc1;
        padding: 14px 18px; border-radius: 6px; margin-bottom: 10px;
    }
    .metric-value { font-size: 1.8rem; font-weight: 700; color: #0d3b6e; }
    .metric-label { font-size: 0.78rem; color: #666; text-transform: uppercase; letter-spacing: 0.05em; }
    .metric-delta { font-size: 0.82rem; color: #2e8b57; font-weight: 600; }
    .metric-delta-neg { font-size: 0.82rem; color: #c0392b; font-weight: 600; }
    .section-title {
        font-size: 1.05rem; font-weight: 600; color: #0d3b6e;
        margin-top: 18px; margin-bottom: 8px;
        border-bottom: 1px solid #dce8f5; padding-bottom: 4px;
    }
    .info-box {
        background: #e8f4fd; border: 1px solid #b3d7f0;
        padding: 10px 14px; border-radius: 6px; font-size: 0.85rem; color: #1a4a6e;
    }
    .warn-box {
        background: #fff8e1; border: 1px solid #ffe082;
        padding: 10px 14px; border-radius: 6px; font-size: 0.85rem; color: #7a5800;
    }
    div[data-testid="stSidebar"] { background-color: #f5f8ff; }
    .stTabs [data-baseweb="tab-list"] { gap: 6px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #eaf1fb; border-radius: 6px 6px 0 0;
        padding: 6px 16px; font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1a7fc1 !important; color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  DATOS BASE — SENER-ICMO + INVENTARIO EMISIONES
# ─────────────────────────────────────────────

# Catálogo de equipos con datos reales de SENER-ICMO (Tabla 8 y 9-11)
EQUIPOS_BASE = {
    "Andén Reefer":         {"potencia_kw": 456,  "factor_kwh_teu": 129.61, "co2_kg_kwh_diesel": 0.74, "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 0.54, "categoria": "Carga fría", "tecnologia_actual": "Mixto (60% elec / 40% diésel)"},
    "Mega Andén Reefer":    {"potencia_kw": 516,  "factor_kwh_teu": 18.90,  "co2_kg_kwh_diesel": 0.74, "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 0.65, "categoria": "Carga fría", "tecnologia_actual": "Mixto (1/3 elec / 2/3 diésel)"},
    "RTG":                  {"potencia_kw": 523,  "factor_kwh_teu": 18.90,  "co2_kg_kwh_diesel": 0.74, "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 1.84, "categoria": "Grúas patio", "tecnologia_actual": "Diésel"},
    "Grúa STS":             {"potencia_kw": 1948, "factor_kwh_teu": 7.59,   "co2_kg_kwh_diesel": 0.0,  "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 10.0, "categoria": "Grúas muelle", "tecnologia_actual": "Eléctrico"},
    "Reach Stacker":        {"potencia_kw": 243,  "factor_kwh_teu": 9.47,   "co2_kg_kwh_diesel": 0.74, "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 1.73, "categoria": "Equipos móviles", "tecnologia_actual": "Diésel"},
    "Top Lifter":           {"potencia_kw": 243,  "factor_kwh_teu": 2.59,   "co2_kg_kwh_diesel": 0.74, "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 0.35, "categoria": "Equipos móviles", "tecnologia_actual": "Diésel"},
    "Tractocamión":         {"potencia_kw": 167,  "factor_kwh_teu": 11.24,  "co2_kg_kwh_diesel": 0.74, "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 0.14, "categoria": "Transporte interno", "tecnologia_actual": "Diésel"},
    "Grúa Horquilla":       {"potencia_kw": 131,  "factor_kwh_teu": 0.22,   "co2_kg_kwh_diesel": 0.74, "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 0.08, "categoria": "Equipos móviles", "tecnologia_actual": "Diésel"},
    "Grúa Móvil":           {"potencia_kw": 765,  "factor_kwh_teu": 0.54,   "co2_kg_kwh_diesel": 0.74, "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 1.50, "categoria": "Grúas muelle", "tecnologia_actual": "Diésel"},
    "Manlift":              {"potencia_kw": 65,   "factor_kwh_teu": 0.06,   "co2_kg_kwh_diesel": 0.74, "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 0.10, "categoria": "Servicios", "tecnologia_actual": "Diésel"},
    "Ed. Administrativo":   {"potencia_kw": 713,  "factor_kwh_teu": 2.66,   "co2_kg_kwh_diesel": 0.0,  "co2_kg_kwh_electrico": 0.0, "capex_base_musd": 0.0,  "categoria": "Infraestructura", "tecnologia_actual": "Eléctrico"},
}

# Flota actual por terminal (Tabla 1 SENER-ICMO)
FLOTA_BASE = {
    "Andén Reefer": 29, "Mega Andén Reefer": 3, "RTG": 15, "Grúa STS": 8,
    "Reach Stacker": 14, "Top Lifter": 6, "Tractocamión": 49,
    "Grúa Horquilla": 60, "Grúa Móvil": 3, "Manlift": 12, "Ed. Administrativo": 1
}

# Dotación por fase (Tabla 7 SENER-ICMO — acumulado)
FLOTA_FASES = {
    "Fase 1 (actual)":  {**FLOTA_BASE},
    "Fase 2 (2029)":    {"Andén Reefer": 54, "Mega Andén Reefer": 6, "RTG": 41, "Grúa STS": 12,
                         "Reach Stacker": 28, "Top Lifter": 12, "Tractocamión": 108,
                         "Grúa Horquilla": 60, "Grúa Móvil": 3, "Manlift": 12, "Ed. Administrativo": 2},
    "Fase 3 (2052)":    {"Andén Reefer": 54, "Mega Andén Reefer": 6, "RTG": 41, "Grúa STS": 12,
                         "Reach Stacker": 28, "Top Lifter": 12, "Tractocamión": 108,
                         "Grúa Horquilla": 97, "Grúa Móvil": 3, "Manlift": 24, "Ed. Administrativo": 2},
}

# Sobrecosto CAPEX por tecnología sobre referencia diésel
# Fuente: SENER-ICMO Tabla 15 + benchmarking internacional
# Sobrecosto CAPEX incremental sobre referencia diésel por tecnología
# Fuente: SENER-ICMO T.15 + IRENA 2024 + benchmarking puertos internacionales
CAPEX_FACTOR = {
    "Diésel (referencia)":              {"default": 1.00},
    "Eficiencia diésel (-20%)":         {"default": 1.05},
    "Electrificación verde (red)":      {
        "RTG": 1.35, "Grúa STS": 1.10,
        "Reach Stacker": 4.00, "Top Lifter": 2.50,
        "Tractocamión": 4.00, "Grúa Horquilla": 1.50,
        "Manlift": 1.30, "default": 1.70,
    },
    "HVO / Biodiésel":                  {
        "RTG": 1.05, "Reach Stacker": 1.05,
        "Top Lifter": 1.10, "Tractocamión": 1.15,
        "Grúa Móvil": 1.05, "default": 1.08,
    },
    "Batería embarcada":                {
        "Reach Stacker": 3.50, "Top Lifter": 2.80,
        "Tractocamión": 3.50, "Manlift": 2.00,
        "default": 2.50,
    },
    # H₂ uso directo: incluye FC embarcada en el equipo
    "H₂ verde — uso directo":           {
        "Reach Stacker": 2.50, "Top Lifter": 2.75,
        "Tractocamión": 4.00, "Grúa Móvil": 3.00,
        "default": 2.80,
    },
    # H₂ generación eléctrica: incluye FC estacionaria + infraestructura H₂
    # CAPEX se asigna al andén/equipo como fracción del costo del sistema FC
    "H₂ verde — generación eléctrica":  {
        "Andén Reefer": 2.20, "Mega Andén Reefer": 2.20,
        "default": 2.00,
    },
    # SMR: costo asignado por equipo como fracción de la potencia instalada
    # (~5-8 MUSD/MWe para SMR de última generación, NuScale/Rolls-Royce)
    "SMR — microcentral nuclear":        {"default": 3.50},
}

# Emisiones base 2015 (Inventario EPV — para módulo CO2)
EMISIONES_BASE_2015 = {
    "Manipulación de carga": {"co2_ton_año": 21118, "nox_ton_año": 331, "pm_ton_año": 15.6},
    "Transporte terrestre":  {"co2_ton_año": 5841,  "nox_ton_año": 151, "pm_ton_año": 2.2},
    "Buques (hotelling)":    {"co2_ton_año": 0,     "nox_ton_año": 282, "pm_ton_año": 46.8},
}

# Proyección TEUs histórica y futura
TEUS_PROYECCION = {
    2017: 800000, 2018: 804000, 2019: 810000, 2020: 528000, 2021: 665000,
    2022: 720000, 2023: 749000, 2024: 779000, 2025: 810000, 2026: 843000,
    2027: 877000, 2028: 912000, 2029: 949000, 2030: 1050000,
    2035: 1200000, 2040: 1380000, 2045: 1500000, 2050: 1650000, 2052: 1700000
}

# Alternativas renovables
RENOVABLES = {
    "FV Bodega Simón Bolívar":     {
        "capacidad_kwp": 300, "gen_anual_mwh": 394,
        "capex_musd": 0.5,  "opex_musd_año": 0.01,
        "capa": "Base", "nota": "Estudio EPV feb. 2026",
    },
    "Parque Eólico Lote B":        {
        "capacidad_kw": 6900, "gen_anual_mwh": 22000,
        "capex_musd": 14.0, "opex_musd_año": 0.35,
        "capa": "Base", "nota": "Estudio EPV feb. 2026 · PMGD",
    },
    "FV Terreno ZEAL":             {
        "capacidad_kwp": 7188, "gen_anual_mwh": 13729,
        "capex_musd": 34.45, "opex_musd_año": 0.69,
        "capa": "Base", "nota": "PVGIS · 426 kWh/m²/año",
    },
    "BESS (almacenamiento)":       {
        "capacidad_kwh": 5000, "gen_anual_mwh": 800,
        "capex_musd": 2.5,  "opex_musd_año": 0.05,
        "capa": "Puente", "nota": "Peak shaving · respaldo",
    },
    "H₂ verde — FC estacionaria":  {
        "capacidad_kw": 2000, "gen_anual_mwh": 8760,
        "capex_musd": 8.5,  "opex_musd_año": 0.42,
        "capa": "Puente",
        "nota": "FC 2 MW · 60% efic. · alimenta reefer y RTG",
    },
    "OPS Contenedores":            {
        "capacidad_mva": 21, "gen_anual_mwh": 0,
        "capex_musd": 25.0, "opex_musd_año": 0.5,
        "capa": "Puente", "nota": "6 puntos conexión · buques atracados",
    },
    "SMR — microcentral nuclear":  {
        "capacidad_kw": 10000, "gen_anual_mwh": 70080,
        "capex_musd": 80.0, "opex_musd_año": 1.2,
        "capa": "Exploración",
        "nota": "~10 MWe · factor planta 80% · cero CO₂ · interés EPV",
    },
}

# ─────────────────────────────────────────────
#  FUNCIONES DE CÁLCULO
# ─────────────────────────────────────────────

def calcular_consumo_equipo(equipo, cantidad, teus_anuales, tecnologia, precio_kwh_clp, precio_diesel_clp, precio_h2_usd=7.0):
    """Calcula consumo energético, emisiones y OPEX de un equipo según tecnología.

    Para H₂ generación eléctrica: el costo se calcula como equivalente eléctrico
    considerando la eficiencia de la celda de combustible (60%) y el PCI del H₂.
    """
    datos = EQUIPOS_BASE[equipo]
    factor = datos["factor_kwh_teu"]
    consumo_kwh = factor * teus_anuales * cantidad
    usa_diesel  = False
    usa_h2_gen  = False
    usa_h2_dir  = False

    if tecnologia == "Diésel (referencia)":
        co2_factor = datos["co2_kg_kwh_diesel"]
        usa_diesel = True

    elif tecnologia == "Eficiencia diésel (-20%)":
        consumo_kwh *= 0.80
        co2_factor  = datos["co2_kg_kwh_diesel"]
        usa_diesel  = True

    elif tecnologia == "Electrificación verde (red)":
        consumo_kwh *= 0.85          # motor eléctrico más eficiente
        co2_factor  = 0.0

    elif tecnologia == "HVO / Biodiésel":
        co2_factor  = datos["co2_kg_kwh_diesel"] * 0.15  # -85% emisiones netas
        usa_diesel  = True

    elif tecnologia == "Batería embarcada":
        consumo_kwh *= 0.82          # pérdidas carga/descarga batería
        co2_factor  = 0.0

    elif tecnologia == "H₂ verde — uso directo":
        # FC en el equipo: eficiencia ~60%, sin emisiones CO₂
        consumo_kwh *= 0.90
        co2_factor  = 0.0
        usa_h2_dir  = True

    elif tecnologia == "H₂ verde — generación eléctrica":
        # FC estacionaria → electricidad → equipo eléctrico
        # Consumo eléctrico del equipo igual que electrificación
        consumo_kwh *= 0.85
        co2_factor  = 0.0
        usa_h2_gen  = True           # costo vía equivalente H₂

    elif tecnologia == "SMR — microcentral nuclear":
        consumo_kwh *= 0.85
        co2_factor  = 0.0            # emisiones operacionales ~0

    else:
        co2_factor = datos["co2_kg_kwh_diesel"]
        usa_diesel = True

    co2_ton = (consumo_kwh * co2_factor) / 1000

    # ── Costo OPEX ────────────────────────────────────────────────────────────
    if usa_diesel:
        costo_musd = (consumo_kwh * precio_diesel_clp / 1e6) / 900

    elif usa_h2_dir:
        # kg H₂ = kWh_equipo / (PCI_H₂ × efic_FC) → luego × precio USD/kg → CLP
        kg_h2 = consumo_kwh / (33.3 * H2_FC_EFICIENCIA)
        costo_musd = (kg_h2 * precio_h2_usd) / 1e6

    elif usa_h2_gen:
        # Electricidad generada por FC: necesita más H₂ que uso directo eléctrico
        # kWh_eléctrico / efic_FC → kWh_H₂; kWh_H₂ / PCI → kg_H₂
        kwh_h2_necesario = consumo_kwh / H2_FC_EFICIENCIA
        kg_h2 = kwh_h2_necesario / 33.3
        costo_musd = (kg_h2 * precio_h2_usd) / 1e6

    else:
        costo_musd = (consumo_kwh * precio_kwh_clp / 1e6) / 900

    return {"consumo_kwh": consumo_kwh, "co2_ton": co2_ton, "opex_musd": costo_musd}


def calcular_capex_equipo(equipo, cantidad, tecnologia):
    """Calcula inversión incremental vs diésel base para un equipo."""
    capex_base = EQUIPOS_BASE[equipo]["capex_base_musd"]
    if capex_base == 0:
        return 0.0
    factor_dict = CAPEX_FACTOR.get(tecnologia, {"default": 1.0})
    factor = factor_dict.get(equipo, factor_dict.get("default", 1.0))
    return capex_base * (factor - 1.0) * cantidad  # sobrecosto incremental


def calcular_costo_co2(capex_musd, co2_evitada_ton_año, horizonte=20):
    """Calcula CAPEX USD por tonelada de CO₂ evitada (métrica clave EPV)."""
    if co2_evitada_ton_año <= 0:
        return float('inf')
    co2_total = co2_evitada_ton_año * horizonte
    return (capex_musd * 1e6) / co2_total  # USD/tCO₂


def calcular_van(capex, ahorro_opex_anual, tasa=0.08, horizonte=20):
    """Calcula VAN simple."""
    flujos = [-capex] + [ahorro_opex_anual] * horizonte
    van = sum(f / (1 + tasa)**t for t, f in enumerate(flujos))
    if ahorro_opex_anual > 0:
        payback = capex / ahorro_opex_anual
    else:
        payback = float('inf')
    return van, payback


# ─────────────────────────────────────────────
#  SIDEBAR — PARÁMETROS GLOBALES
# ─────────────────────────────────────────────

with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/2/2f/Puerto_Valpara%C3%ADso_logo.svg/320px-Puerto_Valpara%C3%ADso_logo.svg.png",
             width=160, use_container_width=False)
    st.markdown("### ⚙️ Parámetros del escenario")

    st.markdown("**Demanda portuaria**")
    fase = st.selectbox("Fase de análisis", ["Fase 1 (actual)", "Fase 2 (2029)", "Fase 3 (2052)"])
    teus = st.slider("TEUs transferidos (miles/año)", 500, 2000, 800, 50)
    teus_anuales = teus * 1000

    st.markdown("---")
    st.markdown("**Precios energéticos**")
    precio_kwh = st.slider("Precio electricidad (CLP/kWh)", 30, 120, 50, 5)
    precio_diesel = st.slider("Precio diésel equivalente (CLP/kWh)", 60, 180, 95, 5)
    precio_h2 = st.slider("Precio H₂ verde (USD/kg)", 4.0, 12.0, 7.0, 0.5)

    st.markdown("---")
    st.markdown("**Evaluación económica**")
    tasa_descuento = st.slider("Tasa de descuento (%)", 5, 15, 8, 1) / 100
    horizonte = st.slider("Horizonte de evaluación (años)", 10, 30, 20, 5)

    st.markdown("---")
    st.markdown("**Renovables y generación a considerar**")
    st.markdown("🟢 Base")
    incl_fv_bodega = st.checkbox("FV Bodega Simón Bolívar (300 kWp)", value=True)
    incl_eolico    = st.checkbox("Parque Eólico Lote B (6,9 MW)", value=True)
    incl_fv_zeal   = st.checkbox("FV Terreno ZEAL (7,2 MWp)", value=False)
    st.markdown("🟡 Puente")
    incl_bess      = st.checkbox("BESS – Almacenamiento (5 MWh)", value=False)
    incl_h2_fc     = st.checkbox("H₂ verde – FC estacionaria (2 MW)", value=False)
    incl_ops       = st.checkbox("OPS – Conexión a buques (21 MVA)", value=False)
    st.markdown("🟣 Exploración")
    incl_smr       = st.checkbox("SMR – Microcentral nuclear (10 MWe)", value=False)

    renovables_activas = []
    if incl_fv_bodega: renovables_activas.append("FV Bodega Simón Bolívar")
    if incl_eolico:    renovables_activas.append("Parque Eólico Lote B")
    if incl_fv_zeal:   renovables_activas.append("FV Terreno ZEAL")
    if incl_bess:      renovables_activas.append("BESS (almacenamiento)")
    if incl_h2_fc:     renovables_activas.append("H₂ verde — FC estacionaria")
    if incl_ops:       renovables_activas.append("OPS Contenedores")
    if incl_smr:       renovables_activas.append("SMR — microcentral nuclear")

# ─────────────────────────────────────────────
#  SELECTOR DE TECNOLOGÍA POR EQUIPO
# ─────────────────────────────────────────────

# ── CAPAS TECNOLÓGICAS ────────────────────────────────────────────────────────
# BASE: implementación inmediata, riesgo bajo
# PUENTE: transición planificada, madurez media
# EXPLORACIÓN: largo plazo, alto potencial
CAPA_TECNOLOGICA = {
    "Diésel (referencia)":              {"capa": "Base",       "color": "#888780"},
    "Eficiencia diésel (-20%)":         {"capa": "Base",       "color": "#1D9E75"},
    "Electrificación verde (red)":      {"capa": "Base",       "color": "#1D9E75"},
    "HVO / Biodiésel":                  {"capa": "Puente",     "color": "#BA7517"},
    "Batería embarcada":                {"capa": "Puente",     "color": "#BA7517"},
    "H₂ verde — uso directo":           {"capa": "Puente",     "color": "#BA7517"},
    "H₂ verde — generación eléctrica":  {"capa": "Puente",     "color": "#BA7517"},
    "SMR — microcentral nuclear":       {"capa": "Exploración","color": "#534AB7"},
}

# Eficiencia de conversión H₂ → electricidad vía celda de combustible
H2_FC_EFICIENCIA   = 0.60   # 60% eficiencia celda combustible
H2_KG_POR_KWH_H2   = 0.033  # kg H₂ por kWh energía H₂ (PCI = 33.3 kWh/kg)
# Factor de costo equivalente kWh eléctrico desde H₂:
#   precio_h2 [USD/kg] / eficiencia_FC / PCI [kWh/kg] → USD/kWh_electrico
# Se calcula dinámicamente con el slider de precio_h2

TECNOLOGIAS_DISPONIBLES = {
    # ── CARGA FRÍA ── alimentados hoy por red (elec.) o grupos electrógenos (diésel)
    "Andén Reefer":       [
        "Electrificación verde (red)",       # BASE: conexión directa red renovable
        "H₂ verde — generación eléctrica",   # PUENTE: FC H₂ reemplaza grupo electrógeno
        "Diésel (referencia)",               # BASE: grupo electrógeno actual
    ],
    "Mega Andén Reefer":  [
        "Electrificación verde (red)",
        "H₂ verde — generación eléctrica",
        "Diésel (referencia)",
    ],
    # ── GRÚAS PATIO ──
    "RTG":                [
        "Electrificación verde (red)",
        "HVO / Biodiésel",
        "Eficiencia diésel (-20%)",
        "Diésel (referencia)",
    ],
    # ── GRÚAS MUELLE ──
    "Grúa STS":           ["Electrificación verde (red)"],
    # ── EQUIPOS MÓVILES ──
    "Reach Stacker":      [
        "Batería embarcada",
        "H₂ verde — uso directo",
        "Electrificación verde (red)",
        "HVO / Biodiésel",
        "Diésel (referencia)",
    ],
    "Top Lifter":         [
        "Batería embarcada",
        "Electrificación verde (red)",
        "HVO / Biodiésel",
        "Diésel (referencia)",
    ],
    "Tractocamión":       [
        "Batería embarcada",
        "H₂ verde — uso directo",
        "HVO / Biodiésel",
        "Eficiencia diésel (-20%)",
        "Diésel (referencia)",
    ],
    "Grúa Horquilla":     [
        "Electrificación verde (red)",
        "HVO / Biodiésel",
        "Eficiencia diésel (-20%)",
        "Diésel (referencia)",
    ],
    "Grúa Móvil":         [
        "H₂ verde — uso directo",
        "HVO / Biodiésel",
        "Eficiencia diésel (-20%)",
        "Diésel (referencia)",
    ],
    "Manlift":            [
        "Batería embarcada",
        "Electrificación verde (red)",
        "Diésel (referencia)",
    ],
    "Ed. Administrativo": ["Electrificación verde (red)"],
}

# ─────────────────────────────────────────────
#  CABECERA PRINCIPAL
# ─────────────────────────────────────────────

st.markdown('<div class="main-header">⚡ Modelo Energético Puerto Valparaíso</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Simulación de consumos, emisiones y evaluación de alternativas renovables · Propuesta Pública EPV 04/2026</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  TABS PRINCIPALES
# ─────────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Diagnóstico energético",
    "🔧 Simulación por equipo",
    "🌱 Alternativas renovables",
    "📈 Evaluación económica",
    "🏆 Cartera priorizada"
])

# ══════════════════════════════════════════════
#  TAB 1 — DIAGNÓSTICO ENERGÉTICO
# ══════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-title">Consumo energético actual por categoría de equipo</div>', unsafe_allow_html=True)

    flota = FLOTA_FASES[fase]
    resultados = {}
    for eq, datos in EQUIPOS_BASE.items():
        cant = flota.get(eq, 0)
        tecnologia_actual = datos["tecnologia_actual"]
        tec = "Electrificación verde (red)" if "Eléctrico" in tecnologia_actual else "Diésel (referencia)"
        r = calcular_consumo_equipo(eq, cant, teus_anuales, tec, precio_kwh, precio_diesel, precio_h2)
        resultados[eq] = {**r, "cantidad": cant, "categoria": datos["categoria"],
                          "potencia_kw": datos["potencia_kw"]}

    rows = []
    for eq, vals in resultados.items():
        rows.append({
            "Equipo":            eq,
            "Consumo (kWh/año)": float(vals["consumo_kwh"]),
            "CO₂ (ton/año)":     float(vals["co2_ton"]),
            "OPEX (MUSD/año)":   float(vals["opex_musd"]),
            "Cantidad":          int(vals["cantidad"]),
            "Categoría":         str(vals["categoria"]),
            "Potencia (kW)":     float(vals["potencia_kw"]),
        })
    df_res = pd.DataFrame(rows)
    df_res["Consumo (MWh/año)"] = df_res["Consumo (kWh/año)"] / 1000

    # KPIs resumen
    total_mwh    = df_res["Consumo (MWh/año)"].sum()
    total_co2    = df_res["CO₂ (ton/año)"].sum()
    total_opex   = df_res["OPEX (MUSD/año)"].sum()
    total_kw_ins = (df_res["Potencia (kW)"] * df_res["Cantidad"]).sum()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_mwh:,.0f}</div><div class="metric-label">MWh / año (consumo total)</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_co2:,.0f}</div><div class="metric-label">Ton CO₂ / año</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_opex:.2f}</div><div class="metric-label">MUSD / año (OPEX energético)</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_kw_ins/1000:.1f} MW</div><div class="metric-label">Potencia total instalada</div></div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2)

    with col_a:
        df_cat = df_res.groupby("Categoría")["Consumo (MWh/año)"].sum().reset_index()
        fig_pie = px.pie(df_cat, values="Consumo (MWh/año)", names="Categoría",
                         title="Consumo por categoría (MWh/año)",
                         color_discrete_sequence=px.colors.qualitative.Set2,
                         hole=0.38)
        fig_pie.update_layout(height=340, margin=dict(t=40,b=10,l=10,r=10),
                               legend=dict(font_size=11))
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_b:
        df_bar = df_res.sort_values("CO₂ (ton/año)", ascending=True).tail(10)
        fig_bar = px.bar(df_bar, x="CO₂ (ton/año)", y="Equipo", orientation="h",
                         title="Emisiones CO₂ por equipo (ton/año)",
                         color="Categoría",
                         color_discrete_sequence=px.colors.qualitative.Set2)
        fig_bar.update_layout(height=340, margin=dict(t=40,b=10,l=10,r=10),
                               yaxis_title="", xaxis_title="ton CO₂/año",
                               showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown('<div class="section-title">Proyección de demanda energética por fase</div>', unsafe_allow_html=True)

    fases_label = ["Fase 1\n(actual)", "Fase 2\n(2029)", "Fase 3\n(2052)"]
    teus_fases  = [800000, 1050000, 1700000]
    mwh_fases, co2_fases = [], []
    for f_key, teus_f in zip(["Fase 1 (actual)", "Fase 2 (2029)", "Fase 3 (2052)"], teus_fases):
        fl = FLOTA_FASES[f_key]
        mwh_t, co2_t = 0, 0
        for eq, dat in EQUIPOS_BASE.items():
            cant = fl.get(eq, 0)
            tec = "Electrificación verde (red)" if "Eléctrico" in dat["tecnologia_actual"] else "Diésel (referencia)"
            r = calcular_consumo_equipo(eq, cant, teus_f, tec, precio_kwh, precio_diesel)
            mwh_t += r["consumo_kwh"] / 1000
            co2_t += r["co2_ton"]
        mwh_fases.append(mwh_t)
        co2_fases.append(co2_t)

    fig_fases = make_subplots(specs=[[{"secondary_y": True}]])
    fig_fases.add_trace(go.Bar(name="Consumo (MWh/año)", x=fases_label, y=mwh_fases,
                                marker_color="#1a7fc1", opacity=0.85), secondary_y=False)
    fig_fases.add_trace(go.Scatter(name="CO₂ (ton/año)", x=fases_label, y=co2_fases,
                                    mode="lines+markers", line_color="#e74c3c",
                                    marker_size=9), secondary_y=True)
    fig_fases.update_layout(height=310, margin=dict(t=30,b=10,l=10,r=10),
                             legend=dict(orientation="h", y=1.1),
                             title_text="Demanda energética y emisiones por fase")
    fig_fases.update_yaxes(title_text="MWh/año", secondary_y=False)
    fig_fases.update_yaxes(title_text="ton CO₂/año", secondary_y=True)
    st.plotly_chart(fig_fases, use_container_width=True)

    with st.expander("Tabla detallada por equipo"):
        df_show = pd.DataFrame({
            "Equipo":         df_res["Equipo"],
            "Categoria":      df_res["Categoría"],
            "Cantidad":       df_res["Cantidad"].astype(int),
            "Potencia kW":    df_res["Potencia (kW)"].astype(float).round(0),
            "Consumo MWh/ano":df_res["Consumo (MWh/año)"].astype(float).round(1),
            "CO2 ton/ano":    df_res["CO₂ (ton/año)"].astype(float).round(1),
            "OPEX MUSD/ano":  df_res["OPEX (MUSD/año)"].astype(float).round(3),
        })
        st.dataframe(df_show, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════
#  TAB 2 — SIMULACIÓN POR EQUIPO
# ══════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">Configurar tecnología por tipo de equipo</div>', unsafe_allow_html=True)
    st.markdown('<div class="info-box">Selecciona la tecnología para cada equipo y observa el impacto en consumo, emisiones e inversión requerida.</div>', unsafe_allow_html=True)

    flota = FLOTA_FASES[fase]
    tecno_seleccionada = {}

    # Leyenda de capas
    col_l1, col_l2, col_l3 = st.columns(3)
    with col_l1:
        st.markdown("🟢 **Base** — implementación inmediata, riesgo bajo")
    with col_l2:
        st.markdown("🟡 **Puente** — transición planificada, madurez media")
    with col_l3:
        st.markdown("🟣 **Exploración** — largo plazo, alto potencial")
    st.markdown("---")

    cols = st.columns(3)
    for i, (eq, opciones) in enumerate(TECNOLOGIAS_DISPONIBLES.items()):
        cant = flota.get(eq, 0)
        with cols[i % 3]:
            # Mostrar capa de cada opción en el label
            opciones_con_capa = []
            for op in opciones:
                capa = CAPA_TECNOLOGICA.get(op, {}).get("capa", "")
                prefijo = {"Base": "🟢", "Puente": "🟡", "Exploración": "🟣"}.get(capa, "")
                opciones_con_capa.append(f"{prefijo} {op}")
            tec_label = st.selectbox(
                f"**{eq}** · {cant} unid.",
                options=opciones_con_capa,
                key=f"tec_{eq}",
                index=0
            )
            # Extraer nombre real (sin emoji y espacio)
            tec = tec_label.split(" ", 1)[1] if " " in tec_label else tec_label
            tecno_seleccionada[eq] = tec

    st.markdown('<div class="section-title">Resultados del escenario configurado</div>', unsafe_allow_html=True)

    res_escenario, res_base = {}, {}
    for eq in EQUIPOS_BASE:
        cant = flota.get(eq, 0)
        tec_base = "Electrificación verde (red)" if "Eléctrico" in EQUIPOS_BASE[eq]["tecnologia_actual"] else "Diésel (referencia)"
        res_escenario[eq] = calcular_consumo_equipo(eq, cant, teus_anuales, tecno_seleccionada[eq], precio_kwh, precio_diesel)
        res_base[eq]      = calcular_consumo_equipo(eq, cant, teus_anuales, tec_base, precio_kwh, precio_diesel)

    total_mwh_esc  = sum(r["consumo_kwh"] for r in res_escenario.values()) / 1000
    total_co2_esc  = sum(r["co2_ton"] for r in res_escenario.values())
    total_opex_esc = sum(r["opex_musd"] for r in res_escenario.values())
    total_capex    = sum(calcular_capex_equipo(eq, flota.get(eq,0), tecno_seleccionada[eq]) for eq in EQUIPOS_BASE)

    total_mwh_base  = sum(r["consumo_kwh"] for r in res_base.values()) / 1000
    total_co2_base  = sum(r["co2_ton"] for r in res_base.values())
    total_opex_base = sum(r["opex_musd"] for r in res_base.values())

    delta_mwh  = total_mwh_esc  - total_mwh_base
    delta_co2  = total_co2_esc  - total_co2_base
    delta_opex = total_opex_esc - total_opex_base

    co2_evitada = max(0.0, total_co2_base - total_co2_esc)
    usd_tco2 = calcular_costo_co2(total_capex, co2_evitada, horizonte) if total_capex > 0 and co2_evitada > 0 else None

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        delta_str = f"{'▼' if delta_mwh < 0 else '▲'} {abs(delta_mwh):,.0f} MWh vs base"
        cls = "metric-delta" if delta_mwh < 0 else "metric-delta-neg"
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_mwh_esc:,.0f}</div><div class="metric-label">MWh / año</div><div class="{cls}">{delta_str}</div></div>', unsafe_allow_html=True)
    with col2:
        delta_str = f"{'▼' if delta_co2 < 0 else '▲'} {abs(delta_co2):,.0f} ton vs base"
        cls = "metric-delta" if delta_co2 < 0 else "metric-delta-neg"
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_co2_esc:,.0f}</div><div class="metric-label">Ton CO₂ / año</div><div class="{cls}">{delta_str}</div></div>', unsafe_allow_html=True)
    with col3:
        delta_str = f"{'▼' if delta_opex < 0 else '▲'} {abs(delta_opex):.2f} MUSD vs base"
        cls = "metric-delta" if delta_opex < 0 else "metric-delta-neg"
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_opex_esc:.2f}</div><div class="metric-label">MUSD OPEX / año</div><div class="{cls}">{delta_str}</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_capex:.1f}</div><div class="metric-label">MUSD inversión (CAPEX)</div><div class="metric-delta">Sobre costo vs diésel</div></div>', unsafe_allow_html=True)
    with col5:
        if usd_tco2 is not None:
            usd_str = f"{usd_tco2:,.0f} USD"
            detalle = f"{co2_evitada:,.0f} tCO₂/año evitadas"
        else:
            usd_str = "—"
            detalle = "Sin inversión incremental"
        st.markdown(f'<div class="metric-card"><div class="metric-value">{usd_str}</div><div class="metric-label">por tCO₂ evitada</div><div class="metric-delta">{detalle}</div></div>', unsafe_allow_html=True)

    # Gráfico comparativo base vs escenario
    equipos_labels = list(EQUIPOS_BASE.keys())
    mwh_base_list = [res_base[eq]["consumo_kwh"]/1000 for eq in equipos_labels]
    mwh_esc_list  = [res_escenario[eq]["consumo_kwh"]/1000 for eq in equipos_labels]

    fig_comp = go.Figure()
    fig_comp.add_trace(go.Bar(name="Escenario base", x=equipos_labels, y=mwh_base_list,
                               marker_color="#aac4e0", opacity=0.8))
    fig_comp.add_trace(go.Bar(name="Escenario configurado", x=equipos_labels, y=mwh_esc_list,
                               marker_color="#1a7fc1", opacity=0.9))
    fig_comp.update_layout(barmode="group", height=340,
                            title="Comparativa consumo energético (MWh/año)",
                            margin=dict(t=40,b=80,l=10,r=10),
                            xaxis_tickangle=-35, yaxis_title="MWh/año",
                            legend=dict(orientation="h", y=1.08))
    st.plotly_chart(fig_comp, use_container_width=True)

# ══════════════════════════════════════════════
#  TAB 3 — ALTERNATIVAS RENOVABLES
# ══════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">Generación renovable disponible</div>', unsafe_allow_html=True)

    if not renovables_activas:
        st.markdown('<div class="warn-box">Selecciona al menos una fuente renovable en el panel lateral.</div>', unsafe_allow_html=True)
    else:
        gen_total_mwh = sum(RENOVABLES[r].get("gen_anual_mwh", 0) for r in renovables_activas)
        capex_total_renov = sum(RENOVABLES[r]["capex_musd"] for r in renovables_activas)
        cobertura_pct = (gen_total_mwh / total_mwh * 100) if total_mwh > 0 else 0

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{gen_total_mwh:,.0f}</div><div class="metric-label">MWh / año generados</div></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{cobertura_pct:.1f}%</div><div class="metric-label">Cobertura demanda total</div></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{capex_total_renov:.1f}</div><div class="metric-label">MUSD inversión total</div></div>', unsafe_allow_html=True)

        # Gráfico de generación por fuente
        labels_renov = renovables_activas
        gen_values   = [RENOVABLES[r].get("gen_anual_mwh", 0) for r in renovables_activas]
        capex_values = [RENOVABLES[r]["capex_musd"] for r in renovables_activas]

        fig_renov = make_subplots(rows=1, cols=2,
                                   subplot_titles=("Generación anual (MWh/año)", "Inversión requerida (MUSD)"))
        fig_renov.add_trace(go.Bar(x=labels_renov, y=gen_values, marker_color="#2ecc71",
                                    name="Generación", showlegend=False), row=1, col=1)
        fig_renov.add_trace(go.Bar(x=labels_renov, y=capex_values, marker_color="#e67e22",
                                    name="CAPEX", showlegend=False), row=1, col=2)
        fig_renov.update_layout(height=320, margin=dict(t=50,b=60,l=10,r=10))
        fig_renov.update_xaxes(tickangle=-20)
        st.plotly_chart(fig_renov, use_container_width=True)

        # Balance demanda vs generación renovable
        demanda_restante = max(0, total_mwh - gen_total_mwh)
        fig_balance = go.Figure()
        fig_balance.add_trace(go.Bar(name="Cubierto por renovables", x=["Balance energético"],
                                      y=[gen_total_mwh], marker_color="#27ae60"))
        fig_balance.add_trace(go.Bar(name="Demanda residual (red)", x=["Balance energético"],
                                      y=[demanda_restante], marker_color="#c0392b"))
        fig_balance.update_layout(barmode="stack", height=280,
                                   title="Balance demanda vs generación renovable (MWh/año)",
                                   margin=dict(t=40,b=10,l=10,r=10),
                                   yaxis_title="MWh/año",
                                   legend=dict(orientation="h", y=1.15))
        st.plotly_chart(fig_balance, use_container_width=True)

        # Tabla detalle renovables
        st.markdown('<div class="section-title">Detalle de alternativas renovables</div>', unsafe_allow_html=True)
        rows_renov = []
        for r in renovables_activas:
            dat = RENOVABLES[r]
            gen = dat.get("gen_anual_mwh", 0)
            lcoe = round(dat["opex_musd_año"]*1e6 / gen, 1) if gen > 0 else "—"
            rows_renov.append({
                "Capa":               dat.get("capa", "—"),
                "Alternativa":        r,
                "Gen. (MWh/año)":     gen,
                "CAPEX (MUSD)":       dat["capex_musd"],
                "OPEX (MUSD/año)":    dat["opex_musd_año"],
                "LCOE (USD/MWh)":     lcoe,
                "Nota":               dat.get("nota", ""),
            })
        st.dataframe(pd.DataFrame(rows_renov), use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════
#  TAB 4 — EVALUACIÓN ECONÓMICA
# ══════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-title">Evaluación financiera por alternativa</div>', unsafe_allow_html=True)

    # Comparar 4 escenarios predefinidos
    escenarios_eval = {
        "E0 — Sin cambios (base)":       {"tecno_override": "Diésel (referencia)",         "renovables": []},
        "E1 — Eficiencia + HVO":         {"tecno_override": "mix_hvo",                      "renovables": []},
        "E2 — Electrificación verde":    {"tecno_override": "Electrificación verde (red)",  "renovables": ["FV Bodega Simón Bolívar", "Parque Eólico Lote B"]},
        "E3 — Batería + H₂ + renovables":{"tecno_override": "mix_h2",                      "renovables": ["FV Bodega Simón Bolívar", "Parque Eólico Lote B", "BESS (almacenamiento)"]},
        "E4 — Cartera completa 2050":    {"tecno_override": "mix_h2",                       "renovables": list(RENOVABLES.keys())},
    }

    flota = FLOTA_FASES[fase]
    resultados_esc = []
    for nombre_esc, config in escenarios_eval.items():
        capex_total_e, opex_total_e, co2_total_e = 0, 0, 0
        for eq in EQUIPOS_BASE:
            cant = flota.get(eq, 0)
            override = config["tecno_override"]
            if override == "mix_hvo":
                # Eficiencia diésel donde aplica, HVO resto
                if "Eficiencia diésel (-20%)" in TECNOLOGIAS_DISPONIBLES.get(eq, []):
                    tec = "Eficiencia diésel (-20%)"
                elif "HVO / Biodiésel" in TECNOLOGIAS_DISPONIBLES.get(eq, []):
                    tec = "HVO / Biodiésel"
                else:
                    tec = "Diésel (referencia)"
            elif override == "mix_h2":
                # H₂ directo para pesados, H₂ generación para reefer,
                # batería para móviles medianos, eléctrico resto
                disponibles = TECNOLOGIAS_DISPONIBLES.get(eq, [])
                if eq in ["Tractocamión", "Grúa Móvil"] and "H₂ verde — uso directo" in disponibles:
                    tec = "H₂ verde — uso directo"
                elif eq in ["Andén Reefer", "Mega Andén Reefer"] and "H₂ verde — generación eléctrica" in disponibles:
                    tec = "H₂ verde — generación eléctrica"
                elif eq in ["Reach Stacker", "Top Lifter", "Manlift"] and "Batería embarcada" in disponibles:
                    tec = "Batería embarcada"
                elif "Electrificación verde (red)" in disponibles:
                    tec = "Electrificación verde (red)"
                else:
                    tec = "Diésel (referencia)"
            else:
                tec = override
            if tec not in TECNOLOGIAS_DISPONIBLES.get(eq, [tec]):
                tec = TECNOLOGIAS_DISPONIBLES[eq][0]
            r = calcular_consumo_equipo(eq, cant, teus_anuales, tec, precio_kwh, precio_diesel, precio_h2)
            capex_total_e += calcular_capex_equipo(eq, cant, tec)
            opex_total_e  += r["opex_musd"]
            co2_total_e   += r["co2_ton"]

        # Sumar renovables
        gen_renov = sum(RENOVABLES[r].get("gen_anual_mwh", 0) for r in config["renovables"])
        capex_renov = sum(RENOVABLES[r]["capex_musd"] for r in config["renovables"])
        opex_renov  = sum(RENOVABLES[r]["opex_musd_año"] for r in config["renovables"])
        ahorro_renov = gen_renov * precio_kwh / 1e6 / 900  # en MUSD

        capex_total_e += capex_renov
        opex_total_e  += opex_renov - ahorro_renov
        ahorro_opex_vs_base = (sum(calcular_consumo_equipo(eq, flota.get(eq,0), teus_anuales,
                                    "Diésel (referencia)", precio_kwh, precio_diesel)["opex_musd"]
                                    for eq in EQUIPOS_BASE) - opex_total_e)

        van, pb = calcular_van(capex_total_e, ahorro_opex_vs_base, tasa_descuento, horizonte)
        resultados_esc.append({
            "Escenario": nombre_esc,
            "CAPEX (MUSD)": round(capex_total_e, 1),
            "OPEX (MUSD/año)": round(opex_total_e, 2),
            "CO₂ (ton/año)": round(co2_total_e, 0),
            "Reducción CO₂ (%)": round(max(0, (1 - co2_total_e / max(resultados_esc[0]["CO₂ (ton/año)"] if resultados_esc else 1, 1)) * 100), 1) if resultados_esc else 0,
            "VAN (MUSD)": round(van, 1),
            "Payback (años)": round(pb, 1) if pb != float('inf') else "—",
        })

    df_eval = pd.DataFrame(resultados_esc)

    # Gráfico comparativo escenarios
    fig_eval = make_subplots(rows=1, cols=3,
                              subplot_titles=("CAPEX total (MUSD)", "OPEX anual (MUSD/año)", "Emisiones CO₂ (ton/año)"))
    colores = ["#95a5a6", "#1a7fc1", "#2ecc71", "#e67e22"]
    nombres = df_eval["Escenario"].tolist()
    for idx, (col_data, col_idx) in enumerate([("CAPEX (MUSD)", 1), ("OPEX (MUSD/año)", 2), ("CO₂ (ton/año)", 3)]):
        fig_eval.add_trace(go.Bar(x=nombres, y=df_eval[col_data].tolist(),
                                   marker_color=colores, showlegend=False,
                                   text=[str(v) for v in df_eval[col_data].tolist()],
                                   textposition="outside"), row=1, col=col_idx)
    fig_eval.update_layout(height=360, margin=dict(t=50,b=80,l=10,r=10))
    fig_eval.update_xaxes(tickangle=-25, tickfont_size=10)
    st.plotly_chart(fig_eval, use_container_width=True)

    st.markdown('<div class="section-title">Tabla resumen de escenarios</div>', unsafe_allow_html=True)
    st.dataframe(df_eval, use_container_width=True, hide_index=True)

    # VAN por escenario
    fig_van = go.Figure()
    for i, row in df_eval.iterrows():
        van_val = row["VAN (MUSD)"]
        color = "#27ae60" if van_val > 0 else "#e74c3c"
        fig_van.add_trace(go.Bar(name=row["Escenario"], x=[row["Escenario"]], y=[van_val],
                                  marker_color=color, showlegend=False))
    fig_van.add_hline(y=0, line_dash="dash", line_color="gray")
    fig_van.update_layout(height=280, title=f"VAN por escenario (tasa {tasa_descuento*100:.0f}%, {horizonte} años)",
                           margin=dict(t=40,b=80,l=10,r=10),
                           yaxis_title="MUSD", xaxis_tickangle=-20)
    st.plotly_chart(fig_van, use_container_width=True)

# ══════════════════════════════════════════════
#  TAB 5 — CARTERA PRIORIZADA
# ══════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-title">Cartera de proyectos energéticos priorizados</div>', unsafe_allow_html=True)
    st.markdown('<div class="info-box">Priorización multicriterio basada en los criterios definidos en los TDR EPV 04/2026: inversión, impacto energético, reducción de emisiones, complejidad e implementación.</div>', unsafe_allow_html=True)

    # Pesos del multicriterio (ajustables)
    st.markdown("**Ajustar pesos de criterios de priorización**")
    col_p1, col_p2, col_p3, col_p4, col_p5 = st.columns(5)
    with col_p1: w_inversion    = st.slider("Inversión", 0, 10, 7, key="w1")
    with col_p2: w_energia      = st.slider("Impacto energético", 0, 10, 9, key="w2")
    with col_p3: w_emisiones    = st.slider("Reducción CO₂", 0, 10, 8, key="w3")
    with col_p4: w_complejidad  = st.slider("Facilidad implementación", 0, 10, 6, key="w4")
    with col_p5: w_operacional  = st.slider("Compatibilidad operacional", 0, 10, 7, key="w5")

    total_peso = w_inversion + w_energia + w_emisiones + w_complejidad + w_operacional
    if total_peso == 0: total_peso = 1

    # Cartera de proyectos
    cartera = [
        {"Proyecto": "Electrificación RTG (15 unidades)", "Horizonte": "Corto (2026-2027)",
         "CAPEX (MUSD)": 8.2, "Gen/Ahorro (MWh/año)": 12500, "Red. CO₂ (ton/año)": 9250,
         "Inv": 7, "Ene": 9, "Emi": 9, "Com": 8, "Ope": 9},
        {"Proyecto": "Electrificación 100% andenes reefer", "Horizonte": "Corto (2026-2027)",
         "CAPEX (MUSD)": 3.5, "Gen/Ahorro (MWh/año)": 5800, "Red. CO₂ (ton/año)": 4290,
         "Inv": 8, "Ene": 8, "Emi": 7, "Com": 9, "Ope": 10},
        {"Proyecto": "FV Bodega Simón Bolívar (300 kWp)", "Horizonte": "Corto (2026-2027)",
         "CAPEX (MUSD)": 0.5, "Gen/Ahorro (MWh/año)": 394, "Red. CO₂ (ton/año)": 158,
         "Inv": 10, "Ene": 5, "Emi": 4, "Com": 10, "Ope": 10},
        {"Proyecto": "Parque Eólico Lote B (6,9 MW)", "Horizonte": "Mediano (2027-2029)",
         "CAPEX (MUSD)": 14.0, "Gen/Ahorro (MWh/año)": 22000, "Red. CO₂ (ton/año)": 8800,
         "Inv": 5, "Ene": 10, "Emi": 9, "Com": 5, "Ope": 7},
        {"Proyecto": "Tractocamiones eléctricos (49 unidades)", "Horizonte": "Mediano (2027-2029)",
         "CAPEX (MUSD)": 28.6, "Gen/Ahorro (MWh/año)": 8200, "Red. CO₂ (ton/año)": 6070,
         "Inv": 3, "Ene": 7, "Emi": 7, "Com": 5, "Ope": 8},
        {"Proyecto": "FV Terreno ZEAL (7,2 MWp)", "Horizonte": "Mediano (2027-2030)",
         "CAPEX (MUSD)": 34.5, "Gen/Ahorro (MWh/año)": 13729, "Red. CO₂ (ton/año)": 5492,
         "Inv": 3, "Ene": 9, "Emi": 7, "Com": 6, "Ope": 8},
        {"Proyecto": "BESS — Almacenamiento 5 MWh", "Horizonte": "Mediano (2028-2030)",
         "CAPEX (MUSD)": 2.5, "Gen/Ahorro (MWh/año)": 800, "Red. CO₂ (ton/año)": 200,
         "Inv": 7, "Ene": 4, "Emi": 3, "Com": 7, "Ope": 8},
        {"Proyecto": "OPS Contenedores (21 MVA, 6 puntos)", "Horizonte": "Largo (2030+)",
         "CAPEX (MUSD)": 25.0, "Gen/Ahorro (MWh/año)": 18000, "Red. CO₂ (ton/año)": 15000,
         "Inv": 4, "Ene": 9, "Emi": 10, "Com": 3, "Ope": 7},
        {"Proyecto": "Tractocamiones H₂ verde (49 unidades)", "Horizonte": "Largo (2032+)",
         "CAPEX (MUSD)": 47.0, "Gen/Ahorro (MWh/año)": 7600, "Red. CO₂ (ton/año)": 6070,
         "Inv": 2, "Ene": 7, "Emi": 8, "Com": 3, "Ope": 6},
        # ── INFRAESTRUCTURA ENERGÉTICA HABILITANTE ──
        {"Proyecto": "Subestaciones MT nuevas (3 × 10 MVA)", "Horizonte": "Corto-Mediano",
         "CAPEX (MUSD)": 12.0, "Gen/Ahorro (MWh/año)": 0, "Red. CO₂ (ton/año)": 0,
         "Inv": 6, "Ene": 8, "Emi": 6, "Com": 7, "Ope": 9},
        {"Proyecto": "BESS — Almacenamiento 5 MWh", "Horizonte": "Mediano (2028-2030)",
         "CAPEX (MUSD)": 2.5, "Gen/Ahorro (MWh/año)": 800, "Red. CO₂ (ton/año)": 200,
         "Inv": 7, "Ene": 4, "Emi": 3, "Com": 7, "Ope": 8},
        {"Proyecto": "EMS — Gestión inteligente de carga", "Horizonte": "Corto (2026-2027)",
         "CAPEX (MUSD)": 0.7, "Gen/Ahorro (MWh/año)": 1200, "Red. CO₂ (ton/año)": 480,
         "Inv": 9, "Ene": 6, "Emi": 5, "Com": 9, "Ope": 9},
        {"Proyecto": "H₂ verde — FC estacionaria para reefer", "Horizonte": "Mediano (2029-2032)",
         "CAPEX (MUSD)": 8.5, "Gen/Ahorro (MWh/año)": 8760, "Red. CO₂ (ton/año)": 4200,
         "Inv": 5, "Ene": 8, "Emi": 8, "Com": 5, "Ope": 7},
        {"Proyecto": "SMR — Microcentral nuclear (10 MWe)", "Horizonte": "Exploración (2035+)",
         "CAPEX (MUSD)": 80.0, "Gen/Ahorro (MWh/año)": 70080, "Red. CO₂ (ton/año)": 28000,
         "Inv": 2, "Ene": 10, "Emi": 10, "Com": 2, "Ope": 6},
    ]

    df_cartera = pd.DataFrame(cartera)
    df_cartera["Puntaje"] = (
        df_cartera["Inv"] * w_inversion +
        df_cartera["Ene"] * w_energia +
        df_cartera["Emi"] * w_emisiones +
        df_cartera["Com"] * w_complejidad +
        df_cartera["Ope"] * w_operacional
    ) / total_peso
    df_cartera["Puntaje"] = df_cartera["Puntaje"].round(2)
    df_cartera = df_cartera.sort_values("Puntaje", ascending=False).reset_index(drop=True)
    df_cartera.index += 1

    # Gráfico burbuja
    colores_horizonte = {
        "Corto (2026-2027)": "#1a7fc1",
        "Mediano (2027-2029)": "#2ecc71",
        "Mediano (2027-2030)": "#2ecc71",
        "Mediano (2028-2030)": "#2ecc71",
        "Largo (2030+)": "#e67e22",
        "Largo (2032+)": "#e74c3c",
    }
    df_cartera["Color"] = df_cartera["Horizonte"].map(colores_horizonte)

    fig_burbuja = px.scatter(
        df_cartera,
        x="CAPEX (MUSD)",
        y="Red. CO₂ (ton/año)",
        size="Gen/Ahorro (MWh/año)",
        color="Horizonte",
        hover_name="Proyecto",
        text="Proyecto",
        title="Cartera de proyectos: inversión vs reducción CO₂ (tamaño = impacto energético)",
        color_discrete_map=colores_horizonte,
        size_max=55,
    )
    fig_burbuja.update_traces(textposition="top center", textfont_size=9)
    fig_burbuja.update_layout(height=460, margin=dict(t=50,b=20,l=10,r=10),
                               xaxis_title="CAPEX (MUSD)",
                               yaxis_title="Reducción CO₂ (ton/año)")
    st.plotly_chart(fig_burbuja, use_container_width=True)

    # Tabla priorizada
    st.markdown('<div class="section-title">Ranking de proyectos por puntaje multicriterio</div>', unsafe_allow_html=True)
    df_cartera["USD/tCO2"] = df_cartera.apply(
        lambda r: f"{calcular_costo_co2(r['CAPEX (MUSD)'], r['Red. CO₂ (ton/año)'], horizonte):,.0f}"
        if r["Red. CO₂ (ton/año)"] > 0 else "Infra", axis=1
    )
    cols_tabla = ["Proyecto", "Horizonte", "CAPEX (MUSD)", "Red. CO₂ (ton/año)", "USD/tCO2", "Puntaje"]
    st.dataframe(df_cartera[cols_tabla].style.background_gradient(subset=["Puntaje"], cmap="Blues"),
                 use_container_width=True)

    # Resumen cartera
    st.markdown('<div class="section-title">Resumen de la cartera seleccionada</div>', unsafe_allow_html=True)
    top5 = df_cartera.head(5)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{top5["CAPEX (MUSD)"].sum():.1f}</div><div class="metric-label">MUSD inversión total Top-5</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{top5["Red. CO₂ (ton/año)"].sum():,.0f}</div><div class="metric-label">Ton CO₂/año evitadas Top-5</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{top5["Gen/Ahorro (MWh/año)"].sum():,.0f}</div><div class="metric-label">MWh/año impacto energético Top-5</div></div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<div style="text-align:center;font-size:0.78rem;color:#999;">'
    'Modelo Energético Puerto Valparaíso · Propuesta Pública EPV 04/2026 · '
    'Datos base: SENER-ICMO (2023) · Inventario de Emisiones EPV (2015) · '
    'Parque Eólico Lote B & FV Bodega Simón Bolívar (EPV, febrero 2026)'
    '</div>',
    unsafe_allow_html=True
)
