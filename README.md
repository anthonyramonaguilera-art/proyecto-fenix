# Proyecto Fénix V2 🔥

## Sistema de Análisis Forense de Correos - LATAM

Sistema profesional para análisis masivo de correos filtrados con:
- 📧 Procesamiento de 100K+ correos con extracción inteligente
- 🧠 Motor quirúrgico de PDFs (ahorra 18-20 horas)
- 🔍 Detección de datos sensibles en 18 países LATAM
- 💀 Dashboard cinematográfico con efectos visuales
- 📊 200+ instituciones en diccionario (bancos, gobiernos, municipios)

---

## 🚀 Inicio Rápido

```bash
# 1. Copiar correos
cp -r /ruta/correos/*.eml data/raw/

# 2. Ejecutar análisis
./run_fenix.sh test       # Prueba 1,000 correos
./run_fenix.sh full       # Análisis completo

# 3. Ver dashboard
./launch_dashboard.sh     # http://localhost:8501
```

---

## 💡 Novedades V2

### Motor Inteligente de PDFs
Solo extrae PDFs con contenido crítico (keywords):
- Pólizas, contratos, facturas
- DNI, pasaportes, identificaciones
- Multas, demandas, procesos legales
- Transferencias, cuentas bancarias

**Ahorro:** 90% de PDFs saltados = ~20 horas menos de procesamiento

### Dashboard Cinematográfico
6 pestañas especializadas:
1. **🎯 Command Center** - Métricas y mapas
2. **☢️ Nuclear Zone** - Casos críticos con calavera animada
3. **🏆 Hall of Shame** - Ranking de instituciones negligentes
4. **🕵️ Forensic Inspector** - Visor de archivos
5. **📊 Deep Analytics** - Análisis profundo
6. **💀 Attack Vectors** - Escenarios de ataque

**Efectos:** Matrix theme, sirena roja, animaciones CSS

### Diccionario Masivo
**200+ instituciones** por país:
- Argentina: 60+ (AFIP, ANSES, bancos, municipios, seguros)
- Venezuela: 35+ (SENIAT, SAIME, alcaldías, bancos)
- Colombia: 45+ (DIAN, EPS, alcaldías, bancos)
- Perú, Ecuador, Guatemala: 25-30 c/u

---

## 📂 Estructura

```
proyecto-fenix/
├── config/settings.py          # Diccionario de 200+ instituciones
├── src/
│   ├── core/
│   │   ├── email_processor.py         # Procesador de emails
│   │   └── smart_pdf_processor.py     # Motor inteligente PDF
│   ├── analytics/risk_analyzer.py     # Análisis de riesgo
│   └── visualization/dashboard_generator.py
├── dashboard/
│   └── fenix_intelligence.py   # Dashboard Streamlit
├── data/
│   ├── raw/                    # Correos .eml
│   ├── processed/              # JSONs generados
│   └── reports/                # Reportes ejecutivos
├── main.py                     # Punto de entrada
├── run_fenix.sh               # Script de análisis
└── launch_dashboard.sh        # Lanzador de dashboard
```

---

## 🎯 Tipos de Datos Detectados

| Categoría | Peso | Ejemplos |
|-----------|------|----------|
| **CREDENTIALS** | 100 | Contraseñas, tokens, PINs, claves |
| **FINANCIAL** | 95 | CBU, CVU, tarjetas, cuentas |
| **MEDICAL** | 95 | Diagnósticos, historias clínicas |
| **LEGAL** | 90 | Multas, demandas, embargos |
| **IDENTITY** | 85 | DNI, CUIT, RUT, CPF, RFC, pasaportes |
| **LOCATION** | 75 | Direcciones, coordenadas GPS |

---

## 🌎 Países Soportados (18)

Argentina, Chile, Colombia, México, Bras il, Perú, Ecuador, Venezuela, 
Uruguay, Paraguay, Bolivia, Costa Rica, Panamá, Rep. Dominicana, 
Guatemala, Honduras, El Salvador, Nicaragua

---

## 💻 Requisitos

- Python 3.8+
- 8GB RAM recomendado
- Espacio: ~500MB por 10K correos

---

## ⚡ Performance

- **Análisis completo**: 12-18 horas (192K correos)
- **Con motor inteligente**: Ahorra ~20 horas
- **Dashboard**: Carga en <3 segundos
- **Velocidad**: ~2-4 correos/segundo

---

## 🔥 Uso del Dashboard

```bash
./launch_dashboard.sh
```

Abre navegador en: `http://localhost:8501`

**Características:**
- Tema matrix (fondo negro, verde neón)
- Calavera animada para riesgo >80%
- Sirena roja parpadeante
- Filtros dinámicos
- Inspector forense
- Mapas de calor
- Ranking de negligencia

---

## 📊 Salidas Generadas

- `data/processed/processed_emails.json` - Datos estructurados
- `data/reports/fenix_report_*.json` - Reporte ejecutivo
- `data/reports/emails_export_*.csv` - Exportación CSV
- `assets/graphs/*.html` - Visualizaciones interactivas

---

## ⚠️ Advertencia

Este sistema procesa datos potencialmente sensibles. Úsalo de manera ética 
y responsable, cumpliendo con regulaciones de protección de datos.

**Fénix V2** está diseñado para:
- Análisis forense de incidentes
- Auditorías de seguridad
- Reportes de impacto
- Concientización pública (con datos anonimizados)

---

## 🎓 Créditos

**Proyecto Fénix V2** - Sistema de Inteligencia Forense  
Desarrollado para exponer la magnitud de filtraciones masivas en LATAM
