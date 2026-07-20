#!/bin/bash
# GitHub Push Script for Autonomous Data Analytics Agent
# Run this script after creating your GitHub repository

set -e

echo "🚀 Pushing to GitHub..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if remote already exists
if git remote | grep -q "origin"; then
    echo -e "${YELLOW}Remote 'origin' already exists.${NC}"
    echo "Current remotes:"
    git remote -v
    read -p "Do you want to update the remote URL? (y/n): " update_remote
    if [[ $update_remote == "y" ]]; then
        read -p "Enter your GitHub repository URL (e.g., https://github.com/username/repo.git): " repo_url
        git remote set-url origin "$repo_url"
        echo -e "${GREEN}✅ Remote updated${NC}"
    fi
else
    echo -e "${YELLOW}No remote configured.${NC}"
    read -p "Enter your GitHub repository URL (e.g., https://github.com/username/repo.git): " repo_url
    git remote add origin "$repo_url"
    echo -e "${GREEN}✅ Remote added${NC}"
fi

# Verify remote
echo ""
echo "📡 Remote configuration:"
git remote -v

# Push to main branch
echo ""
echo "📤 Pushing to main branch..."
git branch -M main

# Try SSH first, then HTTPS with token
if git push -u origin main; then
    echo -e "${GREEN}✅ Successfully pushed to GitHub!${NC}"
else
    echo -e "${RED}❌ Push failed.${NC}"
    echo ""
    echo "If you're using HTTPS, make sure to:"
    echo "1. Use a Personal Access Token (not password)"
    echo "2. URL format: https://TOKEN@github.com/username/repo.git"
    echo ""
    echo "If you're using SSH, make sure to:"
    echo "1. Have SSH keys set up: ssh-keygen -t ed25519 -C 'your@email.com'"
    echo "2. Add key to GitHub: cat ~/.ssh/id_ed25519.pub"
    echo "3. Test: ssh -T git@github.com"
    echo ""
    read -p "Would you like to try with a different URL? (y/n): " retry
    if [[ $retry == "y" ]]; then
        read -p "Enter new URL: " new_url
        git remote set-url origin "$new_url"
        git push -u origin main
    fi
fi

echo ""
echo "🎉 Done! Your repository is now on GitHub."
echo ""
echo "Next steps:"
echo "1. Go to your GitHub repository"
echo "2. Add repository secrets for CI/CD (DOCKER_USERNAME, DOCKER_PASSWORD)"
echo "3. Configure GitHub Pages if needed"
echo "4. Set up branch protection rules"
