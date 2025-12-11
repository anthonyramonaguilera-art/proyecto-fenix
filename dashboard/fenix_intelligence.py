"""
🔥 PROYECTO FÉNIX V2 - INTELLIGENCE DASHBOARD
Dashboard Cinematográfico con Efectos Visuales
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from pathlib import Path
from datetime import datetime
import base64

# ===== CONFIGURACIÓN GLOBAL =====
st.set_page_config(
    page_title="FÉNIX V2 // INTEL",
    layout="wide",
    page_icon="💀",
    initial_sidebar_state="collapsed"
)

# ===== CSS CINEMAT OGRÁFICO =====
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');
    
    /* FONDO Y TEMA GENERAL */
    .stApp {
        background-color: #000000;
        background-image: 
            radial-gradient(circle at 20% 50%, rgba(0, 255, 65, 0.05) 0%, transparent 50%),
            radial-gradient(circle at 80% 80%, rgba(255, 0, 0, 0.05) 0%, transparent 50%);
        font-family: 'Share Tech Mono', monospace;
        color: #00ff41;
    }
    
    /* HEADER */
    h1 {
        color: #00ff41 !important;
        text-transform: uppercase;
        text-shadow: 0 0 20px rgba(0,255,65,0.8), 0 0 30px rgba(0,255,65,0.5);
        font-size: 3em !important;
        letter-spacing: 3px;
        animation: glow 2s ease-in-out infinite alternate;
    }
    
    @keyframes glow {
        from { text-shadow: 0 0 10px rgba(0,255,65,0.5); }
        to { text-shadow: 0 0 20px rgba(0,255,65,1), 0 0 30px rgba(0,255,65,0.8); }
    }
    
    h2, h3 {
        color: #00ff41 !important;
        text-transform: uppercase;
        text-shadow: 0 0 10px rgba(0,255,65,0.5);
    }
    
    /* TABS PERSONALIZADOS */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
        background-color: rgba(0,20,0,0.5);
        padding: 10px;
        border-radius: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 60px;
        background-color: #001100;
        border: 1px solid #003300;
        border-radius: 5px;
        color: #00ff41;
        font-size: 1.1rem;
        padding: 10px 20px;
        transition: all 0.3s;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #003300;
        border-color: #00ff41;
        box-shadow: 0 0 15px rgba(0,255,65,0.5);
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #004400 !important;
        border: 2px solid #00ff41 !important;
        box-shadow: 0 0 20px rgba(0,255,65,0.7);
    }
    
    /* MÉTRICAS */
    .metric-container {
        background: linear-gradient(135deg, rgba(0,20,0,0.8) 0%, rgba(0,40,0,0.6) 100%);
        border: 2px solid #003300;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        transition: all 0.3s;
        position: relative;
        overflow: hidden;
    }
    
    .metric-container:hover {
        border-color: #00ff41;
        box-shadow: 0 0 25px rgba(0,255,65,0.6);
        transform: translateY(-5px);
    }
    
    .metric-value {
        font-size: 3em;
        font-weight: bold;
        color: #ffffff;
        text-shadow: 0 0 15px #fff, 0 0 25px #00ff41;
        margin: 10px 0;
    }
    
    .metric-label {
        font-size: 0.9em;
        color: #00ff41;
        letter-spacing: 2px;
        text-transform: uppercase;
    }
    
    /* ALERTA NUCLEAR */
    .nuclear-alert {
        background: radial-gradient(circle, rgba(255,0,0,0.3) 0%, rgba(0,0,0,0.8) 70%);
        border: 3px solid #ff0000;
        border-radius: 15px;
        padding: 25px;
        animation: nuclear-pulse 1.5s ease-in-out infinite;
        position: relative;
    }
    
    @keyframes nuclear-pulse {
        0%, 100% {
            box-shadow: 0 0 20px rgba(255,0,0,0.5), inset 0 0 20px rgba(255,0,0,0.2);
            border-color: #ff0000;
        }
        50% {
            box-shadow: 0 0 40px rgba(255,0,0,0.8), inset 0 0 30px rgba(255,0,0,0.4);
            border-color: #ff6666;
        }
    }
    
    /* CALAVERA */
    .skull-icon {
        font-size: 5em;
        animation: skull-shake 0.5s ease-in-out infinite;
        display: inline-block;
    }
    
    @keyframes skull-shake {
        0%, 100% { transform: rotate(-5deg); }
        50% { transform: rotate(5deg); }
    }
    
    /* SIRENA */
    .siren {
        width: 100%;
        height: 10px;
        animation: siren-flash 0.5s ease-in-out infinite;
        border-radius: 5px;
        margin: 10px 0;
    }
    
    @keyframes siren-flash {
        0%, 100% { background-color: #ff0000; box-shadow: 0 0 20px #ff0000; }
        50% { background-color: #000000; box-shadow: none; }
    }
    
    /* CARDS */
    .hacker-card {
        background: rgba(0,30,0,0.6);
        border: 1px solid #004400;
        border-left: 4px solid #00ff41;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
        transition: all 0.3s;
    }
    
    .hacker-card:hover {
        background: rgba(0,50,0,0.8);
        border-left-width: 6px;
        box-shadow: 0 0 15px rgba(0,255,65,0.3);
    }
    
    /* DATAFRAME */
    .stDataFrame {
        border: 1px solid #003300;
    }
    
    /* BOTONES */
    .stButton>button {
        background-color: #003300;
        color: #00ff41;
        border: 2px solid #00ff41;
        border-radius: 5px;
        padding: 10px 25px;
        font-family: 'Share Tech Mono', monospace;
        font-weight: bold;
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        background-color: #00ff41;
        color: #000000;
        box-shadow: 0 0 20px rgba(0,255,65,0.8);
    }
    
    /* GLITCH EFFECT */
    .glitch {
        position: relative;
        animation: glitch 2s infinite;
    }
    
    @keyframes glitch {
        0%, 90%, 100% { transform: translate(0); }
        92% { transform: translate(-2px, 2px); }
        94% { transform: translate(2px, -2px); }
        96% { transform: translate(-2px, -2px); }
    }
    
    /* SCROLLBAR */
    ::-webkit-scrollbar {
        width: 10px;
        background-color: #000;
    }
    
    ::-webkit-scrollbar-thumb {
        background-color: #00ff41;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background-color: #00cc33;
    }
</style>
""", unsafe_allow_html=True)

