const API_BASE_URL = "http://localhost:5000";

export class ApiError extends Error {
  status?: number;

  constructor(message: string, status?: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

/* =========================================================
   SHARED TYPES
   ========================================================= */

export interface TextFeatures {
  word_count?: number;
  sentence_count?: number;
  avg_word_length?: number;
  exclamation_count?: number;
  question_count?: number;
  caps_ratio?: number;
  capitalization_ratio?: number;
  unique_word_ratio?: number;
  wordCount?: number;
  sentenceCount?: number;
  average_word_length?: number;
  exclamationMarks?: number;
  questionMarks?: number;
  uniqueWordRatio?: number;

  [key: string]: unknown;
}

export interface ConsistencyAnalysis {
  score?: number;
  consistency_percentage?: number;
  percentage?: number;
  consistent?: boolean;
  status?: string;
  rating?: number;
  sentiment?: string;
  mismatches?: unknown[];
  inconsistent_reviews?: unknown[];

  [key: string]: unknown;
}

export interface DuplicateAnalysis {
  duplicate_count?: number;
  duplicate_percentage?: number;
  groups?: unknown[];

  [key: string]: unknown;
}

export interface TrustAnalysis {
  trust_score?: number;
  reliability_score?: number;
  risk?: string;
  components?: Record<string, unknown>;

  [key: string]: unknown;
}

/* =========================================================
   SINGLE REVIEW RESPONSE
   ========================================================= */

export interface ReviewAnalysis {
  prediction?: string;
  authenticity?: string;
  label?: string;

  confidence?: number;
  authenticity_confidence?: number;
  authenticityConfidence?: number;

  confidence_level?: string;

  rating?: number;

  sentiment?: string;
  sentiment_confidence?: number;
  sentiment_score?: number;

  suspiciousness_score?: number;
  suspiciousnessScore?: number;
  suspicionScore?: number;

  explanation?: string | string[];
  reasoning?: string | string[];

  influential_words?: string[];

  red_flags?: string[];
  redFlags?: string[];
  suspicious_indicators?: string[];
  genuine_indicators?: string[];

  features?: TextFeatures;

  rating_consistency?: ConsistencyAnalysis | number;
  ratingConsistency?: ConsistencyAnalysis | number;
  consistency?: ConsistencyAnalysis | number;

  buy_recommendation?: string;
  recommendation_reason?: string;
  risk_level?: string;

  timestamp?: string;

  [key: string]: unknown;
}

/* =========================================================
   BATCH / PRODUCT RESPONSE
   ========================================================= */

export interface BatchReviewResult {
  review?: string;
  prediction?: string;
  authenticity?: string;

  confidence?: number;
  authenticity_confidence?: number;

  suspiciousness_score?: number;

  sentiment?: string;
  sentiment_confidence?: number;

  explanation?: string | string[];
  influential_words?: string[];

  error?: string;

  [key: string]: unknown;
}

export interface ReviewSetSummary {
  total_reviews?: number;
  fake_reviews?: number;
  genuine_reviews?: number;

  fake_percentage?: number;
  genuine_percentage?: number;

  positive_reviews?: number;
  negative_reviews?: number;
  neutral_reviews?: number;

  sentiment_distribution?: Record<string, number>;

  [key: string]: unknown;
}

export interface ReviewSetAnalysis {
  total_reviews?: number;
  total?: number;

  fake_reviews?: number;
  suspicious_reviews?: number;
  fake_count?: number;

  genuine_reviews?: number;
  genuine_count?: number;

  fake_percentage?: number;
  genuine_percentage?: number;

  positive_reviews?: number;
  negative_reviews?: number;
  neutral_reviews?: number;

  sentiment_distribution?: Record<string, number>;

  results?: BatchReviewResult[];
  detailed_results?: BatchReviewResult[];

  summary?: ReviewSetSummary;

  duplicate_count?: number;

  consistency_percentage?: number;

  trust_score?: number;
  reliability_score?: number;

  duplicate_analysis?: DuplicateAnalysis;

  rating_consistency?: ConsistencyAnalysis;

  trust_analysis?: TrustAnalysis;

  aspect_analysis?: Record<string, unknown>;

  [key: string]: unknown;
}

/* =========================================================
   HTTP HELPER
   ========================================================= */

async function post<T>(
  path: string,
  body: unknown
): Promise<T> {
  let response: Response;

  try {
    response = await fetch(
      `${API_BASE_URL}${path}`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(body),
      }
    );
  } catch {
    throw new ApiError(
      `Cannot reach Flask backend at ${API_BASE_URL}. Start the backend first.`
    );
  }

  const raw = await response.text();

  let data: unknown = {};

  try {
    data = raw
      ? JSON.parse(raw)
      : {};
  } catch {
    data = {
      message: raw,
    };
  }

  if (!response.ok) {
    const errorData =
      typeof data === "object" &&
      data !== null
        ? (data as Record<string, unknown>)
        : {};

    const message =
      typeof errorData.error === "string"
        ? errorData.error
        : typeof errorData.message === "string"
          ? errorData.message
          : `Backend request failed (${response.status})`;

    throw new ApiError(
      message,
      response.status
    );
  }

  return data as T;
}

/* =========================================================
   NORMALIZE SINGLE REVIEW RESPONSE
   ========================================================= */

/**
 * The Flask backend currently returns text analysis
 * under `text_features`, while the React UI uses
 * `features`.
 *
 * We normalize that difference here so the UI does
 * not need to know backend-specific field names.
 */
function normalizeReviewResponse(
  data: ReviewAnalysis
): ReviewAnalysis {
  return {
    ...data,

    features:
      data.features ??
      (
        data.text_features as
          | TextFeatures
          | undefined
      ),

    authenticity:
      data.authenticity ??
      data.prediction,

    authenticity_confidence:
      data.authenticity_confidence ??
      data.confidence,

    suspiciousness_score:
      data.suspiciousness_score ??
      data.suspiciousnessScore ??
      data.suspicionScore,
  };
}

/* =========================================================
   ANALYZE SINGLE REVIEW
   ========================================================= */

export async function analyzeReview(
  review: string,
  rating?: number
): Promise<ReviewAnalysis> {
  const cleanedReview =
    review.trim();

  if (!cleanedReview) {
    throw new ApiError(
      "Review text is required."
    );
  }

  const body: Record<
    string,
    unknown
  > = {
    review: cleanedReview,
  };

  if (
    rating !== undefined &&
    rating !== null
  ) {
    body.rating = rating;
  }

  const response =
    await post<ReviewAnalysis>(
      "/predict",
      body
    );

  return normalizeReviewResponse(
    response
  );
}

/* =========================================================
   ANALYZE REVIEW SET
   ========================================================= */

/**
 * The current Flask `/batch-predict`
 * endpoint returns:
 *
 * {
 *   summary: {...},
 *   results: [...]
 * }
 *
 * We normalize that response into the
 * ReviewSetAnalysis structure expected
 * by the React UI.
 */
export async function analyzeReviewSet(
  reviews: string[]
): Promise<ReviewSetAnalysis> {
  const cleanedReviews =
    reviews
      .map((review) =>
        String(review).trim()
      )
      .filter(Boolean);

  if (!cleanedReviews.length) {
    throw new ApiError(
      "At least one review is required."
    );
  }

  const response =
    await post<ReviewSetAnalysis>(
      "/batch-predict",
      {
        reviews: cleanedReviews,
      }
    );

  const summary =
    response.summary ?? {};

  const normalized: ReviewSetAnalysis = {
    ...response,

    total_reviews:
      response.total_reviews ??
      summary.total_reviews ??
      response.total,

    fake_reviews:
      response.fake_reviews ??
      summary.fake_reviews ??
      response.fake_count,

    genuine_reviews:
      response.genuine_reviews ??
      summary.genuine_reviews ??
      response.genuine_count,

    fake_percentage:
      response.fake_percentage ??
      summary.fake_percentage,

    genuine_percentage:
      response.genuine_percentage ??
      summary.genuine_percentage,

    positive_reviews:
      response.positive_reviews ??
      summary.positive_reviews,

    negative_reviews:
      response.negative_reviews ??
      summary.negative_reviews,

    neutral_reviews:
      response.neutral_reviews ??
      summary.neutral_reviews,

    sentiment_distribution:
      response.sentiment_distribution ??
      summary.sentiment_distribution,

    results:
      response.results ??
      response.detailed_results ??
      [],

    summary,
  };

  return normalized;
}