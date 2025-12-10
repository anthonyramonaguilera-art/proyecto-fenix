"""
GENERADOR DE DASHBOARD - Crea visualizaciones impactantes para el video
Proyecto Fénix - Análisis Forense de Correos Masivo
"""
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import json
from pathlib import Path
import logging
from datetime import datetime
import base64
from io import BytesIO

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from config.settings import GRAPHS_DIR, MAPS_DIR, ASSETS_DIR, DashboardConfig

logger = logging.getLogger(__name__)


class DashboardGenerator:
    """Genera visualizaciones cinematográficas para presentación"""
    
    def __init__(self, theme: str = 'dark'):
        self.theme = theme
        self.setup_theme()
        
        # Asegurar directorios existen
        GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
        MAPS_DIR.mkdir(parents=True, exist_ok=True)
    
    def setup_theme(self):
        """Configura tema visual para gráficos"""
        if self.theme == 'dark':
            self.bg_color = '#0a0a0a'
            self.plot_bgcolor = '#1a1a1a'
            self.paper_bgcolor = '#0a0a0a'
            self.font_color = '#ffffff'
            self.grid_color = '#333333'
            self.primary_color = '#00ff41'  # Verde matrix
            self.secondary_color = '#ff0000'  # Rojo alerta
            self.warning_color = '#ff9900'   # Naranja
            self.info_color = '#0088ff'      # Azul
            self.accent_colors = ['#00ff41', '#ff0000', '#ff9900', '#0088ff', '#ff00ff', '#00ffff']
        else:
            self.bg_color = '#ffffff'
            self.plot_bgcolor = '#f5f5f5'
            self.paper_bgcolor = '#ffffff'
            self.font_color = '#000000'
            self.grid_color = '#cccccc'
            self.primary_color = '#1f77b4'
            self.secondary_color = '#ff7f0e'
            self.warning_color = '#d62728'
            self.info_color = '#2ca02c'
            self.accent_colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
    
    def create_risk_distribution_chart(self, stats: Dict) -> go.Figure:
        """Crea gráfico de distribución de riesgo (donut chart)"""
        risk_dist = stats.get('risk_distribution', {})
        
        if not risk_dist:
            return self._create_empty_chart("No hay datos de distribución de riesgo")
        
        # Ordenar por severidad
        order = ['CRÍTICO', 'ALTO', 'MEDIO', 'BAJO', 'INSIGNIFICANTE']
        labels = [k for k in order if k in risk_dist and risk_dist[k] > 0]
        values = [risk_dist[k] for k in labels]
        
        # Colores por nivel de riesgo
        color_map = {
            'CRÍTICO': '#ff0000',
            'ALTO': '#ff4400',
            'MEDIO': '#ff9900',
            'BAJO': '#ffcc00',
            'INSIGNIFICANTE': '#00cc00'
        }
        colors = [color_map.get(l, '#888888') for l in labels]
        
        fig = go.Figure(data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.5,
                marker_colors=colors,
                textinfo='label+percent+value',
                textposition='outside',
                textfont={'size': 14, 'color': self.font_color},
                hoverinfo='label+value+percent',
                pull=[0.05 if l == 'CRÍTICO' else 0 for l in labels]
            )
        ])
        
        # Agregar texto central
        total = sum(values)
        fig.add_annotation(
            text=f"<b>{total:,}</b><br>correos",
            x=0.5, y=0.5,
            font={'size': 24, 'color': self.font_color},
            showarrow=False
        )
        
        fig.update_layout(
            title={
                'text': '<b>🎯 DISTRIBUCIÓN DE RIESGO</b>',
                'font': {'size': 28, 'color': self.font_color},
                'x': 0.5
            },
            paper_bgcolor=self.paper_bgcolor,
            plot_bgcolor=self.plot_bgcolor,
            font={'color': self.font_color, 'family': 'Arial Black'},
            showlegend=True,
            legend={
                'orientation': 'h',
                'yanchor': 'bottom',
                'y': -0.2,
                'xanchor': 'center',
                'x': 0.5,
                'font': {'size': 12}
            },
            height=600,
            margin={'t': 100, 'b': 100}
        )
        
        return fig
    
    def create_country_bar_chart(self, stats: Dict) -> go.Figure:
        """Crea gráfico de barras por país"""
        countries = stats.get('countries', {}).get('distribution', {})
        
        if not countries:
            return self._create_empty_chart("No hay datos por país")
        
        # Top 15 países
        sorted_countries = sorted(countries.items(), key=lambda x: x[1], reverse=True)[:15]
        names = [c[0] for c in sorted_countries]
        counts = [c[1] for c in sorted_countries]
        
        # Crear gradiente de colores
        colors = [f'rgba(255, {int(255 * (1 - i/len(counts)))}, 0, 0.8)' for i in range(len(counts))]
        
        fig = go.Figure(data=[
            go.Bar(
                x=counts,
                y=names,
                orientation='h',
                marker={
                    'color': colors,
                    'line': {'color': self.primary_color, 'width': 1}
                },
                text=[f'{c:,}' for c in counts],
                textposition='outside',
                textfont={'color': self.font_color, 'size': 12}
            )
        ])
        
        fig.update_layout(
            title={
                'text': '<b>🌎 CORREOS POR PAÍS</b>',
                'font': {'size': 28, 'color': self.font_color},
                'x': 0.5
            },
            xaxis_title="Número de correos",
            yaxis_title="",
            paper_bgcolor=self.paper_bgcolor,
            plot_bgcolor=self.plot_bgcolor,
            font={'color': self.font_color},
            height=600,
            yaxis={'categoryorder': 'total ascending'},
            xaxis={'gridcolor': self.grid_color},
            margin={'l': 150, 'r': 80}
        )
        
        return fig
    
    def create_timeline_chart(self, stats: Dict) -> go.Figure:
        """Crea línea de tiempo de correos procesados"""
        temporal = stats.get('temporal', {})
        by_month = temporal.get('by_month', {})
        
        if not by_month:
            return self._create_empty_chart("No hay datos temporales")
        
        # Ordenar por fecha
        sorted_data = sorted(by_month.items())
        dates = [d[0] for d in sorted_data]
        counts = [d[1] for d in sorted_data]
        
        # Calcular acumulado
        cumulative = np.cumsum(counts)
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Correos por Mes', 'Acumulado'),
            vertical_spacing=0.12,
            row_heights=[0.5, 0.5]
        )
        
        # Gráfico de barras por mes
        fig.add_trace(
            go.Bar(
                x=dates,
                y=counts,
                name='Por mes',
                marker_color=self.primary_color,
                text=counts,
                textposition='outside',
                textfont={'size': 10}
            ),
            row=1, col=1
        )
        
        # Línea acumulada
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=cumulative,
                mode='lines+markers',
                name='Acumulado',
                line={'color': self.secondary_color, 'width': 3},
                marker={'size': 6},
                fill='tozeroy',
                fillcolor=f'rgba(255, 0, 0, 0.1)'
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            title={
                'text': '<b>📅 EVOLUCIÓN TEMPORAL</b>',
                'font': {'size': 28, 'color': self.font_color},
                'x': 0.5
            },
            paper_bgcolor=self.paper_bgcolor,
            plot_bgcolor=self.plot_bgcolor,
            font={'color': self.font_color},
            height=700,
            showlegend=True,
            legend={'orientation': 'h', 'y': 1.1}
        )
        
        fig.update_xaxes(gridcolor=self.grid_color, tickangle=45)
        fig.update_yaxes(gridcolor=self.grid_color)
        
        return fig
    
    def create_findings_treemap(self, stats: Dict) -> go.Figure:
        """Crea treemap de hallazgos por categoría"""
        findings = stats.get('findings_summary', {}).get('count_by_category', {})
        
        if not findings:
            return self._create_empty_chart("No hay datos de hallazgos")
        
        # Preparar datos
        categories = list(findings.keys())
        counts = list(findings.values())
        
        # Traducciones de categorías
        translations = {
            'CREDENTIALS': 'Credenciales',
            'FINANCIAL': 'Financiero',
            'LEGAL': 'Legal/Judicial',
            'MEDICAL': 'Médico',
            'IDENTITY': 'Identidad',
            'LOCATION': 'Ubicación',
            'COMMUNICATIONS': 'Comunicaciones',
            'EMPLOYMENT': 'Laboral',
            'EDUCATION': 'Educación',
            'PII_DENSITY': 'Densidad PII'
        }
        
        labels = [translations.get(c, c) for c in categories]
        
        # Colores por severidad
        color_values = []
        for cat in categories:
            if cat in ['CREDENTIALS', 'MEDICAL']:
                color_values.append(100)
            elif cat in ['FINANCIAL', 'LEGAL']:
                color_values.append(80)
            elif cat in ['IDENTITY']:
                color_values.append(60)
            else:
                color_values.append(40)
        
        fig = go.Figure(go.Treemap(
            labels=[f"{l}<br>{c:,}" for l, c in zip(labels, counts)],
            parents=[""] * len(categories),
            values=counts,
            marker={
                'colors': color_values,
                'colorscale': 'Reds',
                'line': {'width': 2, 'color': self.bg_color}
            },
            textinfo='label',
            textfont={'size': 16, 'color': 'white'},
            hovertemplate='<b>%{label}</b><br>Total: %{value:,}<extra></extra>'
        ))
        
        fig.update_layout(
            title={
                'text': '<b>📊 TIPOS DE DATOS EXPUESTOS</b>',
                'font': {'size': 28, 'color': self.font_color},
                'x': 0.5
            },
            paper_bgcolor=self.paper_bgcolor,
            font={'color': self.font_color},
            height=600,
            margin={'t': 80, 'b': 30, 'l': 30, 'r': 30}
        )
        
        return fig
    
    def create_risk_gauge(self, stats: Dict) -> go.Figure:
        """Crea medidor de riesgo general"""
        summary = stats.get('summary', {})
        avg_risk = summary.get('average_risk', 0)
        max_risk = summary.get('max_risk', 1000)
        
        # Calcular porcentaje de riesgo
        risk_percentage = (avg_risk / 1000) * 100
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=avg_risk,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Riesgo Promedio", 'font': {'size': 24, 'color': self.font_color}},
            delta={'reference': 500, 'increasing': {'color': "red"}, 'decreasing': {'color': "green"}},
            gauge={
                'axis': {'range': [0, 1000], 'tickwidth': 1, 'tickcolor': self.font_color},
                'bar': {'color': self.secondary_color if avg_risk > 600 else self.warning_color if avg_risk > 300 else self.primary_color},
                'bgcolor': self.plot_bgcolor,
                'borderwidth': 2,
                'bordercolor': self.grid_color,
                'steps': [
                    {'range': [0, 300], 'color': 'rgba(0, 255, 0, 0.3)'},
                    {'range': [300, 600], 'color': 'rgba(255, 200, 0, 0.3)'},
                    {'range': [600, 800], 'color': 'rgba(255, 100, 0, 0.3)'},
                    {'range': [800, 1000], 'color': 'rgba(255, 0, 0, 0.3)'}
                ],
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': max_risk
                }
            }
        ))
        
        fig.update_layout(
            paper_bgcolor=self.paper_bgcolor,
            font={'color': self.font_color, 'family': 'Arial'},
            height=400,
            margin={'t': 50, 'b': 50}
        )
        
        return fig
    
    def create_top_senders_chart(self, stats: Dict) -> go.Figure:
        """Crea gráfico de principales remitentes"""
        senders = stats.get('top_domains', {})
        
        if not senders:
            return self._create_empty_chart("No hay datos de remitentes")
        
        # Top 10 dominios
        sorted_senders = sorted(senders.items(), key=lambda x: x[1], reverse=True)[:10]
        domains = [s[0][:30] for s in sorted_senders]
        counts = [s[1] for s in sorted_senders]
        
        fig = go.Figure(data=[
            go.Bar(
                x=domains,
                y=counts,
                marker={
                    'color': counts,
                    'colorscale': 'Viridis',
                    'line': {'color': self.primary_color, 'width': 1}
                },
                text=[f'{c:,}' for c in counts],
                textposition='outside',
                textfont={'color': self.font_color}
            )
        ])
        
        fig.update_layout(
            title={
                'text': '<b>🏢 TOP DOMINIOS AFECTADOS</b>',
                'font': {'size': 28, 'color': self.font_color},
                'x': 0.5
            },
            xaxis_title="Dominio",
            yaxis_title="Correos",
            paper_bgcolor=self.paper_bgcolor,
            plot_bgcolor=self.plot_bgcolor,
            font={'color': self.font_color},
            height=500,
            xaxis={'tickangle': 45},
            yaxis={'gridcolor': self.grid_color}
        )
        
        return fig
    
    def create_attack_scenarios_chart(self, scenarios: List[Dict]) -> go.Figure:
        """Crea visualización de escenarios de ataque"""
        if not scenarios:
            return self._create_empty_chart("No hay escenarios de ataque")
        
        # Contar escenarios por categoría
        category_counts = {}
        category_risk = {}
        
        for scenario in scenarios:
            for s in scenario.get('scenarios', []):
                cat = s.get('category', 'OTRO')
                category_counts[cat] = category_counts.get(cat, 0) + 1
                category_risk[cat] = category_risk.get(cat, 0) + scenario.get('risk_score', 0)
        
        categories = list(category_counts.keys())
        counts = [category_counts[c] for c in categories]
        avg_risks = [category_risk[c] / category_counts[c] for c in categories]
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Cantidad de Escenarios', 'Riesgo Promedio'),
            specs=[[{'type': 'bar'}, {'type': 'bar'}]]
        )
        
        # Cantidad
        fig.add_trace(
            go.Bar(
                x=categories,
                y=counts,
                name='Cantidad',
                marker_color=self.primary_color,
                text=counts,
                textposition='outside'
            ),
            row=1, col=1
        )
        
        # Riesgo promedio
        fig.add_trace(
            go.Bar(
                x=categories,
                y=avg_risks,
                name='Riesgo',
                marker_color=self.secondary_color,
                text=[f'{r:.0f}' for r in avg_risks],
                textposition='outside'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            title={
                'text': '<b>⚠️ ESCENARIOS DE ATAQUE IDENTIFICADOS</b>',
                'font': {'size': 28, 'color': self.font_color},
                'x': 0.5
            },
            paper_bgcolor=self.paper_bgcolor,
            plot_bgcolor=self.plot_bgcolor,
            font={'color': self.font_color},
            height=500,
            showlegend=False
        )
        
        fig.update_xaxes(tickangle=45, gridcolor=self.grid_color)
        fig.update_yaxes(gridcolor=self.grid_color)
        
        return fig
    
    def create_summary_dashboard(self, stats: Dict, nuclear_emails: List[Dict]) -> go.Figure:
        """Crea dashboard resumen con múltiples métricas"""
        summary = stats.get('summary', {})
        risk_dist = stats.get('risk_distribution', {})
        countries = stats.get('countries', {}).get('distribution', {})
        
        fig = make_subplots(
            rows=2, cols=3,
            specs=[
                [{'type': 'indicator'}, {'type': 'indicator'}, {'type': 'indicator'}],
                [{'type': 'pie', 'colspan': 2}, None, {'type': 'bar'}]
            ],
            subplot_titles=('', '', '', 'Distribución de Riesgo', '', 'Top Países'),
            vertical_spacing=0.15,
            horizontal_spacing=0.08
        )
        
        # Indicador 1: Total de correos
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=summary.get('total_emails', 0),
                title={'text': "📧 Total Correos", 'font': {'size': 16}},
                number={'font': {'size': 40, 'color': self.primary_color}}
            ),
            row=1, col=1
        )
        
        # Indicador 2: Correos nucleares
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=len(nuclear_emails),
                title={'text': "☢️ Nucleares", 'font': {'size': 16}},
                number={'font': {'size': 40, 'color': self.secondary_color}}
            ),
            row=1, col=2
        )
        
        # Indicador 3: Países afectados
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=len(countries),
                title={'text': "🌎 Países", 'font': {'size': 16}},
                number={'font': {'size': 40, 'color': self.info_color}}
            ),
            row=1, col=3
        )
        
        # Pie chart de riesgo
        if risk_dist:
            order = ['CRÍTICO', 'ALTO', 'MEDIO', 'BAJO', 'INSIGNIFICANTE']
            labels = [k for k in order if k in risk_dist and risk_dist[k] > 0]
            values = [risk_dist[k] for k in labels]
            colors = ['#ff0000', '#ff4400', '#ff9900', '#ffcc00', '#00cc00'][:len(labels)]
            
            fig.add_trace(
                go.Pie(
                    labels=labels,
                    values=values,
                    hole=0.4,
                    marker_colors=colors,
                    textinfo='percent',
                    showlegend=True
                ),
                row=2, col=1
            )
        
        # Bar chart de países
        if countries:
            top_countries = sorted(countries.items(), key=lambda x: x[1], reverse=True)[:5]
            fig.add_trace(
                go.Bar(
                    x=[c[1] for c in top_countries],
                    y=[c[0] for c in top_countries],
                    orientation='h',
                    marker_color=self.accent_colors[:5],
                    text=[c[1] for c in top_countries],
                    textposition='outside'
                ),
                row=2, col=3
            )
        
        fig.update_layout(
            title={
                'text': '<b>📊 DASHBOARD EJECUTIVO - PROYECTO FÉNIX</b>',
                'font': {'size': 32, 'color': self.font_color},
                'x': 0.5
            },
            paper_bgcolor=self.paper_bgcolor,
            plot_bgcolor=self.plot_bgcolor,
            font={'color': self.font_color},
            height=800,
            showlegend=True,
            legend={'orientation': 'h', 'y': 0.48, 'x': 0.25}
        )
        
        return fig
    
    def create_word_cloud_data(self, nuclear_emails: List[Dict]) -> str:
        """Genera datos para nube de palabras (retorna texto)"""
        all_text = []
        
        for email in nuclear_emails[:200]:
            # Agregar subject
            subject = email.get('subject', '')
            if subject:
                all_text.append(subject)
            
            # Agregar categorías encontradas
            findings = email.get('findings', {})
            for category in findings.keys():
                all_text.append(category)
        
        return ' '.join(all_text)
    
    def _create_empty_chart(self, message: str = "No hay datos disponibles") -> go.Figure:
        """Crea gráfico vacío con mensaje"""
        fig = go.Figure()
        
        fig.add_annotation(
            text=f"⚠️ {message}",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font={'size': 24, 'color': self.warning_color}
        )
        
        fig.update_layout(
            paper_bgcolor=self.paper_bgcolor,
            plot_bgcolor=self.plot_bgcolor,
            height=400,
            xaxis={'showgrid': False, 'zeroline': False, 'visible': False},
            yaxis={'showgrid': False, 'zeroline': False, 'visible': False}
        )
        
        return fig
    
    def save_visualization(self, fig: go.Figure, filename: str, formats: List[str] = None) -> Dict[str, Path]:
        """Guarda visualización en múltiples formatos"""
        if formats is None:
            formats = ['html', 'png']
        
        saved_paths = {}
        
        for fmt in formats:
            output_path = GRAPHS_DIR / f"{filename}.{fmt}"
            
            try:
                if fmt == 'html':
                    fig.write_html(
                        output_path,
                        include_plotlyjs='cdn',
                        full_html=True,
                        config={'responsive': True}
                    )
                elif fmt == 'png':
                    fig.write_image(output_path, width=1600, height=900, scale=2)
                elif fmt == 'svg':
                    fig.write_image(output_path, format='svg')
                elif fmt == 'json':
                    fig.write_json(output_path)
                
                saved_paths[fmt] = output_path
                logger.debug(f"Guardado: {output_path}")
            except Exception as e:
                logger.warning(f"Error guardando {fmt}: {e}")
        
        return saved_paths
    
    def save_all_visualizations(self, stats: Dict, nuclear_emails: List[Dict], 
                                 scenarios: List[Dict] = None) -> Dict[str, Any]:
        """Guarda todas las visualizaciones del análisis"""
        logger.info("🎨 Generando visualizaciones...")
        
        results = {}
        
        try:
            # 1. Dashboard resumen
            fig_summary = self.create_summary_dashboard(stats, nuclear_emails)
            results['summary_dashboard'] = self.save_visualization(fig_summary, 'summary_dashboard')
            logger.info("   ✅ Dashboard resumen")
            
            # 2. Distribución de riesgo
            fig_risk = self.create_risk_distribution_chart(stats)
            results['risk_distribution'] = self.save_visualization(fig_risk, 'risk_distribution')
            logger.info("   ✅ Distribución de riesgo")
            
            # 3. Países
            fig_countries = self.create_country_bar_chart(stats)
            results['countries'] = self.save_visualization(fig_countries, 'countries')
            logger.info("   ✅ Análisis por países")
            
            # 4. Línea de tiempo
            fig_timeline = self.create_timeline_chart(stats)
            results['timeline'] = self.save_visualization(fig_timeline, 'timeline')
            logger.info("   ✅ Evolución temporal")
            
            # 5. Treemap de hallazgos
            fig_treemap = self.create_findings_treemap(stats)
            results['findings_treemap'] = self.save_visualization(fig_treemap, 'findings_treemap')
            logger.info("   ✅ Treemap de hallazgos")
            
            # 6. Medidor de riesgo
            fig_gauge = self.create_risk_gauge(stats)
            results['risk_gauge'] = self.save_visualization(fig_gauge, 'risk_gauge')
            logger.info("   ✅ Medidor de riesgo")
            
            # 7. Top dominios
            fig_domains = self.create_top_senders_chart(stats)
            results['top_domains'] = self.save_visualization(fig_domains, 'top_domains')
            logger.info("   ✅ Top dominios")
            
            # 8. Escenarios de ataque
            if scenarios:
                fig_scenarios = self.create_attack_scenarios_chart(scenarios)
                results['attack_scenarios'] = self.save_visualization(fig_scenarios, 'attack_scenarios')
                logger.info("   ✅ Escenarios de ataque")
            
            logger.info(f"✅ Visualizaciones guardadas en: {GRAPHS_DIR}")
            
        except Exception as e:
            logger.error(f"Error generando visualizaciones: {e}")
        
        return results
    
    def generate_html_report(self, stats: Dict, nuclear_emails: List[Dict], 
                             report: Dict, scenarios: List[Dict] = None) -> Path:
        """Genera reporte HTML completo con todas las visualizaciones embebidas"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Generar gráficos como HTML embebido
        charts = {
            'summary': self.create_summary_dashboard(stats, nuclear_emails).to_html(include_plotlyjs='cdn', full_html=False),
            'risk': self.create_risk_distribution_chart(stats).to_html(include_plotlyjs=False, full_html=False),
            'countries': self.create_country_bar_chart(stats).to_html(include_plotlyjs=False, full_html=False),
            'timeline': self.create_timeline_chart(stats).to_html(include_plotlyjs=False, full_html=False),
            'treemap': self.create_findings_treemap(stats).to_html(include_plotlyjs=False, full_html=False)
        }
        
        # Template HTML
        html_template = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Proyecto Fénix - Reporte de Análisis</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 100%);
            color: #ffffff;
            min-height: 100vh;
        }}
        .container {{ max-width: 1400px; margin: 0 auto; padding: 20px; }}
        header {{
            text-align: center;
            padding: 40px 20px;
            background: rgba(0, 255, 65, 0.1);
            border-bottom: 2px solid #00ff41;
            margin-bottom: 30px;
        }}
        h1 {{
            font-size: 3em;
            color: #00ff41;
            text-shadow: 0 0 20px rgba(0, 255, 65, 0.5);
        }}
        .subtitle {{ color: #888; margin-top: 10px; }}
        .section {{
            background: rgba(255, 255, 255, 0.05);
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 25px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }}
        .section h2 {{
            color: #00ff41;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 1px solid rgba(0, 255, 65, 0.3);
        }}
        .chart-container {{ margin: 20px 0; }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .metric-card {{
            background: rgba(0, 255, 65, 0.1);
            border: 1px solid #00ff41;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
        }}
        .metric-value {{
            font-size: 2.5em;
            color: #00ff41;
            font-weight: bold;
        }}
        .metric-label {{ color: #888; margin-top: 5px; }}
        .alert {{ padding: 15px; border-radius: 8px; margin: 10px 0; }}
        .alert-critical {{ background: rgba(255, 0, 0, 0.2); border-left: 4px solid #ff0000; }}
        .alert-warning {{ background: rgba(255, 153, 0, 0.2); border-left: 4px solid #ff9900; }}
        .findings-list {{ list-style: none; }}
        .findings-list li {{
            padding: 10px;
            margin: 5px 0;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 5px;
        }}
        footer {{
            text-align: center;
            padding: 30px;
            color: #666;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
            margin-top: 40px;
        }}
    </style>
</head>
<body>
    <header>
        <h1>🔥 PROYECTO FÉNIX</h1>
        <p class="subtitle">Análisis Forense de Correos - Reporte Ejecutivo</p>
        <p class="subtitle">Generado: {timestamp}</p>
    </header>
    
    <div class="container">
        <section class="section">
            <h2>📊 Dashboard Ejecutivo</h2>
            <div class="chart-container">
                {charts['summary']}
            </div>
        </section>
        
        <section class="section">
            <h2>📈 Métricas Clave</h2>
            <div class="metrics-grid">
                <div class="metric-card">
                    <div class="metric-value">{stats.get('summary', {}).get('total_emails', 0):,}</div>
                    <div class="metric-label">Correos Analizados</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value" style="color: #ff0000;">{len(nuclear_emails):,}</div>
                    <div class="metric-label">Correos Nucleares</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{len(stats.get('countries', {}).get('distribution', {}))}</div>
                    <div class="metric-label">Países Afectados</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{stats.get('summary', {}).get('average_risk', 0):.0f}</div>
                    <div class="metric-label">Riesgo Promedio</div>
                </div>
            </div>
        </section>
        
        <section class="section">
            <h2>🎯 Distribución de Riesgo</h2>
            <div class="chart-container">
                {charts['risk']}
            </div>
        </section>
        
        <section class="section">
            <h2>🌎 Análisis por País</h2>
            <div class="chart-container">
                {charts['countries']}
            </div>
        </section>
        
        <section class="section">
            <h2>📅 Evolución Temporal</h2>
            <div class="chart-container">
                {charts['timeline']}
            </div>
        </section>
        
        <section class="section">
            <h2>📊 Tipos de Datos Expuestos</h2>
            <div class="chart-container">
                {charts['treemap']}
            </div>
        </section>
    </div>
    
    <footer>
        <p>Proyecto Fénix - Análisis Forense de Correos</p>
        <p>⚠️ Este reporte contiene información sensible. Manejar con precaución.</p>
    </footer>
</body>
</html>
        """
        
        output_path = GRAPHS_DIR / f"fenix_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_template)
        
        logger.info(f"📄 Reporte HTML generado: {output_path}")
        
        return output_path


