#!/bin/bash
# ============================================================================
# PROYECTO FÉNIX - Script de Ejecución
# Sistema de Análisis Forense de Correos Masivo
# ============================================================================

set -e

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Directorio del proyecto
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo -e "${CYAN}"
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                                                               ║"
echo "║           🔥 PROYECTO FÉNIX - ACTIVADO 🔥                     ║"
echo "║                                                               ║"
echo "║         Análisis Forense de Correos Masivo                    ║"
echo "║                                                               ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Verificar entorno virtual
if [ ! -d ".venv" ]; then
    echo -e "${YELLOW}⚠️  No se encontró entorno virtual. Creando...${NC}"
    python3 -m venv .venv
    echo -e "${GREEN}✅ Entorno virtual creado${NC}"
fi

# Activar entorno virtual
echo -e "${BLUE}📦 Activando entorno virtual...${NC}"
source .venv/bin/activate

# Verificar dependencias
if [ ! -f ".venv/installed" ]; then
    echo -e "${YELLOW}📥 Instalando dependencias (esto puede tomar unos minutos)...${NC}"
    .venv/bin/pip install --upgrade pip setuptools wheel -q
    .venv/bin/pip install pandas plotly pdfplumber beautifulsoup4 lxml html2text tqdm chardet matplotlib seaborn wordcloud python-dateutil pytz requests python-dotenv joblib kaleido -q
    touch .venv/installed
    echo -e "${GREEN}✅ Dependencias instaladas${NC}"
fi

# Verificar correos
if [ ! -d "data/raw" ] || [ -z "$(ls -A data/raw 2>/dev/null)" ]; then
    echo -e "${YELLOW}"
    echo "⚠️  ATENCIÓN: No hay correos en data/raw/"
    echo ""
    echo "   Para procesar correos, colócalos en:"
    echo "   $PROJECT_DIR/data/raw/"
    echo ""
    echo "   Formatos soportados: .eml, .msg, .txt, .email"
    echo -e "${NC}"
else
    EMAIL_COUNT=$(find data/raw -type f \( -name "*.eml" -o -name "*.msg" -o -name "*.txt" \) 2>/dev/null | wc -l)
    echo -e "${GREEN}✅ Encontrados $EMAIL_COUNT archivos de correo${NC}"
fi

# Mostrar menú o ejecutar con argumentos
if [ $# -eq 0 ]; then
    # Modo interactivo
    python main.py
else
    # Modo con argumentos
    case "$1" in
        full)
            echo -e "${CYAN}🚀 Ejecutando análisis completo...${NC}"
            python main.py --mode full --parallel
            ;;
        test)
            SAMPLE=${2:-1000}
            echo -e "${CYAN}🧪 Ejecutando prueba con $SAMPLE correos...${NC}"
            python main.py --mode test -n "$SAMPLE"
            ;;
        analyze)
            echo -e "${CYAN}🔍 Ejecutando solo análisis...${NC}"
            python main.py --mode analyze
            ;;
        visualize)
            echo -e "${CYAN}🎨 Generando visualizaciones...${NC}"
            python main.py --mode visualize
            ;;
        help)
            echo ""
            echo "Uso: ./run_fenix.sh [comando] [opciones]"
            echo ""
            echo "Comandos:"
            echo "  full       - Análisis completo de todos los correos"
            echo "  test [n]   - Prueba rápida con n correos (default: 1000)"
            echo "  analyze    - Solo análisis con datos existentes"
            echo "  visualize  - Solo generar visualizaciones"
            echo "  help       - Mostrar esta ayuda"
            echo ""
            echo "Sin argumentos: Menú interactivo"
            echo ""
            ;;
        *)
            echo -e "${RED}❌ Comando desconocido: $1${NC}"
            echo "Usa './run_fenix.sh help' para ver opciones"
            exit 1
            ;;
    esac
fi

echo ""
echo -e "${GREEN}✅ Proceso finalizado${NC}"