# ===== FUNCIONES DE CARGA =====
@st.cache_data
def load_data():
    """Carga datos procesados"""
    try:
        processed_file = Path("data/processed/processed_emails.json")
        with open(processed_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return pd.DataFrame(data)
    except: return pd.DataFrame()

@st.cache_data  
def load_report():
    """Carga reporte de análisis"""
    try:
        report_files = list(Path("data/reports").glob("fenix_report_*.json"))
        if report_files:
            latest = max(report_files, key=lambda x: x.stat().st_mtime)
            with open(latest, 'r', encoding='utf-8') as f:
                return json.load(f)
    except:
        pass
    return {}

# ===== CARGAR DATOS =====
df = load_data()
report = load_report()

if df.empty:
    st.markdown("""
    <div class="nuclear-alert">
        <div class="skull-icon">💀</div>
        <h2 style="color:#ff0000">⚠️ BASE DE DATOS NO ENCONTRADA</h2>
        <p style="color:#ff6666">Ejecuta primero: <code>./run_fenix.sh</code></p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ===== HEADER PRINCIPAL =====
st.markdown("""
<div style="text-align: center; padding: 20px 0;">
    <h1 class="glitch">💀 PROYECTO FÉNIX V2 💀</h1>
    <p style="font-size: 1.3em; color: #ff0000; letter-spacing: 3px;">
        >> GLOBAL INTELLIGENCE SURVEILLANCE <<
    </p>
    <p style="color: #00ff41; font-size: 1.1em;">
        SISTEMA DE DETECCIÓN DE FILTRACIÓN MASIVA // LATAM
    </p>
</div>
<div class="siren"></div>
""", unsafe_allow_html=True)

# Generar timestamp
st.markdown(f"""
<div style="text-align: center; color: #666; font-size: 0.9em; margin-bottom: 20px;">
    ÚLTIMA ACTUALIZACIÓN: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC-4
</div>
""", unsafe_allow_html=True)

# ===== PESTAÑAS PRINCIPALES =====
tabs = st.tabs([
    "🎯 COMMAND CENTER",
    "☢️ NUCLEAR ZONE",
    "🏆 HALL OF SHAME",
    "🕵️ FORENSIC INSPECTOR",
    "📊 DEEP ANALYTICS",
    "💀 ATTACK VECTORS"
])

# ====================
# TAB 1: COMMAND CENTER
# ====================
with tabs[0]:
    st.markdown("## 📡 CENTRO DE COMANDO")
    
    # KPIs principales
    col1, col2, col3, col4 = st.columns(4)
    
    total_emails = len(df)
    nuclear_count = len(df[df['risk_score'] >= 800]) if 'risk_score' in df.columns else 0
    countries_count = df['country'].nunique() if 'country' in df.columns else 0
    avg_risk = df['risk_score'].mean() if 'risk_score' in df.columns else 0
    
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">CORREOS INTERCEPTADOS</div>
            <div class="metric-value">{total_emails:,}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-container" style="border-color: #ff0000;">
            <div class="metric-label">CASOS NUCLEARES</div>
            <div class="metric-value" style="color: #ff0000;">{nuclear_count:,}</div>
            <div style="font-size: 0.8em; color: #ff6666;">ALERTA CRÍTICA</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">PAÍSES AFECTADOS</div>
            <div class="metric-value">{countries_count}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-container" style="border-color: #ff9900;">
            <div class="metric-label">RIESGO PROMEDIO</div>
            <div class="metric-value" style="color: #ff9900;">{avg_risk:.0f}</div>
            <div style="font-size: 0.8em; color: #ffcc66;">/ 1000</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Mapa y distribución
    col_map, col_dist = st.columns([2, 1])
    
    with col_map:
        st.markdown("### 🌐 MAPA DE IMPACTO GLOBAL")
        if 'country' in df.columns:
            country_data = df['country'].value_counts().reset_index()
            country_data.columns = ['País', 'Casos']
            
            fig_map = px.choropleth(
                country_data,
                locations='País',
                locationmode='country names',
                color='Casos',
                color_continuous_scale='Reds',
                template='plotly_dark',
                labels={'Casos': 'Correos Filtrados'}
            )
            fig_map.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                geo=dict(
                    bgcolor='rgba(0,20,0,0.3)',
                    showframe=False,
                    showcountries=True,
                    projection_type='natural earth'
                ),
                height=400
            )
            st.plotly_chart(fig_map, use_container_width=True)
    
    with col_dist:
        st.markdown("### 🎯 DISTRIBUCIÓN DE RIESGO")
        if 'risk_level' in df.columns:
            risk_counts = df['risk_level'].value_counts()
            
            colors_map = {
                'CRÍTICO': '#ff0000',
                'ALTO': '#ff4400',
                'MEDIO': '#ff9900',
                'BAJO': '#ffcc00',
                'INSIGNIFICANTE': '#00cc00'
            }
            
            fig_pie = go.Figure(data=[go.Pie(
                labels=risk_counts.index,
                values=risk_counts.values,
                hole=0.5,
                marker=dict(colors=[colors_map.get(l, '#666') for l in risk_counts.index]),
                textinfo='percent+label',
                textfont=dict(color='white', size=12)
            )])
            
            fig_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                showlegend=False,
                height=400,
                margin=dict(t=0, b=0, l=0, r=0)
            )
            st.plotly_chart(fig_pie, use_container_width=True)

# ====================
# TAB 2: NUCLEAR ZONE
# ====================
with tabs[1]:
    st.markdown("## ☢️ ZONA NUCLEAR - CASOS CRÍTICOS")
    
    if 'risk_score' in df.columns:
        nuclear_df = df[df['risk_score'] >= 800].sort_values('risk_score', ascending=False)
        
        if len(nuclear_df) > 0:
            # Alerta máxima
            st.markdown(f"""
            <div class="nuclear-alert">
                <div class="siren"></div>
                <div style="text-align: center;">
                    <div class="skull-icon">💀</div>
                    <h2 style="color: #ff0000; margin: 20px 0;">
                        {len(nuclear_df):,} CASOS DE MÁXIMA GRAVEDAD DETECTADOS
                    </h2>
                    <p style="color: #ff6666; font-size: 1.2em;">
                        RIESGO DE ROBO DE IDENTIDAD // FRAUDE FINANCIERO // SECUESTRO VIRTUAL
                    </p>
                </div>
                <div class="siren"></div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("### 🔥 TOP 20 CASOS MÁS CRÍTICOS")
            
            for idx, row in nuclear_df.head(20).iterrows():
                risk_score = row.get('risk_score', 0)
                subject = row.get('subject', 'Sin asunto')[:80]
                sender = row.get('from', 'Desconocido')[:60]
                country = row.get('country', '??')
                findings = row.get('findings_categories', [])
                
                st.markdown(f"""
                <div class="hacker-card" style="border-left-color: #ff0000;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <span style="color: #ff0000;font-size: 1.5em; font-weight: bold;">
                                💀 {risk_score}/1000
                            </span>
                            <span style="color: #666; margin-left: 20px;">
                                🌎 {country}
                            </span>
                        </div>
                        <div style="color: #ff6666; font-size: 0.9em;">
                            {', '.join(findings[:3]) if findings else 'N/A'}
                        </div>
                    </div>
                    <div style="margin-top: 10px;">
                        <div style="color: #00ff41;">📧 {sender}</div>
                        <div style="color: #0088ff;">📝 {subject}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("✅ No hay casos nucleares detectados")
    else:
        st.warning("⚠️ Datos de riesgo no disponibles")

# ====================
# TAB 3: HALL OF SHAME
# ====================
with tabs[2]:
    st.markdown("## 🏆 SALÓN DE LA VERGÜENZA")
    st.markdown("### Ranking de Negligencia Digital por Entidad")
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("#### 🏛️ TOP 15 INSTITUCIONES")
        if 'sender_domain' in df.columns:
            top_domains = df['sender_domain'].value_counts().head(15)
            
            fig_bar = px.bar(
                x=top_domains.values,
                y=top_domains.index,
                orientation='h',
                template='plotly_dark',
                color=top_domains.values,
                color_continuous_scale='Reds',
                labels={'x': 'Correos Filtrados', 'y': 'Dominio'}
            )
            
            fig_bar.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,20,0,0.3)',
                yaxis={'categoryorder': 'total ascending'},
                height=500,
                showlegend=False
            )
            
            st.plotly_chart(fig_bar, use_container_width=True)
    
    with col_right:
        st.markdown("#### 🌎 TOP PAÍSES AFECTADOS")
        if 'country' in df.columns:
            country_counts = df['country'].value_counts().head(10)
            
            fig_country = px.bar(
                x=country_counts.values,
                y=country_counts.index,
                orientation='h',
                template='plotly_dark',
                color=country_counts.values,
                color_continuous_scale='Oranges'
            )
            
            fig_country.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,20,0,0.3)',
                yaxis={'categoryorder': 'total ascending'},
                height=500,
                showlegend=False
            )
            
            st.plotly_chart(fig_country, use_container_width=True)

# ====================
# TAB 4: FORENSIC INSPECTOR
# ====================
with tabs[3]:
    st.markdown("## 🕵️ INSPECTOR FORENSE")
    
    # Filtros
    col_f1, col_f2, col_f3 = st.columns(3)
    
    with col_f1:
        min_risk = st.slider("Riesgo Mínimo", 0, 1000, 500)
    
    with col_f2:
        if 'country' in df.columns:
            country_filter = st.selectbox(
                "País",
                ['Todos'] + sorted(df['country'].unique().tolist())
            )
        else:
            country_filter = 'Todos'
    
    with col_f3:
        if 'has_pdf' in df.columns:
            pdf_filter = st.selectbox(
               "Tipo", 
                ['Todos', 'Solo con PDF', 'Solo Email']
            )
        else:
            pdf_filter = 'Todos'
    
    # Aplicar filtros
    filtered_df = df.copy()
    
    if 'risk_score' in df.columns:
        filtered_df = filtered_df[filtered_df['risk_score'] >= min_risk]
    
    if country_filter != 'Todos' and 'country' in df.columns:
        filtered_df = filtered_df[filtered_df['country'] == country_filter]
    
    if pdf_filter == 'Solo con PDF' and 'has_pdf' in df.columns:
        filtered_df = filtered_df[filtered_df['has_pdf'] == True]
    elif pdf_filter == 'Solo Email' and 'has_pdf' in df.columns:
        filtered_df = filtered_df[filtered_df['has_pdf'] == False]
    
    st.markdown(f"**Resultados filtrados:** {len(filtered_df):,} correos")
    
    if len(filtered_df) > 0:
        # Selector
        filtered_df['display'] = filtered_df.apply(
            lambda x: f"[{x.get('risk_score', 0)}/1000] {x.get('country', '??')} - {x.get('subject', 'Sin asunto')[:50]}",
            axis=1
        )
        
        selected = st.selectbox(
            "Seleccionar archivo para inspección:",
            filtered_df['display'].tolist()
        )
        
        if selected:
            item = filtered_df[filtered_df['display'] == selected].iloc[0]
            
            # Mostrar detalles
            col_det1, col_det2 = st.columns([1, 2])
            
            with col_det1:
                risk_color = '#ff0000' if item.get('risk_score', 0) >= 800 else '#ff9900' if item.get('risk_score', 0) >= 600 else '#00ff41'
                
                st.markdown(f"""
                <div class="hacker-card">
                    <h3 style="color: {risk_color};">{item.get('risk_score', 0)}/1000</h3>
                    <div style="font-size: 0.9em; color: #00ff41; margin-top: 10px;">
                        <p>🗓️ <strong>Fecha:</strong> {str(item.get('date', 'N/A'))[:10]}</p>
                        <p>🌎 <strong>País:</strong> {item.get('country', 'Desconocido')}</p>
                        <p>📊 <strong>Nivel:</strong> {item.get('risk_level', 'N/A')}</p>
                        <p>📎 <strong>PDF:</strong> {'SÍ' if item.get('has_pdf') else 'NO'}</p>
                        <p>🔍 <strong>Hallazgos:</strong> {item.get('total_findings_count', 0)}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_det2:
                st.markdown(f"""
                <div class="hacker-card">
                    <p style="color: #0088ff;"><strong>REMITENTE:</strong></p>
                    <p style="color: #00ff41; margin-left: 20px;">{item.get('from', 'Desconocido')}</p>
                    
                    <p style="color: #0088ff; margin-top: 15px;"><strong>ASUNTO:</strong></p>
                    <p style="color: #00ff41; margin-left: 20px;">{item.get('subject', 'Sin asunto')}</p>
                    
                    <p style="color: #0088ff; margin-top: 15px;"><strong>CONTENIDO (PREVIEW):</strong></p>
                    <div style="background: #000; padding: 10px; border-left: 3px solid #00ff41; color: #0088ff; font-size: 0.9em; max-height: 200px; overflow-y: auto;">
                        {item.get('text_preview', 'No disponible')[:500]}...
                    </div>
                    
                    <p style="color: #0088ff; margin-top: 15px;"><strong>CATEGORÍAS DETECTADAS:</strong></p>
                    <div style="margin-left: 20px;">
                        {', '.join(item.get('findings_categories', [])) if item.get('findings_categories') else 'Ninguna'}
                    </div>
                </div>
                """, unsafe_allow_html=True)

# ====================
# TAB 5: DEEP ANALYTICS
# ====================
with tabs[4]:
    st.markdown("## 📊 ANÁLISIS PROFUNDO")
    
    if 'date' in df.columns:
        st.markdown("### 📅 EVOLUCIÓN TEMPORAL")
        
        df_temp = df.copy()
        df_temp['date_parsed'] = pd.to_datetime(df_temp['date'], errors='coerce')
        df_temp = df_temp[df_temp['date_parsed'].notna()]
        
        if len(df_temp) > 0:
            df_temp['year_month'] = df_temp['date_parsed'].dt.to_period('M').astype(str)
            timeline = df_temp.groupby('year_month').size().reset_index(name='count')
            
            fig_timeline = px.line(
                timeline,
                x='year_month',
                y='count',
                template='plotly_dark',
                markers=True,
                labels={'year_month': 'Mes', 'count': 'Correos'}
            )
            
            fig_timeline.update_traces(
                line_color='#00ff41',
                line_width=3,
                marker_size=8
            )
            
            fig_timeline.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,20,0,0.3)',
                height=400
            )
            
            st.plotly_chart(fig_timeline, use_container_width=True)
    
    # Heatmap de categorías
    st.markdown("### 🔥 HEATMAP DE HALLAZGOS")
    if 'findings_categories' in df.columns:
        all_cats = []
        for cats in df['findings_categories']:
            if isinstance(cats, list):
                all_cats.extend(cats)
        
        if all_cats:
            from collections import Counter
            cat_counts = Counter(all_cats)
            
            fig_heat = px.bar(
                x=list(cat_counts.values()),
                y=list(cat_counts.keys()),
                orientation='h',
                template='plotly_dark',
                color=list(cat_counts.values()),
                color_continuous_scale='Reds'
            )
            
            fig_heat.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,20,0,0.3)',
                yaxis={'categoryorder': 'total ascending'},
                height=500,
                showlegend=False,
                xaxis_title="Total Hallazgos",
                yaxis_title="Categoría"
            )
            
            st.plotly_chart(fig_heat, use_container_width=True)

