# Proyecto Fénix 🔥

## Análisis Forense de Correos Masivo

Sistema profesional para el análisis de correos electrónicos filtrados, con capacidad de:

- 📧 Procesar miles de correos EML con extracción de texto y PDFs
- 🔍 Detectar datos sensibles (credenciales, financieros, médicos, legales, identidad)
- 🌎 Identificar país de origen con patrones específicos de LATAM
- 📊 Generar visualizaciones cinematográficas para presentaciones
- 📄 Crear reportes ejecutivos detallados

## Inicio Rápido

```bash
# 1. Hacer ejecutable el script
chmod +x run_fenix.sh

# 2. Colocar correos en data/raw/
cp /ruta/a/correos/*.eml data/raw/

# 3. Ejecutar
./run_fenix.sh
```

## Modos de Ejecución

| Modo | Comando | Descripción |
|------|---------|-------------|
| Interactivo | `./run_fenix.sh` | Menú con opciones |
| Completo | `./run_fenix.sh full` | Todos los correos |
| Prueba | `./run_fenix.sh test 500` | N correos de prueba |
| Análisis | `./run_fenix.sh analyze` | Solo con datos existentes |
| Gráficos | `./run_fenix.sh visualize` | Solo visualizaciones |

## Estructura del Proyecto

```
proyecto-fenix/
├── config/             # Configuración y patrones
├── src/
│   ├── core/           # Procesamiento de emails
│   ├── analytics/      # Análisis de riesgo
│   └── visualization/  # Generación de gráficos
├── data/
│   ├── raw/            # Correos originales (.eml)
│   ├── processed/      # Resultados en JSON/CSV
│   └── reports/        # Reportes generados
├── assets/graphs/      # Visualizaciones
├── main.py             # Punto de entrada
└── run_fenix.sh        # Script de ejecución
```

## Tipos de Datos Detectados

- **CREDENTIALS**: Contraseñas, tokens, PINs
- **FINANCIAL**: CBU, cuentas, tarjetas, transferencias
- **LEGAL**: Demandas, multas, embargos
- **MEDICAL**: Diagnósticos, historias clínicas
- **IDENTITY**: DNI, CUIT, RUT, CPF, RFC, CURP
- **LOCATION**: Direcciones, coordenadas

## Países Soportados

Argentina, Chile, Colombia, México, Brasil, Perú, Ecuador, Venezuela, Uruguay, Paraguay, Bolivia, Costa Rica, Panamá, Rep. Dominicana, Guatemala, Honduras, El Salvador, Nicaragua.

## Salidas Generadas

- `data/processed/processed_emails.json` - Datos estructurados
- `data/reports/fenix_report_*.json` - Reporte completo
- `assets/graphs/*.html` - Gráficos interactivos
- `assets/graphs/fenix_report_*.html` - Reporte HTML visual

## Requisitos

- Python 3.8+
- 4GB RAM mínimo (8GB recomendado para >50K correos)
- Librerías: pandas, plotly, pdfplumber, beautifulsoup4

## Advertencia

⚠️ Este sistema procesa datos potencialmente sensibles. Úsalo de manera ética y responsable, cumpliendo con las regulaciones de protección de datos aplicables.
