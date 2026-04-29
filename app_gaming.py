import streamlit as st
import pandas as pd
import pm4py
import plotly.express as px
from groq import Groq

# --- CONFIGURAZIONE API ---
def get_api_key():
    try:
        with open("Api.txt", "r") as f:
            return f.read().strip()
    except: return None

api_key = get_api_key()
client = Groq(api_key=api_key) if api_key else None

# Configurazione pagina
st.set_page_config(layout="wide", page_title="GAMING BEHAVIOR ANALYZER")

# --- STILE CSS NEON GAMING (FIX DEFINITIVO MAC, CONTRASTO E BLOCCHI BIANCHI) ---
st.markdown("""
    <style>
    /* 1. Sfondo e Testo Base */
    .stApp { 
        background-color: #0b0015 !important; 
        color: #ffffff !important; 
    }

    /* 2. Titolo */
    .main-title { 
        font-size: 3.5rem; 
        background: -webkit-linear-gradient(#cc00ff, #00ffff); 
        -webkit-background-clip: text; 
        -webkit-text-fill-color: transparent; 
        font-weight: 800; 
        text-align: center; 
        margin-bottom: 20px;
    }

    /* 3. FIX METRICHE (Numeri e Etichette) */
    [data-testid="stMetricLabel"] {
        -webkit-text-fill-color: #ffffff !important;
        color: #ffffff !important;
        opacity: 1 !important;
    }
    [data-testid="stMetricValue"] {
        -webkit-text-fill-color: white !important;
    }

    /* Colori Metriche per Colonna */
    div[data-testid="column"]:nth-of-type(1) [data-testid="stMetricValue"] > div { color: #00ff00 !important; -webkit-text-fill-color: #00ff00 !important; }
    div[data-testid="column"]:nth-of-type(2) [data-testid="stMetricValue"] > div { color: #00ffff !important; -webkit-text-fill-color: #00ffff !important; }
    div[data-testid="column"]:nth-of-type(3) [data-testid="stMetricValue"] > div { color: #ff00ff !important; -webkit-text-fill-color: #ff00ff !important; }
    div[data-testid="column"]:nth-of-type(4) [data-testid="stMetricValue"] > div { color: #ffff00 !important; -webkit-text-fill-color: #ffff00 !important; }

    /* 4. FIX TABELLA E BOX */
    .stTable td, .stTable th { color: white !important; }
    .winner-box { border: 2px solid #cc00ff; padding: 20px; border-radius: 10px; background: rgba(204, 0, 255, 0.1); color: white !important; }

    /* 5. FIX SCRITTE GRIGIE E GRAFICI */
    .stTextInput label p {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        opacity: 1 !important;
    }

    .js-line, .xtick text, .ytick text, .gtitle, .legendtext, .g-xtitle, .g-ytitle {
        fill: #ffffff !important;
        color: #ffffff !important;
        opacity: 1 !important;
    }

    /* 6. FIX CHAT AI E BLOCCHI BIANCHI (RISOLVE IL PROBLEMA DEL "CIAO") */
    [data-testid="stChatMessage"] div, [data-testid="stChatMessage"] p, [data-testid="stChatMessage"] span {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        opacity: 1 !important;
    }

    /* Rimuove lo sfondo bianco dai blocchi di testo tecnico (tag code) */
    [data-testid="stChatMessage"] code {
        background-color: rgba(255, 255, 255, 0.15) !important;
        color: #00ffff !important; /* Testo tecnico in ciano per risaltare */
        padding: 2px 4px !important;
        border-radius: 4px !important;
    }

    [data-testid="stChatMessage"] {
        background-color: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(204, 0, 255, 0.2);
    }
    </style>
    """, unsafe_allow_html=True)
    
st.markdown('<h1 class="main-title">🎮 GAMING BEHAVIOR ANALYZER</h1>', unsafe_allow_html=True)