# ====================
# TAB 6: ATTACK VECTORS  
# ====================
with tabs[5]:
    st.markdown("## 💀 VECTORES DE ATAQUE IDENTIFICADOS")
    
    attack_scenarios = report.get('attack_scenarios', [])  
    
    if attack_scenarios:
        st.markdown(f"""
        <div class="nuclear-alert">
            <h3 style="color: #ff0000; text-align: center;">
                ⚠️ {len(attack_scenarios)} ESCENARIOS DE ATAQUE DETECTADOS ⚠️
            </h3>
        </div>
        """, unsafe_allow_html=True)
        
        for scenario in attack_scenarios[:10]:
            scenarios_list = scenario.get('scenarios', [])
            
            st.markdown(f"""
            <div class="hacker-card" style="border-left-color: #ff0000; border-left-width: 5px;">
                <div style="font-size: 1em; color: #ff0000; font-weight: bold;">
                    💀 RIESGO: {scenario.get('risk_score', 0)}/1000
                </div>
                <div style="margin-top: 10px;">
                    <p><strong style="color: #0088ff;">ORIGEN:</strong> 
                       <span style="color: #00ff41;">{scenario.get('country', 'Desconocido')}</span></p>
                    <p><strong style="color: #0088ff;">ASUNTO:</strong> 
                       <span style="color: #00ff41;">{scenario.get('subject', 'N/A')[:70]}...</span></p>
                </div>
                <div style="margin-top: 15px; padding: 10px; background: rgba(255,0,0,0.1); border-left: 3px solid #ff0000;">
                    <strong style="color: #ff6666;">⚠️ ESCENARIOS DE ATAQUE:</strong>
                    <ul style="margin-top: 10px; color: #ffcccc;">
            """, unsafe_allow_html=True)
            
            for s in scenarios_list[:3]:
                st.markdown(f"""
                        <li><strong>{s.get('name', 'N/A')}</strong>: {s.get('description', 'N/A')[:100]}...</li>
                """, unsafe_allow_html=True)
            
            st.markdown("</ul></div></div>", unsafe_allow_html=True)
    else:
        st.info("No hay escenarios de ataque registrados en el reporte")

# ====================
# FOOTER
# ====================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #00444; padding: 20px 0;">
    <p style="font-size: 0.9em;">
        🔥 PROYECTO FÉNIX V2 - SISTEMA DE INTELIGENCIA FORENSE 🔥
    </p>
    <p style="font-size: 0.8em; color: #004400;">
        ⚠️ CLASIFICADO - MANEJAR CON PRECAUCIÓN ⚠️
    </p>
</div>
""", unsafe_allow_html=True)
