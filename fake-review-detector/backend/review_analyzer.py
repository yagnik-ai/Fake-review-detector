import re
from collections import Counter


class ReviewAnalyzer:
    """
    Explainable review-intelligence engine.

    IMPORTANT:
    - Authenticity and sentiment are separate signals.
    - "Genuine" means no strong suspicious writing indicators were found.
    - It does NOT prove that a review is genuine.
    - Sentiment describes whether the review text is positive,
      negative, or neutral.
    """

    def __init__(self):

        # Only strong promotional phrases are treated as suspicious.
        # Normal positive adjectives such as "excellent", "perfect",
        # and "fantastic" are sentiment words, not spam indicators.
        self.promotional_words = [
            'best ever',
            'life changing',
            'highly recommend',
            'five stars',
            'must buy',
            '100% guaranteed',
            'money back guarantee',
            'guaranteed result',
            'buy now',
            'order now',
            'get yours now'
        ]

        # These are actual spam/advertising patterns.
        # Normal negative opinions are deliberately excluded.
        self.spam_phrases = [
            'buy now',
            'click here',
            'limited time offer',
            'special offer',
            'promo code',
            'use my code',
            'free gift',
            'get yours now',
            'order now'
        ]

        self.positive_words = [
            'good', 'great', 'excellent', 'amazing', 'perfect',
            'love', 'happy', 'best', 'fantastic', 'wonderful',
            'satisfied', 'nice', 'solid', 'useful', 'reliable',
            'comfortable', 'durable', 'fast', 'easy', 'helpful',
            'worth', 'works', 'working'
        ]

        self.negative_words = [
            'bad', 'terrible', 'awful', 'worst', 'hate',
            'disappointed', 'poor', 'waste', 'broken',
            'damaged', 'misleading', 'unhelpful', 'delayed',
            'mediocre', 'slow', 'difficult', 'expensive',
            'defective', 'problem', 'problems', 'issue',
            'issues', 'return', 'stopped'
        ]

        self.aspect_keywords = {
            'Quality': [
                'quality', 'build', 'material', 'materials',
                'durable', 'sturdy', 'premium'
            ],
            'Price': [
                'price', 'cost', 'expensive', 'cheap',
                'value', 'worth', 'money'
            ],
            'Delivery': [
                'delivery', 'shipping', 'arrived',
                'arrival', 'package', 'packaging'
            ],
            'Performance': [
                'performance', 'works', 'working',
                'operation', 'speed', 'reliable'
            ],
            'Design': [
                'design', 'look', 'looks',
                'appearance', 'style', 'aesthetic'
            ],
            'Installation': [
                'install', 'installation', 'setup',
                'instructions', 'assembly'
            ],
            'Customer Service': [
                'customer service', 'support',
                'customer support', 'warranty',
                'representative'
            ],
            'Battery': [
                'battery', 'charge', 'charging', 'battery life'
            ],
            'Comfort': [
                'comfortable', 'comfort', 'fit', 'feel'
            ]
        }

    # ==========================================================
    # TEXT / SENTIMENT
    # ==========================================================

    def _extract_features(self, text):
        text = str(text or '')
        text_lower = text.lower()
        length = len(text)

        caps_count = sum(1 for c in text if c.isupper())
        caps_ratio = caps_count / length if length else 0

        exclamation_count = text.count('!')
        question_count = text.count('?')

        found_promo_words = [
            word for word in self.promotional_words
            if word in text_lower
        ]

        found_spam_phrases = [
            phrase for phrase in self.spam_phrases
            if phrase in text_lower
        ]

        positive_count = sum(
            1 for word in self.positive_words
            if re.search(r'\b' + re.escape(word) + r'\b', text_lower)
        )

        negative_count = sum(
            1 for word in self.negative_words
            if re.search(r'\b' + re.escape(word) + r'\b', text_lower)
        )

        if positive_count > negative_count:
            sentiment = 'Positive'
        elif negative_count > positive_count:
            sentiment = 'Negative'
        else:
            sentiment = 'Neutral'

        words = re.findall(r'\b[a-zA-Z]+\b', text_lower)
        word_count = len(words)
        unique_word_count = len(set(words))

        return {
            'length': length,
            'word_count': word_count,
            'caps_ratio': round(caps_ratio, 3),
            'exclamation_count': exclamation_count,
            'question_count': question_count,
            'promo_words': found_promo_words,
            'spam_phrases': found_spam_phrases,
            'sentiment': sentiment,
            'positive_word_count': positive_count,
            'negative_word_count': negative_count,
            'unique_word_ratio': round(
                unique_word_count / word_count, 3
            ) if word_count else 0
        }

    def calculate_sentiment(self, text):
        features = self._extract_features(text)

        positive = features['positive_word_count']
        negative = features['negative_word_count']
        total = positive + negative

        if total == 0:
            score = 0
            confidence = 50
        else:
            score = round(
                ((positive - negative) / total) * 100,
                2
            )
            confidence = round(
                abs(positive - negative) / total * 100
            )

        return {
            'sentiment': features['sentiment'],
            'positive_words': positive,
            'negative_words': negative,
            'sentiment_score': score,
            'sentiment_confidence': confidence
        }

    # ==========================================================
    # AUTHENTICITY / SUSPICIOUSNESS
    # ==========================================================

    def _generate_explanation(self, features):
        reasons = []
        influential_words = (
            features['promo_words'] +
            features['spam_phrases']
        )

        suspiciousness_score = 0

        if features['caps_ratio'] > 0.20:
            reasons.append('Capital letter abuse detected')
            suspiciousness_score += 25

        if features['exclamation_count'] >= 3:
            reasons.append('Excessive exclamation marks')
            suspiciousness_score += 20

        if len(features['promo_words']) >= 2:
            reasons.append('Excessive promotional language')
            suspiciousness_score += 30

        if len(features['spam_phrases']) >= 1:
            reasons.append('Spam-like writing pattern')
            suspiciousness_score += 25

        if features['length'] < 20:
            reasons.append('Unusually short review')
            suspiciousness_score += 15

        if (
            features['word_count'] >= 5
            and features['unique_word_ratio'] < 0.45
        ):
            reasons.append('High word repetition')
            suspiciousness_score += 15

        suspiciousness_score = min(
            100,
            suspiciousness_score
        )

        if not reasons:
            reasons.append(
                'No strong suspicious writing indicators detected'
            )

        return (
            reasons,
            influential_words,
            suspiciousness_score
        )

    def analyze_reviews(self, reviews):
        """
        Analyze reviews with two separate dimensions:

        1. Authenticity indicator:
           Fake / Genuine + confidence
        2. Sentiment:
           Positive / Negative / Neutral + confidence
        """

        analyzed_reviews = []

        for review in reviews:

            text = str(
                review.get('text', '')
                or review.get('review', '')
                or ''
            )

            rating = review.get('rating', 3)

            try:
                rating = float(rating)
            except (TypeError, ValueError):
                rating = 3.0

            features = self._extract_features(text)

            (
                explanations,
                influential_words,
                suspiciousness_score
            ) = self._generate_explanation(features)

            # Authenticity classification is based ONLY on
            # suspicious writing signals.
            if (
                suspiciousness_score >= 45
                or (
                    suspiciousness_score >= 30
                    and rating >= 4.5
                )
            ):
                prediction = 'Fake'
                authenticity_confidence = min(
                    100,
                    max(
                        70,
                        suspiciousness_score + 5
                    )
                )
            else:
                prediction = 'Genuine'
                authenticity_confidence = min(
                    90,
                    max(
                        70,
                        70 + (30 - suspiciousness_score) * 0.67
        )
    )

            sentiment_result = self.calculate_sentiment(
                text
            )

            # Keep the old "confidence" field for frontend
            # compatibility, but make it explicitly mean
            # authenticity confidence.
            analyzed_reviews.append({
                'text': text,

                # Existing frontend/API field.
                'prediction': prediction,
                'confidence': round(
                    authenticity_confidence,
                    2
                ),

                # Explicit names to prevent confusion.
                'authenticity': prediction,
                'authenticity_confidence': round(
                    authenticity_confidence,
                    2
                ),

                'rating': rating,

                'sentiment': sentiment_result[
                    'sentiment'
                ],

                'sentiment_confidence': sentiment_result[
                    'sentiment_confidence'
                ],

                'sentiment_score': sentiment_result[
                    'sentiment_score'
                ],

                'explanation': explanations,
                'influential_words': influential_words,

                # Explicitly name this as suspiciousness.
                'suspiciousness_score': suspiciousness_score,

                # Keep compatibility with previous code.
                'spam_score': suspiciousness_score,

                'features': features
            })

        return analyzed_reviews

    # ==========================================================
    # ASPECT ANALYSIS
    # ==========================================================

    def extract_aspects(self, analysis_results):

        if not analysis_results:
            return []

        aspect_data = {}

        for result in analysis_results:

            text_lower = str(
                result.get('text', '')
            ).lower()

            sentiment = result.get(
                'sentiment',
                'Neutral'
            )

            for aspect, keywords in self.aspect_keywords.items():

                matched = [
                    keyword
                    for keyword in keywords
                    if keyword in text_lower
                ]

                if not matched:
                    continue

                if aspect not in aspect_data:
                    aspect_data[aspect] = {
                        'mentions': 0,
                        'positive': 0,
                        'negative': 0,
                        'neutral': 0,
                        'keywords': Counter()
                    }

                aspect_data[aspect]['mentions'] += 1

                if sentiment == 'Positive':
                    aspect_data[aspect]['positive'] += 1
                elif sentiment == 'Negative':
                    aspect_data[aspect]['negative'] += 1
                else:
                    aspect_data[aspect]['neutral'] += 1

                for keyword in matched:
                    aspect_data[aspect]['keywords'][
                        keyword
                    ] += 1

        aspects = []

        for aspect, data in aspect_data.items():

            mentions = data['mentions']

            if data['positive'] > data['negative']:
                sentiment = 'Positive'
            elif data['negative'] > data['positive']:
                sentiment = 'Negative'
            else:
                sentiment = 'Mixed'

            aspects.append({
                'aspect': aspect,
                'mentions': mentions,
                'sentiment': sentiment,
                'positive_mentions': data['positive'],
                'negative_mentions': data['negative'],
                'neutral_mentions': data['neutral'],
                'positive_percentage': round(
                    data['positive'] / mentions * 100
                ),

                'negative_percentage': round(
                    data['negative'] / mentions * 100
                ),

                'neutral_percentage': round(
                    data['neutral'] / mentions * 100
                ),
                'keywords': [
                    word
                    for word, _ in
                    data['keywords'].most_common(5)
                ]
            })

        aspects.sort(
            key=lambda item: item['mentions'],
            reverse=True
        )

        return aspects[:8]

    # ==========================================================
    # PROS / CONS
    # ==========================================================

    def generate_pros_cons(self, analysis_results):

        aspects = self.extract_aspects(
            analysis_results
        )

        pros = []
        cons = []

        for aspect in aspects:

            if aspect['sentiment'] == 'Positive':
                pros.append({
                    'aspect': aspect['aspect'],
                    'mentions': aspect['mentions'],
                    'reason': (
                        f"{aspect['aspect']} received mostly "
                        f"positive sentiment."
                    )
                })

            elif aspect['sentiment'] == 'Negative':
                cons.append({
                    'aspect': aspect['aspect'],
                    'mentions': aspect['mentions'],
                    'reason': (
                        f"{aspect['aspect']} received mostly "
                        f"negative sentiment."
                    )
                })

        return {
            'pros': pros[:5],
            'cons': cons[:5]
        }

    # ==========================================================
    # RATING / TEXT CONSISTENCY
    # ==========================================================

    def check_rating_consistency(self, analysis_results):

        if not analysis_results:
            return {
                'total_reviews': 0,
                'consistent_reviews': 0,
                'inconsistent_reviews': 0,
                'consistency_percentage': 0,
                'inconsistencies': []
            }

        consistent = 0
        inconsistent = 0
        inconsistencies = []

        for index, result in enumerate(
            analysis_results
        ):

            rating = result.get(
                'rating',
                3
            )

            sentiment = result.get(
                'sentiment',
                'Neutral'
            )

            try:
                rating = float(rating)
            except (TypeError, ValueError):
                rating = 3.0

            if rating >= 4:
                expected = 'Positive'
            elif rating <= 2:
                expected = 'Negative'
            else:
                expected = 'Neutral'

            is_consistent = (
                expected == 'Neutral'
                or sentiment == expected
            )

            if is_consistent:
                consistent += 1
            else:
                inconsistent += 1

                inconsistencies.append({
                    'review_index': index + 1,
                    'rating': rating,
                    'text_sentiment': sentiment,
                    'indicator': (
                        'High rating with negative text'
                        if rating >= 4
                        else
                        'Low rating with positive text'
                    )
                })

        total = len(analysis_results)

        return {
            'total_reviews': total,
            'consistent_reviews': consistent,
            'inconsistent_reviews': inconsistent,
            'consistency_percentage': round(
                consistent / total * 100
            ),
            'inconsistency_percentage': round(
                inconsistent / total * 100
            ),
            'inconsistencies': inconsistencies[:20],
            'note': (
                'A rating/text mismatch is only a consistency '
                'indicator. It does not prove that a review is fake.'
            )
        }

    # ==========================================================
    # DUPLICATE DETECTION
    # ==========================================================

    def _normalize_for_duplicate_detection(self, text):

        text = str(text or '').lower()

        text = re.sub(
            r'[^a-z0-9\s]',
            ' ',
            text
        )

        text = re.sub(
            r'\s+',
            ' ',
            text
        ).strip()

        return text

    def _calculate_text_similarity(
        self,
        text_a,
        text_b
    ):

        words_a = set(
            self._normalize_for_duplicate_detection(
                text_a
            ).split()
        )

        words_b = set(
            self._normalize_for_duplicate_detection(
                text_b
            ).split()
        )

        if not words_a or not words_b:
            return 0.0

        intersection = len(
            words_a.intersection(words_b)
        )

        union = len(
            words_a.union(words_b)
        )

        return (
            intersection / union
            if union
            else 0.0
        )

    def detect_duplicate_reviews(
        self,
        analysis_results
    ):

        if not analysis_results:
            return {
                'duplicate_groups': [],
                'duplicate_review_count': 0,
                'duplicate_percentage': 0
            }

        texts = [
            result.get('text', '')
            for result in analysis_results
        ]

        normalized = [
            self._normalize_for_duplicate_detection(
                text
            )
            for text in texts
        ]

        groups = []
        assigned = set()

        text_map = {}

        for index, text in enumerate(
            normalized
        ):

            if text:
                text_map.setdefault(
                    text,
                    []
                ).append(index)

        for text, indexes in text_map.items():

            if len(indexes) > 1:

                groups.append({
                    'type': 'Exact duplicate',
                    'review_indices': [
                        index + 1
                        for index in indexes
                    ],
                    'similarity': 100,
                    'count': len(indexes)
                })

                assigned.update(indexes)

        for i in range(len(texts)):

            if i in assigned:
                continue

            group = [i]

            for j in range(
                i + 1,
                len(texts)
            ):

                if j in assigned:
                    continue

                similarity = (
                    self._calculate_text_similarity(
                        texts[i],
                        texts[j]
                    )
                )

                if similarity >= 0.80:
                    group.append(j)

            if len(group) > 1:

                similarity_values = [
                    self._calculate_text_similarity(
                        texts[i],
                        texts[x]
                    )
                    for x in group[1:]
                ]

                average_similarity = (
                    sum(similarity_values)
                    / len(similarity_values)
                    if similarity_values
                    else 1.0
                )

                groups.append({
                    'type': 'Near duplicate',
                    'review_indices': [
                        index + 1
                        for index in group
                    ],
                    'similarity': round(
                        average_similarity * 100
                    ),
                    'count': len(group)
                })

                assigned.update(group)

        duplicate_review_count = sum(
            group['count']
            for group in groups
        )

        total = len(texts)

        return {
            'duplicate_groups': groups[:20],
            'duplicate_review_count': (
                duplicate_review_count
            ),
            'duplicate_percentage': round(
                duplicate_review_count /
                total * 100
            ) if total else 0,
            'note': (
                'Repeated review text is a suspicious indicator, '
                'not proof of coordinated or fake activity.'
            )
        }

    # ==========================================================
    # SUMMARY
    # ==========================================================

    def generate_ai_summary(self, analysis_results):

        if not analysis_results:
            return None

        total = len(analysis_results)

        fake_count = sum(
            1
            for result in analysis_results
            if result.get('prediction') == 'Fake'
        )

        fake_percentage = round(
            fake_count / total * 100
        )

        sentiment_counts = Counter(
            result.get(
                'sentiment',
                'Neutral'
            )
            for result in analysis_results
        )

        positive_count = sentiment_counts.get(
            'Positive',
            0
        )

        negative_count = sentiment_counts.get(
            'Negative',
            0
        )

        neutral_count = sentiment_counts.get(
            'Neutral',
            0
        )

        if positive_count > negative_count:
            overall_sentiment = 'Mostly Positive'
        elif negative_count > positive_count:
            overall_sentiment = 'Mostly Negative'
        else:
            overall_sentiment = 'Mixed'

        pros_cons = self.generate_pros_cons(
            analysis_results
        )

        aspects = self.extract_aspects(
            analysis_results
        )

        consistency = self.check_rating_consistency(
            analysis_results
        )

        duplicates = self.detect_duplicate_reviews(
            analysis_results
        )

        if aspects:
            top_aspect = aspects[0]['aspect']
            top_aspect_mentions = aspects[0]['mentions']
        else:
            top_aspect = 'No clear aspect'
            top_aspect_mentions = 0

        if fake_percentage >= 40:
            suspicious_pattern = (
                f"High suspicious-review signal: "
                f"{fake_percentage}% of analyzed reviews "
                f"were flagged by the authenticity indicators."
            )
        elif fake_percentage >= 20:
            suspicious_pattern = (
                f"Moderate suspicious-review signal: "
                f"{fake_percentage}% of analyzed reviews "
                f"were flagged by the authenticity indicators."
            )
        else:
            suspicious_pattern = (
                f"Low suspicious-review signal: "
                f"{fake_percentage}% of analyzed reviews "
                f"were flagged by the authenticity indicators."
            )

        if total < 5:
            final_note = (
                'Limited review data is available, so the '
                'analysis should be interpreted cautiously.'
            )
        elif fake_percentage >= 40:
            final_note = (
                'A relatively high share of reviews shows '
                'suspicious writing patterns. Consider checking '
                'additional independent sources.'
            )
        elif consistency['inconsistency_percentage'] >= 25:
            final_note = (
                'Some reviews show a mismatch between their '
                'numerical ratings and detected text sentiment.'
            )
        else:
            final_note = (
                'The analyzed reviews provide useful signals '
                'about sentiment and review patterns, but no '
                'text-based analysis can establish authenticity '
                'with certainty.'
            )

        return {
            'overall_sentiment': overall_sentiment,

            'sentiment_distribution': {
                'positive': round(
                    positive_count / total * 100
                ),
                'neutral': round(
                    neutral_count / total * 100
                ),
                'negative': round(
                    negative_count / total * 100
                )
            },

            'appreciated': [
                item['aspect']
                for item in pros_cons['pros']
            ],

            'complaints': [
                item['aspect']
                for item in pros_cons['cons']
            ],

            'top_aspect': {
                'name': top_aspect,
                'mentions': top_aspect_mentions
            },

            'suspicious_pattern': suspicious_pattern,

            'consistency_indicator': {
                'percentage': (
                    consistency[
                        'consistency_percentage'
                    ]
                ),
                'inconsistent_reviews': (
                    consistency[
                        'inconsistent_reviews'
                    ]
                )
            },

            'duplicate_indicator': {
                'percentage': (
                    duplicates[
                        'duplicate_percentage'
                    ]
                ),
                'duplicate_reviews': (
                    duplicates[
                        'duplicate_review_count'
                    ]
                )
            },

            'final_note': final_note
        }

    # ==========================================================
    # TRUST SCORE
    # ==========================================================

    def generate_trust_analysis(
        self,
        analysis_results,
        include_rating_consistency=True
    ):

        if not analysis_results:
            return None

        total = len(analysis_results)

        genuine_count = sum(
            1
            for result in analysis_results
            if result.get('prediction') == 'Genuine'
        )

        fake_count = total - genuine_count

        genuine_percentage = (
            genuine_count / total * 100
        )

        fake_percentage = (
            fake_count / total * 100
        )

        avg_confidence = (
            sum(
                result.get(
                    'authenticity_confidence',
                    result.get('confidence', 0)
                )
                for result in analysis_results
            ) / total
        )

        avg_suspiciousness = (
            sum(
                result.get(
                    'suspiciousness_score',
                    result.get('spam_score', 0)
                )
                for result in analysis_results
            ) / total
        )

        if include_rating_consistency:
            consistency = self.check_rating_consistency(
                analysis_results
            )
        else:
            consistency = {
                'consistency_percentage': 0,
                'inconsistency_percentage': 0,
                'inconsistent_reviews': []
            }

        duplicates = self.detect_duplicate_reviews(
            analysis_results
        )

        # Start with the proportion of reviews that do not
        # show strong suspicious patterns.
        base_score = genuine_percentage

        suspiciousness_penalty = (
            avg_suspiciousness * 0.15
        )

        consistency_penalty = (
            consistency[
                'inconsistency_percentage'
            ] * 0.10
        )

        duplicate_penalty = (
            duplicates[
                'duplicate_percentage'
            ] * 0.10
        )

        trust_score = round(
            base_score
            - suspiciousness_penalty
            - consistency_penalty
            - duplicate_penalty
        )

        trust_score = max(
            0,
            min(
                100,
                trust_score
            )
        )

        if trust_score >= 75:
            risk_level = 'Low Risk'
        elif trust_score >= 45:
            risk_level = 'Medium Risk'
        else:
            risk_level = 'High Risk'

        return {
            'trust_score': trust_score,
            'score_label': 'Indicative Trust Score',
            'risk_level': risk_level,

            'genuine_percentage': round(
                genuine_percentage
            ),

            'fake_percentage': round(
                fake_percentage
            ),

            'average_confidence': round(
                avg_confidence
            ),

            'average_suspicious_pattern_score': round(
                avg_suspiciousness
            ),

            'rating_consistency': (
                consistency[
                    'consistency_percentage'
                ]
            ),

            'duplicate_review_percentage': (
                duplicates[
                    'duplicate_percentage'
                ]
            ),

            'score_components': {
                'genuine_review_signal': round(
                    genuine_percentage
                ),
                'suspicious_language_penalty': round(
                    suspiciousness_penalty,
                    2
                ),
                'consistency_penalty': round(
                    consistency_penalty,
                    2
                ),
                'duplicate_penalty': round(
                    duplicate_penalty,
                    2
                )
            },

            'note': (
                'This is an indicative reliability score based '
                'on available review signals. It is not a factual '
                'determination of review authenticity or product quality.'
            )
        }

    # ==========================================================
    # AGGREGATE ANALYTICS
    # ==========================================================

    def aggregate_suspicious_patterns(
        self,
        analysis_results
    ):

        if not analysis_results:
            return {
                'patterns': {},
                'sentiment_distribution': {}
            }

        promo_words_count = 0
        caps_abuse_count = 0
        exclamations_count = 0
        high_suspiciousness_count = 0

        sentiment_counts = {
            'Positive': 0,
            'Neutral': 0,
            'Negative': 0
        }

        for result in analysis_results:

            features = result.get(
                'features',
                {}
            )

            promo_words_count += len(
                features.get(
                    'promo_words',
                    []
                )
            )

            if features.get(
                'caps_ratio',
                0
            ) > 0.20:
                caps_abuse_count += 1

            if features.get(
                'exclamation_count',
                0
            ) >= 3:
                exclamations_count += 1

            if result.get(
                'suspiciousness_score',
                result.get('spam_score', 0)
            ) >= 45:
                high_suspiciousness_count += 1

            sentiment = result.get(
                'sentiment',
                'Neutral'
            )

            if sentiment not in sentiment_counts:
                sentiment = 'Neutral'

            sentiment_counts[sentiment] += 1

        total = len(analysis_results)

        consistency = self.check_rating_consistency(
            analysis_results
        )

        duplicates = self.detect_duplicate_reviews(
            analysis_results
        )

        return {
            'patterns': {
                'promotional_words': promo_words_count,
                'caps_abuse': caps_abuse_count,
                'excessive_exclamations': exclamations_count,
                'high_spam_reviews': high_suspiciousness_count,
                'duplicate_reviews': (
                    duplicates[
                        'duplicate_review_count'
                    ]
                ),
                'rating_text_inconsistencies': (
                    consistency[
                        'inconsistent_reviews'
                    ]
                )
            },

            'sentiment_distribution': {
                'positive': round(
                    sentiment_counts['Positive']
                    / total * 100
                ) if total else 0,

                'neutral': round(
                    sentiment_counts['Neutral']
                    / total * 100
                ) if total else 0,

                'negative': round(
                    sentiment_counts['Negative']
                    / total * 100
                ) if total else 0
            },

            'aspect_analysis': self.extract_aspects(
                analysis_results
            ),

            'rating_consistency': consistency,

            'duplicate_analysis': duplicates
        }

    # ==========================================================
    # RECOMMENDATION
    # ==========================================================

    def generate_recommendation(
        self,
        analysis_results
    ):

        if not analysis_results:
            return {
                'decision': 'INSUFFICIENT DATA',
                'reason': (
                    'No reviews available for analysis.'
                )
            }

        trust_analysis = self.generate_trust_analysis(
            analysis_results
        )

        trust_score = trust_analysis[
            'trust_score'
        ]

        fake_percentage = trust_analysis[
            'fake_percentage'
        ]

        if trust_score >= 75:

            return {
                'decision': 'Generally Reliable',
                'reason': (
                    f'The available review signals produce '
                    f'an indicative trust score of '
                    f'{trust_score}/100. Approximately '
                    f'{fake_percentage}% of analyzed reviews '
                    f'were flagged by the suspicious-pattern '
                    f'indicators.'
                ),
                'trust_score': trust_score
            }

        if trust_score >= 45:

            return {
                'decision': 'Review Carefully',
                'reason': (
                    f'The available signals produce an '
                    f'indicative trust score of '
                    f'{trust_score}/100. The review set contains '
                    f'a mixture of normal and suspicious patterns.'
                ),
                'trust_score': trust_score
            }

        return {
            'decision': 'High Review Risk',
            'reason': (
                f'The available signals produce a low '
                f'indicative trust score of {trust_score}/100. '
                f'A relatively large share of the analyzed '
                f'reviews shows suspicious patterns.'
            ),
            'trust_score': trust_score
        }
