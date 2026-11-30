# Git Push Commands for KANU Project

# Step 1: Initialize git (if not already done)
git init

# Step 2: Add remote repository
git remote add origin https://github.com/Rebelronak/kanu-amazon-review-analyzer.git

# Step 3: Check current status
git status

# Step 4: Add all files
git add .

# Step 5: Commit with message
git commit -m "Add Vercel deployment configuration and update for production"

# Step 6: Check current branch
git branch

# Step 7: Rename to main if needed
git branch -M main

# Step 8: Push to GitHub
git push -u origin main

# If you get errors about existing history, force push (use carefully):
# git push -u origin main --force

# Future pushes (after first push):
# git add .
# git commit -m "Your commit message"
# git push