#!/bin/bash
# Setup script for Autonomous Data Analytics Agent

set -e

echo "🚀 Setting up Autonomous Data Analytics Agent..."

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first."
    exit 1
fi

echo "✅ All prerequisites met"

# Copy environment file
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your API keys before starting the application"
fi

# Create necessary directories
mkdir -p uploads tmp logs

# Build and start services
echo "🔨 Building Docker images..."
docker-compose build

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys (ANTHROPIC_API_KEY, OPENAI_API_KEY, etc.)"
echo "2. Run: docker-compose up -d"
echo "3. Access the app at http://localhost:3000"
echo "4. API docs at http://localhost:8000/docs"
echo ""
echo "For development mode:"
echo "  Backend: cd backend && uvicorn src.main:app --reload"
echo "  Frontend: cd frontend && npm run dev"
echo "  Agents: cd agents && python -m src.main"
