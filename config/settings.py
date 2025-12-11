"""
CONFIGURACIÓN PRINCIPAL - PROYECTO FÉNIX
Sistema de Análisis Forense de Correos Masivo
"""
import os
from pathlib import Path
from datetime import datetime
import logging

# Directorios base
BASE_DIR = Path(__file__).resolve().parent.parent

# Directorios de datos
DATA_DIR = BASE_DIR / "data"
RAW_EMAILS_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = DATA_DIR / "reports"
EXPORTS_DIR = DATA_DIR / "exports"

# Directorios de assets
ASSETS_DIR = BASE_DIR / "assets"
MAPS_DIR = ASSETS_DIR / "maps"
GRAPHS_DIR = ASSETS_DIR / "graphs"
SCREENS_DIR = ASSETS_DIR / "screenshots"

# Directorios de logs
LOGS_DIR = BASE_DIR / "logs"


class ProcessingConfig:
    """Configuración del procesamiento paralelo"""
    CHUNK_SIZE = 1000  # Correos por lote
    MAX_WORKERS = 4    # Procesos paralelos (ajustar según CPU)
    TIMEOUT_PER_EMAIL = 30  # segundos máximo por correo
    
    # Extensiones de archivo válidas
    VALID_EXTENSIONS = ['.eml', '.msg', '.txt', '.email']
    
    # Tamaños máximos
    MAX_EMAIL_SIZE = 50 * 1024 * 1024  # 50MB
    MAX_PDF_SIZE = 10 * 1024 * 1024    # 10MB


class AnalysisConfig:
    """Configuración del análisis de riesgo"""
    # Umbrales de riesgo
    RISK_THRESHOLDS = {
        'LOW': 300,
        'MEDIUM': 600,
        'HIGH': 800,
        'CRITICAL': 900
    }
    
    # Ponderaciones por categoría
    RISK_WEIGHTS = {
        'CREDENTIALS': 100,      # Claves, tokens
        'FINANCIAL': 95,         # CBU, tarjetas, cuentas
        'LEGAL': 90,             # Multas, demandas, embargos
        'MEDICAL': 95,           # Diagnósticos, historias clínicas
        'IDENTITY': 85,          # DNI, pasaportes, direcciones
        'LOCATION': 75,          # Ubicaciones precisas
        'COMMUNICATIONS': 60,    # Correos, teléfonos
        'OTHER_PII': 70          # Otros datos personales
    }


