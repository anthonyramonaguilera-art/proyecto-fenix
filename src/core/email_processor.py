"""
PROCESADOR DE EMAILS - Extrae y analiza correos EML
Proyecto Fénix - Análisis Forense de Correos Masivo
"""
import email
from email.header import decode_header
from email.utils import parsedate_to_datetime
import pdfplumber
import re
import json
import hashlib
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
import logging
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from tqdm import tqdm
import html2text
from bs4 import BeautifulSoup

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from config.settings import (
    RAW_EMAILS_DIR, PROCESSED_DIR, ProcessingConfig,
    PatternConfig, CountryConfig, AnalysisConfig
)

logger = logging.getLogger(__name__)


class EmailProcessor:
    """Procesa archivos EML y extrae contenido con análisis de riesgo"""
    
    def __init__(self):
        self.patterns = PatternConfig.PATTERNS
        self.countries = CountryConfig.COUNTRIES
        self.risk_weights = AnalysisConfig.RISK_WEIGHTS
        self.risk_thresholds = AnalysisConfig.RISK_THRESHOLDS
        self.html_converter = html2text.HTML2Text()
        self.html_converter.ignore_links = False
        self.html_converter.ignore_images = True
        
    def extract_email_metadata(self, eml_path: Path) -> Dict[str, Any]:
        """Extrae metadatos básicos del email"""
        try:
            with open(eml_path, 'rb') as f:
                msg = email.message_from_binary_file(f)
            
            return {
                'file_path': str(eml_path),
                'file_name': eml_path.name,
                'file_size': eml_path.stat().st_size,
                'file_hash': self.calculate_file_hash(eml_path),
                'message_id': msg.get('Message-ID', '').strip('<>'),
                'from': self.decode_header_value(msg.get('From', '')),
                'to': self.decode_header_value(msg.get('To', '')),
                'cc': self.decode_header_value(msg.get('Cc', '')),
                'bcc': self.decode_header_value(msg.get('Bcc', '')),
                'subject': self.decode_header_value(msg.get('Subject', '')),
                'date': self.parse_email_date(msg.get('Date', '')),
                'content_type': msg.get_content_type(),
                'has_attachments': self.has_attachments(msg),
                'reply_to': self.decode_header_value(msg.get('Reply-To', '')),
                'x_mailer': msg.get('X-Mailer', ''),
                'x_originating_ip': msg.get('X-Originating-IP', '')
            }
        except Exception as e:
            logger.error(f"Error extrayendo metadatos de {eml_path}: {e}")
            return {'file_path': str(eml_path), 'error': str(e)}
    
    def decode_header_value(self, header: str) -> str:
        """Decodifica valores de cabecera del email"""
        if not header:
            return ""
        
        try:
            decoded_parts = decode_header(header)
            result = ""
            for part, encoding in decoded_parts:
                if isinstance(part, bytes):
                    result += part.decode(encoding or 'utf-8', errors='ignore')
                else:
                    result += part
            return self.clean_header(result)
        except Exception:
            return self.clean_header(str(header))
    
    def extract_email_content(self, eml_path: Path) -> Dict[str, Any]:
        """Extrae contenido completo del email incluyendo adjuntos"""
        try:
            with open(eml_path, 'rb') as f:
                msg = email.message_from_binary_file(f)
            
            content = {
                'text_body': '',
                'html_body': '',
                'attachments': [],
                'embedded_images': [],
                'links': []
            }
            
            # Procesar cada parte del mensaje
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))
                
                # Texto plano
                if content_type == "text/plain" and "attachment" not in content_disposition:
                    payload = part.get_payload(decode=True)
                    if payload:
                        # Detectar encoding
                        charset = part.get_content_charset() or 'utf-8'
                        try:
                            content['text_body'] += payload.decode(charset, errors='ignore')
                        except:
                            content['text_body'] += payload.decode('utf-8', errors='ignore')
                
                # HTML
                elif content_type == "text/html" and "attachment" not in content_disposition:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        try:
                            html_content = payload.decode(charset, errors='ignore')
                        except:
                            html_content = payload.decode('utf-8', errors='ignore')
                        
                        content['html_body'] += html_content
                        
                        # Extraer enlaces
                        soup = BeautifulSoup(html_content, 'lxml')
                        for link in soup.find_all('a', href=True):
                            href = link.get('href', '')
                            if href and href.startswith(('http://', 'https://')):
                                content['links'].append({
                                    'url': href[:500],
                                    'text': link.get_text()[:100]
                                })
                        
                        # Convertir HTML a texto
                        content['text_body'] += self.html_converter.handle(html_content)
                
                # Adjuntos (incluyendo PDFs)
                elif part.get_filename():
                    filename = self.decode_header_value(part.get_filename())
                    payload = part.get_payload(decode=True)
                    
                    if payload:
                        attachment_info = {
                            'filename': filename,
                            'content_type': content_type,
                            'size': len(payload),
                            'hash': hashlib.md5(payload).hexdigest()
                        }
                        
                        # Procesar PDFs para extraer texto
                        if filename.lower().endswith('.pdf') and len(payload) < ProcessingConfig.MAX_PDF_SIZE:
                            try:
                                pdf_text = self.extract_text_from_pdf(payload)
                                attachment_info['extracted_text'] = pdf_text[:50000]  # Limitar tamaño
                                attachment_info['pdf_pages'] = self.count_pdf_pages(payload)
                            except Exception as e:
                                logger.warning(f"Error extrayendo PDF {filename}: {e}")
                                attachment_info['extracted_text'] = ''
                                attachment_info['pdf_error'] = str(e)
                        
                        content['attachments'].append(attachment_info)
            
            return content
            
        except Exception as e:
            logger.error(f"Error extrayendo contenido de {eml_path}: {e}")
            return {'error': str(e)}
    
    def extract_text_from_pdf(self, pdf_content: bytes) -> str:
        """Extrae texto de archivos PDF preservando estructura"""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp.write(pdf_content)
            tmp_path = tmp.name
        
        try:
            full_text = ""
            with pdfplumber.open(tmp_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    # Extraer texto
                    text = page.extract_text()
                    if text:
                        full_text += f"\n--- Página {page_num} ---\n"
                        full_text += text + "\n"
                    
                    # Extraer tablas
                    tables = page.extract_tables()
                    for table_idx, table in enumerate(tables):
                        if table:
                            full_text += f"\n[TABLA {table_idx + 1}]\n"
                            for row in table:
                                if row:
                                    full_text += "| " + " | ".join(str(cell) if cell else "" for cell in row) + " |\n"
                            full_text += "[/TABLA]\n"
            
            return full_text
        except Exception as e:
            logger.error(f"Error procesando PDF: {e}")
            return ""
        finally:
            # Limpiar archivo temporal
            try:
                Path(tmp_path).unlink()
            except:
                pass
    
    def count_pdf_pages(self, pdf_content: bytes) -> int:
        """Cuenta páginas de un PDF"""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp.write(pdf_content)
            tmp_path = tmp.name
        
        try:
            with pdfplumber.open(tmp_path) as pdf:
                return len(pdf.pages)
        except:
            return 0
        finally:
            try:
                Path(tmp_path).unlink()
            except:
                pass
    
    def analyze_content_risk(self, content: Dict[str, Any], metadata: Dict[str, Any] = None) -> Tuple[int, str, Dict]:
        """Analiza contenido y calcula puntaje de riesgo"""
        risk_score = 0
        findings = {}
        
        # Combinar todo el texto para análisis
        all_text = content.get('text_body', '') + " " + content.get('html_body', '')
        
        # Agregar texto de adjuntos
        for attachment in content.get('attachments', []):
            all_text += " " + attachment.get('extracted_text', '')
        
        # Agregar metadatos relevantes
        if metadata:
            all_text += " " + metadata.get('subject', '')
            all_text += " " + metadata.get('from', '')
        
        # Buscar patrones de datos sensibles
        for category, category_data in self.patterns.items():
            category_findings = []
            weight = category_data['weight']
            
            for pattern in category_data['patterns']:
                try:
                    matches = re.findall(pattern, all_text, re.IGNORECASE | re.MULTILINE)
                    if matches:
                        # Limpiar y filtrar matches
                        clean_matches = []
                        for match in matches[:20]:  # Limitar a 20 por patrón
                            if isinstance(match, tuple):
                                match = match[0] if match[0] else match[-1]
                            if match and len(str(match)) > 2:
                                clean_matches.append(str(match)[:100])  # Limitar longitud
                        
                        if clean_matches:
                            category_findings.extend(clean_matches)
                            risk_score += len(clean_matches) * weight
                except Exception as e:
                    logger.debug(f"Error con patrón {pattern}: {e}")
            
            if category_findings:
                # Eliminar duplicados preservando orden
                unique_findings = list(dict.fromkeys(category_findings))
                findings[category] = {
                    'count': len(unique_findings),
                    'samples': unique_findings[:5],  # Guardar solo 5 ejemplos
                    'weight': weight
                }
        
        # Bonificación por densidad de datos PII
        pii_count = self.count_pii(all_text)
        if pii_count > 0:
            risk_score += min(pii_count * 10, 200)
            findings['PII_DENSITY'] = {
                'count': pii_count,
                'samples': [],
                'weight': 10
            }
        
        # Bonificación por PDFs con datos sensibles
        pdf_risk = sum(
            50 for a in content.get('attachments', [])
            if a.get('extracted_text') and len(a.get('extracted_text', '')) > 1000
        )
        risk_score += pdf_risk
        
        # Normalizar puntaje (0-1000)
        risk_score = min(risk_score, 1000)
        
        # Determinar nivel de riesgo
        risk_level = self.determine_risk_level(risk_score)
        
        return risk_score, risk_level, findings
    
    def detect_country(self, text: str, from_email: str) -> Tuple[str, float]:
        """Detecta país de origen con múltiples métodos y confianza"""
        text_lower = text.lower()
        from_lower = from_email.lower()
        
        country_scores = {}
        
        for country, data in self.countries.items():
            score = 0
            
            # Método 1: TLD del email (peso alto)
            for tld in data['tlds']:
                if tld in from_lower:
                    score += 50
                    break
            
            # Método 2: Instituciones mencionadas (peso muy alto)
            for institution in data['institutions']:
                if institution.lower() in text_lower:
                    score += 40
            
            # Método 3: Patrones de identificación (peso alto)
            for pattern in data['id_patterns']:
                if re.search(pattern, text):
                    score += 30
                    break
            
            # Método 4: Palabras clave específicas (peso medio)
            for keyword in data['keywords']:
                if keyword.lower() in text_lower:
                    score += 10
            
            # Método 5: Moneda (peso bajo)
            for currency in data['currency']:
                if currency.lower() in text_lower:
                    score += 5
            
            if score > 0:
                country_scores[country] = score
        
        if country_scores:
            best_country = max(country_scores, key=country_scores.get)
            max_score = country_scores[best_country]
            confidence = min(max_score / 100, 1.0)  # Normalizar a 0-1
            return best_country, confidence
        
        return "Desconocido", 0.0
    
    def count_pii(self, text: str) -> int:
        """Cuenta datos personales identificables"""
        count = 0
        
        # Números de identificación (genéricos)
        count += len(re.findall(r'\b\d{7,11}\b', text))
        
        # Email addresses
        count += len(re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text))
        
        # Teléfonos (varios formatos internacionales)
        phone_patterns = [
            r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',
            r'\b\d{2}[-.\s]?\d{4}[-.\s]?\d{4}\b',
            r'\b\+\d{1,3}[-.\s]?\d{8,12}\b'
        ]
        
        for pattern in phone_patterns:
            count += len(re.findall(pattern, text))
        
        # Fechas de nacimiento
        count += len(re.findall(r'\b\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}\b', text))
        
        return count
    
    def determine_risk_level(self, score: int) -> str:
        """Determina nivel de riesgo basado en puntaje"""
        if score >= self.risk_thresholds['CRITICAL']:
            return 'CRÍTICO'
        elif score >= self.risk_thresholds['HIGH']:
            return 'ALTO'
        elif score >= self.risk_thresholds['MEDIUM']:
            return 'MEDIO'
        elif score >= self.risk_thresholds['LOW']:
            return 'BAJO'
        else:
            return 'INSIGNIFICANTE'
    
    def process_single_email(self, eml_path: Path) -> Optional[Dict]:
        """Procesa un solo correo EML completo"""
        try:
            logger.debug(f"Procesando: {eml_path.name}")
            
            # Verificar tamaño
            if eml_path.stat().st_size > ProcessingConfig.MAX_EMAIL_SIZE:
                logger.warning(f"Archivo muy grande, saltando: {eml_path.name}")
                return None
            
            # Extraer metadatos
            metadata = self.extract_email_metadata(eml_path)
            if 'error' in metadata:
                return None
            
            # Extraer contenido
            content = self.extract_email_content(eml_path)
            if 'error' in content:
                content = {'text_body': '', 'html_body': '', 'attachments': [], 'links': []}
            
            # Detectar país
            combined_text = content.get('text_body', '') + content.get('html_body', '')
            country, country_confidence = self.detect_country(
                combined_text,
                metadata.get('from', '')
            )
            
            # Analizar riesgo
            risk_score, risk_level, findings = self.analyze_content_risk(content, metadata)
            
            # Extraer dominio del remitente
            from_email = metadata.get('from', '')
            sender_domain = ''
            email_match = re.search(r'@([a-zA-Z0-9.-]+)', from_email)
            if email_match:
                sender_domain = email_match.group(1).lower()
            
            # Combinar resultados
            result = {
                **metadata,
                'sender_domain': sender_domain,
                'country': country,
                'country_confidence': country_confidence,
                'risk_score': risk_score,
                'risk_level': risk_level,
                'findings': findings,
                'findings_categories': list(findings.keys()),
                'total_findings_count': sum(f.get('count', 0) for f in findings.values()),
                'text_preview': combined_text[:1000] + "..." if len(combined_text) > 1000 else combined_text,
                'text_length': len(combined_text),
                'attachment_count': len(content.get('attachments', [])),
                'attachments_info': [
                    {
                        'filename': a.get('filename', ''),
                        'size': a.get('size', 0),
                        'content_type': a.get('content_type', '')
                    }
                    for a in content.get('attachments', [])
                ],
                'has_pdf': any(a.get('filename', '').lower().endswith('.pdf') for a in content.get('attachments', [])),
                'links_count': len(content.get('links', [])),
                'processing_date': datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error procesando {eml_path}: {e}")
            return None
    
    def process_batch(self, eml_files: List[Path], show_progress: bool = True) -> List[Dict]:
        """Procesa un lote de correos"""
        results = []
        
        iterator = tqdm(eml_files, desc="Procesando correos", unit="email") if show_progress else eml_files
        
        for eml_file in iterator:
            result = self.process_single_email(eml_file)
            if result:
                results.append(result)
        
        return results
    
    def process_batch_parallel(self, eml_files: List[Path], max_workers: int = None) -> List[Dict]:
        """Procesa correos en paralelo usando ThreadPool"""
        if max_workers is None:
            max_workers = ProcessingConfig.MAX_WORKERS
        
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self.process_single_email, eml_file): eml_file
                for eml_file in eml_files
            }
            
            for future in tqdm(as_completed(futures), total=len(futures), desc="Procesando en paralelo"):
                try:
                    result = future.result(timeout=ProcessingConfig.TIMEOUT_PER_EMAIL)
                    if result:
                        results.append(result)
                except Exception as e:
                    eml_file = futures[future]
                    logger.error(f"Error procesando {eml_file}: {e}")
        
        return results
    
    def find_all_eml_files(self, directory: Path = None) -> List[Path]:
        """Encuentra todos los archivos EML recursivamente"""
        if directory is None:
            directory = RAW_EMAILS_DIR
        
        eml_files = []
        
        for ext in ProcessingConfig.VALID_EXTENSIONS:
            eml_files.extend(directory.rglob(f"*{ext}"))
        
        # Filtrar por tamaño máximo
        eml_files = [
            f for f in eml_files 
            if f.is_file() and f.stat().st_size <= ProcessingConfig.MAX_EMAIL_SIZE
        ]
        
        return sorted(set(eml_files))
    
    def calculate_file_hash(self, file_path: Path) -> str:
        """Calcula hash MD5 del archivo"""
        hasher = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    def clean_header(self, header: str) -> str:
        """Limpia encabezados de email"""
        if not header:
            return ""
        
        # Remover espacios extra y caracteres problemáticos
        header = re.sub(r'\s+', ' ', header.strip())
        
        # Remover caracteres de control
        header = ''.join(c for c in header if ord(c) >= 32 or c in '\n\r\t')
        
        return header[:500]  # Limitar longitud
    
    def parse_email_date(self, date_str: str) -> str:
        """Intenta parsear fecha del email"""
        if not date_str:
            return ""
        
        try:
            dt = parsedate_to_datetime(date_str)
            return dt.isoformat()
        except Exception:
            # Intentar otros formatos comunes
            date_formats = [
                "%a, %d %b %Y %H:%M:%S %z",
                "%d %b %Y %H:%M:%S %z",
                "%Y-%m-%d %H:%M:%S",
                "%d/%m/%Y %H:%M:%S"
            ]
            
            for fmt in date_formats:
                try:
                    dt = datetime.strptime(date_str.strip(), fmt)
                    return dt.isoformat()
                except:
                    continue
            
            return date_str[:50]
    
    def has_attachments(self, msg) -> bool:
        """Verifica si el email tiene adjuntos"""
        for part in msg.walk():
            if part.get_filename():
                return True
        return False
    
    def save_results(self, results: List[Dict], filename: str = None) -> Path:
        """Guarda resultados en archivo JSON"""
        if filename is None:
            filename = f"processed_emails_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        output_path = PROCESSED_DIR / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)
        
        logger.info(f"💾 Resultados guardados: {output_path}")
        
        return output_path


# Función de utilidad para procesamiento desde línea de comandos
def main():
    """Función principal para pruebas"""
    from config.settings import LogConfig
    LogConfig.setup_logging()
    
    processor = EmailProcessor()
    
    print("\n📂 Buscando correos...")
    eml_files = processor.find_all_eml_files()
    print(f"✅ Encontrados {len(eml_files):,} archivos")
    
    if eml_files:
        # Procesar muestra
        sample = eml_files[:10]
        print(f"\n⚙️  Procesando muestra de {len(sample)} correos...")
        
        results = processor.process_batch(sample)
        
        print(f"\n✅ Procesados {len(results)} correos exitosamente")
        
        if results:
            # Mostrar resumen
            risk_levels = {}
            for r in results:
                level = r.get('risk_level', 'DESCONOCIDO')
                risk_levels[level] = risk_levels.get(level, 0) + 1
            
            print("\n📊 Distribución de riesgo:")
            for level, count in sorted(risk_levels.items()):
                print(f"   • {level}: {count}")


if __name__ == "__main__":
    main()
