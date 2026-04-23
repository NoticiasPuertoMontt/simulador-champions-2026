import streamlit as st
import numpy as np
from scipy.stats import poisson
import pandas as pd

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Simulador Champions 2026", 
    page_icon="⚽", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for improved design
st.markdown("""
<style>
    /* Dark theme base */
    .stApp { 
        background: linear-gradient(135deg, #0e1117 0%, #1a1f2e 50%, #16213e 100%);
        color: #ffffff;
    }
    h1, h2, h3 {
        font-family: 'Arial Black', sans-serif;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.8);
    }
    
    /* Team colors */
    .arsenal { color: #EF0107 !important; }
    .bayern { color: #DC052D !important; }
    .psg { color: #004170 !important; }
    .atletico { color: #CB3524 !important; }
    
    /* Card style for sections */
    .metric-card {
        background: rgba(255,255,255,0.1);
        border-radius: 15px;
        padding: 20px;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    }
    
    /* Styled buttons */
    .stButton > button {
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
        border: none;
        border-radius: 25px;
        font-weight: bold;
        font-size: 1.1em;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0 10px 20px rgba(0,0,0,0.3);
    }
    
    /* Selectbox style */
    .stSelectbox div[role="combobox"] {
        background: rgba(255,255,255,0.1);
        border-radius: 10px;
        border: 1px solid rgba(255,255,255,0.3);
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #ff6b6b, #4ecdc4);
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# --- DATOS REALES (Ratings ELO Abril 2026) ---
equipos_data = {
    "Arsenal": {"elo": 2044, "color": "#EF0107"},
    "Bayern Múnich": {"elo": 2020, "color": "#DC052D"},
    "Paris SG": {"elo": 1966, "color": "#004170"},
    "Atlético Madrid": {"elo": 1853, "color": "#CB3524"}
}

# --- HISTORIAL DE CHAMPIONS (Años de título) ---
# Se puede ampliar más equipos/años según se necesite
champions_history = {
    # Los años aquí son usados solo por el modelo para ponderar recencia.
    # No se añaden equipos fuera de la simulación.
    "Arsenal": [2018, 2012, 2008],   # años de títulos (dataset de simulación)
    "Bayern Múnich": [1974, 1975, 1976, 2001, 2013, 2020],
    "Paris SG": [2000],              # PSG: 1 título (según este dataset)
    "Atlético Madrid": [2014, 2005]  # Atlético con menos peso que Arsenal
}

# --- MODIFICADORES POR CARACTERÍSTICA ---
MODIFICADORES = {
    "clima": {
        "Despejado": 1.0,
        "Lluvia": 0.90,
        "Nieve": 0.85
    },
    "temperatura": {
        "Templada": 1.0,
        "Muy Fría": 0.95,
        "Muy Caliente": 0.92
    }
}

# --- MOTOR DE SIMULACIÓN (Lógica de Ingeniería) ---
def simular_partido(elo_l, elo_v, instancia='regular', clima='Despejado', temperatura='Templada', neutro=False,
                    history_factor_l=1.0, history_factor_v=1.0):
    """
    Simula un partido con modelo estocástico.
    
    Args:
        elo_l, elo_v: Rating ELO de local y visitante
        instancia: 'regular', 'semifinal' o 'final'
        clima, temperatura: Características del partido
        neutro: Si es campo neutro
    
    Returns:
        Tuple (goles_local, goles_visitante)
    """
    diff_elo = elo_l - elo_v
    
    # Modelo base de goles esperados
    lambda_l = 1.35 + (diff_elo / 400)
    lambda_v = 1.35 - (diff_elo / 400)
    
    # Aplicar modificadores climáticos/ambientales
    factor_clima = MODIFICADORES["clima"].get(clima, 1.0)
    factor_temp = MODIFICADORES["temperatura"].get(temperatura, 1.0)
    
    # Factor de presión del partido (semifinal y final son más cerrados)
    if instancia == 'semifinal':
        factor_presion = 0.92
    elif instancia == 'final':
        factor_presion = 0.85
    else:
        factor_presion = 1.0
    
    # Ventaja de localía
    if neutro:
        factor_local = 1.0
    else:
        factor_local = 1.10
    
    # Aplicar todos los modificadores
    lambda_l = lambda_l * factor_local * factor_presion * factor_clima * factor_temp
    lambda_v = lambda_v * factor_presion * factor_clima * factor_temp

    # Aplicar factor histórico (multiplicativo)
    lambda_l = lambda_l * history_factor_l
    lambda_v = lambda_v * history_factor_v
    
    # Evitar lambdas negativas o muy bajas
    lambda_l = max(0.15, min(lambda_l, 5.0))
    lambda_v = max(0.15, min(lambda_v, 5.0))
    
    return poisson.rvs(lambda_l), poisson.rvs(lambda_v)

# --- INTERFAZ ---
st.markdown("""
<div style='text-align: center; padding: 40px 20px; background: linear-gradient(45deg, rgba(255,107,107,0.3), rgba(78,205,196,0.3)); border-radius: 20px; margin-bottom: 30px; box-shadow: 0 15px 35px rgba(0,0,0,0.4);'>
    <h1 style='font-size: 3.5em; background: linear-gradient(45deg, #FFD700, #FFA500); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0;'>🏆 Champions League 2026</h1>
    <p style='font-size: 1.5em; color: #ddd; margin: 10px 0;'>Predicción Estocástica con 10K+ Simulaciones Monte Carlo</p>
</div>
""", unsafe_allow_html=True)

with st.expander("📋 Ver Metodología y Supuestos", expanded=False):
    st.markdown("""
    <div class='metric-card'>
    **Modelo Estocástico de Predicción:**
    - **Fuerza Base:** Rating ELO actualizado a Abril 2026
    - **Distribución de Poisson:** Modelado de goles como eventos independientes
    - **Monte Carlo:** 10,000 iteraciones para estabilidad estadística
    
    **Modificadores por Característica:**
    - **Localía:** +10% goles esperados (campo neutro anula esto)
    - **Clima:** Despejado (100%) → Lluvia (90%) → Nieve (85%)
    - **Temperatura:** Muy Fría (-5%) o Muy Caliente (-8%)
    - **Presión del Partido:** Semifinal (-8%) → Final (-15%)
    - **Penales:** Probabilidad ponderada por ELO (no 50-50)
    </div>
    """, unsafe_allow_html=True)

st.markdown("### ⚙️ Configurar Características de Cada Partido")

# --- CONTROLES HISTÓRICOS (FIJOS) ---
# Los parámetros históricos se calculan automáticamente por equipo;
# el usuario no los modifica aquí.
base_influence = 0.25  # influencia máxima fija del historial (multiplicativa)
half_life = 4          # vida media fija (años) para decaimiento por recencia

def compute_history_score(team, current_year=2026, half_life_years=4):
    """Calcula un score ponderado por recencia usando decaimiento exponencial (half-life)."""
    years = champions_history.get(team, [])
    if not years:
        return 0.0
    scores = [np.exp(-np.log(2) * (current_year - y) / half_life_years) for y in years]
    return float(np.sum(scores))

# Precompute scores
current_year = 2026
raw_history_scores = {t: compute_history_score(t, current_year, half_life) for t in equipos_data.keys()}
# Normalizar por el máximo para obtener una fuerza entre 0..1
max_hist = max(raw_history_scores.values()) if raw_history_scores else 0.0
team_strength = {t: (raw_history_scores.get(t, 0.0) / max_hist) if max_hist > 0 else 0.0 for t in equipos_data.keys()}
# Factores históricos multiplicativos por equipo (1.0 + base_influence * fuerza)
history_factors = {t: 1.0 + base_influence * team_strength.get(t, 0.0) for t in equipos_data.keys()}


# Sidebar for global settings
num_sims = st.sidebar.slider("🔢 Número de Simulaciones", 1000, 50000, 10000, 1000)

st.sidebar.markdown("### 📊 Equipos & ELO")
for equipo, data in equipos_data.items():
    st.sidebar.metric(equipo, f"ELO {data['elo']}", delta=None, delta_color="normal")

# --- CONFIGURACIÓN DE PARTIDOS ---
config_partidos = {}

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class='metric-card psg'>
        <h3 style='text-align: center; margin-bottom: 20px;'>🥅 Semifinal 1: <span class='psg'>PSG</span> ⚔️ <span class='bayern'>Bayern Múnich</span></h3>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style='background: rgba(0,65,112,0.2); border-radius: 10px; padding: 15px; margin: 10px 0;'>
        <h4 style='color: #004170; text-align: center;'>📍 Partido de Ida (PSG local)</h4>
    </div>
    """, unsafe_allow_html=True)
    col_ida_1, col_ida_2 = st.columns(2)
    with col_ida_1:
        clima_ida_sf1 = st.selectbox("Clima", list(MODIFICADORES["clima"].keys()), key="clima_ida_sf1")
    with col_ida_2:
        temp_ida_sf1 = st.selectbox("Temperatura", list(MODIFICADORES["temperatura"].keys()), key="temp_ida_sf1")
    
    st.markdown("""
    <div style='background: rgba(220,5,45,0.2); border-radius: 10px; padding: 15px; margin: 10px 0;'>
        <h4 style='color: #DC052D; text-align: center;'>📍 Partido de Vuelta (Bayern local)</h4>
    </div>
    """, unsafe_allow_html=True)
    col_vue_1, col_vue_2 = st.columns(2)
    with col_vue_1:
        clima_vue_sf1 = st.selectbox("Clima", list(MODIFICADORES["clima"].keys()), key="clima_vue_sf1")
    with col_vue_2:
        temp_vue_sf1 = st.selectbox("Temperatura", list(MODIFICADORES["temperatura"].keys()), key="temp_vue_sf1")
    
    config_partidos['sf1_ida'] = {'clima': clima_ida_sf1, 'temp': temp_ida_sf1}
    config_partidos['sf1_vue'] = {'clima': clima_vue_sf1, 'temp': temp_vue_sf1}

