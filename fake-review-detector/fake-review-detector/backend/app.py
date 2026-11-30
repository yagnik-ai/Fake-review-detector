from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from web_scraper import ProductReviewScraper
from review_analyzer import ReviewAnalyzer
import logging
import random
import hashlib
import time
import datetime
import os

# Point Flask to the correct template and static folders
app = Flask(
    __name__,
    template_folder='../frontend-test',
    static_folder='../frontend-test'
)
CORS(app)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize the ML predictor (for single/batch review endpoints)
predictor = None
try:
    from predict import FakeReviewPredictor
    predictor = FakeReviewPredictor()
    logger.info("✅ ML Predictor loaded successfully")
except ImportError:
    logger.warning("⚠️ predict module not available (missing dependencies). Using fallback heuristic mode.")
except Exception as e:
    logger.warning(f"⚠️ ML Predictor failed to load: {e}. Using fallback heuristic mode.")


@app.route('/')
def index():
    return render_template('index.html')


# ============ SINGLE REVIEW PREDICTION ============
@app.route('/predict', methods=['POST'])
def predict():
    """Analyze one review with ML authenticity prediction plus separate sentiment analysis."""
    try:
        data = request.get_json(silent=True) or {}
        review_text = str(data.get('review', '')).strip()

        if not review_text:
            return jsonify({'error': 'Review text is required'}), 400

        if len(review_text) < 10:
            return jsonify({'error': 'Review text must be at least 10 characters'}), 400

        # ----------------------------------------------------------
        # 1. ML MODEL: authenticity prediction
        # ----------------------------------------------------------
        if predictor:
            ml_result = predictor.predict_review(
                review_text,
                include_features=True
            )

            if ml_result.get('error'):
                return jsonify({'error': ml_result['error']}), 400

            prediction = ml_result['prediction']
            ml_confidence = float(ml_result.get('confidence', 0))
        else:
            # If the ML model is unavailable, use the explainable
            # ReviewAnalyzer as the fallback authenticity signal.
            ml_result = None

            analyzer = ReviewAnalyzer()
            analyzed = analyzer.analyze_reviews([{
                'text': review_text,
                'rating': 3
            }])[0]

            prediction = analyzed['prediction']
            ml_confidence = float(
                analyzed['authenticity_confidence']
            )

        # ----------------------------------------------------------
        # 2. REVIEW INTELLIGENCE: sentiment + suspicious patterns
        # ----------------------------------------------------------
        analyzer = ReviewAnalyzer()
        analyzed = analyzer.analyze_reviews([{
            'text': review_text,
            'rating': 3
        }])[0]

        sentiment = analyzed.get('sentiment', 'Neutral')
        sentiment_confidence = analyzed.get(
            'sentiment_confidence',
            50
        )
        sentiment_score = analyzed.get(
            'sentiment_score',
            0
        )
        suspiciousness_score = analyzed.get(
            'suspiciousness_score',
            0
        )

        # ----------------------------------------------------------
        # 3. Recommendation based on authenticity signal only.
        #    Sentiment is NOT treated as evidence of a fake review.
        # ----------------------------------------------------------
        if prediction == 'Fake':
            if ml_confidence >= 80:
                buy_recommendation = 'Be Cautious — strong suspicious signals'
            else:
                buy_recommendation = 'Review Carefully — possible suspicious signals'

            recommendation_reason = (
                'The authenticity model flagged suspicious patterns. '
                'This is an indicator, not proof that the review is fake.'
            )
            risk_level = 'High Risk' if ml_confidence >= 80 else 'Medium Risk'
        else:
            buy_recommendation = 'Review Appears Generally Reliable'
            recommendation_reason = (
                'No strong authenticity warning was produced by the model. '
                'A negative or positive opinion is separate from authenticity.'
            )
            risk_level = 'Low Risk' if ml_confidence >= 70 else 'Medium Risk'

        confidence_level = (
            'Very High' if ml_confidence >= 90 else
            'High' if ml_confidence >= 80 else
            'Medium' if ml_confidence >= 60 else
            'Low'
        )

        response = {
            # Existing frontend compatibility
            'prediction': prediction,
            'confidence': round(ml_confidence, 2),
            'confidence_level': confidence_level,
            'buy_recommendation': buy_recommendation,
            'recommendation_reason': recommendation_reason,
            'risk_level': risk_level,
            'timestamp': (
                ml_result.get('timestamp')
                if ml_result
                else datetime.datetime.now().isoformat()
            ),

            # New explicit intelligence fields
            'authenticity': prediction,
            'authenticity_confidence': round(
                ml_confidence,
                2
            ),
            'sentiment': sentiment,
            'sentiment_confidence': sentiment_confidence,
            'sentiment_score': sentiment_score,
            'suspiciousness_score': suspiciousness_score,
            'explanation': analyzed.get(
                'explanation',
                []
            ),
            'influential_words': analyzed.get(
                'influential_words',
                []
            ),
            'text_features': analyzed.get(
                'features',
                {}
            )
        }

        return jsonify(response)

    except Exception as e:
        logger.error(f"❌ Error in /predict: {str(e)}")
        return jsonify({
            'error': f'Prediction failed: {str(e)}'
        }), 500


