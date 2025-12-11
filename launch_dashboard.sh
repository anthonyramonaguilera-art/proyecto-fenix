#!/bin/bash
# ============================================================================
# FÉNIX V2 - DASHBOARD LAUNCHER
# Ejecuta el dashboard cinematográfico
# ============================================================================

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo "═══════════════════════════════════════ ═════════════════════════"
echo "🔥 PROYECTO FÉNIX V2 - INTELLIGENCE DASHBOARD 🔥"
echo "════════════════════════════════════════════════════════════════"

# Verificar datos procesados
if [ ! -f "data/processed/processed_emails.json" ]; then
    echo "⚠️  ADVERTENCIA: No hay datos procesados"
    echo ""
    echo "Ejecuta primero el análisis:"
    echo "  ./run_fenix.sh test     # Prueba rápida"
    echo "  ./run_fenix.sh full     # Análisis completo"
    echo ""
    read -p "¿Continuar de todos modos? (s/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Ss]$ ]]; then
        exit 1
    fi
fi

# Activar entorno virtual
if [ ! -d ".venv" ]; then
    echo "❌ Entorno virtual no encontrado. Ejecuta primero ./run_fenix.sh"
    exit 1
fi

source .venv/bin/activate

# Verificar streamlit
if ! .venv/bin/pip show streamlit &> /dev/null; then
    echo "📥 Instalando Streamlit..."
    .venv/bin/pip install streamlit streamlit-extras -q
fi

echo ""
echo "🚀 Iniciando dashboard..."
echo "🌐 URL: http://localhost:8501"
echo ""
echo "💡 Presiona Ctrl+C para detener"
echo ""

# Ejecutar Streamlit
.venv/bin/streamlit run dashboard/fenix_intelligence.py \
    --server.port 8501 \
    --server.address localhost \
    --theme.base dark \
    --theme.primaryColor "#00ff41" \
    --theme.backgroundColor "#000000" \
    --theme.secondaryBackgroundColor "#003300" \
    --theme.textColor "#00ff41"