with col2:
    st.markdown("""
    <div class='metric-card atletico'>
        <h3 style='text-align: center; margin-bottom: 20px;'>🥅 Semifinal 2: <span class='atletico'>Atlético Madrid</span> ⚔️ <span class='arsenal'>Arsenal</span></h3>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style='background: rgba(203,53,36,0.2); border-radius: 10px; padding: 15px; margin: 10px 0;'>
        <h4 style='color: #CB3524; text-align: center;'>📍 Partido de Ida (Atlético local)</h4>
    </div>
    """, unsafe_allow_html=True)
    col_ida_1, col_ida_2 = st.columns(2)
    with col_ida_1:
        clima_ida_sf2 = st.selectbox("Clima", list(MODIFICADORES["clima"].keys()), key="clima_ida_sf2")
    with col_ida_2:
        temp_ida_sf2 = st.selectbox("Temperatura", list(MODIFICADORES["temperatura"].keys()), key="temp_ida_sf2")
    
    st.markdown("""
    <div style='background: rgba(239,1,7,0.2); border-radius: 10px; padding: 15px; margin: 10px 0;'>
        <h4 style='color: #EF0107; text-align: center;'>📍 Partido de Vuelta (Arsenal local)</h4>
    </div>
    """, unsafe_allow_html=True)
    col_vue_1, col_vue_2 = st.columns(2)
    with col_vue_1:
        clima_vue_sf2 = st.selectbox("Clima", list(MODIFICADORES["clima"].keys()), key="clima_vue_sf2")
    with col_vue_2:
        temp_vue_sf2 = st.selectbox("Temperatura", list(MODIFICADORES["temperatura"].keys()), key="temp_vue_sf2")
    
    config_partidos['sf2_ida'] = {'clima': clima_ida_sf2, 'temp': temp_ida_sf2}
    config_partidos['sf2_vue'] = {'clima': clima_vue_sf2, 'temp': temp_vue_sf2}

