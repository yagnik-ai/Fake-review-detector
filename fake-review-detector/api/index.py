from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import datetime
import re

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Lightweight rule-based detector for Vercel
class LightweightFakeDetector:
    """Lightweight fake review detector using pattern matching"""
    
    def __init__(self):
        self.fake_patterns = [
            r'\b(amazing|awesome|perfect|incredible|fantastic)\b.*!{2,}',
            r'\b(best|worst)\s+(ever|product|purchase)\b',
            r'\b(must buy|highly recommend|don\'t buy)\b',
            r'!{3,}',
            r'\b(fake|scam|waste|terrible)\b.*!+',
        ]
        self.genuine_patterns = [
            r'\b(purchased|bought|ordered)\b',
            r'\b(delivery|shipping|arrived)\b',
            r'\b(however|but|although)\b',
            r'\b(quality|price|value)\b',
        ]
    
    def analyze_review(self, text):
        """Analyze a single review"""
        try:
            text_lower = text.lower()
            
            # Count pattern matches
            fake_score = sum(1 for pattern in self.fake_patterns if re.search(pattern, text_lower, re.IGNORECASE))
            genuine_score = sum(1 for pattern in self.genuine_patterns if re.search(pattern, text_lower, re.IGNORECASE))
            
            # Additional heuristics
            exclamation_count = text.count('!')
            caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
            word_count = len(text.split())
            
            # Scoring
            fake_score += exclamation_count * 0.5
            fake_score += caps_ratio * 10
            
            if word_count < 10:
                fake_score += 2
            elif word_count > 50:
                genuine_score += 1
            
            # Determine prediction
            total_score = fake_score + genuine_score
            if total_score == 0:
                confidence = 0.5
                prediction = "Genuine"
            else:
                fake_probability = fake_score / total_score
                prediction = "Fake" if fake_probability > 0.5 else "Genuine"
                confidence = max(fake_probability, 1 - fake_probability)
            
            return {
                'prediction': prediction,
                'confidence': round(confidence, 2),
                'text': text[:100] + '...' if len(text) > 100 else text
            }
        except Exception as e:
            logger.error(f"Error analyzing review: {str(e)}")
            return {
                'prediction': "Unknown",
                'confidence': 0.5,
                'text': text[:100] if len(text) > 100 else text
            }
    
    def analyze_reviews(self, reviews):
        """Analyze multiple reviews"""
        return [self.analyze_review(review) for review in reviews]

# Initialize detector
detector = LightweightFakeDetector()

@app.route('/')
def index():
    """Home endpoint"""
    return jsonify({
        'message': '🔍 Fake Review Detector API',
        'status': 'running',
        'version': '2.0',
        'deployment': 'vercel',
        'model': 'lightweight_rule_based',
        'endpoints': {
            '/': 'API info',
            '/api/health': 'Health check',
            '/api/analyze': 'Analyze reviews (POST)',
            '/api/demo': 'Demo analysis (GET)'
        }
    })

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.datetime.now().isoformat(),
        'deployment': 'vercel',
        'model': 'lightweight_rule_based',
        'version': '2.0'
    })

@app.route('/api/demo')
def demo():
    """Demo endpoint with sample analysis"""
    sample_reviews = [
        "This product is AMAZING!!! Best purchase ever!!!",
        "Good quality product. Delivery was fast and packaging was secure.",
        "Terrible product! Complete waste of money! DON'T BUY!!!"
    ]
    
    analysis = detector.analyze_reviews(sample_reviews)
    
    return jsonify({
        'success': True,
        'demo': True,
        'sample_reviews': sample_reviews,
        'analysis': analysis
    })

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Analyze reviews endpoint"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        # Handle single review
        if 'review' in data:
            review = data['review']
            result = detector.analyze_review(review)
            return jsonify({
                'success': True,
                'single_review': True,
                'result': result
            })
        
        # Handle multiple reviews
        if 'reviews' in data:
            reviews = data['reviews']
            if not isinstance(reviews, list):
                return jsonify({'error': 'Reviews must be a list'}), 400
            
            analysis = detector.analyze_reviews(reviews)
            
            fake_count = sum(1 for r in analysis if r['prediction'] == 'Fake')
            genuine_count = sum(1 for r in analysis if r['prediction'] == 'Genuine')
            total = len(analysis)
            fake_percentage = round((fake_count / max(total, 1)) * 100)
            
            # Generate recommendation
            if fake_percentage > 50:
                recommendation = "⚠️ High fake review percentage detected. Be cautious about this product."
            elif fake_percentage > 30:
                recommendation = "⚡ Moderate fake reviews detected. Research more before purchasing."
            else:
                recommendation = "✅ Most reviews appear genuine. This product seems trustworthy."
            
            return jsonify({
                'success': True,
                'multiple_reviews': True,
                'summary': {
                    'total_reviews': total,
                    'genuine_reviews': genuine_count,
                    'fake_reviews': fake_count,
                    'fake_percentage': fake_percentage
                },
                'analysis': analysis,
                'recommendation': recommendation,
                'note': 'Using lightweight pattern-based detection for Vercel deployment.'
            })
        
        return jsonify({'error': 'Please provide either "review" or "reviews" in the request'}), 400
        
    except Exception as e:
        logger.error(f"Error in analyze endpoint: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found', 'status': 404}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error', 'status': 500}), 500

# For local development
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
