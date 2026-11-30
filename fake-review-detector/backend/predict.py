import joblib
import json
import re
import sys
from datetime import datetime

from review_analyzer import ReviewAnalyzer
from fake_detector import FakeReviewDetector

class FakeReviewPredictor:
    """
    Prediction service used by the Flask application.

    IMPORTANT:
    The saved TF-IDF + Logistic Regression model was trained on the
    Amazon Polarity dataset. That model learns review SENTIMENT
    (positive/negative), not fake/genuine authenticity.

    Therefore:
      - ML model -> sentiment + sentiment confidence
      - ReviewAnalyzer -> suspicious-pattern/authenticity signal

    The "Genuine/Fake" result is an indicative text-pattern result,
    not proof of authenticity.
    """

    def __init__(self, config_path="model/config.json"):
        self.model = None
        self.vectorizer = None
        self.config = None
        self.analyzer = ReviewAnalyzer()
        self.duplicate_detector = FakeReviewDetector()

        self.load_config(config_path)
        self.load_models()

    # ==========================================================
    # MODEL LOADING
    # ==========================================================

    def load_config(self, config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                self.config = json.load(f)

            print("✅ Configuration loaded successfully")

        except FileNotFoundError:
            print(f"❌ Config file not found at: {config_path}")
            sys.exit(1)

        except json.JSONDecodeError:
            print("❌ Invalid JSON in configuration file")
            sys.exit(1)

    def load_models(self):
        try:
            print("📦 Loading trained model...")

            self.model = joblib.load(
                self.config["model_path"]
            )

            self.vectorizer = joblib.load(
                self.config["vectorizer_path"]
            )

            print("✅ Models loaded successfully!")

        except FileNotFoundError as e:
            print(f"❌ Model files not found: {e}")
            print(
                "Please train the model first using: "
                "python train_model.py"
            )
            sys.exit(1)

        except Exception as e:
            print(f"❌ Error loading models: {e}")
            sys.exit(1)

    # ==========================================================
    # TEXT CLEANING
    # ==========================================================

    def clean_text(self, text):
        if not text:
            return ""

        text = str(text).lower()

        # Remove URLs.
        text = re.sub(
            r"http\S+|www\S+|https\S+",
            "",
            text,
            flags=re.MULTILINE
        )

        # Remove email addresses.
        text = re.sub(
            r"\S+@\S+",
            "",
            text
        )

        # Remove HTML.
        text = re.sub(
            r"<[^>]+>",
            "",
            text
        )

        # Keep basic punctuation because it can be useful
        # to the sentiment model.
        text = re.sub(
            r"[!]{2,}",
            "!",
            text
        )

        text = re.sub(
            r"[?]{2,}",
            "?",
            text
        )

        text = re.sub(
            r"[.]{3,}",
            "...",
            text
        )

        text = re.sub(
            r"[^a-zA-Z0-9\s.,!?'’-]",
            " ",
            text
        )

        text = re.sub(
            r"\s+",
            " ",
            text
        ).strip()

        return text

    # ==========================================================
    # EXPLAINABLE TEXT FEATURES
    # ==========================================================

    def extract_features(self, text):
        text = str(text or "")

        words = text.lower().split()

        word_frequency = {}

        for word in words:
            word_frequency[word] = (
                word_frequency.get(word, 0) + 1
            )

        max_word_repetition = (
            max(word_frequency.values())
            if word_frequency
            else 0
        )

        unique_word_ratio = (
            len(set(words)) / len(words)
            if words
            else 0
        )

        return {
            "length": len(text),
            "word_count": len(words),
            "sentence_count": len(
                [
                    s
                    for s in re.split(
                        r"[.!?]+",
                        text
                    )
                    if s.strip()
                ]
            ),
            "exclamation_count": text.count("!"),
            "question_count": text.count("?"),
            "caps_ratio": (
                sum(
                    1
                    for c in text
                    if c.isupper()
                ) / len(text)
                if text
                else 0
            ),
            "max_word_repetition": (
                max_word_repetition
            ),
            "unique_word_ratio": (
                unique_word_ratio
            )
        }

    # ==========================================================
    # SENTIMENT MODEL
    # ==========================================================

    def _sentiment_from_model(
        self,
        cleaned_text
    ):
        """
        Use the trained Amazon Polarity model only for sentiment.

        Amazon Polarity convention:
          0 -> Negative
          1 -> Positive
        """

        X_vec = self.vectorizer.transform(
            [cleaned_text]
        )

        prediction = self.model.predict(
            X_vec
        )[0]

        probabilities = self.model.predict_proba(
            X_vec
        )[0]

        classes = list(
            getattr(
                self.model,
                "classes_",
                [0, 1]
            )
        )

        probability_map = {
            str(cls): float(probability)
            for cls, probability in zip(
                classes,
                probabilities
            )
        }

        # The project's trained model uses Amazon Polarity:
        # class 0 = negative, class 1 = positive.
        if prediction == 1:
            sentiment = "Positive"
        elif prediction == 0:
            sentiment = "Negative"
        else:
            # Safe fallback for unexpected class labels.
            sentiment = (
                "Positive"
                if float(prediction) > 0
                else "Negative"
            )

        confidence = float(
            max(probabilities)
        ) * 100

        if confidence >= 80:
            confidence_level = "Very High"
        elif confidence >= 70:
            confidence_level = "High"
        elif confidence >= 60:
            confidence_level = "Medium"
        else:
            confidence_level = "Low"

        return {
            "sentiment": sentiment,
            "sentiment_confidence": round(
                confidence,
                2
            ),
            "sentiment_confidence_level": (
                confidence_level
            ),
            "sentiment_model_class": int(
                prediction
            ) if isinstance(
                prediction,
                (int,)
            ) else str(prediction),
            "sentiment_probabilities": (
                probability_map
            )
        }

    # ==========================================================
    # SINGLE REVIEW
    # ==========================================================

    def predict_review(
        self,
        review_text,
        include_features=False
    ):
        """
        Return a complete review analysis.

        prediction/confidence remain backward compatible:
          prediction -> Genuine/Fake authenticity signal
          confidence -> authenticity confidence

        Additional fields:
          sentiment -> Positive/Negative
          sentiment_confidence
          suspiciousness_score
        """

        if not review_text or not str(
            review_text
        ).strip():

            return {
                "error": "Empty review text provided",
                "prediction": None,
                "confidence": 0
            }

        original_text = str(
            review_text
        ).strip()

        cleaned_text = self.clean_text(
            original_text
        )

        if len(cleaned_text) < 5:
            return {
                "error": (
                    "Review text too short "
                    "after cleaning"
                ),
                "prediction": None,
                "confidence": 0
            }

        try:
            # --------------------------------------------------
            # 1. ML MODEL = SENTIMENT
            # --------------------------------------------------
            sentiment_result = (
                self._sentiment_from_model(
                    cleaned_text
                )
            )

            # --------------------------------------------------
            # 2. REVIEW ANALYZER = AUTHENTICITY SIGNAL
            # --------------------------------------------------
            analysis = (
                self.analyzer.analyze_reviews(
                    [
                        {
                            "text": original_text,
                            "rating": 3
                        }
                    ]
                )[0]
            )

            authenticity = analysis[
                "prediction"
            ]

            authenticity_confidence = (
                analysis[
                    "authenticity_confidence"
                ]
            )

            suspiciousness_score = (
                analysis[
                    "suspiciousness_score"
                ]
            )

            # --------------------------------------------------
            # 3. RECOMMENDATION
            # --------------------------------------------------
            if authenticity == "Fake":
                if authenticity_confidence >= 80:
                    recommendation = (
                        "Be Cautious - strong "
                        "suspicious patterns detected"
                    )
                    risk_level = "High Risk"
                else:
                    recommendation = (
                        "Be Cautious - possible "
                        "suspicious patterns"
                    )
                    risk_level = "Medium Risk"

            else:
                recommendation = (
                    "Review appears relatively natural"
                )
                risk_level = (
                    "Low Risk"
                    if suspiciousness_score < 30
                    else "Medium Risk"
                )

            response = {
                # Backward-compatible authenticity result.
                "prediction": authenticity,
                "confidence": (
                    authenticity_confidence
                ),
                "confidence_level": (
                    "Very High"
                    if authenticity_confidence >= 85
                    else "High"
                    if authenticity_confidence >= 75
                    else "Medium"
                ),

                # Explicit authenticity fields.
                "authenticity": authenticity,
                "authenticity_confidence": (
                    authenticity_confidence
                ),
                "suspiciousness_score": (
                    suspiciousness_score
                ),

                # ML sentiment fields.
                "sentiment": sentiment_result[
                    "sentiment"
                ],
                "sentiment_confidence": (
                    sentiment_result[
                        "sentiment_confidence"
                    ]
                ),
                "sentiment_confidence_level": (
                    sentiment_result[
                        "sentiment_confidence_level"
                    ]
                ),
                "sentiment_model_class": (
                    sentiment_result[
                        "sentiment_model_class"
                    ]
                ),
                "sentiment_probabilities": (
                    sentiment_result[
                        "sentiment_probabilities"
                    ]
                ),

                "recommendation": recommendation,
                "risk_level": risk_level,

                "original_length": len(
                    original_text
                ),
                "cleaned_length": len(
                    cleaned_text
                ),

                "explanation": analysis.get(
                    "explanation",
                    []
                ),

                "influential_words": analysis.get(
                    "influential_words",
                    []
                ),

                "timestamp": datetime.now().isoformat()
            }

            if include_features:
                response[
                    "text_features"
                ] = self.extract_features(
                    original_text
                )

            return response

        except Exception as e:
            return {
                "error": (
                    f"Prediction failed: {str(e)}"
                ),
                "prediction": None,
                "confidence": 0
            }

    # ==========================================================
    # BATCH PREDICTION
    # ==========================================================

    def predict_batch(
        self,
        reviews,
        include_features=False
    ):

        if not reviews or not isinstance(
            reviews,
            list
        ):
            return {
                "error": (
                    "Invalid reviews list provided"
                )
            }

        if len(reviews) > 100:
            return {
                "error": (
                    "Maximum 100 reviews "
                    "allowed per batch"
                )
            }

        results = []
        
        duplicate_analysis = self.duplicate_detector.detect_duplicate_reviews(
            [
                item.get("text", item.get("review", ""))
                if isinstance(item, dict)
                else str(item)
                for item in reviews
            ]
        )

        fake_count = 0
        genuine_count = 0
        total_confidence = 0

        sentiment_counts = {
            "Positive": 0,
            "Negative": 0,
            "Neutral": 0
        }

        for index, item in enumerate(
            reviews
        ):

            # Support both:
            # "review text"
            # {"text": "...", "rating": 5}
            if isinstance(item, dict):
                review_text = item.get(
                    "text",
                    item.get(
                        "review",
                        ""
                    )
                )
            else:
                review_text = str(item)

            result = self.predict_review(
                review_text,
                include_features
            )

            result["index"] = index

            if result.get(
                "prediction"
            ):

                if result[
                    "prediction"
                ] == "Fake":

                    fake_count += 1

                else:
                    genuine_count += 1

                total_confidence += (
                    result.get(
                        "confidence",
                        0
                    )
                )

            sentiment = result.get(
                "sentiment"
            )

            if sentiment in sentiment_counts:
                sentiment_counts[
                    sentiment
                ] += 1

            results.append(result)

        valid_predictions = (
            fake_count
            + genuine_count
        )

        average_confidence = (
            total_confidence
            / valid_predictions
            if valid_predictions
            else 0
        )

        fake_percentage = (
            fake_count
            / valid_predictions
            * 100
            if valid_predictions
            else 0
        )

        if fake_percentage > 60:
            overall_recommendation = (
                "HIGH REVIEW RISK"
            )
        elif fake_percentage > 30:
            overall_recommendation = (
                "MEDIUM REVIEW RISK"
            )
        elif fake_percentage > 10:
            overall_recommendation = (
                "LOW REVIEW RISK"
            )
        else:
            overall_recommendation = (
                "MOST REVIEWS SHOW LOW "
                "SUSPICIOUSNESS"
            )

        return {
            "batch_summary": {
                "total_reviews": len(
                    reviews
                ),
                "valid_predictions": (
                    valid_predictions
                ),
                "fake_reviews": fake_count,
                "genuine_reviews": (
                    genuine_count
                ),
                "fake_percentage": round(
                    fake_percentage,
                    2
                ),
                "average_confidence": round(
                    average_confidence,
                    2
                ),
                "overall_recommendation": (
                    overall_recommendation
                ),
                "sentiment_distribution": (
                    sentiment_counts
                ),
                "duplicate_analysis": duplicate_analysis
            },
            "individual_results": results,
            "timestamp": datetime.now().isoformat()
        }

    # ==========================================================
    # PRODUCT ANALYSIS
    # ==========================================================

    def analyze_product_reviews(
        self,
        product_reviews
    ):

        if not product_reviews:
            return {
                "error": "No reviews provided"
            }

        # Use ReviewAnalyzer for product-level
        # authenticity and intelligence signals.
        normalized_reviews = []

        for item in product_reviews:

            if isinstance(item, dict):
                normalized_reviews.append({
                    "text": item.get(
                        "text",
                        item.get(
                            "review",
                            ""
                        )
                    ),
                    "rating": item.get(
                        "rating",
                        3
                    )
                })
            else:
                normalized_reviews.append({
                    "text": str(item),
                    "rating": 3
                })
            duplicate_analysis = (
                self.duplicate_detector.detect_duplicate_reviews(
                    [
                        review["text"]
                        for review in normalized_reviews
                    ]
                )
            )

        analyzed = (
            self.analyzer.analyze_reviews(
                normalized_reviews
            )
        )

        fake_count = sum(
            1
            for result in analyzed
            if result["prediction"]
            == "Fake"
        )

        genuine_count = (
            len(analyzed)
            - fake_count
        )

        fake_percentage = (
            fake_count
            / len(analyzed)
            * 100
            if analyzed
            else 0
        )

        average_confidence = (
            sum(
                result[
                    "authenticity_confidence"
                ]
                for result in analyzed
            )
            / len(analyzed)
            if analyzed
            else 0
        )

        if fake_percentage > 60:
            overall_recommendation = (
                "HIGH REVIEW RISK"
            )
        elif fake_percentage > 30:
            overall_recommendation = (
                "MEDIUM REVIEW RISK"
            )
        elif fake_percentage > 10:
            overall_recommendation = (
                "LOW REVIEW RISK"
            )
        else:
            overall_recommendation = (
                "MOST REVIEWS SHOW LOW "
                "SUSPICIOUSNESS"
            )

        return {
            "product_analysis": {
                "total_reviews_analyzed": (
                    len(analyzed)
                ),
                "fake_review_count": (
                    fake_count
                ),
                "genuine_review_count": (
                    genuine_count
                ),
                "fake_review_percentage": (
                    round(
                        fake_percentage,
                        2
                    )
                ),
                "confidence_score": round(
                    average_confidence,
                    2
                )
            },
            
            "duplicate_analysis": duplicate_analysis,
            
            "buying_recommendation": {
                "should_buy": (
                    fake_percentage < 30
                ),
                "confidence_level": (
                    "High"
                    if average_confidence >= 75
                    else "Medium"
                    if average_confidence >= 60
                    else "Low"
                ),
                "risk_assessment": (
                    overall_recommendation
                ),
                "reasons": (
                    []
                )
            },

            "detailed_results": analyzed,

            "sentiment_summary": {
                "positive": sum(
                    1
                    for result in analyzed
                    if result[
                        "sentiment"
                    ] == "Positive"
                ),
                "negative": sum(
                    1
                    for result in analyzed
                    if result[
                        "sentiment"
                    ] == "Negative"
                ),
                "neutral": sum(
                    1
                    for result in analyzed
                    if result[
                        "sentiment"
                    ] == "Neutral"
                )
            },

            "timestamp": datetime.now().isoformat()
        }

    # ==========================================================
    # BACKWARD-COMPATIBLE GLOBAL HELPERS
    # ==========================================================


predictor = None


def initialize_predictor():
    global predictor

    if predictor is None:
        predictor = FakeReviewPredictor()

    return predictor


def predict_review(review_text):
    pred = initialize_predictor()

    return pred.predict_review(
        review_text
    )


def predict_batch(reviews):
    pred = initialize_predictor()

    return pred.predict_batch(
        reviews
    )


# ==========================================================
# COMMAND-LINE TESTING
# ==========================================================

if __name__ == "__main__":

    print(
        "🕵️ Fake Review Detector - "
        "Prediction Module"
    )
    print("=" * 60)
    print(
        "ML model role: Sentiment classification"
    )
    print(
        "Authenticity role: Explainable "
        "suspicious-pattern analysis"
    )
    print("=" * 60)

    try:
        pred = FakeReviewPredictor()

        while True:

            print("\nChoose an option:")
            print("1. Analyze single review")
            print("2. Analyze multiple reviews")
            print("3. Test sample reviews")
            print("4. Exit")

            choice = input(
                "\nEnter your choice (1-4): "
            ).strip()

            if choice == "1":

                review = input(
                    "\nEnter a review: "
                ).strip()

                if not review:
                    print(
                        "❌ No review entered."
                    )
                    continue

                result = pred.predict_review(
                    review,
                    include_features=True
                )

                print("\n" + "=" * 40)
                print("ANALYSIS RESULT")
                print("=" * 40)

                if result.get("error"):
                    print(
                        f"❌ {result['error']}"
                    )
                    continue

                print(
                    "Authenticity:",
                    result["prediction"]
                )

                print(
                    "Authenticity confidence:",
                    f"{result['confidence']}%"
                )

                print(
                    "Sentiment:",
                    result["sentiment"]
                )

                print(
                    "Sentiment confidence:",
                    f"{result['sentiment_confidence']}%"
                )

                print(
                    "Suspiciousness:",
                    result["suspiciousness_score"]
                )

                print(
                    "Recommendation:",
                    result["recommendation"]
                )

            elif choice == "2":

                print(
                    "\nEnter reviews "
                    "(one per line). "
                    "Press Enter twice to finish:"
                )

                reviews = []

                while True:
                    review = input().strip()

                    if not review:
                        break

                    reviews.append(review)

                if not reviews:
                    print(
                        "❌ No reviews entered."
                    )
                    continue

                result = pred.predict_batch(
                    reviews
                )

                if result.get("error"):
                    print(
                        f"❌ {result['error']}"
                    )
                    continue

                summary = result[
                    "batch_summary"
                ]

                print("\n" + "=" * 40)
                print("BATCH RESULT")
                print("=" * 40)

                print(
                    "Total:",
                    summary[
                        "total_reviews"
                    ]
                )

                print(
                    "Genuine:",
                    summary[
                        "genuine_reviews"
                    ]
                )

                print(
                    "Suspicious:",
                    summary[
                        "fake_reviews"
                    ]
                )

                print(
                    "Suspicious percentage:",
                    f"{summary['fake_percentage']}%"
                )

                print(
                    "Sentiment:",
                    summary[
                        "sentiment_distribution"
                    ]
                )

            elif choice == "3":

                samples = [
                    (
                        "I have used this product "
                        "for three weeks. The build "
                        "quality is solid and the "
                        "battery lasts all day."
                    ),
                    (
                        "Very disappointed. The "
                        "stitching came undone within "
                        "the first week and customer "
                        "service did not help."
                    ),
                    (
                        "AMAZING!!! PERFECT PRODUCT!!! "
                        "BEST EVER!!! BUY NOW!!!"
                    )
                ]

                result = pred.predict_batch(
                    samples
                )

                for item in result[
                    "individual_results"
                ]:
                    print("\n" + "-" * 40)
                    print(
                        "Review:",
                        item["text"][:120]
                        if "text" in item
                        else "N/A"
                    )
                    print(
                        "Authenticity:",
                        item["prediction"],
                        f"({item['confidence']}%)"
                    )
                    print(
                        "Sentiment:",
                        item["sentiment"],
                        f"({item['sentiment_confidence']}%)"
                    )
                    print(
                        "Suspiciousness:",
                        item[
                            "suspiciousness_score"
                        ]
                    )

            elif choice == "4":
                print("Goodbye.")
                break

            else:
                print(
                    "❌ Please choose 1, 2, 3 or 4."
                )

    except KeyboardInterrupt:
        print("\n\nStopped by user.")

    except Exception as e:
        print(
            f"\n❌ Unexpected error: {e}"
        )
        sys.exit(1)