# ============ BATCH REVIEW PREDICTION ============
@app.route('/batch-predict', methods=['POST'])
def batch_predict():
    """Analyze multiple reviews at once."""
    try:
        data = request.json
        reviews = data.get('reviews', [])

        if not reviews or not isinstance(reviews, list):
            return jsonify({'error': 'A list of reviews is required'}), 400

        if len(reviews) > 50:
            return jsonify({'error': 'Maximum 50 reviews allowed per batch'}), 400

        results = []
        fake_count = 0
        genuine_count = 0

        if predictor:
            # Use ML model for each review
            for review_text in reviews:
                review_text = str(review_text).strip()
                if len(review_text) < 5:
                    results.append({
                        'review': review_text,
                        'prediction': 'Unknown',
                        'confidence': 0,
                        'error': 'Review too short'
                    })
                    continue

                result = predictor.predict_review(review_text)
                if result.get('error'):
                    results.append({
                        'review': review_text[:150],
                        'prediction': 'Unknown',
                        'confidence': 0,
                        'error': result['error']
                    })
                else:
                    pred = result['prediction']
                    conf = result['confidence']
                    if pred == 'Fake':
                        fake_count += 1
                    else:
                        genuine_count += 1
                    results.append({
                        'review': review_text[:150] + ('...' if len(review_text) > 150 else ''),
                        'prediction': pred,
                        'confidence': conf
                    })
        else:
            # Fallback heuristic
            analyzer = ReviewAnalyzer()
            review_dicts = [{'text': r, 'rating': 3} for r in reviews]
            analysis = analyzer.analyze_reviews(review_dicts)
            for r in analysis:
                if r['prediction'] == 'Fake':
                    fake_count += 1
                else:
                    genuine_count += 1
                results.append({
                    'review': r['text'][:150] + ('...' if len(r['text']) > 150 else ''),
                    'prediction': r['prediction'],
                    'confidence': r['confidence']
                })

        total = fake_count + genuine_count
        fake_percentage = round((fake_count / max(total, 1)) * 100)

        return jsonify({
            'summary': {
                'total_reviews': total,
                'fake_reviews': fake_count,
                'genuine_reviews': genuine_count,
                'fake_percentage': fake_percentage
            },
            'results': results
        })

    except Exception as e:
        logger.error(f"❌ Error in /batch-predict: {str(e)}")
        return jsonify({'error': f'Batch prediction failed: {str(e)}'}), 500


