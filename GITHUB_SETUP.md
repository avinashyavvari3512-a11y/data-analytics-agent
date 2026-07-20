# GitHub Setup Guide

## Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Enter repository name: `data-analytics-agent` (or your preferred name)
3. Choose visibility: Public (recommended for portfolio) or Private
4. **DO NOT** initialize with README, .gitignore, or License (we already have these)
5. Click "Create repository"

## Step 2: Push Local Repository

### Option A: Using HTTPS (Recommended for beginners)

```bash
# In your project directory
cd data-analytics-agent

# Add remote (replace with your username and repo name)
git remote add origin https://github.com/YOUR_USERNAME/data-analytics-agent.git

# Push to GitHub
git branch -M main
git push -u origin main
```

If you have 2FA enabled (recommended), use a Personal Access Token:
1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token with `repo` scope
3. Use token as password: `git push https://TOKEN@github.com/YOUR_USERNAME/data-analytics-agent.git`

### Option B: Using SSH (Recommended for regular use)

```bash
# Generate SSH key (if you don't have one)
ssh-keygen -t ed25519 -C "your-email@example.com"

# Add to SSH agent
ssh-add ~/.ssh/id_ed25519

# Copy public key and add to GitHub
cat ~/.ssh/id_ed25519.pub
# → Go to GitHub → Settings → SSH and GPG keys → New SSH key

# Test connection
ssh -T git@github.com

# Add remote and push
git remote add origin git@github.com:YOUR_USERNAME/data-analytics-agent.git
git branch -M main
git push -u origin main
```

### Option C: Using the provided script

```bash
# Run the interactive push script
bash push-to-github.sh
```

## Step 3: Verify Push

Visit `https://github.com/YOUR_USERNAME/data-analytics-agent` to confirm all files are uploaded.

## Step 4: Configure Repository Settings

### General Settings
1. Go to Settings → General
2. Enable "Issues" (for bug tracking)
3. Enable "Discussions" (for Q&A)
4. Disable "Wiki" (we have docs/ folder)
5. Enable "Sponsorships" (if applicable)

### Branch Protection (for main branch)
1. Go to Settings → Branches
2. Add rule for `main`:
   - Require pull request reviews before merging
   - Require status checks to pass (CI/CD)
   - Require branches to be up to date
   - Include administrators (optional)

### Secrets for CI/CD
1. Go to Settings → Secrets and variables → Actions
2. Add these secrets:
   - `DOCKER_USERNAME`: Your Docker Hub username
   - `DOCKER_PASSWORD`: Your Docker Hub password or token
   - `ANTHROPIC_API_KEY`: For testing (optional)

## Step 5: Enable GitHub Actions

The `.github/workflows/ci.yml` file is already configured. Go to:
1. Actions tab → Enable GitHub Actions
2. The workflow will run automatically on next push to main

## Step 6: Add Topics and Description

Edit the repository description:
- **Description**: "Autonomous Data Analytics Agent - AI-powered natural language data analysis with multi-agent orchestration"
- **Topics**: `ai`, `data-analysis`, `llm`, `langgraph`, `fastapi`, `nextjs`, `plotly`, `machine-learning`, `business-intelligence`, `natural-language-processing`

## Step 7: Create GitHub Pages (Optional)

For documentation:
1. Go to Settings → Pages
2. Source: Deploy from a branch → `main` → `/docs` folder
3. Your docs will be at `https://your-username.github.io/data-analytics-agent`

## Step 8: Social Preview

1. Go to Settings → Social preview
2. Upload a custom image (1280×640px recommended)
3. This appears when sharing on social media

## Repository Structure on GitHub

```
data-analytics-agent/
├── .github/
│   └── workflows/
│       └── ci.yml              # CI/CD pipeline
├── agents/
│   └── src/                    # LangGraph multi-agent system
├── backend/
│   └── src/                    # FastAPI application
├── database/
│   ├── migrations/             # Alembic migrations
│   └── seeds/                  # Seed data
├── docker/
│   ├── backend/                # Backend Dockerfile
│   ├── frontend/               # Frontend Dockerfile
│   └── agents/                 # Agents Dockerfile
├── docs/
│   └── ARCHITECTURE.md         # System architecture docs
├── frontend/
│   └── src/                    # Next.js 14 application
├── tests/
│   ├── unit/                   # Unit tests
│   ├── integration/            # Integration tests
│   └── e2e/                    # End-to-end tests
├── tools/
│   └── src/                    # Data tools and connectors
├── .env.example                # Environment template
├── .gitignore                  # Git ignore rules
├── CONTRIBUTING.md             # Contribution guidelines
├── docker-compose.yml          # Full stack deployment
├── LICENSE                     # MIT License
├── Makefile                    # Development commands
├── README.md                   # Main documentation
├── setup.sh                    # Setup script
└── push-to-github.sh           # This guide's script
```

## Troubleshooting

### Push rejected (non-fast-forward)
```bash
git pull origin main --rebase
git push origin main
```

### Large files rejected
```bash
# Install git-lfs
git lfs install
git lfs track "*.parquet"
git lfs track "*.csv"
git add .gitattributes
git commit -m "Add LFS tracking"
git push origin main
```

### Authentication failed
- For HTTPS: Use Personal Access Token, not password
- For SSH: Ensure key is added to ssh-agent and GitHub

## Next Steps After Push

1. **Set up CI/CD**: The GitHub Actions workflow will run on next push
2. **Add collaborators**: Settings → Manage access → Invite collaborators
3. **Create issues**: Use GitHub Issues for bug tracking and feature requests
4. **Write tests**: Add more comprehensive tests
5. **Deploy**: Use the Docker Compose setup for production

## Portfolio Tips

This repository demonstrates:
- **System Design**: Multi-agent architecture with LangGraph
- **Backend Engineering**: FastAPI, async, security, testing
- **Frontend Engineering**: Next.js 14, TypeScript, state management
- **DevOps**: Docker, CI/CD, observability
- **AI/ML**: LLM integration, prompt engineering, agent orchestration
- **Data Engineering**: SQL generation, code execution, visualization

Pin this repository on your GitHub profile for maximum visibility to recruiters!