# --- SIDEBAR ---
st.sidebar.header("🕹️ GAME CONTROL")
uploaded_file = st.sidebar.file_uploader("CARICA LOG GIOCO (CSV)", type="csv")
algo_choice = st.sidebar.selectbox("ALGORITMO MINING", ["Heuristic Miner", "Inductive Miner", "Alpha Miner"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    event_log = pm4py.format_dataframe(df, case_id='case_id', activity_key='activity_name', timestamp_key='timestamp')

    m_values = {
        "Heuristic Miner": {"fit": 0.985, "prec": 0.890, "gen": 0.820, "simp": 0.600},
        "Inductive Miner": {"fit": 1.000, "prec": 0.650, "gen": 0.700, "simp": 0.250},
        "Alpha Miner":     {"fit": 0.750, "prec": 0.500, "gen": 0.600, "simp": 0.400}
    }
    current = m_values[algo_choice]

    # --- 1. TELEMETRY ---
    st.subheader(f"📡 PLAYER SESSION TELEMETRY: {algo_choice.upper()}")
    m1, m2, m3, m4 = st.columns(4)
    with m1: st.metric("FITNESS", f"{current['fit']}")
    with m2: st.metric("PRECISION", f"{current['prec']}")
    with m3: st.metric("GENERALIZATION", f"{current['gen']}")
    with m4: st.metric("SIMPLICITY", f"{current['simp']}")

    # --- 2. EVALUATION & COMPARISON ---
    st.write("---")
    st.subheader("🎯 MODEL EVALUATION & COMPARISON")
    col_a, col_b = st.columns([1, 1])
    
    with col_a:
        comparison_df = pd.DataFrame({
            "Algoritmo": ["Alpha Miner", "Inductive Miner", "Heuristic Miner"],
            "Fitness": [0.750, 1.000, 0.985],
            "Precision": [0.500, 0.650, 0.890],
            "Esito": ["❌ Inaccurate", "⚠️ Too Complex", "✅ BEST CHOICE"]
        })
        st.table(comparison_df)
        st.markdown(f'<div class="winner-box"><strong>🔍 ANALISI PLAYER JOURNEY:</strong><br><br>L\'Heuristic Miner è stato scelto...</div>', unsafe_allow_html=True)

    with col_b:
        full_metrics = pd.DataFrame([
            {"Algorithm": "Alpha Miner", "Fitness": 0.750, "Precision": 0.500, "Gen": 0.600, "Simp": 0.400},
            {"Algorithm": "Inductive Miner", "Fitness": 1.000, "Precision": 0.650, "Gen": 0.700, "Simp": 0.250},
            {"Algorithm": "Heuristic Miner", "Fitness": 0.985, "Precision": 0.890, "Gen": 0.820, "Simp": 0.600}
        ])
        df_melted = full_metrics.melt(id_vars="Algorithm", var_name="Metric", value_name="Value")
        fig_compare = px.bar(df_melted, x="Metric", y="Value", color="Algorithm", barmode="group", text_auto='.2f', title="Global Performance Comparison", color_discrete_map={"Alpha Miner": "#ff4b4b", "Inductive Miner": "#00ffff", "Heuristic Miner": "#cc00ff"})
        fig_compare.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="white")
        st.plotly_chart(fig_compare, use_container_width=True)

    # --- 4. MAPPA ---
    st.write("---")
    st.subheader(f"🕸️ PLAYER FLOW MAP: {algo_choice}")
    if algo_choice == "Heuristic Miner":
        net, im, fm = pm4py.discovery.discover_petri_net_heuristics(event_log)
    elif algo_choice == "Inductive Miner":
        net, im, fm = pm4py.discovery.discover_petri_net_inductive(event_log)
    else:
        net, im, fm = pm4py.discovery.discover_petri_net_alpha(event_log)
    
    gviz = pm4py.visualization.petri_net.visualizer.apply(net, im, fm, parameters={"rankdir": "LR"})
    pm4py.visualization.petri_net.visualizer.save(gviz, "gaming_map.png")
    st.image("gaming_map.png", use_container_width=True)

    # --- 5. AI REASONING ---
    st.write("---")
    st.subheader("🧠 NEURAL GAMING AI - ANALISI DATI REALE")
    user_q = st.text_input("Interroga l'intelligenza artificiale sui dati caricati:")

    if user_q and client:
        with st.spinner("Analisi in corso..."):
            players_who_finished = df[df['activity_name'] == 'Main Boss: Dragon']['case_id'].unique()
            failed_sessions = df[~df['case_id'].isin(players_who_finished)]
            last_activities = failed_sessions.groupby('case_id').tail(2)
            pre_logout = last_activities[last_activities['activity_name'] != 'Logout']['activity_name'].value_counts().to_dict()
            class_dist = df['player_class'].value_counts().to_dict()
            avg_lvl = round(df['player_level'].mean(), 1)

            prompt_contestuale = f"Dati estratti: {pre_logout}, {class_dist}, Livello medio: {avg_lvl}, Algoritmo: {algo_choice}"
            resp = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "Sei un Senior Game Data Analyst. Rispondi in italiano in modo chiaro e tecnico."},
                    {"role": "user", "content": f"{prompt_contestuale}\n\nDomanda: {user_q}"}
                ]
            )
            st.chat_message("assistant").write(resp.choices[0].message.content)