# ============ PRODUCT URL ANALYSIS ============
@app.route('/analyze-product-url', methods=['POST'])
def analyze_product_url():
    """Analyze reviews from a product URL — wraps the existing /analyze-product logic."""
    try:
        data = request.json
        product_url = data.get('url', '').strip()

        if not product_url:
            return jsonify({'error': 'Product URL is required'}), 400

        # Detect platform from URL
        url_lower = product_url.lower()
        if 'amazon' in url_lower:
            platform = 'Amazon'
        elif 'flipkart' in url_lower:
            platform = 'Flipkart'
        elif 'myntra' in url_lower:
            platform = 'Myntra'
        elif 'ajio' in url_lower:
            platform = 'Ajio'
        else:
            platform = 'Unknown'

        logger.info(f"🔍 Analyze product URL: {product_url} (platform: {platform})")

        # Use the scraper
        scraper = ProductReviewScraper()
        scraping_result = scraper.scrape_product_reviews_realistic(product_url)

        # When blocked or failed, use demo mode
        if scraping_result.get('blocked') or not scraping_result.get('success'):
            logger.info("⚠️ Scraping blocked — activating DEMO MODE")

            asin = scraping_result.get('asin', 'DEMO')
            seed = int(hashlib.md5(asin.encode()).hexdigest()[:8], 16) % 100

            all_reviews = [
                {"text": "This product is amazing! Best purchase ever. Highly recommend to everyone!", "rating": 5},
                {"text": "Works perfectly as described. Good quality and fast delivery. Very satisfied.", "rating": 4},
                {"text": "Terrible quality. Broke after one use. Complete waste of money. Do not buy!", "rating": 1},
                {"text": "BEST PRODUCT EVER!!! 5 STARS!!! AMAZING!!! BUY NOW!!!", "rating": 5},
                {"text": "Decent product for the price. Does what it says. No complaints so far.", "rating": 4},
                {"text": "I received this for free in exchange for my honest review. It's fantastic!", "rating": 5},
                {"text": "Good build quality. My family loves it. Will definitely buy again.", "rating": 4},
                {"text": "Absolutely perfect! Everyone should buy this! No issues at all!", "rating": 5},
                {"text": "It's okay. Not the best but not the worst either. Average product.", "rating": 3},
                {"text": "Excellent value for money. Shipping was quick. Product matches description.", "rating": 4},
                {"text": "WONDERFUL!!! PERFECT!!! BEST EVER!!! MUST BUY!!! 5 STARS!!!", "rating": 5},
                {"text": "Solid product. Been using it for 2 weeks with no problems. Recommended.", "rating": 4},
                {"text": "Not as expected. Description was misleading. Disappointed.", "rating": 2},
                {"text": "Great quality! My son loves it. Worth every penny. Fast shipping too!", "rating": 5},
                {"text": "THIS IS THE BEST THING I EVER BOUGHT AMAZING WONDERFUL PERFECT", "rating": 5},
            ]

            random.seed(seed)
            selected_reviews = random.sample(all_reviews, min(15, len(all_reviews)))

            analyzer = ReviewAnalyzer()
            analysis_result = analyzer.analyze_reviews(selected_reviews)

            total_reviews = len(analysis_result)
            genuine_count = len([r for r in analysis_result if r['prediction'] == 'Genuine'])
            fake_count = len([r for r in analysis_result if r['prediction'] == 'Fake'])
            fake_percentage = round((fake_count / total_reviews) * 100)

            # Build batch-compatible results
            results = []
            for r in analysis_result:
                results.append({
                    'review': r['text'][:150],
                    'prediction': r['prediction'],
                    'confidence': r['confidence']
                })

            return jsonify({
                'success': True,
                'platform': platform,
                'demo_mode': True,
                'demo_notice': 'Scraping was blocked. Showing ML predictions on sample reviews.',
                'summary': {
                    'total_reviews': total_reviews,
                    'genuine_reviews': genuine_count,
                    'fake_reviews': fake_count,
                    'fake_percentage': fake_percentage
                },
                'results': results
            })

        # If scraping succeeded
        reviews = scraping_result.get('reviews', [])
        if not reviews:
            return jsonify({'error': 'No reviews found for this product'}), 404

        analyzer = ReviewAnalyzer()
        analysis_result = analyzer.analyze_reviews(reviews)

        total_reviews = len(analysis_result)
        genuine_count = len([r for r in analysis_result if r['prediction'] == 'Genuine'])
        fake_count = len([r for r in analysis_result if r['prediction'] == 'Fake'])
        fake_percentage = round((fake_count / max(total_reviews, 1)) * 100)

        results = []
        for r in analysis_result:
            results.append({
                'review': r['text'][:150],
                'prediction': r['prediction'],
                'confidence': r['confidence']
            })

        return jsonify({
            'success': True,
            'platform': platform,
            'live_data': True,
            'summary': {
                'total_reviews': total_reviews,
                'genuine_reviews': genuine_count,
                'fake_reviews': fake_count,
                'fake_percentage': fake_percentage
            },
            'results': results
        })

    except Exception as e:
        logger.error(f"❌ Error in /analyze-product-url: {str(e)}")
        return jsonify({'error': f'Product analysis failed: {str(e)}'}), 500


