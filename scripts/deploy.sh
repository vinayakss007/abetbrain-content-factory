#!/bin/bash
# Deploy AbetBrain Content Factory

set -e

echo "🚀 Deploying AbetBrain Content Factory..."
echo ""

# Check dependencies
if ! command -v git &> /dev/null; then
    echo "❌ git is required. Install with: apt install git"
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo "❌ docker is required. Install with: curl -fsSL https://get.docker.com | sh"
    exit 1
fi

# Setup environment
if [ ! -f .env ]; then
    cp config/.env.example .env
    echo "⚠️  Created .env from template. Edit it with your API keys."
    echo "   Then run: ./scripts/deploy.sh"
    exit 0
fi

# Create output directory
mkdir -p output

# Start infrastructure
echo "📦 Starting infrastructure..."
docker compose up -d 2>/dev/null || docker-compose up -d

echo ""
echo "✅ AbetBrain Content Factory is running!"
echo "   📝 Blog pipeline: daily at 8 AM"
echo "   🎬 YouTube pipeline: daily at 8 AM"
echo "   📚 Digital products: weekly on Monday"
echo ""
echo "   🌐 n8n dashboard: http://localhost:5678"
echo "   🔧 Edit .env to configure API keys"
echo ""
echo "   📊 Run manually: python scripts/orchestrator.py"
echo ""
