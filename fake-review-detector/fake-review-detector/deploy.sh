#!/bin/bash

echo "🚀 Preparing to push to GitHub..."

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "📦 Initializing git repository..."
    git init
fi

# Add all files
echo "📝 Adding all files..."
git add .

# Commit
echo "💾 Committing changes..."
read -p "Enter commit message (default: 'Vercel deployment ready'): " commit_msg
commit_msg=${commit_msg:-"Vercel deployment ready"}
git commit -m "$commit_msg"

# Check if remote exists
if ! git remote | grep -q origin; then
    echo "🔗 Adding remote origin..."
    git remote add origin https://github.com/Rebelronak/kanu-amazon-review-analyzer.git
fi

# Push to GitHub
echo "⬆️ Pushing to GitHub..."
git branch -M main
git push -u origin main

echo "✅ Successfully pushed to GitHub!"
echo "🌐 Now you can deploy to Vercel:"
echo "   1. Go to https://vercel.com/new"
echo "   2. Import: Rebelronak/kanu-amazon-review-analyzer"
echo "   3. Click Deploy"