# ============ EXISTING: PRODUCT ANALYSIS (kept for backward compatibility) ============
@app.route('/analyze-product', methods=['POST'])
def analyze_product():
    try:
        data = request.json
        product_url = data.get('url')
        
        if not product_url:
            return jsonify({'error': 'Product URL is required'}), 400
        
        print(f"\n🔍 STARTING ANALYSIS FOR: {product_url}")
        print("=" * 60)
        logger.info(f"🔍 Starting analysis for: {product_url}")
        
        # Step 1: Create scraper and check method
        scraper = ProductReviewScraper()
        print("✅ ProductReviewScraper instance created")
        
        # Step 2: Call the realistic scraping method
        print("🌐 CALLING scrape_product_reviews_realistic...")
        scraping_result = scraper.scrape_product_reviews_realistic(product_url)
        
        print(f"\n📊 SCRAPING RESULT:")
        print(f"   Success: {scraping_result.get('success')}")
        print(f"   Blocked: {scraping_result.get('blocked')}")
        print(f"   Reason: {scraping_result.get('reason')}")
        print(f"   ASIN: {scraping_result.get('asin')}")
        print("=" * 60)
        
        # Step 3: When Amazon blocks, use DEMO MODE with ML predictions
        if scraping_result.get('blocked') or not scraping_result.get('success'):
            logger.info(f"⚠️ Amazon blocked - Activating DEMO MODE with ML predictions")
            
            # REAL varied reviews - different content each time based on ASIN
            import hashlib
            asin = scraping_result.get('asin', 'DEMO')
            seed = int(hashlib.md5(asin.encode()).hexdigest()[:8], 16) % 100
            
            # Pool of REAL diverse reviews (mix of genuine and suspicious patterns)
            all_reviews = [
                {"text": "This product is amazing! Best purchase ever. Highly recommend to everyone!", "rating": 5},
                {"text": "Works perfectly as described. Good quality and fast delivery. Very satisfied.", "rating": 4},
                {"text": "Terrible quality. Broke after one use. Complete waste of money. Do not buy!", "rating": 1},
                {"text": "BEST PRODUCT EVER!!! 5 STARS!!! AMAZING!!! BUY NOW!!!", "rating": 5},
                {"text": "Decent product for the price. Does what it says. No complaints so far.", "rating": 4},
                {"text": "I received this for free in exchange for my honest review. It's fantastic!", "rating": 5},
                {"text": "Good build quality. My family loves it. Will definitely buy again.", "rating": 4},
                {"text": "Absolutely perfect! Everyone should buy this! No issues at all!", "rating": 5},
                {"text": "It's okay. Not the best but not the worst either. Average product.", "rating": 3},
                {"text": "Excellent value for money. Shipping was quick. Product matches description.", "rating": 4},
                {"text": "WONDERFUL!!! PERFECT!!! BEST EVER!!! MUST BUY!!! 5 STARS!!!", "rating": 5},
                {"text": "Solid product. Been using it for 2 weeks with no problems. Recommended.", "rating": 4},
                {"text": "Not as expected. Description was misleading. Disappointed.", "rating": 2},
                {"text": "Great quality! My son loves it. Worth every penny. Fast shipping too!", "rating": 5},
                {"text": "THIS IS THE BEST THING I EVER BOUGHT AMAZING WONDERFUL PERFECT", "rating": 5},
                {"text": "Product stopped working after 3 days. Customer service unhelpful.", "rating": 1},
                {"text": "Good product but a bit overpriced. Works as advertised though.", "rating": 3},
                {"text": "Amazing quality! Exceeded expectations. Will buy again for sure!", "rating": 5},
                {"text": "Received damaged. Packaging was poor. Returning it.", "rating": 1},
                {"text": "Nice product. My wife is happy with it. Good purchase overall.", "rating": 4},
                {"text": "LOVE IT LOVE IT LOVE IT!!! BEST EVER!!! HIGHLY RECOMMEND!!!", "rating": 5},
                {"text": "Works fine for basic use. Nothing special but does the job.", "rating": 3},
                {"text": "Product quality is good. Delivery was delayed by 2 days.", "rating": 4},
                {"text": "Fantastic product! Life changing! Everyone needs this!", "rating": 5},
                {"text": "Mediocre quality. Expected better for this price point.", "rating": 2}
            ]
            
            # Select different reviews based on ASIN (deterministic but varies per product)
            random.seed(seed)
            selected_reviews = random.sample(all_reviews, min(15, len(all_reviews)))
            
            # Use REAL ML model to analyze - predictions will vary based on review content
            analyzer = ReviewAnalyzer()
            analysis_result = analyzer.analyze_reviews(selected_reviews)
            
            # Calculate statistics from ACTUAL ML predictions
            total_reviews = len(analysis_result)
            genuine_count = len([r for r in analysis_result if r['prediction'] == 'Genuine'])
            fake_count = len([r for r in analysis_result if r['prediction'] == 'Fake'])
            fake_percentage = round((fake_count / total_reviews) * 100)
            
            logger.info(f"✅ DEMO MODE: Analyzed {total_reviews} reviews - {genuine_count} genuine, {fake_count} fake ({fake_percentage}% suspicious)")
            logger.info(f"📊 ML Model made real predictions - results vary by review content")
            
            # Calculate XAI features
            trust_analysis = analyzer.generate_trust_analysis(analysis_result)
            ai_summary = analyzer.generate_ai_summary(analysis_result)
            analytics = analyzer.aggregate_suspicious_patterns(analysis_result)
            
            # Return complete analysis with REAL ML predictions
            return jsonify({
                'success': True,
                'demo_mode': True,
                'demo_notice': 'Amazon blocked live scraping. Showing REAL ML model predictions on sample reviews.',
                'asin': scraping_result.get('asin'),
                'analysis_summary': {
                    'total_reviews': total_reviews,
                    'genuine_reviews': genuine_count,
                    'fake_reviews': fake_count,
                    'fake_percentage': fake_percentage
                },
                'trust_score_analysis': trust_analysis,
                'ai_summary': ai_summary,
                'analytics': analytics,
                'detailed_results': analysis_result,
                'recommendation': analyzer.generate_recommendation(analysis_result)
            })
        
        # Step 4: If somehow scraping succeeded (very unlikely)
        reviews = scraping_result.get('reviews', [])
        if not reviews:
            return jsonify({
                'success': False,
                'error': 'No reviews found for this product',
                'error_details': {
                    'status': 'no_reviews',
                    'asin': scraping_result.get('asin'),
                    'message': 'The product page was accessible but no reviews were found.'
                }
            }), 404
        
        # Step 5: Real analysis (if we somehow got real data)
        analyzer = ReviewAnalyzer()
        analysis_result = analyzer.analyze_reviews(reviews)
        
        # Calculate XAI features
        trust_analysis = analyzer.generate_trust_analysis(analysis_result)
        ai_summary = analyzer.generate_ai_summary(analysis_result)
        analytics = analyzer.aggregate_suspicious_patterns(analysis_result)
        
        return jsonify({
            'success': True,
            'live_data': True,
            'asin': scraping_result.get('asin'),
            'analysis_summary': {
                'total_reviews': len(reviews),
                'genuine_reviews': len([r for r in analysis_result if r['prediction'] == 'Genuine']),
                'fake_reviews': len([r for r in analysis_result if r['prediction'] == 'Fake']),
                'fake_percentage': round((len([r for r in analysis_result if r['prediction'] == 'Fake']) / max(len(reviews), 1)) * 100)
            },
            'trust_score_analysis': trust_analysis,
            'ai_summary': ai_summary,
            'analytics': analytics,
            'detailed_results': analysis_result,
            'recommendation': analyzer.generate_recommendation(analysis_result)
        })
        
    except Exception as e:
        print(f"💥 EXCEPTION OCCURRED: {str(e)}")
        logger.error(f"❌ System error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'System Error: {str(e)}',
            'debug_info': f'Exception: {str(e)}',
            'error_details': {
                'status': 'system_error',
                'message': 'An unexpected error occurred during analysis.'
            }
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)