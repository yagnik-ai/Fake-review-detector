@echo off
echo 🚀 Preparing to push to GitHub...

REM Check if git is initialized
if not exist ".git" (
    echo 📦 Initializing git repository...
    git init
)

REM Add all files
echo 📝 Adding all files...
git add .

REM Commit
set /p commit_msg="Enter commit message (press Enter for default): "
if "%commit_msg%"=="" set commit_msg=Vercel deployment ready

echo 💾 Committing changes...
git commit -m "%commit_msg%"

REM Check if remote exists
git remote | findstr "origin" > nul
if errorlevel 1 (
    echo 🔗 Adding remote origin...
    git remote add origin https://github.com/Rebelronak/kanu-amazon-review-analyzer.git
)

REM Push to GitHub
echo ⬆️ Pushing to GitHub...
git branch -M main
git push -u origin main

echo ✅ Successfully pushed to GitHub!
echo 🌐 Now you can deploy to Vercel:
echo    1. Go to https://vercel.com/new
echo    2. Import: Rebelronak/kanu-amazon-review-analyzer
echo    3. Click Deploy
pause
