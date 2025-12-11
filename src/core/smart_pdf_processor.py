"""
PROCESADOR INTELIGENTE DE PDFs - Motor Quirúrgico
Proyecto Fénix V2 - Solo extrae PDFs con contenido crítico
AHORRA: 18-20 horas de procesamiento
"""
import pdfplumber
import tempfile
from pathlib import Path
import logging
import re
from typing import Dict, Optional, Tuple

logger = logging.getLogger(__name__)


class SmartPDFProcessor:
    """Procesador inteligente que solo extrae PDFs críticos"""
    
    # Keywords que indican contenido de alto valor
    CRITICAL_KEYWORDS = [
        # FINANCIERO
        'póliza', 'poliza', 'solicitud', 'contrato', 'transferencia',
        'cuenta','tarjeta', 'crédito', 'credito', 'préstamo', 'prestamo',
        'cbu', 'cvu', 'clabe', 'swift', 'iban',
        
        # LEGAL/MULTAS
        'multa', 'infracción', 'infraccion', 'juzgado', 'demanda',
        'citación', 'citacion', 'sentencia', 'embargo',
        
        # IDENTIDAD
        'dni', 'cuit', 'cuil', 'rut', 'rfc', 'curp', 'cpf',
        'pasaporte', 'cédula', 'cedula', 'identidad',
        
        # DOCUMENTOS OFICIALES
        'factura', 'resumen', 'extracto', 'comprobante',
        'certificado', 'constancia', 'acta',
        
        # TRANSPORTE
        'pasaje', 'boleto', 'itinerario', 'viaje',
        
        # SEGUROS
        'asegurado', 'cobertura', 'prima', 'siniestro',
        'patente', 'vehículo', 'vehiculo', 'rodado'
    ]
    
    # Patrones que indican escaneo de documentos
    SCAN_INDICATORS = [
        'foto', 'imagen', 'escaneo', 'scan', 'digitalización',
        'digitalizado', 'copia certificada', 'firma autógrafa',
        'huella digital', 'huella dactilar', 'thumb', 'biométrico'
    ]
    
    def __init__(self):
        self.stats = {
            'total_checked': 0,
            'pdfs_extracted': 0,
            'pdfs_skipped': 0,
            'scans_detected': 0
        }
    
    def should_extract_pdf(self, subject: str, body_preview: str, sender: str) -> Tuple[bool, str]:
        """
        Decide si vale la pena extraer el PDF basado en el contexto del email
        
        Returns:
            (should_extract: bool, reason: str)
        """
        combined_text = f"{subject} {body_preview} {sender}".lower()
        
        # Verificar keywords críticas
        matched_keywords = []
        for keyword in self.CRITICAL_KEYWORDS:
            if keyword in combined_text:
                matched_keywords.append(keyword)
        
        if matched_keywords:
            reason = f"Keywords críticas: {', '.join(matched_keywords[:3])}"
            return True, reason
        
        # Si no hay keywords, es probablemente spam genérico
        return False, "No contiene keywords críticas - probablemente spam"
    
    def extract_pdf_smart(self, pdf_content: bytes, context: Dict) -> Optional[Dict]:
        """
        Extrae PDF solo si el contexto indica que es crítico
        
        Args:
            pdf_content: contenido binario del PDF
            context: {'subject': str, 'body_preview': str, 'sender': str}
        
        Returns:
            Dict con texto extraído o None si se saltó
        """
        self.stats['total_checked'] += 1
        
        # Decisión: ¿extraer o saltar?
        should_extract, reason = self.should_extract_pdf(
            context.get('subject', ''),
            context.get('body_preview', ''),
            context.get('sender', '')
        )
        
        if not should_extract:
            self.stats['pdfs_skipped'] += 1
            logger.debug(f"PDF saltado: {reason}")
            return None
        
        # EXTRAER PDF
        self.stats['pdfs_extracted'] += 1
        logger.info(f"✅ EXTRAYENDO PDF: {reason}")
        
        try:
            extracted_data = self._extract_pdf_content(pdf_content)
            
            # Detectar si es escaneo
            is_scan = self._is_scanned_document(extracted_data['text'])
            if is_scan:
                self.stats['scans_detected'] += 1
                extracted_data['is_scan'] = True
                extracted_data['scan_indicators'] = [
                    ind for ind in self.SCAN_INDICATORS 
                    if ind in extracted_data['text'].lower()
                ]
                logger.warning(f"⚠️  ESCANEO DETECTADO - Posible foto de documento")
            
            extracted_data['extraction_reason'] = reason
            return extracted_data
            
        except Exception as e:
            logger.error(f"Error extrayendo PDF: {e}")
            return None
    
    def _extract_pdf_content(self, pdf_content: bytes) -> Dict:
        """Extrae contenido del PDF (texto + tablas)"""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp.write(pdf_content)
            tmp_path = tmp.name
        
        try:
            full_text = ""
            tables_found = []
            
            with pdfplumber.open(tmp_path) as pdf:
                page_count = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, 1):
                    # Texto
                    text = page.extract_text()
                    if text:
                        full_text += f"\\n--- Página {page_num} ---\\n{text}\\n"
                    
                    # Tablas
                    tables = page.extract_tables()
                    for table_idx, table in enumerate(tables):
                        if table:
                            table_text = "\\n".join([" | ".join(str(cell) or "" for cell in row) for row in table])
                            tables_found.append({
                                'page': page_num,
                                'table_num': table_idx + 1,
                                'content': table_text[:500]  # Limitar tamaño
                            })
            
            return {
                'text': full_text[:20000],  # Límite 20K caracteres
                'page_count': page_count,
                'tables_count': len(tables_found),
                'tables': tables_found,
                'is_scan': False
            }
        
        finally:
            try:
                Path(tmp_path).unlink()
            except:
                pass
    
    def _is_scanned_document(self, text: str) -> bool:
        """Detecta si el PDF es un escaneo de documento físico"""
        text_lower = text.lower()
        
        # Método 1: Buscar indicadores de escaneo
        scan_count = sum(1 for indicator in self.SCAN_INDICATORS if indicator in text_lower)
        if scan_count >= 2:
            return True
        
        # Método 2: Densidad de texto baja (típico de OCR malo)
        if len(text) < 100 and 'page' in text_lower:
            return True
        
        # Método 3: Palabras clave de documentos físicos
        physical_doc_keywords = ['firma autógrafa', 'huella', 'sello', 'timbre']
        if any(kw in text_lower for kw in physical_doc_keywords):
            return True
        
        return False
    
    def get_stats(self) -> Dict:
        """Retorna estadísticas del procesamiento"""
        efficiency = 0
        if self.stats['total_checked'] > 0:
            efficiency = (self.stats['pdfs_skipped'] / self.stats['total_checked']) * 100
        
        return {
            **self.stats,
            'efficiency_percent': round(efficiency, 1),
            'time_saved_estimate_hours': round((self.stats['pdfs_skipped'] * 0.5) / 60, 1)
        }
    
    def print_stats(self):
        """Imprime estadísticas en consola"""
        stats = self.get_stats()
        print("\\n" + "="*60)
        print("📊 SMART PDF PROCESSOR - ESTADÍSTICAS")
        print("="*60)
        print(f"PDFs verificados:      {stats['total_checked']:,}")
        print(f"PDFs extraídos:        {stats['pdfs_extracted']:,} (CRÍTICOS)")
        print(f"PDFs saltados:         {stats['pdfs_skipped']:,} (SPAM)")
        print(f"Escaneos detectados:   {stats['scans_detected']:,} (⚠️  ALTO RIESGO)")
        print(f"Eficiencia:            {stats['efficiency_percent']:.1f}% saltados")
        print(f"⏱️  Tiempo ahorrado:     ~{stats['time_saved_estimate_hours']:.1f} horas")
        print("="*60 + "\\n")


# Función de utilidad
def create_smart_processor() -> SmartPDFProcessor:
    """Factory para crear procesador inteligente"""
    return SmartPDFProcessor()
