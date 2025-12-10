#!/usr/bin/env python3
"""
PUNTO DE ENTRADA PRINCIPAL - PROYECTO FÉNIX
Sistema de Análisis Forense de Correos Masivo
"""
import sys
import time
import argparse
from pathlib import Path
import logging
from datetime import datetime

# Agregar el directorio actual al path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import (
    create_directories, LogConfig, RAW_EMAILS_DIR, 
    PROCESSED_DIR, REPORTS_DIR, GRAPHS_DIR
)
from src.core.email_processor import EmailProcessor
from src.analytics.risk_analyzer import RiskAnalyzer
from src.visualization.dashboard_generator import DashboardGenerator

# Configurar logging
LogConfig.setup_logging()
logger = logging.getLogger(__name__)


class FenixProject:
    """Clase principal que coordina todo el proyecto"""
    
    def __init__(self, theme: str = 'dark'):
        self.email_processor = EmailProcessor()
        self.risk_analyzer = RiskAnalyzer()
        self.dashboard_generator = DashboardGenerator(theme=theme)
        
    def run_pipeline(self, sample_size: int = None, parallel: bool = False, 
                     skip_viz: bool = False) -> dict:
        """
        Ejecuta el pipeline completo de análisis
        
        Args:
            sample_size: Número de correos a procesar (None = todos)
            parallel: Si usar procesamiento paralelo
            skip_viz: Si omitir generación de visualizaciones
        
        Returns:
            Diccionario con resultados del análisis
        """
        self._print_header()
        start_time = time.time()
        
        try:
            # PASO 1: Encontrar y procesar correos
            logger.info("📂 Buscando archivos de correo...")
            eml_files = self.email_processor.find_all_eml_files()
            
            if not eml_files:
                logger.error("❌ No se encontraron archivos de correo")
                logger.info(f"💡 Coloca los correos en: {RAW_EMAILS_DIR}")
                return {'error': 'No emails found'}
            
            logger.info(f"✅ Encontrados {len(eml_files):,} archivos de correo")
            
            if sample_size:
                eml_files = eml_files[:sample_size]
                logger.info(f"🧪 Modo prueba: procesando {sample_size} correos")
            
            # PASO 2: Procesar correos
            logger.info("⚙️  Procesando correos...")
            
            if parallel and len(eml_files) > 100:
                all_results = self.email_processor.process_batch_parallel(eml_files)
            else:
                all_results = self.email_processor.process_batch(eml_files)
            
            logger.info(f"✅ Procesados {len(all_results):,} correos exitosamente")
            
            # PASO 3: Guardar resultados procesados
            logger.info("💾 Guardando resultados...")
            processed_path = self.email_processor.save_results(all_results, "processed_emails.json")
            
            # PASO 4: Análisis de riesgo
            logger.info("🔍 Analizando riesgos...")
            nuclear_emails = self.risk_analyzer.identify_nuclear_emails(all_results)
            stats = self.risk_analyzer.generate_statistics(all_results)
            
            # PASO 5: Generar reporte
            logger.info("📄 Generando reporte...")
            report = self.risk_analyzer.generate_report(all_results, stats, nuclear_emails)
            report_path, summary_path = self.risk_analyzer.save_report(report)
            
            # PASO 6: Exportar CSV
            csv_path = self.risk_analyzer.export_to_csv(all_results)
            
            # PASO 7: Generar visualizaciones
            viz_paths = {}
            html_report_path = None
            
            if not skip_viz:
                logger.info("🎨 Creando visualizaciones...")
                attack_scenarios = report.get('attack_scenarios', [])
                viz_paths = self.dashboard_generator.save_all_visualizations(
                    stats, nuclear_emails, attack_scenarios
                )
                
                # Generar reporte HTML
                html_report_path = self.dashboard_generator.generate_html_report(
                    stats, nuclear_emails, report, attack_scenarios
                )
            
            # PASO 8: Mostrar resumen
            elapsed_time = time.time() - start_time
            self._show_summary(all_results, nuclear_emails, stats, elapsed_time)
            
            self._print_footer()
            
            return {
                'success': True,
                'total_emails': len(all_results),
                'nuclear_emails': len(nuclear_emails),
                'processed_path': str(processed_path),
                'report_path': str(report_path),
                'summary_path': str(summary_path),
                'csv_path': str(csv_path),
                'html_report': str(html_report_path) if html_report_path else None,
                'viz_paths': {k: str(v) for k, v in viz_paths.items()} if viz_paths else {},
                'elapsed_time': elapsed_time
            }
            
        except Exception as e:
            logger.error(f"❌ Error en el pipeline: {e}", exc_info=True)
            return {'error': str(e)}
    
    def analyze_only(self) -> dict:
        """Ejecuta solo el análisis con datos existentes"""
        logger.info("🔍 Cargando datos existentes para análisis...")
        
        emails = self.risk_analyzer.load_processed_data()
        
        if not emails:
            return {'error': 'No processed data found'}
        
        nuclear_emails = self.risk_analyzer.identify_nuclear_emails(emails)
        stats = self.risk_analyzer.generate_statistics(emails)
        report = self.risk_analyzer.generate_report(emails, stats, nuclear_emails)
        report_path, summary_path = self.risk_analyzer.save_report(report)
        
        return {
            'success': True,
            'total_emails': len(emails),
            'nuclear_emails': len(nuclear_emails),
            'report_path': str(report_path),
            'summary_path': str(summary_path)
        }
    
    def visualize_only(self) -> dict:
        """Genera solo las visualizaciones con datos existentes"""
        logger.info("🎨 Generando visualizaciones con datos existentes...")
        
        emails = self.risk_analyzer.load_processed_data()
        
        if not emails:
            return {'error': 'No processed data found'}
        
        nuclear_emails = self.risk_analyzer.identify_nuclear_emails(emails)
        stats = self.risk_analyzer.generate_statistics(emails)
        attack_scenarios = self.risk_analyzer.identify_attack_scenarios(nuclear_emails)
        
        viz_paths = self.dashboard_generator.save_all_visualizations(
            stats, nuclear_emails, attack_scenarios
        )
        
        report = self.risk_analyzer.generate_report(emails, stats, nuclear_emails)
        html_report_path = self.dashboard_generator.generate_html_report(
            stats, nuclear_emails, report, attack_scenarios
        )
        
        return {
            'success': True,
            'viz_paths': {k: str(v) for k, v in viz_paths.items()},
            'html_report': str(html_report_path)
        }
    
    def _print_header(self):
        """Imprime cabecera del proyecto"""
        print("\n" + "="*70)
        print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║           🔥 PROYECTO FÉNIX - ACTIVADO 🔥                     ║
    ║                                                               ║
    ║         Análisis Forense de Correos Masivo                    ║
    ║         Sistema de Detección de Datos Sensibles               ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
        """)
        print("="*70 + "\n")
    
    def _print_footer(self):
        """Imprime pie del proyecto"""
        print("\n" + "="*70)
        print("    ✅ PROCESO COMPLETADO EXITOSAMENTE")
        print("="*70 + "\n")
    
    def _show_summary(self, all_results, nuclear_emails, stats, elapsed_time):
        """Muestra resumen del análisis"""
        print("\n" + "="*70)
        print("                    📊 RESUMEN DEL ANÁLISIS")
        print("="*70)
        
        print(f"\n📨 CORREOS PROCESADOS: {len(all_results):,}")
        print(f"☢️  CORREOS NUCLEARES:  {len(nuclear_emails):,}")
        print(f"⏱️  TIEMPO TOTAL:       {elapsed_time:.1f} segundos")
        print(f"⚡ VELOCIDAD:          {len(all_results)/elapsed_time:.1f} correos/seg" if elapsed_time > 0 else "")
        
        # Países
        countries = stats.get('countries', {}).get('distribution', {})
        print(f"\n🌎 PAÍSES AFECTADOS: {len(countries)}")
        if countries:
            top_countries = list(countries.items())[:5]
            for country, count in top_countries:
                print(f"   • {country}: {count:,} correos")
        
        # Distribución de riesgo
        print(f"\n⚠️  DISTRIBUCIÓN DE RIESGO:")
        risk_dist = stats.get('risk_distribution', {})
        for level, count in risk_dist.items():
            percentage = (count / len(all_results)) * 100 if all_results else 0
            bar = "█" * int(percentage / 5) + "░" * (20 - int(percentage / 5))
            print(f"   {level:15} [{bar}] {count:,} ({percentage:.1f}%)")
        
        # Hallazgos
        print(f"\n🔍 TIPOS DE DATOS DETECTADOS:")
        findings = stats.get('findings_summary', {}).get('count_by_category', {})
        for cat, count in list(findings.items())[:5]:
            print(f"   • {cat}: {count:,} hallazgos")
        
        # Adjuntos
        attachments = stats.get('attachments', {})
        print(f"\n📎 ADJUNTOS:")
        print(f"   • Con adjuntos: {attachments.get('with_attachments', 0):,}")
        print(f"   • Con PDFs:     {attachments.get('with_pdf', 0):,}")
        
        # Rutas de salida
        print(f"\n📁 ARCHIVOS GENERADOS:")
        print(f"   • Datos:     {PROCESSED_DIR}")
        print(f"   • Reportes:  {REPORTS_DIR}")
        print(f"   • Gráficos:  {GRAPHS_DIR}")
        
        # Top 5 nucleares
        if nuclear_emails:
            print("\n" + "="*70)
            print("              🔥 TOP 5 CORREOS NUCLEARES")
            print("="*70)
            
            for i, email in enumerate(nuclear_emails[:5], 1):
                print(f"\n{i}. ⚠️  RIESGO: {email.get('risk_score', 0)} ({email.get('risk_level', '')})")
                print(f"   📧 De: {email.get('from', '')[:60]}...")
                print(f"   📝 Asunto: {email.get('subject', '')[:50]}...")
                print(f"   🏳️  País: {email.get('country', 'Desconocido')}")
                
                findings = email.get('findings', {})
                if findings:
                    cats = [c for c in findings.keys() if c != 'PII_DENSITY'][:3]
                    print(f"   🔍 Categorías: {', '.join(cats)}")


def parse_arguments():
    """Parsea argumentos de línea de comandos"""
    parser = argparse.ArgumentParser(
        description='Proyecto Fénix - Sistema de Análisis Forense de Correos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python main.py                    # Menú interactivo
  python main.py --mode full        # Análisis completo
  python main.py --mode test        # Prueba con 1000 correos
  python main.py --mode test -n 500 # Prueba con 500 correos
  python main.py --mode analyze     # Solo análisis (datos existentes)
  python main.py --mode visualize   # Solo visualizaciones
        """
    )
    
    parser.add_argument(
        '--mode', '-m',
        type=str,
        choices=['full', 'test', 'analyze', 'visualize', 'interactive'],
        default='interactive',
        help='Modo de ejecución (default: interactive)'
    )
    
    parser.add_argument(
        '--sample-size', '-n',
        type=int,
        default=1000,
        help='Número de correos para modo test (default: 1000)'
    )
    
    parser.add_argument(
        '--parallel', '-p',
        action='store_true',
        help='Usar procesamiento paralelo'
    )
    
    parser.add_argument(
        '--no-viz',
        action='store_true',
        help='Omitir generación de visualizaciones'
    )
    
    parser.add_argument(
        '--theme',
        type=str,
        choices=['dark', 'light'],
        default='dark',
        help='Tema visual para gráficos (default: dark)'
    )
    
    return parser.parse_args()


