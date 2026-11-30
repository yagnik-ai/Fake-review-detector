<<<<<<< HEAD
# Vercel Deployment Guide

## 🚀 Quick Deploy to Vercel
=======
# Deploying KANU to Vercel - Complete Guide

## 🚀 Quick Deployment Steps
>>>>>>> 914477a (Add Vercel deployment configuration and production-ready setup)

### Prerequisites
- GitHub account
- Vercel account (free tier works)
<<<<<<< HEAD
- Repository pushed to GitHub

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit - Vercel ready"
git remote add origin https://github.com/Rebelronak/kanu-amazon-review-analyzer.git
git push -u origin main
```

### Step 2: Deploy to Vercel

#### Option A: Vercel CLI (Recommended)
```bash
# Install Vercel CLI
npm install -g vercel

# Login to Vercel
vercel login

# Deploy
vercel

# Deploy to production
vercel --prod
```

#### Option B: Vercel Dashboard
1. Go to https://vercel.com/new
2. Import your GitHub repository
3. Select the repository: `Rebelronak/kanu-amazon-review-analyzer`
4. Vercel will auto-detect the configuration
5. Click "Deploy"

### Step 3: Configure Environment (Optional)
If you need environment variables:
```bash
vercel env add FLASK_ENV production
```

## 📋 What Was Changed for Vercel

### Files Added:
- ✅ `vercel.json` - Vercel configuration
- ✅ `api/index.py` - Serverless function entry point
- ✅ `requirements.txt` - Python dependencies (root level)
- ✅ `.vercelignore` - Files to exclude from deployment
- ✅ `runtime.txt` - Python version specification

### Project Structure for Vercel:
```
fake-review-detector/
├── api/
│   └── index.py              # Vercel serverless entry point
├── backend/
│   ├── web_scraper.py
│   ├── review_analyzer.py
│   ├── fake_detector.py
│   └── model/
│       ├── fake_review_model.joblib
│       └── vectorizer.joblib
├── frontend/
│   └── templates/
│       └── index.html
├── vercel.json               # Vercel config
├── requirements.txt          # Dependencies
├── runtime.txt               # Python version
└── .vercelignore            # Ignore files
```

## 🔧 Configuration Details

### vercel.json
- Routes all requests to `api/index.py`
- Uses Python serverless functions
- Optimized for US East region

### api/index.py
- Serverless-compatible Flask app
- Auto-imports backend modules
- Health check endpoint: `/api/health`
- Main endpoint: `/api/analyze-product`

## 🌐 API Endpoints After Deployment

- **Homepage**: `https://your-app.vercel.app/`
- **Health Check**: `https://your-app.vercel.app/api/health`
- **Analyze Product**: `https://your-app.vercel.app/api/analyze-product` (POST)

## ⚡ Testing Deployment

```bash
# Test health endpoint
curl https://your-app.vercel.app/api/health

# Test analyze endpoint
curl -X POST https://your-app.vercel.app/api/analyze-product \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.amazon.com/product/B08N5WRWNW"}'
```

## 🐛 Troubleshooting

### Deployment fails:
- Check `vercel` logs: `vercel logs`
- Ensure all dependencies are in `requirements.txt`
- Check Python version compatibility

### Module import errors:
- Verify file paths in `api/index.py`
- Check that model files are included in deployment

### Function timeout:
- Vercel free tier: 10s timeout
- Consider upgrading to Pro for 60s timeout
- Optimize ML model loading

## 💡 Important Notes

1. **Model Files**: Ensure `backend/model/` directory is included
2. **File Size**: Vercel has a 250MB deployment limit
3. **Cold Starts**: First request may be slow (serverless warmup)
4. **Caching**: Browser caching enabled for static assets
5. **CORS**: Already configured in the Flask app

## 🎯 Production Optimization

### Reduce Cold Starts:
- Keep dependencies minimal
- Use Vercel Edge Functions (if applicable)
- Implement response caching

### Monitor Performance:
```bash
vercel logs --follow
```

