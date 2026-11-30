# Verifai --- AI Review Intelligence & Trust Analyzer

> **Fake Review Detector with multi-signal review analysis**

Verifai is a full-stack AI-assisted review analysis system developed as
a B.Tech CSE (AI) project.

It combines **ML-based fake/genuine detection** with supporting signals
such as suspicious patterns, sentiment, duplicate reviews, rating-text
consistency, aspect analysis, and multi-review analysis.

The system helps users understand review evidence. It does **not** claim
that a review is definitely fake or that a product is objectively
trustworthy.

------------------------------------------------------------------------

## Project Overview

### Problem

Online reviews can contain misleading, repetitive, promotional, or
suspicious content. A simple Fake/Genuine classifier alone does not
explain the broader review evidence.

### Solution

Verifai provides:

-   Fake/Genuine Review Detection
-   Suspicious Pattern Detection
-   Sentiment Analysis
-   Exact Duplicate Detection
-   Rating vs Text Consistency
-   Batch / Product-Level Review Analysis
-   Aspect-Level Analysis
-   Review-Level Results & Filtering
-   Indicative Reliability / Trust Signal
-   Review Analysis History

------------------------------------------------------------------------

## Technology Stack

  Component       Technology
  --------------- -----------------------------------------
  Frontend        React + TypeScript
  Backend         Python + Flask
  ML              Scikit-learn
  Text Features   TF-IDF
  Classifier      Logistic Regression
  API             Flask REST-style endpoints
  Storage         Browser/local storage where implemented

------------------------------------------------------------------------

## System Flow

``` text
User
 ↓
React + TypeScript
 ↓
Flask API
 ↓
┌──────────────────────┬────────────────────────┐
│ ML Authenticity      │ Review Intelligence    │
│ TF-IDF + Logistic    │ Suspicious Patterns    │
│ Regression           │ Sentiment              │
│                      │ Duplicates             │
│                      │ Rating/Text Consistency│
└──────────┬───────────┴───────────┬────────────┘
           ↓                       ↓
        Review-Level / Multi-Review Analysis
                       ↓
              Indicative Reliability
                       ↓
                  Result UI
```

------------------------------------------------------------------------

## Machine Learning

``` text
Dataset
 ↓
Data Cleaning & Preprocessing
 ↓
Train/Test Split
 ↓
TF-IDF
 ↓
Model Comparison + 5-Fold Cross-Validation
 ↓
Logistic Regression
 ↓
Evaluation
 ↓
Saved Model + Vectorizer
```

### Final Dataset

``` text
Total reviews: 28,530
Genuine:       14,162
Fake:          14,368

Training:      22,824
Testing:        5,706
```

### Reference Metrics

``` text
Accuracy:     72.59%
Precision:    72.59%
Recall:       72.59%
F1 Score:     72.59%
ROC-AUC:      80.59%
```

These metrics describe performance on the evaluated dataset and do not
represent guaranteed real-world detection accuracy.

------------------------------------------------------------------------

## Main Features

-   **Fake/Genuine Detection:** TF-IDF + Logistic Regression provides
    the primary authenticity signal.
-   **Suspicious Pattern Detection:** Identifies textual and structural
    signals such as excessive praise, repetition, promotional language,
    and unusual writing patterns.
-   **Sentiment Analysis:** Identifies positive, negative, or neutral
    sentiment independently from authenticity.
-   **Duplicate Detection:** Detects exact repeated review text after
    normalization.
-   **Rating vs Text Consistency:** Compares written opinion with the
    supplied star rating.
-   **Multi-Review Analysis:** Aggregates evidence across multiple
    reviews.
-   **Aspect Analysis:** Covers themes such as quality, price, delivery,
    packaging, and durability.
-   **Reliability / Trust Signal:** Provides an indicative summary of
    available review evidence.

> Positive does not mean genuine, and negative does not mean fake.
> Supporting signals are not proof of fraud.

------------------------------------------------------------------------

## Project Structure

``` text
verifai/
├── backend/
│   ├── app.py
│   ├── fake_detector.py
│   ├── predict.py
│   ├── review_analyzer.py
│   ├── train_model.py
│   ├── utils.py
│   ├── requirements.txt
│   └── model/
│       ├── fake_review_model.joblib
│       ├── vectorizer.joblib
│       └── training_metadata.json
│
├── frontend/
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
│
└── README.md
```

------------------------------------------------------------------------

## Testing

Verified areas include:

-   Single-review prediction
-   Sentiment analysis
-   Suspicious-pattern analysis
-   Rating consistency
-   Exact duplicate detection
-   Batch analysis
-   Review-level results and filtering
-   Multi-review aggregation

``` text
3 reviews → 2 unique → 1 duplicate
8 reviews → 6 genuine indicators → 2 suspicious indicators
```

------------------------------------------------------------------------

## Limitations

-   Model performance depends on the training dataset.
-   Fake-review detection is not guaranteed for every real-world review.
-   Heuristic signals are supporting evidence, not proof of fraud.
-   Rating consistency requires an actual rating.
-   Duplicate detection focuses on exact duplicate text.
-   External product-review scraping can be unreliable because websites
    may block or change their interfaces.

------------------------------------------------------------------------

## Project Scope

Verifai demonstrates how **machine learning and multiple review-analysis
signals can be combined into a practical review intelligence system**.

It is designed as an academic project and should be interpreted as an
**evidence-based assistance tool**, not a definitive fraud-detection
authority.
