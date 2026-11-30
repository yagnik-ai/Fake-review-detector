import pandas as pd
import numpy as np
import joblib
import json
import os
import re
import sys
from datetime import datetime

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    precision_recall_fscore_support,
    roc_auc_score
)

import warnings
warnings.filterwarnings("ignore")


class FakeReviewModelTrainer:
    """
    Training system for Verifai.

    Uses:
    - Fake/Genuine labelled reviews
    - TF-IDF text conversion
    - Logistic Regression
    - Multinomial Naive Bayes
    - Random Forest
    """

    def __init__(self, config_path="model/config.json"):
        self.config = self.load_config(config_path)

        self.data = None

        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None

        self.best_model = None
        self.best_vectorizer = None
        self.best_score = 0.0
        self.training_history = {}

    # ---------------------------------------------------------
    # CONFIG
    # ---------------------------------------------------------

    def load_config(self, config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)

            print("✅ Configuration loaded successfully")
            return config

        except FileNotFoundError:
            print(f"❌ Config file not found: {config_path}")
            sys.exit(1)

        except json.JSONDecodeError:
            print("❌ Invalid JSON in config file")
            sys.exit(1)

    # ---------------------------------------------------------
    # TEXT CLEANING
    # ---------------------------------------------------------

    def clean_text(self, text):
        """
        Simple cleaning of review text.
        """

        if pd.isna(text):
            return ""

        text = str(text).lower()

        # Remove URLs
        text = re.sub(r"https?://\S+|www\.\S+", " ", text)

        # Remove email addresses
        text = re.sub(r"\S+@\S+", " ", text)

        # Remove HTML
        text = re.sub(r"<[^>]+>", " ", text)

        # Expand a few common contractions
        contractions = {
            "won't": "will not",
            "can't": "cannot",
            "n't": " not",
            "'re": " are",
            "'ve": " have",
            "'ll": " will",
            "'d": " would",
            "'m": " am",
            "it's": "it is",
            "that's": "that is"
        }

        for old, new in contractions.items():
            text = text.replace(old, new)

        # Keep normal letters, numbers and basic punctuation
        text = re.sub(r"[^a-zA-Z0-9\s.,!?'\-]", " ", text)

        # Remove repeated spaces
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    # ---------------------------------------------------------
    # LOAD DATA
    # ---------------------------------------------------------

    def load_and_preprocess_data(self):
        """
        Load our prepared Fake/Genuine dataset.
        """

        print("\n🔍 Loading Fake/Genuine dataset...")

        file_path = self.config["data_path"]

        if not os.path.exists(file_path):
            print(f"❌ Dataset not found:")
            print(f"   {file_path}")
            sys.exit(1)

        try:
            self.data = pd.read_csv(
                file_path,
                low_memory=False
            )

        except Exception as e:
            print(f"❌ Could not read dataset: {e}")
            sys.exit(1)

        print(f"✅ Dataset loaded: {len(self.data):,} reviews")

        # -----------------------------------------------------
        # CHECK COLUMNS
        # -----------------------------------------------------

        required_columns = ["review_text", "label"]

        missing = [
            column
            for column in required_columns
            if column not in self.data.columns
        ]

        if missing:
            print(f"❌ Missing columns: {missing}")
            print(f"Available columns: {list(self.data.columns)}")
            sys.exit(1)

        # -----------------------------------------------------
        # CLEAN LABELS
        # -----------------------------------------------------

        self.data = self.data.dropna(
            subset=["review_text", "label"]
        )

        self.data["label"] = pd.to_numeric(
            self.data["label"],
            errors="coerce"
        )

        self.data = self.data.dropna(
            subset=["label"]
        )

        self.data["label"] = self.data["label"].astype(int)

        # Make sure only 0 and 1 exist
        invalid_labels = set(
            self.data["label"].unique()
        ) - {0, 1}

        if invalid_labels:
            print(f"❌ Unexpected labels found: {invalid_labels}")
            print("Expected labels: 0 = Genuine, 1 = Fake")
            sys.exit(1)

        # -----------------------------------------------------
        # REMOVE DUPLICATE REVIEWS
        # -----------------------------------------------------

        before = len(self.data)

        self.data = self.data.drop_duplicates(
            subset=["review_text"]
        )

        removed = before - len(self.data)

        print(f"🧹 Removed duplicate reviews: {removed:,}")

        # -----------------------------------------------------
        # CLEAN TEXT
        # -----------------------------------------------------

        print("🧹 Cleaning review text...")

        self.data["text_cleaned"] = (
            self.data["review_text"]
            .apply(self.clean_text)
        )

        # Remove empty reviews
        self.data = self.data[
            self.data["text_cleaned"].str.strip() != ""
        ]

        # Remove extremely short reviews
        min_length = 10

        self.data = self.data[
            self.data["text_cleaned"].str.len() >= min_length
        ]

        print(
            f"✅ Reviews after cleaning: "
            f"{len(self.data):,}"
        )

        self.display_dataset_stats()

        return self.data

    # ---------------------------------------------------------
    # DATASET STATISTICS
    # ---------------------------------------------------------

    def display_dataset_stats(self):
        print("\n" + "=" * 55)
        print("📊 DATASET INFORMATION")
        print("=" * 55)

        total = len(self.data)

        genuine = int(
            (self.data["label"] == 0).sum()
        )

        fake = int(
            (self.data["label"] == 1).sum()
        )

        print(f"Total reviews : {total:,}")
        print(f"Genuine       : {genuine:,}")
        print(f"Fake          : {fake:,}")

        if total > 0:
            print(
                f"Genuine %     : {(genuine / total) * 100:.2f}%"
            )
            print(
                f"Fake %        : {(fake / total) * 100:.2f}%"
            )

        text_lengths = self.data["text_cleaned"].str.len()

        print("\nReview length:")
        print(
            f"Average       : {text_lengths.mean():.1f} characters"
        )
        print(
            f"Median        : {text_lengths.median():.1f} characters"
        )
        print(
            f"Minimum       : {text_lengths.min()} characters"
        )
        print(
            f"Maximum       : {text_lengths.max()} characters"
        )

        print("=" * 55)

    # ---------------------------------------------------------
    # TRAIN / TEST SPLIT
    # ---------------------------------------------------------

    def prepare_data_splits(self):
        print("\n🔧 Preparing training and testing data...")

        X = self.data["text_cleaned"]
        y = self.data["label"]

        self.X_train, self.X_test, self.y_train, self.y_test = (
            train_test_split(
                X,
                y,
                test_size=self.config.get("test_size", 0.2),
                random_state=self.config.get("random_state", 42),
                stratify=y
            )
        )

        print(
            f"✅ Training reviews: {len(self.X_train):,}"
        )

        print(
            f"✅ Testing reviews : {len(self.X_test):,}"
        )

        print("\nTraining labels:")

        print(
            f"  Genuine: {(self.y_train == 0).sum():,}"
        )

        print(
            f"  Fake:    {(self.y_train == 1).sum():,}"
        )

        print("\nTesting labels:")

        print(
            f"  Genuine: {(self.y_test == 0).sum():,}"
        )

        print(
            f"  Fake:    {(self.y_test == 1).sum():,}"
        )

    # ---------------------------------------------------------
    # TF-IDF
    # ---------------------------------------------------------

    def create_vectorizers(self):
        print("\n🔤 Preparing TF-IDF settings...")

        max_features = self.config.get(
            "max_features",
            10000
        )
        vectorizers = {

            "tfidf_basic": TfidfVectorizer(
                max_features=max_features,
                stop_words="english",
                ngram_range=(1, 1),
                min_df=2
            ),

            "tfidf_optimized": TfidfVectorizer(
                max_features=max_features,
                stop_words="english",
                ngram_range=(1, 2),
                min_df=2,
                max_df=0.95,
                sublinear_tf=True
            )
        }

        print(
            f"✅ Maximum text features: {max_features:,}"
        )

        return vectorizers

    # ---------------------------------------------------------
    # MODELS
    # ---------------------------------------------------------

    def create_models(self):
        print("\n🤖 Preparing models...")

        models = {

            'logistic_regression_c025': LogisticRegression(
                    C=0.25,
                    max_iter=500,
                    random_state=self.config.get(
                        "random_state", 42
                    ),
                    class_weight="balanced",
                    solver="liblinear"
                ),

                'logistic_regression_c05': LogisticRegression(
                    C=0.5,
                    max_iter=500,
                    random_state=self.config.get(
                        "random_state", 42
                    ),
                    class_weight="balanced",
                    solver="liblinear"
                ),

                'logistic_regression_c1': LogisticRegression(
                    C=1.0,
                    max_iter=500,
                    random_state=self.config.get(
                        "random_state", 42
                    ),
                    class_weight="balanced",
                    solver="liblinear"
                ),

                'logistic_regression_c2': LogisticRegression(
                    C=2.0,
                    max_iter=500,
                    random_state=self.config.get(
                        "random_state", 42
                    ),
                    class_weight="balanced",
                    solver="liblinear"
                ),

                'logistic_regression_c4': LogisticRegression(
                    C=4.0,
                    max_iter=500,
                    random_state=self.config.get(
                        "random_state", 42
                    ),
                    class_weight="balanced",
                    solver="liblinear"
                ),

            "naive_bayes": MultinomialNB(
                alpha=1.0
            ),

            "random_forest": RandomForestClassifier(
                n_estimators=50,
                max_depth=8,
                class_weight="balanced",
                random_state=self.config.get(
                    "random_state", 42
                ),
                n_jobs=-1
            )
        }

        print(
            "✅ Logistic Regression, Naive Bayes "
            "and Random Forest ready"
        )

        return models

    # ---------------------------------------------------------
    # TRAIN MODELS
    # ---------------------------------------------------------

    def train_and_evaluate_models(self):

        print("\n" + "=" * 60)
        print("🤖 TRAINING AND COMPARING MODELS")
        print("=" * 60)

        vectorizers = self.create_vectorizers()
        models = self.create_models()

        results = []

        for vec_name, vectorizer in vectorizers.items():

            print("\n" + "-" * 60)
            print(f"🔤 Vectorizer: {vec_name}")
            print("-" * 60)

            # Convert review text into numbers
            X_train_vec = vectorizer.fit_transform(
                self.X_train
            )

            X_test_vec = vectorizer.transform(
                self.X_test
            )

            print(
                f"✅ Training data converted to numbers: "
                f"{X_train_vec.shape}"
            )

            for model_name, model in models.items():

                print(
                    f"\n🎯 Training: {model_name}"
                )

                try:

                    

                    # Create a separate model for this experiment
                    current_model = clone(model)

                    # Train
                    current_model.fit(
                        X_train_vec,
                        self.y_train
                    )

                    # Predict
                    y_pred = current_model.predict(
                        X_test_vec
                    )

                    y_proba = current_model.predict_proba(
                        X_test_vec
                    )[:, 1]

                    # Metrics
                    accuracy = accuracy_score(
                        self.y_test,
                        y_pred
                    )

                    precision, recall, f1, _ = (
                        precision_recall_fscore_support(
                            self.y_test,
                            y_pred,
                            average="weighted",
                            zero_division=0
                        )
                    )

                    auc = roc_auc_score(
                        self.y_test,
                        y_proba
                    )

                    # 3-fold validation with TF-IDF fitted separately in each fold
                    cv_pipeline = Pipeline([
                        ("tfidf", clone(vectorizer)),
                        ("model", clone(model))
                    ])

                    cv_scores = cross_val_score(
                        cv_pipeline,
                        self.X_train,
                        self.y_train,
                        cv=self.config.get(
                            "training_config", {}
                        ).get(
                            "cross_validation_folds", 3
                        ),
                        scoring="f1_weighted"
                    )

                    cv_mean = cv_scores.mean()
                    cv_std = cv_scores.std()

                    result = {
                        "vectorizer": vec_name,
                        "model": model_name,
                        "accuracy": accuracy,
                        "precision": precision,
                        "recall": recall,
                        "f1_score": f1,
                        "auc_score": auc,
                        "cv_mean": cv_mean,
                        "cv_std": cv_std,
                        "model_obj": current_model,
                        "vectorizer_obj": vectorizer
                    }

                    results.append(result)

                    print(
                        f"   Accuracy : {accuracy:.4f}"
                    )

                    print(
                        f"   Precision: {precision:.4f}"
                    )

                    print(
                        f"   Recall   : {recall:.4f}"
                    )

                    print(
                        f"   F1 Score : {f1:.4f}"
                    )

                    print(
                        f"   AUC      : {auc:.4f}"
                    )

                    print(
                        f"   CV       : "
                        f"{cv_mean:.4f} ± {cv_std:.4f}"
                    )

                except Exception as e:

                    print(
                        f"   ❌ {model_name} failed:"
                        f" {str(e)}"
                    )

        if not results:

            print("\n❌ No model trained successfully.")
            return None

        
        # Choose the best model using cross-validation
        best = max(
            results,
            key=lambda x: x["cv_mean"]
        )

        print("\n" + "=" * 60)
        print("🏆 BEST MODEL")
        print("=" * 60)

        print(
            f"Model      : {best['model']}"
        )

        print(
            f"Vectorizer : {best['vectorizer']}"
        )

        print(
            f"Accuracy   : {best['accuracy']:.4f}"
        )

        print(
            f"Precision  : {best['precision']:.4f}"
        )

        print(
            f"Recall     : {best['recall']:.4f}"
        )

        print(
            f"F1 Score   : {best['f1_score']:.4f}"
        )

        print(
            f"AUC        : {best['auc_score']:.4f}"
        )

        self.best_model = best["model_obj"]
        self.best_vectorizer = best["vectorizer_obj"]
        self.best_score = best["f1_score"]

        self.training_history = best

        return results

    # ---------------------------------------------------------
    # DETAILED EVALUATION
    # ---------------------------------------------------------

    def detailed_evaluation(self):

        if (
            self.best_model is None
            or self.best_vectorizer is None
        ):
            print("❌ No trained model available.")
            return

        print("\n" + "=" * 60)
        print("📊 DETAILED MODEL EVALUATION")
        print("=" * 60)

        X_test_vec = self.best_vectorizer.transform(
            self.X_test
        )

        y_pred = self.best_model.predict(
            X_test_vec
        )

        y_proba = self.best_model.predict_proba(
            X_test_vec
        )[:, 1]

        print("\n📋 Classification Report:")

        print(
            classification_report(
                self.y_test,
                y_pred,
                target_names=["Genuine", "Fake"],
                zero_division=0
            )
        )

        cm = confusion_matrix(
            self.y_test,
            y_pred
        )

        print("🔍 Confusion Matrix:")
        print()
        print("                 Predicted")
        print("                 Genuine   Fake")
        print(
            f"Actual Genuine   {cm[0, 0]:7d} "
            f"{cm[0, 1]:7d}"
        )
        print(
            f"Actual Fake      {cm[1, 0]:7d} "
            f"{cm[1, 1]:7d}"
        )

        tn, fp, fn, tp = cm.ravel()

        sensitivity = (
            tp / (tp + fn)
            if (tp + fn) > 0
            else 0
        )

        specificity = (
            tn / (tn + fp)
            if (tn + fp) > 0
            else 0
        )

        print("\n📈 Additional information:")

        print(
            f"True Positives  : {tp}"
        )

        print(
            f"True Negatives  : {tn}"
        )

        print(
            f"False Positives : {fp}"
        )

        print(
            f"False Negatives : {fn}"
        )

        print(
            f"Sensitivity     : {sensitivity:.4f}"
        )

        print(
            f"Specificity     : {specificity:.4f}"
        )

        print(
            f"ROC-AUC         : "
            f"{roc_auc_score(self.y_test, y_proba):.4f}"
        )

    # ---------------------------------------------------------
    # SAVE MODEL
    # ---------------------------------------------------------

    def save_model(self):

        if (
            self.best_model is None
            or self.best_vectorizer is None
        ):
            print("❌ Nothing to save.")
            return False

        print("\n💾 Saving trained model...")

        try:

            model_path = self.config["model_path"]
            vectorizer_path = self.config[
                "vectorizer_path"
            ]

            model_dir = os.path.dirname(
                model_path
            )

            os.makedirs(
                model_dir,
                exist_ok=True
            )

            # Save model
            joblib.dump(
                self.best_model,
                model_path
            )

            # Save TF-IDF vectorizer
            joblib.dump(
                self.best_vectorizer,
                vectorizer_path
            )

            # Save metadata
            metadata = {

                "training_date":
                    datetime.now().isoformat(),

                "dataset":
                    self.config["data_path"],

                "dataset_size":
                    len(self.data),

                "train_size":
                    len(self.X_train),

                "test_size":
                    len(self.X_test),

                "label_meaning": {
                    "0": "Genuine",
                    "1": "Fake"
                },

                "best_model":
                    self.training_history["model"],

                "best_vectorizer":
                    self.training_history["vectorizer"],

                "model_performance": {

                    "accuracy":
                        float(
                            self.training_history[
                                "accuracy"
                            ]
                        ),

                    "precision":
                        float(
                            self.training_history[
                                "precision"
                            ]
                        ),

                    "recall":
                        float(
                            self.training_history[
                                "recall"
                            ]
                        ),

                    "f1_score":
                        float(
                            self.training_history[
                                "f1_score"
                            ]
                        ),

                    "auc_score":
                        float(
                            self.training_history[
                                "auc_score"
                            ]
                        ),

                    "cv_mean":
                        float(
                            self.training_history[
                                "cv_mean"
                            ]
                        ),

                    "cv_std":
                        float(
                            self.training_history[
                                "cv_std"
                            ]
                        )
                },

                "purpose":
                    "Fake versus Genuine review classification"
            }

            metadata_path = os.path.join(
                model_dir,
                "training_metadata.json"
            )

            with open(
                metadata_path,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    metadata,
                    f,
                    indent=2
                )

            print(
                f"✅ Model saved: {model_path}"
            )

            print(
                f"✅ Vectorizer saved: "
                f"{vectorizer_path}"
            )

            print(
                f"✅ Metadata saved: "
                f"{metadata_path}"
            )

            return True

        except Exception as e:

            print(
                f"❌ Error while saving model: {e}"
            )

            return False

    # ---------------------------------------------------------
    # COMPLETE PIPELINE
    # ---------------------------------------------------------

    def train_complete_pipeline(self):

        print("\n" + "=" * 60)
        print("🚀 VERIFAI MODEL TRAINING")
        print("=" * 60)

        # 1. Load data
        self.load_and_preprocess_data()

        # 2. Split data
        self.prepare_data_splits()

        # 3. Train models
        results = self.train_and_evaluate_models()

        if not results:
            return False

        # 4. Detailed evaluation
        self.detailed_evaluation()

        # 5. Save best model
        saved = self.save_model()

        if saved:

            print("\n" + "=" * 60)
            print("🎉 TRAINING COMPLETED")
            print("=" * 60)

            print(
                f"Best model: "
                f"{self.training_history['model']}"
            )

            print(
                f"Best vectorizer: "
                f"{self.training_history['vectorizer']}"
            )

            print(
                f"F1 score: "
                f"{self.best_score:.4f}"
            )

            return True

        return False


# -------------------------------------------------------------
# BACKWARD COMPATIBILITY
# -------------------------------------------------------------

def train():

    trainer = FakeReviewModelTrainer()

    return trainer.train_complete_pipeline()


# -------------------------------------------------------------
# MAIN
# -------------------------------------------------------------

if __name__ == "__main__":

    print("🕵️ Verifai - Fake Review Model Training")

    try:

        trainer = FakeReviewModelTrainer()

        success = trainer.train_complete_pipeline()

        if success:

            print(
                "\n✅ Verifai model is ready."
            )

        else:

            print(
                "\n❌ Training failed."
            )

            sys.exit(1)

    except KeyboardInterrupt:

        print(
            "\n🛑 Training stopped by user."
        )

        sys.exit(1)

    except Exception as e:

        print(
            f"\n❌ Unexpected error: {e}"
        )

        sys.exit(1)