## 📞 Support

- Vercel Docs: https://vercel.com/docs
- Vercel Support: https://vercel.com/support
- Your App Logs: `vercel logs`

---

**Your app is now ready for Vercel deployment! 🚀**
=======
- Git installed locally

### Step 1: Prepare Your Repository

1. Make sure all files are committed:
```bash
git status
git add .
git commit -m "Prepare for Vercel deployment"
```

2. Push to GitHub:
```bash
git push origin main
```

### Step 2: Deploy on Vercel

#### Option A: Via Vercel Dashboard (Easiest)

1. Go to [vercel.com](https://vercel.com)
2. Sign in with GitHub
3. Click "Add New Project"
4. Select "Import Git Repository"
5. Choose `kanu-amazon-review-analyzer`
6. Vercel will auto-detect the `vercel.json` configuration
7. Click "Deploy"
8. Wait 2-3 minutes for deployment
9. Your app will be live at `https://your-app.vercel.app`

#### Option B: Via Vercel CLI

1. Install Vercel CLI:
```bash
npm install -g vercel
```

2. Login:
```bash
vercel login
```

3. Deploy:
```bash
cd e:\downloads\fake-review-detector
vercel
```

4. Follow prompts:
   - Set up and deploy? **Y**
   - Which scope? Select your account
   - Link to existing project? **N**
   - Project name? **kanu-amazon-review-analyzer**
   - Directory? **./** (press Enter)
   - Override settings? **N**

5. For production:
```bash
vercel --prod
```

### Step 3: Verify Deployment

1. Visit the deployed URL
2. Test the home page loads
3. Try entering an Amazon product URL
4. Verify the analysis functionality works

## 🔧 Troubleshooting

### Issue: Import Errors

**Solution**: The app.py now has dual import logic:
```python
try:
    from web_scraper import ProductReviewScraper
except ImportError:
    from backend.web_scraper import ProductReviewScraper
```

### Issue: Template Not Found

**Solution**: Using absolute paths now:
```python
template_folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend', 'templates')
```

### Issue: Static Files 404

**Solution**: Check `vercel.json` routes configuration:
```json
{
  "src": "/static/(.*)",
  "dest": "frontend/static/$1"
}
```

### Issue: Python Dependencies

**Solution**: Ensure `requirements.txt` is in root directory with all dependencies.

## 📁 Required Files for Vercel

✅ `vercel.json` - Deployment configuration
✅ `requirements.txt` - Python dependencies  
✅ `index.py` - Entry point for Vercel
✅ `.gitignore` - Files to exclude
✅ `backend/app.py` - Main Flask application

## 🌐 Custom Domain (Optional)

1. Go to Vercel Dashboard
2. Select your project
3. Click "Settings" → "Domains"
4. Add your custom domain
5. Update DNS records as instructed

## 📊 Environment Variables (If Needed)

1. Vercel Dashboard → Project → Settings → Environment Variables
2. Add any needed variables:
   - `FLASK_ENV=production`
   - `DEBUG=False`

## 🔄 Continuous Deployment

Once connected to GitHub, Vercel will automatically:
- Deploy on every push to `main` branch
- Create preview deployments for PRs
- Run build checks before deployment

## 📝 Post-Deployment Checklist

- [ ] Verify home page loads
- [ ] Test form submission
- [ ] Check error handling
- [ ] Verify static files load
- [ ] Test on mobile devices
- [ ] Check browser console for errors
- [ ] Test with different Amazon URLs
- [ ] Verify API responses

## 🎉 Success!

Your app should now be live at:
- **Production**: `https://kanu-amazon-review-analyzer.vercel.app`
- **Custom Domain**: `https://your-domain.com` (if configured)

## 📞 Need Help?

- Vercel Docs: https://vercel.com/docs
- Vercel Support: https://vercel.com/support
- GitHub Issues: Create an issue in your repository
>>>>>>> 914477a (Add Vercel deployment configuration and production-ready setup)
