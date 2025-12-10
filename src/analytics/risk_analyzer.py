"""
ANALIZADOR DE RIESGO - Clasifica y prioriza correos por criticidad
Proyecto Fénix - Análisis Forense de Correos Masivo
"""
import json
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import logging
import numpy as np
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from config.settings import PROCESSED_DIR, REPORTS_DIR, AnalysisConfig

logger = logging.getLogger(__name__)


class RiskAnalyzer:
    """Analiza y clasifica riesgos en los correos procesados"""
    
    def __init__(self):
        self.nuclear_threshold = AnalysisConfig.RISK_THRESHOLDS['HIGH']
        self.critical_threshold = AnalysisConfig.RISK_THRESHOLDS['CRITICAL']
        self.critical_categories = ['CREDENTIALS', 'FINANCIAL', 'LEGAL', 'MEDICAL']
    
    def load_processed_data(self, file_path: str = None) -> List[Dict]:
        """Carga datos procesados desde archivo JSON"""
        if file_path is None:
            # Buscar el archivo más reciente
            json_files = list(PROCESSED_DIR.glob("processed_emails*.json"))
            if not json_files:
                logger.error("❌ No se encontraron archivos procesados")
                return []
            file_path = max(json_files, key=lambda x: x.stat().st_mtime)
        else:
            file_path = Path(file_path)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"✅ Datos cargados: {len(data):,} correos de {file_path.name}")
            return data
        except FileNotFoundError:
            logger.error(f"❌ Archivo no encontrado: {file_path}")
            return []
        except json.JSONDecodeError as e:
            logger.error(f"❌ Error decodificando JSON: {e}")
            return []
    
    def identify_nuclear_emails(self, emails: List[Dict]) -> List[Dict]:
        """Identifica los correos más peligrosos (nucleares)"""
        nuclear_emails = []
        
        for email in emails:
            is_nuclear = False
            
            # Criterio 1: Puntaje alto
            if email.get('risk_score', 0) >= self.nuclear_threshold:
                is_nuclear = True
            
            # Criterio 2: Contiene categorías críticas con hallazgos significativos
            findings = email.get('findings', {})
            for cat in self.critical_categories:
                if cat in findings and findings[cat].get('count', 0) >= 2:
                    is_nuclear = True
                    break
            
            # Criterio 3: PDFs con datos sensibles
            if email.get('has_pdf') and email.get('total_findings_count', 0) > 5:
                is_nuclear = True
            
            if is_nuclear:
                nuclear_emails.append(email)
        
        # Ordenar por riesgo descendente
        nuclear_emails.sort(key=lambda x: x.get('risk_score', 0), reverse=True)
        
        logger.info(f"☢️  Correos nucleares identificados: {len(nuclear_emails):,}")
        return nuclear_emails
    
    def generate_statistics(self, emails: List[Dict]) -> Dict[str, Any]:
        """Genera estadísticas detalladas del análisis"""
        if not emails:
            return {}
        
        # Convertir a DataFrame para análisis
        df = pd.DataFrame(emails)
        
        # Asegurar columnas numéricas
        numeric_cols = ['risk_score', 'attachment_count', 'text_length', 'links_count', 'total_findings_count']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        stats = {
            'summary': {
                'total_emails': len(emails),
                'total_risk_score': int(df['risk_score'].sum()),
                'average_risk': round(float(df['risk_score'].mean()), 2),
                'max_risk': int(df['risk_score'].max()),
                'min_risk': int(df['risk_score'].min()),
                'median_risk': float(df['risk_score'].median()),
                'std_risk': round(float(df['risk_score'].std()), 2)
            },
            'risk_distribution': {
                'CRÍTICO': int(len(df[df['risk_score'] >= self.critical_threshold])),
                'ALTO': int(len(df[(df['risk_score'] >= self.nuclear_threshold) & (df['risk_score'] < self.critical_threshold)])),
                'MEDIO': int(len(df[(df['risk_score'] >= 600) & (df['risk_score'] < self.nuclear_threshold)])),
                'BAJO': int(len(df[(df['risk_score'] >= 300) & (df['risk_score'] < 600)])),
                'INSIGNIFICANTE': int(len(df[df['risk_score'] < 300]))
            },
            'countries': {},
            'top_senders': {},
            'top_domains': {},
            'attachments': {},
            'temporal': {},
            'findings_summary': {}
        }
        
        # Estadísticas por país
        if 'country' in df.columns:
            country_stats = df.groupby('country').agg({
                'risk_score': ['count', 'sum', 'mean', 'max']
            }).round(2)
            country_stats.columns = ['count', 'total_risk', 'avg_risk', 'max_risk']
            country_stats = country_stats.sort_values('count', ascending=False)
            
            stats['countries'] = {
                'distribution': country_stats['count'].to_dict(),
                'risk_by_country': country_stats['total_risk'].to_dict(),
                'avg_risk_by_country': country_stats['avg_risk'].to_dict()
            }
        
        # Top remitentes
        if 'from' in df.columns:
            stats['top_senders'] = dict(Counter(df['from'].dropna()).most_common(30))
        
        # Top dominios
        if 'sender_domain' in df.columns:
            stats['top_domains'] = dict(Counter(df['sender_domain'].dropna()).most_common(30))
        
        # Estadísticas de adjuntos
        if 'attachment_count' in df.columns:
            stats['attachments'] = {
                'with_attachments': int(len(df[df['attachment_count'] > 0])),
                'with_pdf': int(len(df[df.get('has_pdf', False) == True])) if 'has_pdf' in df.columns else 0,
                'total_attachments': int(df['attachment_count'].sum()),
                'avg_attachments': round(float(df['attachment_count'].mean()), 2)
            }
        
        # Análisis temporal
        if 'date' in df.columns:
            stats['temporal'] = self._analyze_temporal(df)
        
        # Resumen de hallazgos
        stats['findings_summary'] = self._aggregate_findings(emails)
        
        return stats
    
    def _analyze_temporal(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analiza distribución temporal de los correos"""
        temporal = {
            'date_range': {'min': None, 'max': None},
            'by_year': {},
            'by_month': {},
            'by_day_of_week': {},
            'risk_evolution': {}
        }
        
        try:
            df['date_parsed'] = pd.to_datetime(df['date'], errors='coerce')
            valid_dates = df[df['date_parsed'].notna()]
            
            if len(valid_dates) > 0:
                temporal['date_range'] = {
                    'min': valid_dates['date_parsed'].min().strftime('%Y-%m-%d'),
                    'max': valid_dates['date_parsed'].max().strftime('%Y-%m-%d')
                }
                
                # Por año
                temporal['by_year'] = valid_dates.groupby(valid_dates['date_parsed'].dt.year).size().to_dict()
                
                # Por año-mes
                valid_dates['year_month'] = valid_dates['date_parsed'].dt.to_period('M').astype(str)
                temporal['by_month'] = valid_dates.groupby('year_month').size().to_dict()
                
                # Por día de la semana
                day_names = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
                day_counts = valid_dates['date_parsed'].dt.dayofweek.value_counts().sort_index()
                temporal['by_day_of_week'] = {day_names[i]: int(v) for i, v in day_counts.items()}
                
                # Evolución del riesgo promedio por mes
                risk_by_month = valid_dates.groupby('year_month')['risk_score'].mean().round(2)
                temporal['risk_evolution'] = risk_by_month.to_dict()
        except Exception as e:
            logger.warning(f"Error en análisis temporal: {e}")
        
        return temporal
    
    def _aggregate_findings(self, emails: List[Dict]) -> Dict[str, Any]:
        """Agrega hallazgos de todos los correos"""
        category_counts = Counter()
        category_examples = defaultdict(list)
        
        for email in emails:
            findings = email.get('findings', {})
            for category, data in findings.items():
                if category == 'PII_DENSITY':
                    continue
                category_counts[category] += data.get('count', 0)
                
                # Guardar ejemplos únicos (máximo 5 por categoría)
                samples = data.get('samples', [])
                for sample in samples:
                    if len(category_examples[category]) < 5 and sample not in category_examples[category]:
                        category_examples[category].append(sample)
        
        return {
            'count_by_category': dict(category_counts.most_common()),
            'sample_findings': dict(category_examples),
            'most_common_category': category_counts.most_common(1)[0][0] if category_counts else None,
            'categories_detected': list(category_counts.keys())
        }
    
    def identify_attack_scenarios(self, nuclear_emails: List[Dict]) -> List[Dict]:
        """Identifica escenarios de ataque específicos para cada correo nuclear"""
        scenarios = []
        
        attack_templates = {
            'CREDENTIALS': {
                'name': 'Compromiso de Credenciales',
                'description': 'Acceso inmediato a cuentas con credenciales expuestas',
                'impact': 'CRÍTICO',
                'probability': 'MUY ALTA',
                'actions': [
                    'Acceso no autorizado a sistemas bancarios',
                    'Robo de identidad completo',
                    'Transacciones fraudulentas inmediatas',
                    'Secuestro de cuentas de correo y redes sociales'
                ],
                'estimated_damage': 'Pérdida financiera directa + daño reputacional'
            },
            'FINANCIAL': {
                'name': 'Fraude Financiero Directo',
                'description': 'Uso de datos bancarios para transacciones fraudulentas',
                'impact': 'CRÍTICO',
                'probability': 'ALTA',
                'actions': [
                    'Transferencias bancarias no autorizadas',
                    'Clonación de tarjetas con datos expuestos',
                    'Apertura de créditos fraudulentos',
                    'Vaciado de cuentas de ahorro'
                ],
                'estimated_damage': 'Pérdida económica directa significativa'
            },
            'LEGAL': {
                'name': 'Extorsión con Información Legal',
                'description': 'Uso de información judicial/legal para extorsión',
                'impact': 'ALTO',
                'probability': 'MEDIA-ALTA',
                'actions': [
                    'Extorsión con amenazas de exposición',
                    'Suplantación en procesos judiciales',
                    'Manipulación de notificaciones legales',
                    'Chantaje basado en datos de multas/embargos'
                ],
                'estimated_damage': 'Daño psicológico + potencial pérdida económica'
            },
            'MEDICAL': {
                'name': 'Extorsión con Datos Médicos',
                'description': 'Uso de información médica sensible para extorsión',
                'impact': 'CRÍTICO',
                'probability': 'MEDIA',
                'actions': [
                    'Extorsión con diagnósticos sensibles',
                    'Fraude de seguros médicos',
                    'Discriminación laboral basada en historial médico',
                    'Venta de datos a farmacéuticas/aseguradoras'
                ],
                'estimated_damage': 'Daño psicológico severo + discriminación + pérdida económica'
            },
            'IDENTITY': {
                'name': 'Robo de Identidad Completo',
                'description': 'Suplantación de identidad con documentos expuestos',
                'impact': 'ALTO',
                'probability': 'ALTA',
                'actions': [
                    'Creación de identidades falsas',
                    'Apertura de cuentas bancarias fraudulentas',
                    'Contratación de servicios a nombre de la víctima',
                    'Obtención de créditos fraudulentos'
                ],
                'estimated_damage': 'Daño a largo plazo en historial crediticio y reputación'
            },
            'LOCATION': {
                'name': 'Riesgo de Seguridad Física',
                'description': 'Ubicación exacta de personas con otros datos sensibles',
                'impact': 'ALTO',
                'probability': 'MEDIA-BAJA',
                'actions': [
                    'Acoso físico o stalking',
                    'Robos dirigidos',
                    'Secuestro (especialmente con datos financieros)',
                    'Ingeniería social presencial'
                ],
                'estimated_damage': 'Riesgo a integridad física + daño psicológico'
            }
        }
        
        for email in nuclear_emails[:100]:  # Limitar a 100
            email_scenarios = []
            findings = email.get('findings', {})
            
            # Determinar escenarios basados en hallazgos
            for category in findings.keys():
                if category in attack_templates and category != 'PII_DENSITY':
                    template = attack_templates[category]
                    scenario = {
                        **template,
                        'category': category,
                        'findings_count': findings[category].get('count', 0),
                        'samples': findings[category].get('samples', [])[:2]
                    }
                    email_scenarios.append(scenario)
            
            if email_scenarios:
                # Calcular riesgo combinado
                combined_risk = 'CRÍTICO' if any(s['impact'] == 'CRÍTICO' for s in email_scenarios) else 'ALTO'
                
                scenarios.append({
                    'email_id': email.get('message_id', '')[:50],
                    'file_name': email.get('file_name', ''),
                    'subject': email.get('subject', '')[:100],
                    'from': email.get('from', '')[:100],
                    'country': email.get('country', 'Desconocido'),
                    'risk_score': email.get('risk_score', 0),
                    'combined_risk': combined_risk,
                    'scenarios': email_scenarios,
                    'categories_affected': list(findings.keys())
                })
        
        return scenarios
    
    def generate_report(self, emails: List[Dict], stats: Dict, nuclear_emails: List[Dict]) -> Dict[str, Any]:
        """Genera reporte completo del análisis"""
        attack_scenarios = self.identify_attack_scenarios(nuclear_emails)
        
        report = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'report_version': '2.0',
                'total_emails_analyzed': len(emails),
                'nuclear_emails_count': len(nuclear_emails),
                'analysis_type': 'Forensic Email Analysis'
            },
            'executive_summary': {
                'overall_risk_level': self._calculate_overall_risk(stats),
                'key_findings': self._extract_key_findings(stats, nuclear_emails),
                'impact_assessment': self._assess_impact(stats, nuclear_emails),
                'recommendations': self._generate_recommendations(stats, nuclear_emails)
            },
            'detailed_analysis': stats,
            'nuclear_emails': [
                {
                    'file_name': e.get('file_name', ''),
                    'subject': e.get('subject', '')[:150],
                    'from': e.get('from', '')[:100],
                    'country': e.get('country', ''),
                    'risk_score': e.get('risk_score', 0),
                    'risk_level': e.get('risk_level', ''),
                    'categories': list(e.get('findings', {}).keys()),
                    'date': e.get('date', '')[:20]
                }
                for e in nuclear_emails[:200]
            ],
            'attack_scenarios': attack_scenarios[:50],
            'top_risks': self._identify_top_risks(nuclear_emails),
            'affected_entities': self._identify_affected_entities(emails)
        }
        
        return report
    
    def _calculate_overall_risk(self, stats: Dict) -> Dict[str, Any]:
        """Calcula nivel de riesgo general con justificación"""
        risk_dist = stats.get('risk_distribution', {})
        total = stats.get('summary', {}).get('total_emails', 1)
        
        critical = risk_dist.get('CRÍTICO', 0)
        high = risk_dist.get('ALTO', 0)
        
        total_risky = critical + high
        percentage_risky = (total_risky / total) * 100 if total > 0 else 0
        
        if percentage_risky > 10 or critical > 100:
            level = 'CRÍTICO'
            justification = f'{critical:,} correos críticos ({percentage_risky:.1f}% de alto riesgo)'
        elif percentage_risky > 5 or critical > 50:
            level = 'ALTO'
            justification = f'{total_risky:,} correos de alto riesgo identificados'
        elif percentage_risky > 2:
            level = 'MEDIO'
            justification = f'{total_risky:,} correos requieren atención'
        else:
            level = 'BAJO'
            justification = 'Pocos correos con riesgo significativo'
        
        return {
            'level': level,
            'justification': justification,
            'critical_count': critical,
            'high_risk_count': high,
            'percentage_risky': round(percentage_risky, 2)
        }
    
    def _extract_key_findings(self, stats: Dict, nuclear_emails: List[Dict]) -> List[str]:
        """Extrae hallazgos clave para resumen ejecutivo"""
        findings = []
        
        # Resumen de correos críticos
        risk_dist = stats.get('risk_distribution', {})
        if risk_dist.get('CRÍTICO', 0) > 0:
            findings.append(f"⚠️ {risk_dist['CRÍTICO']:,} correos con riesgo CRÍTICO requieren acción inmediata")
        
        # Países afectados
        countries = stats.get('countries', {}).get('distribution', {})
        if countries:
            top_countries = list(countries.items())[:3]
            country_list = ', '.join(f"{c} ({n:,})" for c, n in top_countries)
            findings.append(f"🌎 Datos expuestos en {len(countries)} países. Top: {country_list}")
        
        # Categorías de datos más expuestos
        category_counts = stats.get('findings_summary', {}).get('count_by_category', {})
        if category_counts:
            top_cats = list(category_counts.items())[:3]
            cat_list = ', '.join(f"{c} ({n:,})" for c, n in top_cats)
            findings.append(f"📊 Tipos de datos más expuestos: {cat_list}")
        
        # PDFs con información sensible
        pdfs = stats.get('attachments', {}).get('with_pdf', 0)
        if pdfs > 0:
            findings.append(f"📎 {pdfs:,} correos contienen PDFs con información sensible potencial")
        
        # Dominios más comprometidos
        domains = stats.get('top_domains', {})
        if domains:
            top_domain = list(domains.items())[0]
            findings.append(f"🏢 Dominio más afectado: {top_domain[0]} ({top_domain[1]:,} correos)")
        
        return findings
    
    def _assess_impact(self, stats: Dict, nuclear_emails: List[Dict]) -> Dict[str, Any]:
        """Evalúa el impacto potencial de la filtración"""
        total = stats.get('summary', {}).get('total_emails', 0)
        
        # Estimar personas afectadas (asumiendo 1 persona por correo como mínimo)
        estimated_people = total
        
        # Estimar por categorías
        category_impacts = {}
        category_counts = stats.get('findings_summary', {}).get('count_by_category', {})
        
        impact_descriptions = {
            'CREDENTIALS': 'Cuentas potencialmente comprometidas',
            'FINANCIAL': 'Datos financieros expuestos',
            'LEGAL': 'Información judicial filtrada',
            'MEDICAL': 'Historiales médicos comprometidos',
            'IDENTITY': 'Documentos de identidad expuestos',
            'LOCATION': 'Direcciones personales filtradas'
        }
        
        for cat, count in category_counts.items():
            if cat in impact_descriptions:
                category_impacts[cat] = {
                    'count': count,
                    'description': impact_descriptions.get(cat, 'Datos sensibles')
                }
        
        return {
            'estimated_people_affected': estimated_people,
            'countries_affected': len(stats.get('countries', {}).get('distribution', {})),
            'category_impacts': category_impacts,
            'severity': 'ALTO' if len(nuclear_emails) > 50 else 'MEDIO'
        }
    
    def _generate_recommendations(self, stats: Dict, nuclear_emails: List[Dict]) -> List[Dict[str, str]]:
        """Genera recomendaciones basadas en hallazgos"""
        recommendations = []
        category_counts = stats.get('findings_summary', {}).get('count_by_category', {})
        
        # Recomendaciones generales
        base_recommendations = [
            {
                'priority': 'ALTA',
                'category': 'Notificación',
                'recommendation': 'Notificar a las autoridades de protección de datos correspondientes'
            },
            {
                'priority': 'ALTA',
                'category': 'Comunicación',
                'recommendation': 'Preparar comunicación para afectados según regulaciones locales'
            },
            {
                'priority': 'MEDIA',
                'category': 'Seguridad',
                'recommendation': 'Auditar sistemas de correo para identificar origen de la filtración'
            }
        ]
        recommendations.extend(base_recommendations)
        
        # Recomendaciones específicas por categoría
        if 'CREDENTIALS' in category_counts:
            recommendations.append({
                'priority': 'CRÍTICA',
                'category': 'Credenciales',
                'recommendation': 'Forzar cambio de contraseñas e implementar 2FA para usuarios afectados'
            })
        
        if 'FINANCIAL' in category_counts:
            recommendations.append({
                'priority': 'CRÍTICA',
                'category': 'Financiero',
                'recommendation': 'Alertar a instituciones financieras sobre cuentas potencialmente comprometidas'
            })
        
        if 'MEDICAL' in category_counts:
            recommendations.append({
                'priority': 'ALTA',
                'category': 'Médico',
                'recommendation': 'Revisar compliance con regulaciones de salud (HIPAA equivalentes locales)'
            })
        
        return recommendations
    
    def _identify_top_risks(self, nuclear_emails: List[Dict]) -> List[Dict]:
        """Identifica los riesgos más críticos"""
        top_risks = []
        
        for email in nuclear_emails[:30]:
            risk = {
                'rank': len(top_risks) + 1,
                'file_name': email.get('file_name', ''),
                'subject': email.get('subject', '')[:100],
                'from': email.get('from', '')[:80],
                'risk_score': email.get('risk_score', 0),
                'risk_level': email.get('risk_level', ''),
                'country': email.get('country', ''),
                'key_findings': list(email.get('findings', {}).keys())[:4],
                'findings_count': email.get('total_findings_count', 0),
                'has_pdf': email.get('has_pdf', False),
                'date': email.get('date', '')[:10]
            }
            top_risks.append(risk)
        
        return top_risks
    
    def _identify_affected_entities(self, emails: List[Dict]) -> Dict[str, Any]:
        """Identifica entidades afectadas (empresas, instituciones)"""
        domains = Counter()
        institutions = set()
        
        for email in emails:
            # Contar dominios
            domain = email.get('sender_domain', '')
            if domain:
                domains[domain] += 1
            
            # Buscar instituciones en el contenido
            subject = email.get('subject', '').upper()
            text = email.get('text_preview', '').upper()
            
            # Lista de instituciones conocidas
            known_institutions = [
                'BANCO', 'BANK', 'AFIP', 'SUNAT', 'SAT', 'SII', 'DIAN',
                'HOSPITAL', 'CLÍNICA', 'SEGURO', 'INSURANCE', 'TRIBUNAL',
                'JUZGADO', 'FISCALÍA', 'POLICÍA', 'GOBIERNO', 'MINISTERIO'
            ]
            
            for inst in known_institutions:
                if inst in subject or inst in text:
                    institutions.add(inst)
        
        return {
            'top_domains': dict(domains.most_common(20)),
            'total_unique_domains': len(domains),
            'institutions_detected': list(institutions),
            'estimated_organizations': min(len(domains), 100)
        }
    
    def save_report(self, report: Dict, filename: str = None) -> Tuple[Path, Path]:
        """Guarda reporte en disco"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"fenix_report_{timestamp}.json"
        
        # Asegurar directorio existe
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        
        report_path = REPORTS_DIR / filename
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, default=str)
        
        logger.info(f"📄 Reporte completo guardado: {report_path}")
        
        # También guardar versión resumida
        summary = {
            'metadata': report['metadata'],
            'executive_summary': report['executive_summary'],
            'top_risks': report['top_risks'][:10],
            'attack_scenarios': report['attack_scenarios'][:10]
        }
        
        summary_filename = f"summary_{filename}"
        summary_path = REPORTS_DIR / summary_filename
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2, default=str)
        
        logger.info(f"📄 Resumen ejecutivo guardado: {summary_path}")
        
        return report_path, summary_path
    
    def export_to_csv(self, emails: List[Dict], filename: str = None) -> Path:
        """Exporta datos a CSV para análisis externo"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"emails_export_{timestamp}.csv"
        
        # Seleccionar columnas para exportar
        export_cols = [
            'file_name', 'from', 'to', 'subject', 'date', 'country',
            'risk_score', 'risk_level', 'findings_categories',
            'attachment_count', 'has_pdf', 'sender_domain'
        ]
        
        # Crear DataFrame y exportar
        df = pd.DataFrame(emails)
        
        # Filtrar columnas existentes
        available_cols = [c for c in export_cols if c in df.columns]
        df_export = df[available_cols].copy()
        
        # Convertir listas a strings
        for col in df_export.columns:
            if df_export[col].apply(lambda x: isinstance(x, list)).any():
                df_export[col] = df_export[col].apply(lambda x: ', '.join(map(str, x)) if isinstance(x, list) else x)
        
        export_path = REPORTS_DIR / filename
        df_export.to_csv(export_path, index=False, encoding='utf-8')
        
        logger.info(f"📊 Datos exportados a CSV: {export_path}")
        
        return export_path


def main():
    """Función principal para pruebas"""
    from config.settings import LogConfig
    LogConfig.setup_logging()
    
    analyzer = RiskAnalyzer()
    
    print("\n📂 Cargando datos procesados...")
    emails = analyzer.load_processed_data()
    
    if emails:
        print(f"\n🔍 Analizando {len(emails):,} correos...")
        
        # Identificar nucleares
        nuclear = analyzer.identify_nuclear_emails(emails)
        
        # Generar estadísticas
        stats = analyzer.generate_statistics(emails)
        
        # Generar reporte
        report = analyzer.generate_report(emails, stats, nuclear)
        
        # Guardar
        report_path, summary_path = analyzer.save_report(report)
        
        print(f"\n✅ Análisis completado")
        print(f"   📄 Reporte: {report_path}")
        print(f"   📄 Resumen: {summary_path}")
    else:
        print("❌ No hay datos para analizar")


if __name__ == "__main__":
    main()