class CountryConfig:
    """Configuración específica por país LATAM"""
    
    COUNTRIES = {
        'Argentina': {
            'code': 'AR',
            'tlds': ['.ar', '.com.ar', '.gob.ar', '.gov.ar'],
            'id_patterns': [r'\b\d{7,8}\b', r'\b\d{2}-\d{8}-\d{1}\b'],  # DNI, CUIT
            'currency': ['$', 'ARS', 'pesos', 'pesos argentinos'],
            'institutions': [
                # GOBIERNO NACIONAL
                'AFIP', 'ANSES', 'RENAPER', 'PAMI', 'IGJ', 'CNV', 'SSN',
                'Ministerio de Economía', 'Ministerio del Interior', 'ARBA',
                'Administración de Infracciones', 'Migraciones', 'Aduana',
                
                # BANCOS PRINCIPALES (detectados en análisis)
                'Banco Nación', 'Banco Santander Rio', 'Banco Galicia', 'BBVA',
                'Banco Macro', 'Banco Supervielle', 'Banco Patagonia',
                'ICBC', 'Banco Ciudad', 'Banco Provincia', 'HSBC',
                'Credicoop', 'Banco Comafi', 'Banco Piano', 'Brubank',
                'Mercado Pago', 'Ualá', 'Naranja X', 'BACS',
                
                # ENTIDADES FINANCIERAS
                'BCRA', 'Banco Central', 'UIF', 'CNV',
                
                # OBRAS SOCIALES Y SALUD
                'OSDE', 'Swiss Medical', 'Galeno', 'IOMA', 'OSPF',
                'OSECAC', 'OSDOP', 'OSPE', 'Sancor Salud', 'Medifé',
                
                # ASEGURADORAS (detectadas)
                'Zurich', 'Mercantil Andina', 'La Caja', 'Federación Patronal',
                'Allianz', 'Sancor Seguros', 'Río Uruguay', 'Provincia Seguros',
                'Nación Seguros', 'Galicia Seguros', 'Mapfre', 'Berkley',
                
                # TELECOMUNICACIONES
                'Telecom', 'Movistar', 'Claro', 'Personal', 'Tuenti',
                'Fibertel', 'Cablevision', 'Flow', 'DirecTV',
                
                # SERVICIOS PÚBLICOS
                'Edenor', 'Edesur', 'Metrogas', 'Camuzzi', 'Aysa',
                'Aguas Argentinas', 'Edelap', 'EPEC',
                
                # MUNICIPIOS Y COMUNAS
                'Gobierno de Buenos Aires', 'Municipalidad de Córdoba',
                'Ciudad de Buenos Aires', 'Rosario', 'Mendoza',
                'La Plata', 'AGIP CABA', 'Rentas CABA',
                
                # TRANSPORTE
                'Flecha Bus', 'Chevallier', 'Via Bariloche', 'Andesmar',
                'SUBE', 'Metrovías', 'Aerolíneas Argentinas',
                
                # JUSTICIA Y LEGAL
                'Poder Judicial', 'Juzgado', 'Fiscalía', 'Defensoría',
                'Ministerio Público', 'Colegio de Abogados'
            ],
            'keywords': ['DNI', 'CUIT', 'CUIL', 'CDI', 'Monotributo', 'IIBB', 'CBU', 
                        'CVU', 'SUBE', 'Resumen', 'Vencimiento', 'Factura']
        },
        'Chile': {
            'code': 'CL',
            'tlds': ['.cl'],
            'id_patterns': [r'\b\d{7,8}-[0-9Kk]\b'],  # RUT
            'currency': ['$', 'CLP', 'pesos chilenos', 'UF'],
            'institutions': ['SII', 'Fonasa', 'BancoEstado', 'Isapre', 'AFP',
                           'Banco de Chile', 'Banco Santander Chile'],
            'keywords': ['RUT', 'ROL Único Tributario', 'boleta', 'Previred']
        },
        'Colombia': {
            'code': 'CO',
            'tlds': ['.co', '.com.co', '.gov.co'],
            'id_patterns': [r'\b\d{6,10}\b', r'\b\d{3}\.\d{3}\.\d{3}\b'],  # Cédula
            'currency': ['$', 'COP', 'pesos colombianos'],
            'institutions': [
                # GOBIERNO NACIONAL
                'DIAN', 'Sisbén', 'Registraduría', 'Migración Colombia',
                'Supersalud', 'Superfinanciera', 'SIC', 'Contraloría',
                'Procuraduría', 'Ministerio de Hacienda',
                
                # ALCALDÍAS Y MUNICIPIOS (detectado: Tigo)
                'Alcaldía de Bogotá', 'Secretaría de Hacienda Bogotá',
                'Alcaldía de Medellín', 'Alcaldía de Cali',
                'Alcaldía de Barranquilla', 'Alcaldía de Cartagena',
                
                # BANCOS PRINCIPALES
                'Bancolombia', 'Davivienda', 'Banco de Bogotá', 'BBVA Colombia',
                'Banco Popular', 'Banco Occidente', 'Banco AV Villas',
                'Banco Agrario', 'Colpatria', 'Banco Caja Social',
                'Nequi', 'Daviplata', 'Banco Falabella', 'Scotiabank Colpatria',
                
                # EPS Y SALUD
                'Sura EPS', 'Sanitas', 'Compensar', 'Cafesalud',
                'Nueva EPS', 'Famisanar', 'Coomeva', 'Medimás',
                'Salud Total', 'Cruz Blanca', 'SOS',
                
                # PENSIONES Y CESANTÍAS
                'COLPENSIONES', 'Porvenir', 'Protección', 'Colfondos',
                'Old Mutual', 'Skandia',
                
                # TELECOMUNICACIONES (detectado)
                'Tigo', 'Claro', 'Movistar', 'WOM', 'ETB', 'DirecTV',
                
                # SERVICIOS PÚBLICOS
                'Codensa', 'Enel', 'EPM', 'Acueducto Bogotá',
                'Gas Natural', 'Vanti',
                
                # TRANSPORTE
                'TransMilenio', 'Metro de Medellín', 'Avianca',
                'LATAM', 'Wingo'
            ],
            'keywords': ['Cédula', 'NIT', 'NUIP', 'EPS', 'Cédula de Ciudadanía',
                        'Radicado', 'Facturas', 'Recibo', 'Paz y Salvo']
        },
        'México': {
            'code': 'MX',
            'tlds': ['.mx', '.com.mx', '.gob.mx'],
            'id_patterns': [r'\b[A-Z]{4}\d{6}[A-Z0-9]{3}\b', r'\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]{2}\b'],  # RFC, CURP
            'currency': ['$', 'MXN', 'pesos mexicanos', 'pesos'],
            'institutions': ['SAT', 'IMSS', 'ISSSTE', 'Banorte', 'BBVA México',
                           'Banco Azteca', 'Santander México', 'Infonavit'],
            'keywords': ['RFC', 'CURP', 'INE', 'NSS', 'CLABE', 'Credencial para votar']
        },
        'Brasil': {
            'code': 'BR',
            'tlds': ['.br', '.com.br', '.gov.br'],
            'id_patterns': [r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b', r'\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b'],  # CPF, CNPJ
            'currency': ['R$', 'BRL', 'reais', 'real'],
            'institutions': ['Receita Federal', 'Caixa', 'Banco do Brasil', 'Itaú',
                           'Bradesco', 'Nubank', 'INSS'],
            'keywords': ['CPF', 'CNPJ', 'RG', 'PIS', 'PASEP', 'Carteira de Trabalho']
        },
        'Perú': {
            'code': 'PE',
            'tlds': ['.pe', '.com.pe', '.gob.pe'],
            'id_patterns': [r'\b\d{8}\b', r'\b\d{11}\b'],  # DNI, RUC
            'currency': ['S/', 'S/.', 'PEN', 'soles', 'nuevo sol'],
            'institutions': [
                # GOBIERNO
                'SUNAT', 'Essalud', 'RENIEC', 'Migraciones',
                'Ministerio de Economía', 'SBS', 'SUNARP',
                
                # BANCOS
                'BCP', 'Interbank', 'BBVA Perú', 'Scotiabank Perú',
                'Banco de la Nación', 'Banco Pichincha Perú',
                'BANBIF', 'Banco Falabella', 'Yape', 'Plin',
                
                # PENSIONES
                'ONP', 'AFP Integra', 'AFP Prima', 'AFP Profuturo', 'AFP Habitat',
                
                # TELCOS
                'Claro Perú', 'Movistar Perú', 'Entel', 'Bitel',
                
                # SERVICIOS
                'Luz del Sur', 'Enel Perú',  'Sedapal'
            ],
            'keywords': ['DNI', 'RUC', 'Carné de extranjería', 'Partida de nacimiento',
                        'Boleta', 'Comprobante']
        },
        'Ecuador': {
            'code': 'EC',
            'tlds': ['.ec', '.com.ec', '.gob.ec'],
            'id_patterns': [r'\b\d{10}\b', r'\b\d{13}\b'],  # Cédula, RUC
            'currency': ['$', 'USD', 'dólares'],
            'institutions': [
                # GOBIERNO
                'SRI', 'IESS', 'Registro Civil', 'Ministerio de Salud',
                'Ministerio de Finanzas', 'ARCH', 'ANT',
                
                # BANCOS (detectado: Banco Guayaquil)
                'Banco Pichincha', 'Banco Guayaquil', 'Produbanco',
                'Banco del Pacífico', 'Banco Internacional', 'Banco Bolivariano',
                'Banco Austro', 'Banco Machala', 'Ban Ecuador',
                
                # SEGUROS
                'Seguros Equinoccial', 'Seguros Colonial',
                
                # TELCOS
                'CNT', 'Claro Ecuador', 'Movistar Ecuador',
                
                # SERVICIOS
                'EMELEC', 'CNEL', 'EMAPA', 'ETAPA'
            ],
            'keywords': ['Cédula', 'RUC', 'Papeleta de votación', 'RISE']
        },
        'Venezuela': {
            'code': 'VE',
            'tlds': ['.ve', '.com.ve', '.gob.ve'],
            'id_patterns': [r'\b[VEJPGvejpg]-?\d{5,8}\b'],  # Cédula, RIF
            'currency': ['Bs', 'Bs.', 'VES', 'bolívares', '$', 'USD'],
            'institutions': [
                # GOBIERNO NACIONAL (críticos detectados)
                'SENIAT', 'SAIME', 'IVSS', 'CNE', 'SUNDEE',
                'Contraloría General', 'Ministerio del Poder Popular',
                'Aduanas de Venezuela', 'CADIVI', 'CENCOEX',
                
                # ALCALDÍAS Y MUNICIPIOS
                'Alcaldía de Caracas', 'Alcaldía de Maracaibo',
                'Alcaldía de Valencia', 'Alcaldía de Barquisimeto',
                'SENIAT Caracas', 'SENIAT Zulia',
                
                # BANCOS (detectados: Banesco, Venezolano, Provincial)
                'Banco de Venezuela', 'Banesco', 'Mercantil', 'Provincial',
                'Banco Bicentenario', 'Banco Venezolano de Crédito',
                'Banco del Tesoro', 'Bancaribe', 'BOD', 'Exterior',
                'Banco Nacional de Crédito', 'BFC', 'Sofitasa',
                '100% Banco', 'Activo', 'Banco Plaza',
                
                # TELECOMUNICACIONES
                'Movistar Venezuela', 'Digitel', 'CANTV', 'Inter',
                
                # SERVICIOS PÚBLICOS
                'CORPOELEC', 'Hidrocapital', 'PDVSA Gas',
                
                # TRANSPORTE
                'Conviasa', 'Venezolana', 'IPOSTEL'
            ],
            'keywords': ['Cédula', 'RIF', 'Carnet de la patria', 'NIT',
                        'Planilla', 'Declaración', 'IVA', 'ISLR']
        },
        'Uruguay': {
            'code': 'UY',
            'tlds': ['.uy', '.com.uy', '.gub.uy'],
            'id_patterns': [r'\b\d{7,8}\b', r'\b\d{12}\b'],  # CI, RUT
            'currency': ['$', '$U', 'UYU', 'pesos uruguayos'],
            'institutions': ['DGI', 'BPS', 'BROU', 'Santander Uruguay', 'Itaú Uruguay'],
            'keywords': ['Cédula', 'RUT', 'Credencial cívica']
        },
        'Paraguay': {
            'code': 'PY',
            'tlds': ['.py', '.com.py', '.gov.py'],
            'id_patterns': [r'\b\d{6,8}\b'],  # CI
            'currency': ['₲', 'Gs', 'PYG', 'guaraníes'],
            'institutions': ['SET', 'IPS', 'Banco Nacional de Fomento', 'Itaú Paraguay'],
            'keywords': ['Cédula', 'RUC', 'Certificado de nacimiento']
        },
        'Bolivia': {
            'code': 'BO',
            'tlds': ['.bo', '.com.bo', '.gob.bo'],
            'id_patterns': [r'\b\d{7,8}\b', r'\b\d{7,8}[A-Z]{2}\b'],  # CI
            'currency': ['Bs', 'Bs.', 'BOB', 'bolivianos'],
            'institutions': ['SIN', 'CNS', 'Banco Unión', 'BNB', 'Banco Mercantil'],
            'keywords': ['Carnet', 'CI', 'NIT', 'Certificado de nacimiento']
        },
        'Costa Rica': {
            'code': 'CR',
            'tlds': ['.cr', '.co.cr', '.go.cr'],
            'id_patterns': [r'\b\d{9}\b', r'\b\d-\d{4}-\d{4}\b'],  # Cédula
            'currency': ['₡', 'CRC', 'colones'],
            'institutions': ['Ministerio de Hacienda', 'CCSS', 'Banco Nacional',
                           'Banco de Costa Rica', 'BAC'],
            'keywords': ['Cédula', 'DIMEX', 'NITE']
        },
        'Panamá': {
            'code': 'PA',
            'tlds': ['.pa', '.com.pa', '.gob.pa'],
            'id_patterns': [r'\b\d{1,2}-\d{1,4}-\d{1,6}\b', r'\bPE-\d+-\d+\b'],  # Cédula
            'currency': ['B/.', 'PAB', 'balboas', '$', 'USD'],
            'institutions': ['DGI', 'CSS', 'Banco Nacional de Panamá', 'Banistmo'],
            'keywords': ['Cédula', 'RUC', 'Pasaporte']
        },
        'República Dominicana': {
            'code': 'DO',
            'tlds': ['.do', '.com.do', '.gob.do'],
            'id_patterns': [r'\b\d{3}-\d{7}-\d{1}\b', r'\b\d{11}\b'],  # Cédula
            'currency': ['RD$', 'DOP', 'pesos dominicanos'],
            'institutions': ['DGII', 'TSS', 'Banco Popular', 'Banco BHD León',
                           'Banreservas'],
            'keywords': ['Cédula', 'RNC', 'Pasaporte']
        },
        'Guatemala': {
            'code': 'GT',
            'tlds': ['.gt', '.com.gt', '.gob.gt'],
            'id_patterns': [r'\b\d{4}\s?\d{5}\s?\d{4}\b'],  # DPI
            'currency': ['Q', 'GTQ', 'quetzales'],
            'institutions': [
                #GOBIERNO
                'SAT', 'IGSS', 'RENAP', 'Migración Guatemala',
                
                # BANCOS (detectado: Promerica)
                'Banrural', 'Banco Industrial', 'BAM',
                'Banco Promerica', 'Banco G&T Continental',
                'Banc Credomatic', 'Banco Agrom ercantil',
                
                # TELCOS
                'Tigo Guatemala', 'Claro Guatemala', 'Movistar Guatemala'
            ],
            'keywords': ['DPI', 'CUI', 'NIT', 'Pasaporte', 'Constancia', 'Certificación']
        },
        'Honduras': {
            'code': 'HN',
            'tlds': ['.hn', '.com.hn', '.gob.hn'],
            'id_patterns': [r'\b\d{4}-\d{4}-\d{5}\b'],  # Identidad
            'currency': ['L', 'HNL', 'lempiras'],
            'institutions': ['SAR', 'IHSS', 'Banco Atlántida', 'BAC Honduras', 'Ficohsa'],
            'keywords': ['Identidad', 'RTN', 'Pasaporte']
        },
        'El Salvador': {
            'code': 'SV',
            'tlds': ['.sv', '.com.sv', '.gob.sv'],
            'id_patterns': [r'\b\d{8}-\d{1}\b'],  # DUI
            'currency': ['$', 'USD', 'dólares'],
            'institutions': ['Ministerio de Hacienda', 'ISSS', 'Banco Agrícola',
                           'Banco Davivienda', 'BAC El Salvador'],
            'keywords': ['DUI', 'NIT', 'NUP', 'Pasaporte']
        },
        'Nicaragua': {
            'code': 'NI',
            'tlds': ['.ni', '.com.ni', '.gob.ni'],
            'id_patterns': [r'\b\d{3}-\d{6}-\d{4}[A-Z]\b'],  # Cédula
            'currency': ['C$', 'NIO', 'córdobas'],
            'institutions': ['DGI', 'INSS', 'Banpro', 'BAC Nicaragua', 'Lafise'],
            'keywords': ['Cédula', 'RUC', 'Pasaporte']
        }
    }


class PatternConfig:
    """Patrones regex para detección de datos sensibles"""
    
    PATTERNS = {
        # CREDENCIALES DE ACCESO (Riesgo: CRITICAL)
        'CREDENTIALS': {
            'weight': 100,
            'patterns': [
                r'(?i)(?:clave|contraseña|password|código\s*secreto|pin)[\s:=]*([a-zA-Z0-9!@#$%^&*]{4,30})',
                r'(?i)token[\s:=]*([a-zA-Z0-9\-_]{10,100})',
                r'(?i)(?:código|code|otp)[\s:=]*(\d{4,8})',
                r'(?i)pin[\s:=]*(\d{4,6})',
                r'(?i)(?:api[_-]?key|secret[_-]?key|access[_-]?token)[\s:=]*([a-zA-Z0-9\-_]{20,100})',
                r'(?i)usuario[\s:=]*([a-zA-Z0-9._@\-]{4,50})\s*(?:clave|contraseña|password)',
                r'(?i)credencial(?:es)?[\s:]*',
                r'(?i)acceso\s+(?:con|mediante)\s+(?:usuario|clave)'
            ]
        },
        
        # DATOS FINANCIEROS (Riesgo: HIGH)
        'FINANCIAL': {
            'weight': 95,
            'patterns': [
                r'(?i)(?:CBU|CVU|CLABE|CCI)[\s:=]*(\d{16,24})',
                r'(?i)(?:cuenta|account|cta)[\s:]*(?:n[°º]?|número)?[\s:]*(\d{8,22})',
                r'(?i)tarjeta.*(?:terminada?\s+en|termina\s+en|últimos\s+\d+\s+dígitos?)[\s:]*(\d{4})',
                r'\b(?:4[0-9]{3}|5[1-5][0-9]{2}|6(?:011|5[0-9]{2})|3[47][0-9]{2})[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?(\d{4})\b',
                r'(?i)transferencia.*(?:monto|importe|valor)[\s:]*[\$]?\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)',
                r'(?i)saldo[\s:]*[\$]?\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})?)',
                r'(?i)(?:débito|crédito|ahorro|corriente)[\s:]*(?:cuenta|nro|número)',
                r'(?i)vencimiento[\s:]*(\d{2}[/\-]\d{2,4})',
                r'(?i)(?:cvv|cvc|código\s*de\s*seguridad)[\s:]*(\d{3,4})',
                r'(?i)(?:swift|iban|bic)[\s:]*([A-Z0-9]{8,34})',
                r'(?i)(?:préstamo|crédito|hipoteca|deuda)[\s:]*(?:por|de)?[\s]*[\$]?\s*(\d{1,3}(?:[.,]\d{3})*)',
                r'(?i)(?:cuota|mensualidad|pago\s+mensual)[\s:]*[\$]?\s*(\d{1,3}(?:[.,]\d{3})*)',
                r'(?i)(?:mora|atraso|vencida?)[\s:]*(?:de)?[\s]*(\d+)\s*(?:días?|meses?)'
            ]
        },
        
        # DATOS JUDICIALES Y LEGALES (Riesgo: HIGH)
        'LEGAL': {
            'weight': 90,
            'patterns': [
                r'(?i)(?:demanda|juicio|causa|expediente|proceso)[\s:]*(?:n[°º]?|número)?[\s:]*([A-Z0-9\-/]+)',
                r'(?i)(?:acta|resolución|sentencia)[\s:]*(?:n[°º]?|número)?[\s:]*(\d+[A-Z0-9\-/]*)',
                r'(?i)(?:infracción|multa|citación|comparendo)[\s:]*(?:n[°º]?|número)?[\s:]*([A-Z0-9\-]+)',
                r'(?i)(?:declarado|declara)\s+(?:en\s+)?rebelde',
                r'(?i)embargo\s+(?:preventivo|ejecutivo|sobre)',
                r'(?i)inhibici[óo]n\s+(?:general|de\s+bienes)',
                r'(?i)retenci[óo]n\s+(?:de\s+)?(?:haberes|sueldo|salario)',
                r'(?i)(?:multa|sanción|penalidad)[\s:]*[\$]?\s*(\d{1,3}(?:[.,]\d{3})*)',
                r'(?i)(?:notificación|citación)\s+(?:judicial|legal)',
                r'(?i)(?:apremio|ejecución)\s+(?:fiscal|forzosa)',
                r'(?i)(?:quiebra|concurso|insolvencia)',
                r'(?i)(?:alimentos|cuota\s+alimentaria)[\s:]*[\$]?\s*(\d{1,3}(?:[.,]\d{3})*)',
                r'(?i)(?:divorcio|separación|custodia)',
                r'(?i)(?:antecedentes\s+)?(?:penales?|policiales?)',
                r'(?i)(?:denuncia|querella|imputación)'
            ]
        },
        
        # DATOS MÉDICOS (Riesgo: CRITICAL)
        'MEDICAL': {
            'weight': 95,
            'patterns': [
                r'(?i)diagn[óo]stico[\s:]*(?:de\s+)?(?:VIH|SIDA|HIV|AIDS)',
                r'(?i)diagn[óo]stico[\s:]*(?:de\s+)?(?:c[aá]ncer|tumor|carcinoma|leucemia|linfoma)',
                r'(?i)diagn[óo]stico[\s:]*(?:de\s+)?(?:diabetes|diab[eé]tic[oa])',
                r'(?i)diagn[óo]stico[\s:]*(?:de\s+)?(?:card[ií]ac[oa]|infarto|arritmia|hipertensi[óo]n)',
                r'(?i)diagn[óo]stico[\s:]*(?:de\s+)?(?:depresi[óo]n|ansiedad|bipolar|esquizofrenia|psicosis)',
                r'(?i)resultado[\s:]*(?:positivo|negativo|reactivo|no\s+reactivo)[\s:]*(?:para\s+)?(?:VIH|hepatitis|COVID|ETS|ITS|s[ií]filis|clamidia)',
                r'(?i)(?:enfermedad|patolog[ií]a)[\s:]*(?:grave|cr[óo]nica|terminal|degenerativa)',
                r'(?i)historia\s+cl[ií]nica',
                r'(?i)(?:receta|prescripci[óo]n)\s+m[ée]dica',
                r'(?i)tratamiento[\s:]*(?:con\s+)?(?:quimioterapia|radiaci[óo]n|di[aá]lisis|antiretroviral)',
                r'(?i)(?:medicamento|f[aá]rmaco)[\s:]*(?:recetado|prescrito)',
                r'(?i)(?:discapacidad|incapacidad)[\s:]*(?:permanente|temporal|parcial|total)',
                r'(?i)(?:aborto|interrupci[óo]n\s+del\s+embarazo)',
                r'(?i)(?:embarazo|gestaci[óo]n|prenatal)',
                r'(?i)(?:ETS|ITS|enfermedades?\s+de\s+transmisi[óo]n\s+sexual)',
                r'(?i)(?:adicci[óo]n|dependencia)[\s:]*(?:a\s+)?(?:drogas?|alcohol|sustancias?)',
                r'(?i)(?:grupo\s+sangu[ií]neo|tipo\s+de\s+sangre)[\s:]*([ABO]{1,2}[\+\-]?)',
                r'(?i)(?:biopsia|autopsia|necropsia)',
                r'(?i)(?:cirug[ií]a|operaci[óo]n|intervenci[óo]n\s+quir[úu]rgica)'
            ]
        },
        
        # IDENTIFICACIÓN PERSONAL (Riesgo: HIGH)
        'IDENTITY': {
            'weight': 85,
            'patterns': [
                # DNI genérico
                r'\b\d{7,9}\b',
                # CUIT/CUIL Argentina
                r'\b(?:20|23|24|27|30|33|34)-?\d{8}-?\d{1}\b',
                # RUT Chile
                r'\b\d{7,8}-[0-9Kk]\b',
                # RFC México
                r'\b[A-Z]{4}\d{6}[A-Z0-9]{3}\b',
                # CURP México
                r'\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]{2}\b',
                # CPF Brasil
                r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b',
                # CNPJ Brasil
                r'\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b',
                # Pasaportes
                r'(?i)pasaporte[\s:]*([A-Z]{1,2}\d{6,9})',
                # Licencias de conducir
                r'(?i)(?:licencia|carnet)\s+(?:de\s+)?(?:conducir|manejo)[\s:]*([A-Z0-9]{6,15})',
                # Fecha de nacimiento
                r'(?i)(?:fecha\s+de\s+)?nacimiento[\s:]*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})',
                # Nombres completos con contexto
                r'(?i)(?:nombre\s+completo|titular|propietario|beneficiario)[\s:]*([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){2,4})',
                # Número de afiliación/seguro social
                r'(?i)(?:afiliaci[óo]n|seguro\s+social|NSS|NUA)[\s:]*(\d{8,15})'
            ]
        },
        
        # UBICACIÓN Y DIRECCIONES (Riesgo: MEDIUM-HIGH)
        'LOCATION': {
            'weight': 75,
            'patterns': [
                r'(?i)(?:domicilio|direcci[óo]n|residencia|vive\s+en|calle)[\s:]*([A-Za-z0-9\s#,.\-°ºª]{10,150})',
                r'(?i)(?:entre|esq\.|esquina|y)\s+[A-Za-záéíóúñÁÉÍÓÚÑ\s]+\s+(?:y|entre|esq\.?)',
                r'(?i)coordenadas[\s:]*([-]?\d+[.,]\d+,?\s*[-]?\d+[.,]\d+)',
                r'(?i)(?:código\s+postal|CP|C\.P\.)[\s:]*(\d{4,6})',
                r'(?i)(?:departamento|depto?\.?|apto?\.?|piso)[\s:]*([A-Z0-9]{1,4})',
                r'(?i)(?:localidad|ciudad|municipio|provincia|estado)[\s:]*([A-Za-záéíóúñÁÉÍÓÚÑ\s]{3,50})',
                r'(?i)(?:GPS|ubicaci[óo]n|geolocaliza)',
                r'(?i)(?:manzana|lote|parcela|block)[\s:]*([A-Z0-9]{1,10})'
            ]
        },
        
        # COMUNICACIONES (Riesgo: MEDIUM)
        'COMMUNICATIONS': {
            'weight': 60,
            'patterns': [
                # Emails
                r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Z|a-z]{2,}\b',
                # Teléfonos con variaciones internacionales
                r'(?i)(?:tel[éeè]fono|celular|móvil|whatsapp|wsp)[\s:]*[\+]?[\d\s\-\(\)]{8,20}',
                r'\b\+?\d{1,3}[\s\-]?\(?\d{2,4}\)?[\s\-]?\d{3,4}[\s\-]?\d{3,4}\b',
                # IPs
                r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
                # URLs con parámetros sensibles
                r'(?i)https?://[^\s]+(?:token|key|pass|auth|session)=[^\s&]+',
                # Redes sociales
                r'(?i)(?:facebook|instagram|twitter|linkedin|tiktok)\.com/[A-Za-z0-9._\-]+',
                r'(?i)@[A-Za-z0-9._]{3,30}'
            ]
        },
        
        # DATOS LABORALES (Riesgo: MEDIUM)
        'EMPLOYMENT': {
            'weight': 65,
            'patterns': [
                r'(?i)(?:salario|sueldo|remuneraci[óo]n|ingreso)[\s:]*[\$]?\s*(\d{1,3}(?:[.,]\d{3})*)',
                r'(?i)(?:legajo|expediente\s+laboral)[\s:]*([A-Z0-9\-]+)',
                r'(?i)(?:contrato|relaci[óo]n)\s+(?:laboral|de\s+trabajo)',
                r'(?i)(?:despido|desvinculaci[óo]n|renuncia)',
                r'(?i)(?:liquidaci[óo]n|finiquito|indemnizaci[óo]n)[\s:]*[\$]?\s*(\d{1,3}(?:[.,]\d{3})*)',
                r'(?i)(?:recibo\s+de\s+)?(?:sueldo|haberes|n[óo]mina)',
                r'(?i)(?:CUIT|RFC|NIT)\s+(?:empleador|empresa|patr[óo]n)',
                r'(?i)(?:afiliaci[óo]n\s+)?sindical'
            ]
        },
        
        # DATOS EDUCATIVOS (Riesgo: LOW-MEDIUM)
        'EDUCATION': {
            'weight': 50,
            'patterns': [
                r'(?i)(?:matr[ií]cula|legajo\s+estudiantil)[\s:]*([A-Z0-9\-]+)',
                r'(?i)(?:promedio|calificaci[óo]n|nota)[\s:]*(\d{1,2}[.,]?\d{0,2})',
                r'(?i)(?:t[ií]tulo|diploma|certificado)\s+(?:de|en)',
                r'(?i)(?:expediente|historial)\s+acad[ée]mic[oa]',
                r'(?i)(?:beca|cr[ée]dito\s+educativo)',
                r'(?i)(?:deserci[óo]n|expulsi[óo]n|suspensi[óo]n)\s+(?:escolar|acad[ée]mica)'
            ]
        }
    }