def main():
    """Función principal para pruebas"""
    from config.settings import LogConfig
    LogConfig.setup_logging()
    
    # Datos de ejemplo para prueba
    stats = {
        'summary': {'total_emails': 1000, 'average_risk': 450, 'max_risk': 950},
        'risk_distribution': {'CRÍTICO': 50, 'ALTO': 150, 'MEDIO': 300, 'BAJO': 300, 'INSIGNIFICANTE': 200},
        'countries': {
            'distribution': {'Argentina': 300, 'Chile': 200, 'México': 150, 'Brasil': 100, 'Colombia': 80}
        },
        'findings_summary': {
            'count_by_category': {'FINANCIAL': 500, 'IDENTITY': 400, 'CREDENTIALS': 150}
        },
        'temporal': {
            'by_month': {'2024-01': 100, '2024-02': 150, '2024-03': 200, '2024-04': 180}
        }
    }
    
    generator = DashboardGenerator(theme='dark')
    
    print("\n🎨 Generando visualizaciones de prueba...")
    
    # Crear gráfico de ejemplo
    fig = generator.create_risk_distribution_chart(stats)
    paths = generator.save_visualization(fig, 'test_risk_dist')
    
    print(f"✅ Visualización guardada: {paths}")


if __name__ == "__main__":
    main()