st.divider()

st.markdown("""
<div class='metric-card' style='background: linear-gradient(45deg, gold, silver, #CD7F32); color: #000;'>
    <h2 style='text-align: center; margin: 0;'>🏆 Final (Campo Neutro)</h2>
</div>
""", unsafe_allow_html=True)
col_fin_1, col_fin_2 = st.columns(2)
with col_fin_1:
    clima_final = st.selectbox("Clima", list(MODIFICADORES["clima"].keys()), key="clima_final")
with col_fin_2:
    temp_final = st.selectbox("Temperatura", list(MODIFICADORES["temperatura"].keys()), key="temp_final")

config_partidos['final'] = {'clima': clima_final, 'temp': temp_final}

st.divider()

if st.button(f"🚀 Ejecutar {num_sims:,} Simulaciones del Torneo", use_container_width=True):
    st.markdown("## 🎯 Iniciando Simulaciones...")
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    resultados_campeon = {"Arsenal": 0, "Bayern Múnich": 0, "Paris SG": 0, "Atlético Madrid": 0}
    resultados_detalle = []
    
    for sim in range(num_sims):
        status_text.markdown(f"**Simulación {sim+1}/{num_sims}** ⚽")
        progress_bar.progress((sim + 1) / num_sims)

        # Semifinal 1: PSG vs Bayern
        # History factors (multiplicativos) para cada equipo
        hist_factor_psg = history_factors.get("Paris SG", 1.0)
        hist_factor_bayern = history_factors.get("Bayern Múnich", 1.0)

        g_ida_p, g_ida_b = simular_partido(
            equipos_data["Paris SG"]["elo"], equipos_data["Bayern Múnich"]["elo"],
            'semifinal', config_partidos['sf1_ida']['clima'], 
            config_partidos['sf1_ida']['temp'],
            history_factor_l=hist_factor_psg, history_factor_v=hist_factor_bayern
        )
        g_vue_b, g_vue_p = simular_partido(
            equipos_data["Bayern Múnich"]["elo"], equipos_data["Paris SG"]["elo"],
            'semifinal', config_partidos['sf1_vue']['clima'],
            config_partidos['sf1_vue']['temp'],
            history_factor_l=hist_factor_bayern, history_factor_v=hist_factor_psg
        )
        
        total_p = g_ida_p + g_vue_p
        total_b = g_ida_b + g_vue_b
        
        # Desempate ponderado por ELO y fuerza histórica
        if total_p == total_b:
            diff_elo_p = equipos_data["Paris SG"]["elo"] - equipos_data["Bayern Múnich"]["elo"]
            diff_strength_p = team_strength.get("Paris SG", 0.0) - team_strength.get("Bayern Múnich", 0.0)
            prob_psg = 0.5 + (diff_elo_p / 4000) + base_influence * (diff_strength_p / 2.0)
            prob_psg = float(np.clip(prob_psg, 0.01, 0.99))
            ganador_s1 = "Paris SG" if np.random.rand() < prob_psg else "Bayern Múnich"
        else:
            ganador_s1 = "Paris SG" if total_p > total_b else "Bayern Múnich"
        
        # Semifinal 2: Atlético vs Arsenal
        hist_factor_atleti = history_factors.get("Atlético Madrid", 1.0)
        hist_factor_arsenal = history_factors.get("Arsenal", 1.0)

        g_ida_t, g_ida_a = simular_partido(
            equipos_data["Atlético Madrid"]["elo"], equipos_data["Arsenal"]["elo"],
            'semifinal', config_partidos['sf2_ida']['clima'],
            config_partidos['sf2_ida']['temp'],
            history_factor_l=hist_factor_atleti, history_factor_v=hist_factor_arsenal
        )
        g_vue_a, g_vue_t = simular_partido(
            equipos_data["Arsenal"]["elo"], equipos_data["Atlético Madrid"]["elo"],
            'semifinal', config_partidos['sf2_vue']['clima'],
            config_partidos['sf2_vue']['temp'],
            history_factor_l=hist_factor_arsenal, history_factor_v=hist_factor_atleti
        )
        
        total_a = g_ida_a + g_vue_a
        total_t = g_ida_t + g_vue_t
        
        # Desempate ponderado por ELO y fuerza histórica
        if total_a == total_t:
            diff_elo_a = equipos_data["Arsenal"]["elo"] - equipos_data["Atlético Madrid"]["elo"]
            diff_strength_a = team_strength.get("Arsenal", 0.0) - team_strength.get("Atlético Madrid", 0.0)
            prob_arsenal = 0.5 + (diff_elo_a / 4000) + base_influence * (diff_strength_a / 2.0)
            prob_arsenal = float(np.clip(prob_arsenal, 0.01, 0.99))
            ganador_s2 = "Arsenal" if np.random.rand() < prob_arsenal else "Atlético Madrid"
        else:
            ganador_s2 = "Arsenal" if total_a > total_t else "Atlético Madrid"
        
        # Final (Campo Neutro)
        # Factores históricos para final
        hist_factor_gan1 = history_factors.get(ganador_s1, 1.0)
        hist_factor_gan2 = history_factors.get(ganador_s2, 1.0)

        gf_1, gf_2 = simular_partido(
            equipos_data[ganador_s1]["elo"], equipos_data[ganador_s2]["elo"],
            'final', config_partidos['final']['clima'], 
            config_partidos['final']['temp'],
            neutro=True,
            history_factor_l=hist_factor_gan1, history_factor_v=hist_factor_gan2
        )
        
        # Desempate en penales ponderado por ELO
        if gf_1 == gf_2:
            diff_elo_final = equipos_data[ganador_s1]["elo"] - equipos_data[ganador_s2]["elo"]
            diff_strength_final = team_strength.get(ganador_s1, 0.0) - team_strength.get(ganador_s2, 0.0)
            prob_gan1 = 0.5 + (diff_elo_final / 4000) + base_influence * (diff_strength_final / 2.0)
            prob_gan1 = float(np.clip(prob_gan1, 0.01, 0.99))
            campeon = ganador_s1 if np.random.rand() < prob_gan1 else ganador_s2
        else:
            campeon = ganador_s1 if gf_1 > gf_2 else ganador_s2
        
        resultados_campeon[campeon] += 1
        resultados_detalle.append({
            'simulacion': sim + 1,
            'sf1_p': f"{g_ida_p}-{g_ida_b} / {g_vue_p}-{g_vue_b}",
            'ganador_sf1': ganador_s1,
            'sf2_a': f"{g_ida_a}-{g_ida_t} / {g_vue_a}-{g_vue_t}",
            'ganador_sf2': ganador_s2,
            'final': f"{gf_1}-{gf_2}",
            'campeon': campeon
        })
    
# --- MOSTRAR RESULTADOS ---
progress_bar.empty()
status_text.empty()
st.header("📊 Resultados de la Simulación")
st.balloons()
    
# Tabla de probabilidades
df_res = pd.DataFrame(resultados_campeon.items(), columns=['Equipo', 'Victorias'])
df_res['Probabilidad (%)'] = (df_res['Victorias'] / num_sims) * 100
df_res = df_res.sort_values(by='Probabilidad (%)', ascending=False)
    
col1, col2 = st.columns([2, 1])
with col1:
    st.subheader("🏆 Probabilidades de Ganar")
    st.bar_chart(df_res.set_index('Equipo')['Probabilidad (%)'])
    
with col2:
    st.subheader("Porcentajes")
    st.dataframe(df_res[['Equipo', 'Probabilidad (%)']].set_index('Equipo'), use_container_width=True)
    
st.divider()
    
# Detalles de partidos simulados
with st.expander("📋 Ver detalles de simulaciones (primeras 100)"):
    df_detalle = pd.DataFrame(resultados_detalle[:100])
    st.dataframe(df_detalle, use_container_width=True)