class LogConfig:
    """Configuración de logging"""
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
    
    @staticmethod
    def setup_logging():
        """Configura el sistema de logging"""
        # Crear directorio de logs si no existe
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        
        logging.basicConfig(
            level=getattr(logging, LogConfig.LOG_LEVEL),
            format=LogConfig.LOG_FORMAT,
            datefmt=LogConfig.LOG_DATE_FORMAT,
            handlers=[
                logging.FileHandler(LOGS_DIR / "fenix.log", encoding='utf-8'),
                logging.StreamHandler()
            ]
        )


class DashboardConfig:
    """Configuración del dashboard"""
    THEME = {
        'dark': True,
        'primary_color': '#00ff41',  # Verde matrix
        'secondary_color': '#ff0000',  # Rojo alerta
        'warning_color': '#ff9900',  # Naranja warning
        'info_color': '#0088ff',  # Azul info
        'background_color': '#0a0a0a',
        'text_color': '#ffffff'
    }
    
    # Métricas a mostrar
    METRICS = [
        'total_emails',
        'nuclear_count', 
        'countries_affected',
        'companies_exposed',
        'total_risk_score',
        'estimated_people_affected'
    ]


def create_directories():
    """Crea todos los directorios necesarios"""
    directories = [
        DATA_DIR, RAW_EMAILS_DIR, PROCESSED_DIR, 
        REPORTS_DIR, EXPORTS_DIR, ASSETS_DIR,
        MAPS_DIR, GRAPHS_DIR, SCREENS_DIR, LOGS_DIR
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    
    print("✅ Directorios verificados/creados:")
    for d in directories:
        print(f"   📁 {d}")


# Inicializar directorios al importar el módulo
if __name__ != '__main__':
    create_directories()