def interactive_menu():
    """Muestra menú interactivo"""
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║           🔥 PROYECTO FÉNIX - ACTIVADO 🔥                     ║
    ║                                                               ║
    ║         Análisis Forense de Correos Masivo                    ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    
    print("\n🎯 SELECCIONA MODO DE EJECUCIÓN:\n")
    print("   1. 🚀 Análisis COMPLETO (todos los correos)")
    print("   2. 🧪 Prueba RÁPIDA (1,000 correos)")
    print("   3. 🔍 Solo ANÁLISIS (con datos existentes)")
    print("   4. 🎨 Solo VISUALIZACIONES")
    print("   5. ❌ Salir\n")
    
    try:
        choice = input("   Tu elección [1-5]: ").strip()
        return choice
    except KeyboardInterrupt:
        print("\n\n❌ Cancelado por el usuario")
        return "5"


def main():
    """Función principal"""
    # Crear directorios necesarios
    create_directories()
    
    # Parsear argumentos
    args = parse_arguments()
    
    # Crear instancia del proyecto
    fenix = FenixProject(theme=args.theme)
    
    if args.mode == 'interactive':
        # Menú interactivo
        choice = interactive_menu()
        
        if choice == "1":
            print("\n🚀 INICIANDO ANÁLISIS COMPLETO...")
            print("⚠️  Esto puede tomar tiempo dependiendo de la cantidad de correos")
            
            try:
                confirm = input("\n¿Continuar? (s/n): ").strip().lower()
                if confirm in ['s', 'si', 'sí', 'y', 'yes']:
                    result = fenix.run_pipeline(parallel=True)
                else:
                    print("❌ Análisis cancelado")
                    return
            except KeyboardInterrupt:
                print("\n❌ Cancelado")
                return
        
        elif choice == "2":
            print("\n🧪 INICIANDO PRUEBA RÁPIDA (1,000 correos)...")
            result = fenix.run_pipeline(sample_size=1000)
        
        elif choice == "3":
            print("\n🔍 EJECUTANDO SOLO ANÁLISIS...")
            result = fenix.analyze_only()
            
            if 'error' in result:
                print(f"❌ Error: {result['error']}")
                print("💡 Ejecuta primero un análisis completo o prueba rápida")
            else:
                print(f"✅ Análisis completado")
                print(f"   📄 Reporte: {result['report_path']}")
        
        elif choice == "4":
            print("\n🎨 GENERANDO VISUALIZACIONES...")
            result = fenix.visualize_only()
            
            if 'error' in result:
                print(f"❌ Error: {result['error']}")
                print("💡 Ejecuta primero un análisis completo o prueba rápida")
            else:
                print(f"✅ Visualizaciones generadas")
                print(f"   📄 Reporte HTML: {result['html_report']}")
        
        elif choice == "5":
            print("\n👋 ¡Hasta luego!")
            return
        
        else:
            print("❌ Opción no válida")
    
    elif args.mode == 'full':
        print("\n🚀 Ejecutando análisis completo...")
        result = fenix.run_pipeline(parallel=args.parallel, skip_viz=args.no_viz)
    
    elif args.mode == 'test':
        print(f"\n🧪 Ejecutando prueba con {args.sample_size} correos...")
        result = fenix.run_pipeline(
            sample_size=args.sample_size, 
            parallel=args.parallel,
            skip_viz=args.no_viz
        )
    
    elif args.mode == 'analyze':
        print("\n🔍 Ejecutando solo análisis...")
        result = fenix.analyze_only()
    
    elif args.mode == 'visualize':
        print("\n🎨 Generando visualizaciones...")
        result = fenix.visualize_only()


if __name__ == "__main__":
    main()
