import {
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { AnimatePresence, motion } from "motion/react";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  CheckCircle2,
  ChevronRight,
  Clock3,
  Database,
  FileText,
  History,
  Info,
  Loader2,
  Search,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Trash2,
  Upload,
  XCircle,
} from "lucide-react";

import {
  analyzeReview,
  analyzeReviewSet,
  ApiError,
  type ReviewAnalysis,
  type ReviewSetAnalysis,
} from "./services/api";

/* =========================================================
   TYPES
   ========================================================= */

type Page =
  | "analyze"
  | "product"
  | "insights"
  | "history"
  | "about";

type AnalyzeMode = "single" | "batch";

interface SingleHistoryItem {
  id: string;
  type: "single";
  text: string;
  rating?: number;
  result: ReviewAnalysis;
  createdAt: number;
}

interface BatchHistoryItem {
  id: string;
  type: "batch";
  text: string;
  reviews: string[];
  batchResult: ReviewSetAnalysis;
  createdAt: number;
}

type HistoryItem =
  | SingleHistoryItem
  | BatchHistoryItem;

/* =========================================================
   CONSTANTS
   ========================================================= */

const SAMPLE_REVIEW =
  "I have been using this product for 2 months and it works really well. The build quality feels premium and delivery was on time. Only issue is the battery life could be a bit better, but overall a good purchase.";

const SAMPLE_REVIEWS = [
  "I have been using this product for two months and the build quality is good. Delivery was on time and performance has been reliable.",
  "Amazing amazing amazing product! Best product ever! Everyone should buy this immediately!!!",
  "The battery lasts around six hours for me. Charging is quick, but the included cable feels a little weak.",
  "Very useful product and easy to use. Packaging was secure and delivery arrived one day late.",
];

/* =========================================================
   SAFE VALUE HELPERS
   ========================================================= */

function toNumber(value: unknown): number | undefined {
  if (typeof value === "number" && Number.isFinite(value)) {
    return value;
  }

  if (typeof value === "string" && value.trim() !== "") {
    const parsed = Number(value);

    if (Number.isFinite(parsed)) {
      return parsed;
    }
  }

  return undefined;
}

function toStringValue(value: unknown): string | undefined {
  if (typeof value === "string" && value.trim()) {
    return value;
  }

  if (
    typeof value === "number" ||
    typeof value === "boolean"
  ) {
    return String(value);
  }

  return undefined;
}

function toStringArray(value: unknown): string[] {
  if (!Array.isArray(value)) {
    return [];
  }

  return value
    .filter(
      (item) =>
        typeof item === "string" ||
        typeof item === "number"
    )
    .map(String)
    .filter(Boolean);
}

function toRecord(
  value: unknown
): Record<string, unknown> {
  if (
    typeof value === "object" &&
    value !== null &&
    !Array.isArray(value)
  ) {
    return value as Record<string, unknown>;
  }

  return {};
}

function percentValue(value: unknown): number | undefined {
  const number = toNumber(value);

  if (number === undefined) {
    return undefined;
  }

  if (number >= 0 && number <= 1) {
    return number * 100;
  }

  return number;
}

function formatPercent(
  value: unknown,
  fallback = "N/A"
): string {
  const number = percentValue(value);

  if (number === undefined) {
    return fallback;
  }

  return `${Math.round(number)}%`;
}

function formatScore(
  value: unknown,
  fallback = "N/A"
): string {
  const number = toNumber(value);

  if (number === undefined) {
    return fallback;
  }

  return `${Math.round(number)}`;
}

function normalizePrediction(
  result: ReviewAnalysis
): string {
  return String(
    result.prediction ??
      result.label ??
      result.authenticity ??
      ""
  ).toLowerCase();
}

function isSuspiciousResult(
  result: ReviewAnalysis
): boolean {
  const prediction = normalizePrediction(result);

  return (
    prediction.includes("fake") ||
    prediction.includes("suspicious")
  );
}

function displayText(value: unknown): string {
  if (typeof value === "string") {
    return value;
  }

  if (Array.isArray(value)) {
    return value.map(String).join(" ");
  }

  return "";
}

function getFeature(
  result: ReviewAnalysis,
  ...keys: string[]
): unknown {
  const features = toRecord(result.features);

  for (const key of keys) {
    if (features[key] !== undefined) {
      return features[key];
    }
  }

  return undefined;
}

/* =========================================================
   SHARED UI
   ========================================================= */

function LogoMark() {
  return (
    <div className="logo-mark">
      <span>V</span>
    </div>
  );
}

function SectionTitle({
  eyebrow,
  title,
  description,
}: {
  eyebrow: string;
  title: ReactNode;
  description: string;
}) {
  return (
    <div className="page-heading">
      <span className="eyebrow">{eyebrow}</span>

      <h1>{title}</h1>

      <p>{description}</p>
    </div>
  );
}

function MetricCard({
  icon: Icon,
  label,
  value,
  detail,
  tone = "blue",
}: {
  icon: typeof ShieldCheck;
  label: string;
  value: string;
  detail?: string;
  tone?: "blue" | "red" | "green" | "black" | "orange";
}) {
  return (
    <div className={`metric-card metric-${tone}`}>
      <div className="metric-top">
        <div className="metric-icon">
          <Icon size={20} />
        </div>

        <span>{label}</span>
      </div>

      <strong>{value}</strong>

      {detail && <small>{detail}</small>}
    </div>
  );
}

function Panel({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={`panel ${className}`}>
      {children}
    </section>
  );
}

function PanelHeading({
  eyebrow,
  title,
  icon: Icon,
}: {
  eyebrow?: string;
  title: string;
  icon?: typeof Activity;
}) {
  return (
    <div className="panel-heading">
      <div>
        {eyebrow && (
          <span className="panel-eyebrow">
            {eyebrow}
          </span>
        )}

        <h3>{title}</h3>
      </div>

      {Icon && (
        <div className="panel-heading-icon">
          <Icon size={18} />
        </div>
      )}
    </div>
  );
}

function EmptyState({
  title,
  description,
  icon: Icon = FileText,
}: {
  title: string;
  description: string;
  icon?: typeof FileText;
}) {
  return (
    <div className="empty-state">
      <div className="empty-state-icon">
        <Icon size={26} />
      </div>

      <h3>{title}</h3>

      <p>{description}</p>
    </div>
  );
}

/* =========================================================
   SIDEBAR
   ========================================================= */

function Sidebar({
  page,
  onNavigate,
}: {
  page: Page;
  onNavigate: (page: Page) => void;
}) {
  const navigation = [
    {
      id: "analyze" as Page,
      label: "Analyze",
      icon: Search,
    },
    {
      id: "product" as Page,
      label: "Product Analysis",
      icon: BarChart3,
    },
    {
      id: "insights" as Page,
      label: "Insights",
      icon: Activity,
    },
    {
      id: "history" as Page,
      label: "History",
      icon: History,
    },
    {
      id: "about" as Page,
      label: "About",
      icon: Info,
    },
  ];

  return (
    <aside className="sidebar">
      <div className="brand">
        <LogoMark />

        <div className="brand-copy">
          <strong>Verifai</strong>

          <span>AI Review Intelligence</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        {navigation.map((item) => {
          const Icon = item.icon;
          const active = page === item.id;

          return (
            <button
              key={item.id}
              className={`nav-item ${
                active ? "active" : ""
              }`}
              onClick={() =>
                onNavigate(item.id)
              }
            >
              <Icon size={20} />

              <span>{item.label}</span>

              {active && (
                <ChevronRight
                  className="nav-arrow"
                  size={16}
                />
              )}
            </button>
          );
        })}
      </nav>

      <div className="sidebar-spacer" />

      <div className="engine-card">
        <div className="engine-icon">
          <Sparkles size={19} />
        </div>

        <div>
          <strong>AI Engine Active</strong>

          <span>
            Ready to analyze reviews
          </span>
        </div>
      </div>

      <div className="sidebar-message">
        <span>“Real reviews.</span>
        <span>Better decisions.”</span>
      </div>

      <div className="sidebar-footer">
        <span>Verifai v1.0</span>
        <span>B.Tech Major Project</span>
      </div>
    </aside>
  );
}

/* =========================================================
   HEADER
   ========================================================= */

function Header() {
  return (
    <header className="top-header">
      <div className="mobile-brand">
        <LogoMark />

        <strong>Verifai</strong>
      </div>

      <div className="global-search">
        <Search size={17} />

        <input
          type="text"
          placeholder="Search reviews, products or insights..."
          aria-label="Search"
        />
      </div>

      <div className="header-right">
        <button
          className="notification-button"
          aria-label="Notifications"
        >
          <Bell size={19} />

          <span />
        </button>

        <div className="profile">
          <div className="profile-avatar">
            SS
          </div>

          <span>Soham</span>

          <ChevronRight
            size={15}
            className="profile-chevron"
          />
        </div>
      </div>
    </header>
  );
}

/* =========================================================
   ANALYSIS HERO
   ========================================================= */

function AnalysisHero({
  result,
}: {
  result: ReviewAnalysis;
}) {
  const suspicious =
    isSuspiciousResult(result);

  const confidence =
    result.authenticity_confidence ??
    result.authenticityConfidence ??
    result.confidence;

  const width =
    percentValue(confidence) ?? 0;

  const explanation =
    displayText(
      result.explanation ??
        result.reasoning
    ) ||
    (suspicious
      ? "This review contains signals associated with suspicious review behavior."
      : "This review shows characteristics associated with a genuine customer review.");

  return (
    <div
      className={`analysis-hero ${
        suspicious
          ? "hero-danger"
          : "hero-safe"
      }`}
    >
      <div className="analysis-hero-main">
        <div className="result-shield">
          {suspicious ? (
            <ShieldAlert size={34} />
          ) : (
            <ShieldCheck size={34} />
          )}
        </div>

        <div className="result-copy">
          <span className="result-kicker">
            Model assessment
          </span>

          <h2>
            {suspicious
              ? "Likely Suspicious"
              : "Likely Genuine"}
          </h2>

          <p>{explanation}</p>
        </div>
      </div>

      <div className="confidence-block">
        <span>Confidence</span>

        <strong>
          {formatPercent(confidence)}
        </strong>

        <div className="confidence-track">
          <div
            style={{
              width: `${Math.min(
                100,
                Math.max(0, width)
              )}%`,
            }}
          />
        </div>
      </div>

      <div className="analysis-disclaimer">
        <Info size={14} />

        <span>
          This is an indicative model result,
          not proof of fraud.
        </span>
      </div>
    </div>
  );
}

/* =========================================================
   PATTERN ANALYSIS
   ========================================================= */

function PatternAnalysis({
  result,
}: {
  result: ReviewAnalysis;
}) {
  const suspiciousSignals = toStringArray(
    result.red_flags ??
      result.redFlags ??
      result.suspicious_indicators
  );

  const genuineSignals = toStringArray(
    result.genuine_indicators
  );

  const patternRows = [
    {
      label: "Promotional language",
      found: suspiciousSignals.some(
        (signal) =>
          signal
            .toLowerCase()
            .includes("promot")
      ),
    },
    {
      label: "Repetitive phrases",
      found: suspiciousSignals.some(
        (signal) =>
          signal
            .toLowerCase()
            .includes("repet")
      ),
    },
    {
      label: "Generic content",
      found: suspiciousSignals.some(
        (signal) =>
          signal
            .toLowerCase()
            .includes("generic")
      ),
    },
    {
      label: "Urgency / pressure language",
      found: suspiciousSignals.some(
        (signal) =>
          signal
            .toLowerCase()
            .includes("urgency") ||
          signal
            .toLowerCase()
            .includes("pressure")
      ),
    },
    {
      label: "Specific product details",
      found: genuineSignals.some(
        (signal) =>
          signal
            .toLowerCase()
            .includes("specific")
      ),
    },
    {
      label: "Balanced opinion",
      found: genuineSignals.some(
        (signal) =>
          signal
            .toLowerCase()
            .includes("balanced")
      ),
    },
  ];

  return (
    <Panel>
      <PanelHeading
        eyebrow="Evidence layer"
        title="Suspicious Pattern Analysis"
        icon={AlertTriangle}
      />

      <div className="signal-list">
        {patternRows.map((row) => (
          <div
            className="signal-row"
            key={row.label}
          >
            <div
              className={`signal-status ${
                row.found
                  ? "signal-warning"
                  : "signal-safe"
              }`}
            >
              {row.found ? (
                <AlertTriangle size={15} />
              ) : (
                <CheckCircle2 size={15} />
              )}
            </div>

            <span>{row.label}</span>

            <strong
              className={
                row.found
                  ? "signal-found"
                  : "signal-not-found"
              }
            >
              {row.found
                ? "Detected"
                : "Not detected"}
            </strong>
          </div>
        ))}
      </div>

      {suspiciousSignals.length > 0 && (
        <div className="signal-footnote">
          <AlertTriangle size={14} />

          <span>
            {suspiciousSignals.length} suspicious
            signal
            {suspiciousSignals.length !== 1
              ? "s"
              : ""}{" "}
            returned by the analyzer.
          </span>
        </div>
      )}
    </Panel>
  );
}

/* =========================================================
   TEXT ANALYSIS
   ========================================================= */

function TextAnalysis({
  result,
}: {
  result: ReviewAnalysis;
}) {
  const rows = [
    {
      label: "Word count",
      value: getFeature(
        result,
        "word_count",
        "wordCount"
      ),
    },
    {
      label: "Sentence count",
      value: getFeature(
        result,
        "sentence_count",
        "sentenceCount"
      ),
    },
    {
      label: "Average word length",
      value: getFeature(
        result,
        "avg_word_length",
        "average_word_length"
      ),
    },
    {
      label: "Exclamation marks",
      value: getFeature(
        result,
        "exclamation_count",
        "exclamationMarks"
      ),
    },
    {
      label: "Question marks",
      value: getFeature(
        result,
        "question_count",
        "questionMarks"
      ),
    },
    {
      label: "Capitalization ratio",
      value: getFeature(
        result,
        "caps_ratio",
        "capitalization_ratio"
      ),
    },
    {
      label: "Unique word ratio",
      value: getFeature(
        result,
        "unique_word_ratio",
        "uniqueWordRatio"
      ),
    },
  ];

  return (
    <Panel>
      <PanelHeading
        eyebrow="Language signals"
        title="Text Analysis"
        icon={FileText}
      />

      <div className="text-analysis-list">
        {rows.map((row) => {
          const number = toNumber(
            row.value
          );

          const isRatio =
            row.label
              .toLowerCase()
              .includes("ratio");

          let display = "N/A";

          if (number !== undefined) {
            display =
              isRatio
                ? formatPercent(number)
                : row.label.includes(
                      "Average"
                    )
                  ? number.toFixed(1)
                  : String(
                      Math.round(number)
                    );
          }

          return (
            <div
              className="text-analysis-row"
              key={row.label}
            >
              <span>{row.label}</span>

              <strong>{display}</strong>
            </div>
          );
        })}
      </div>
    </Panel>
  );
}

/* =========================================================
   KEY INSIGHTS
   ========================================================= */

function KeyInsights({
  result,
}: {
  result: ReviewAnalysis;
}) {
  const suspicious =
    isSuspiciousResult(result);

  const suspiciousness =
    result.suspiciousness_score ??
    result.suspiciousnessScore ??
    result.suspicionScore;

  const sentiment =
    toStringValue(result.sentiment) ??
    "N/A";

  const genuineSignals = toStringArray(
    result.genuine_indicators
  );

  const suspiciousSignals =
    toStringArray(
      result.red_flags ??
        result.redFlags ??
        result.suspicious_indicators
    );

  const insights: string[] = [];

  if (genuineSignals.length > 0) {
    insights.push(
      genuineSignals[0]
    );
  }

  if (suspiciousSignals.length > 0) {
    insights.push(
      suspiciousSignals[0]
    );
  }

  if (sentiment !== "N/A") {
    insights.push(
      `Sentiment is ${sentiment.toLowerCase()}.`
    );
  }

  if (suspiciousness !== undefined) {
    const score =
      toNumber(suspiciousness) ?? 0;

    insights.push(
      `Suspiciousness indicator is ${Math.round(score)}/100.`
    );
  }

  if (insights.length === 0) {
    insights.push(
      suspicious
        ? "The review was classified with a suspicious indicator."
        : "No additional detailed insights were returned by the backend."
    );
  }

  return (
    <Panel>
      <PanelHeading
        eyebrow="Interpretation"
        title="Key Insights"
        icon={Sparkles}
      />

      <ul className="insight-list">
        {insights
          .slice(0, 5)
          .map((insight, index) => (
            <li key={index}>
              <span className="insight-dot" />

              <span>{insight}</span>
            </li>
          ))}
      </ul>
    </Panel>
  );
}

/* =========================================================
   RATING CONSISTENCY
   ========================================================= */

function ConsistencyCard({
  result,
}: {
  result: ReviewAnalysis;
}) {
  const raw =
    result.rating_consistency ??
    result.ratingConsistency ??
    result.consistency;

  if (
    raw === undefined ||
    raw === null
  ) {
    return (
      <div className="consistency-card consistency-unavailable">
        <div className="consistency-icon">
          <Info size={20} />
        </div>

        <div>
          <span>
            Rating vs Text Consistency
          </span>

          <strong>
            Not available
          </strong>

          <small>
            Provide a rating to evaluate this
            signal.
          </small>
        </div>
      </div>
    );
  }

  let score: number | undefined;
  let consistent: boolean | undefined;

  if (typeof raw === "number") {
    score = raw;
  } else {
    const value = toRecord(raw);

    score =
      toNumber(value.score) ??
      toNumber(
        value.consistency_percentage
      ) ??
      toNumber(value.percentage);

    if (typeof value.consistent === "boolean") {
      consistent = value.consistent;
    }

    if (
      consistent === undefined &&
      typeof value.status === "string"
    ) {
      consistent =
        value.status
          .toLowerCase()
          .includes("consistent");
    }
  }

  if (
    consistent === undefined &&
    score !== undefined
  ) {
    consistent =
      (percentValue(score) ?? 0) >= 70;
  }

  const isGood = consistent === true;

  return (
    <div
      className={`consistency-card ${
        isGood
          ? "consistency-good"
          : "consistency-warning"
      }`}
    >
      <div className="consistency-icon">
        {isGood ? (
          <CheckCircle2 size={20} />
        ) : (
          <AlertTriangle size={20} />
        )}
      </div>

      <div>
        <span>
          Rating vs Text Consistency
        </span>

        <strong>
          {isGood
            ? "Consistent"
            : "Potential mismatch"}
        </strong>

        <small>
          {score !== undefined
            ? `${formatPercent(
                score
              )} consistency`
            : "Indicator available"}
        </small>
      </div>
    </div>
  );
}

/* =========================================================
   REVIEW CONTEXT
   ========================================================= */

function ReviewContext({
  text,
}: {
  text: string;
}) {
  return (
    <Panel>
      <PanelHeading
        eyebrow="Original input"
        title="Review Context"
        icon={FileText}
      />

      <div className="review-quote">
        <span className="quote-mark">
          “
        </span>

        <p>{text}</p>
      </div>
    </Panel>
  );
}

/* =========================================================
   RECOMMENDATION
   ========================================================= */

function Recommendation({
  result,
}: {
  result: ReviewAnalysis;
}) {
  const suspicious =
    isSuspiciousResult(result);

  const recommendation =
    toStringValue(
      result.buy_recommendation ??
        result.recommendation
    );

  const reason =
    toStringValue(
      result.recommendation_reason
    );

  return (
    <Panel>
      <PanelHeading
        eyebrow="Decision support"
        title="Recommendation"
        icon={ShieldCheck}
      />

      <div
        className={`recommendation-box ${
          suspicious
            ? "recommendation-warning"
            : "recommendation-safe"
        }`}
      >
        <div className="recommendation-icon">
          {suspicious ? (
            <ShieldAlert size={24} />
          ) : (
            <ShieldCheck size={24} />
          )}
        </div>

        <div>
          <strong>
            {recommendation ??
              (suspicious
                ? "Review Requires Caution"
                : "Review Appears Reliable")}
          </strong>

          <p>
            {reason ??
              (suspicious
                ? "Consider the detected signals before relying on this review."
                : "The available signals do not show major suspicious patterns.")}
          </p>
        </div>
      </div>
    </Panel>
  );
}

/* =========================================================
   SINGLE REVIEW RESULT
   ========================================================= */

function SingleReviewResult({
  result,
  text,
}: {
  result: ReviewAnalysis;
  text: string;
}) {
  const suspicious =
    isSuspiciousResult(result);

  const authenticity =
    result.authenticity_confidence ??
    result.authenticityConfidence ??
    result.confidence;

  const sentiment =
    toStringValue(result.sentiment) ??
    "N/A";

  const suspiciousness =
    result.suspiciousness_score ??
    result.suspiciousnessScore ??
    result.suspicionScore;

  return (
    <motion.div
      className="result-area"
      initial={{
        opacity: 0,
        y: 16,
      }}
      animate={{
        opacity: 1,
        y: 0,
      }}
      transition={{
        duration: 0.3,
      }}
    >
      <div className="result-header">
        <div>
          <span className="eyebrow">
            Completed analysis
          </span>

          <h2>Analysis Result</h2>
        </div>

        <div className="result-time">
          <Clock3 size={15} />

          <span>
            {new Date().toLocaleTimeString(
              [],
              {
                hour: "2-digit",
                minute: "2-digit",
              }
            )}
          </span>
        </div>
      </div>

      <div className="result-summary-grid">
        <AnalysisHero result={result} />

        <MetricCard
          icon={ShieldCheck}
          label="Authenticity"
          value={formatPercent(
            authenticity
          )}
          detail={
            suspicious
              ? "Suspicious indicator"
              : "Genuine indicator"
          }
          tone="blue"
        />

        <MetricCard
          icon={Activity}
          label="Sentiment"
          value={sentiment}
          detail={
            result.sentiment_confidence !==
            undefined
              ? `${formatPercent(
                  result.sentiment_confidence
                )} confidence`
              : "Text sentiment"
          }
          tone="blue"
        />

        <MetricCard
          icon={AlertTriangle}
          label="Suspiciousness"
          value={`${formatScore(
            suspiciousness
          )} / 100`}
          detail={
            toNumber(
              suspiciousness
            ) !== undefined
              ? (toNumber(
                  suspiciousness
                ) ?? 0) >= 60
                ? "High indicator"
                : (toNumber(
                      suspiciousness
                    ) ?? 0) >= 30
                  ? "Medium indicator"
                  : "Low indicator"
              : "Not returned"
          }
          tone="red"
        />

        <MetricCard
          icon={CheckCircle2}
          label="Rating Consistency"
          value={
            result.rating_consistency &&
            typeof result.rating_consistency === "object"
              ? `${Number(
                  (result.rating_consistency as Record<string, unknown>)
                    .consistency_percentage ?? 0
                )}%`
              : "N/A"
          }
          detail={
            result.rating !== undefined
              ? `Rating ${result.rating}/5`
              : "Optional rating"
          }
          tone="green"
        />
      </div>

      <div className="result-grid-three">
        <PatternAnalysis
          result={result}
        />

        <TextAnalysis
          result={result}
        />

        <KeyInsights
          result={result}
        />
      </div>

      <div className="result-bottom-grid">
        <ReviewContext text={text} />

        <Recommendation
          result={result}
        />
      </div>

      <ConsistencyCard
        result={result}
      />
    </motion.div>
  );
}

/* =========================================================
   SINGLE REVIEW INPUT
   ========================================================= */

function SingleReviewInput({
  value,
  rating,
  loading,
  onChange,
  onRatingChange,
  onAnalyze,
  onClear,
  onSample,
}: {
  value: string;
  rating: string;
  loading: boolean;
  onChange: (value: string) => void;
  onRatingChange: (value: string) => void;
  onAnalyze: () => void;
  onClear: () => void;
  onSample: () => void;
}) {
  return (
    <div className="input-card">
      <div className="input-label-row">
        <div className="input-label">
          <FileText size={17} />

          <span>
            Enter the customer review
          </span>
        </div>

        <span className="input-hint">
          Add more details for better
          analysis
        </span>
      </div>

      <div className="input-content">
        <textarea
          value={value}
          onChange={(event) =>
            onChange(event.target.value)
          }
          placeholder="Paste a customer review here..."
          maxLength={5000}
        />

        <div className="input-side">
          <label>
            <span>Optional rating</span>

            <select
              value={rating}
              onChange={(event) =>
                onRatingChange(
                  event.target.value
                )
              }
            >
              <option value="">
                Not provided
              </option>

              <option value="1">
                1 / 5
              </option>

              <option value="2">
                2 / 5
              </option>

              <option value="3">
                3 / 5
              </option>

              <option value="4">
                4 / 5
              </option>

              <option value="5">
                5 / 5
              </option>
            </select>
          </label>

          <button
            className="primary-button"
            disabled={
              loading ||
              !value.trim()
            }
            onClick={onAnalyze}
          >
            {loading ? (
              <Loader2
                className="spin"
                size={18}
              />
            ) : (
              <Sparkles size={18} />
            )}

            <span>
              {loading
                ? "Analyzing..."
                : "Analyze Review"}
            </span>

            {!loading && (
              <ChevronRight size={17} />
            )}
          </button>

          <button
            className="secondary-button"
            onClick={onClear}
          >
            <Trash2 size={16} />

            Clear
          </button>
        </div>
      </div>

      <div className="input-footer">
        <span>
          {value.length}/5000
        </span>

        <button
          className="sample-button"
          onClick={onSample}
        >
          <Sparkles size={14} />

          Load sample review
        </button>
      </div>
    </div>
  );
}

/* =========================================================
   BATCH INPUT
   ========================================================= */

function BatchInput({
  value,
  loading,
  onChange,
  onAnalyze,
  onClear,
}: {
  value: string;
  loading: boolean;
  onChange: (value: string) => void;
  onAnalyze: () => void;
  onClear: () => void;
}) {
  return (
    <div className="input-card batch-input-card">
      <div className="input-label-row">
        <div className="input-label">
          <Database size={17} />

          <span>
            Enter multiple reviews
          </span>
        </div>

        <span className="input-hint">
          One review per line
        </span>
      </div>

      <textarea
        className="batch-textarea"
        value={value}
        onChange={(event) =>
          onChange(event.target.value)
        }
        placeholder={`Paste multiple reviews here...

Review 1...
Review 2...
Review 3...`}
      />

      <div className="batch-input-footer">
        <span>
          {value.trim()
            ? value
                .split(/\n+/)
                .filter(Boolean).length
            : 0}{" "}
          reviews entered
        </span>

        <div>
          <button
            className="secondary-button"
            onClick={onClear}
          >
            <Trash2 size={16} />

            Clear
          </button>

          <button
            className="primary-button"
            disabled={
              loading ||
              !value.trim()
            }
            onClick={onAnalyze}
          >
            {loading ? (
              <Loader2
                className="spin"
                size={18}
              />
            ) : (
              <BarChart3 size={18} />
            )}

            {loading
              ? "Analyzing..."
              : "Analyze Review Set"}

            {!loading && (
              <ChevronRight size={17} />
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

/* =========================================================
   BATCH RESULT
   ========================================================= */

function BatchResult({
  result,
}: {
  result: ReviewSetAnalysis;
}) {
  

  const total =
    toNumber(result.total_reviews) ??
    toNumber(result.total) ??
    0;

  const fake =
    toNumber(result.fake_reviews) ??
    toNumber(result.suspicious_reviews) ??
    toNumber(result.fake_count);

  const genuine =
    toNumber(result.genuine_reviews) ??
    toNumber(result.genuine_count);

  const duplicates =
    toNumber(
      result.duplicate_analysis
        ?.duplicate_review_count
    ) ??
    toNumber(result.duplicate_count);

  const trust =
    toNumber(
      result.trust_analysis?.trust_score
    ) ??
    toNumber(result.trust_score) ??
    toNumber(result.reliability_score);

  const consistency =
    toNumber(
      result.rating_consistency
        ?.consistency_percentage
    ) ??
    toNumber(
      result.consistency_percentage
    );

  const genuinePercentage =
    total > 0 && genuine !== undefined
      ? (genuine / total) * 100
      : 0;

  const suspiciousPercentage =
    total > 0 && fake !== undefined
      ? (fake / total) * 100
      : 0;

  const sentimentDistribution =
    result.sentiment_distribution ??
    {};

    const reviewResults = Array.isArray(result.results)
    ? result.results
    : [];

  const [reviewFilter, setReviewFilter] =
    useState<"all" | "genuine" | "suspicious">(
      "all"
    );

  const filteredReviews =
    reviewResults.filter((item) => {
      if (reviewFilter === "all") {
        return true;
      }

      const prediction = String(
        item.prediction ??
          item.authenticity ??
          ""
      ).toLowerCase();

      if (reviewFilter === "suspicious") {
        return (
          prediction.includes("fake") ||
          prediction.includes("suspicious")
        );
      }

      return prediction.includes("genuine");
    });

  return (
    <motion.div
      className="batch-result"
      initial={{
        opacity: 0,
        y: 15,
      }}
      animate={{
        opacity: 1,
        y: 0,
      }}
    >
      <div className="result-header">
        <div>
          <span className="eyebrow">
            Review-set intelligence
          </span>

          <h2>
            Product Review Analysis
          </h2>
        </div>

        {trust !== undefined && (
          <div className="trust-score">
            <span>
              Indicative reliability
            </span>

            <strong>
              {Math.round(trust)}
              <small>/100</small>
            </strong>
          </div>
        )}
      </div>

      <div className="metric-grid">
        <MetricCard
          icon={FileText}
          label="Reviews analyzed"
          value={String(total)}
          tone="black"
        />

        <MetricCard
          icon={ShieldCheck}
          label="Genuine indicators"
          value={
            genuine !== undefined
              ? String(genuine)
              : "N/A"
          }
          detail={
            genuine !== undefined
              ? `${Math.round(
                  genuinePercentage
                )}% of set`
              : undefined
          }
          tone="green"
        />

        <MetricCard
          icon={ShieldAlert}
          label="Suspicious indicators"
          value={
            fake !== undefined
              ? String(fake)
              : "N/A"
          }
          detail={
            fake !== undefined
              ? `${Math.round(
                  suspiciousPercentage
                )}% of set`
              : undefined
          }
          tone="red"
        />

        <MetricCard
          icon={Database}
          label="Duplicate reviews"
          value={
            duplicates !== undefined
              ? String(duplicates)
              : "N/A"
          }
          detail="Detected in review set"
          tone="blue"
        />
      </div>

      <div className="batch-grid">
        <Panel>
          <PanelHeading
            eyebrow="Distribution"
            title="Authenticity Signals"
            icon={ShieldCheck}
          />

          <div className="distribution">
            <div className="distribution-row">
              <div>
                <span>Genuine</span>

                <strong>
                  {formatPercent(
                    total > 0 &&
                      genuine !== undefined
                      ? genuine / total
                      : undefined
                  )}
                </strong>
              </div>

              <div className="distribution-track">
                <div
                  className="distribution-safe"
                  style={{
                    width: `${Math.min(
                      100,
                      genuinePercentage
                    )}%`,
                  }}
                />
              </div>
            </div>

            <div className="distribution-row">
              <div>
                <span>
                  Suspicious
                </span>

                <strong>
                  {formatPercent(
                    total > 0 &&
                      fake !== undefined
                      ? fake / total
                      : undefined
                  )}
                </strong>
              </div>

              <div className="distribution-track">
                <div
                  className="distribution-danger"
                  style={{
                    width: `${Math.min(
                      100,
                      suspiciousPercentage
                    )}%`,
                  }}
                />
              </div>
            </div>
          </div>
        </Panel>

        <Panel>
          <PanelHeading
            eyebrow="Sentiment"
            title="Review Sentiment"
            icon={Activity}
          />

          <div className="sentiment-distribution">
            {Object.entries(
              sentimentDistribution
            ).length > 0 ? (
              Object.entries(
                sentimentDistribution
              )
                .slice(0, 4)
                .map(
                  ([label, value]) => (
                    <div
                      className="sentiment-item"
                      key={label}
                    >
                      <span className="text-sm text-slate-600">
                        {label}
                      </span>

                      <strong className="text-base font-semibold text-slate-900">
                        {String(value)}
                      </strong>
                    </div>
                  )
                )
            ) : (
              <EmptyState
                title="Sentiment data unavailable"
                description="The current batch endpoint did not return a sentiment distribution."
                icon={Activity}
              />
            )}
          </div>
        </Panel>
      </div>

      <div className="batch-grid">
        <Panel>
          <PanelHeading
            eyebrow="Consistency"
            title="Rating vs Text"
            icon={CheckCircle2}
          />

          <div className="batch-score">
            <strong>
              {formatPercent(
                consistency
              )}
            </strong>

            <span className="text-sm text-slate-600">
              consistency indicator
            </span>
          </div>

          <p className="panel-note">
            A mismatch is an indicator for
            further investigation, not proof of
            manipulation.
          </p>
        </Panel>

        <Panel>
          <PanelHeading
            eyebrow="Repetition"
            title="Duplicate Detection"
            icon={Database}
          />

          <div className="duplicate-stats">
            <div>
              <strong>
                {duplicates !== undefined
                  ? duplicates
                  : "N/A"}
              </strong>

              <span className="text-sm text-slate-600">
                duplicate reviews
              </span>
            </div>

            <div>
              <strong>
                {formatPercent(
                  result
                    .duplicate_analysis
                    ?.duplicate_percentage
                )}
              </strong>

              <span className="text-sm text-slate-600">
                duplicate percentage
              </span>
            </div>
          </div>
        </Panel>
      </div>

      {Array.isArray(result.aspect_analysis) &&
  result.aspect_analysis.length > 0 && (
    <Panel>
      <PanelHeading
        eyebrow="Review themes"
        title="Aspect Analysis"
        icon={Activity}
      />

      <div className="aspect-grid">
        {result.aspect_analysis
          .slice(0, 8)
          .map((item, index) => (
            <div
              className="aspect-card"
              key={`${item.aspect}-${index}`}
            >
              <div className="aspect-card-header">
                <strong>
                  {item.aspect}
                </strong>

                <span>
                  {item.mentions} mention
                  {item.mentions !== 1
                    ? "s"
                    : ""}
                </span>
              </div>

              <div className="aspect-detail">
                <span>Sentiment</span>
                <strong>
                  {item.sentiment}
                </strong>
              </div>

              <div className="aspect-percentages">
                <div>
                  <span>Positive</span>
                  <strong>
                    {item.positive_percentage}%
                  </strong>
                </div>
                <div>
                  <span>Neutral</span>
                  <strong>
                    {item.neutral_percentage}%
                  </strong>
                </div>  
                <div>
                  <span>Negative</span>
                  <strong>
                    {item.negative_percentage}%
                  </strong>
                </div>
              </div>

              {Array.isArray(item.keywords) &&
                item.keywords.length > 0 && (
                  <div className="aspect-keywords">
                    <span>Keywords</span>

                    <p>
                      {item.keywords.join(", ")}
                    </p>
                  </div>
                )}
            </div>
          ))}
      </div>
    </Panel>
  )}

          {/* =====================================================
          REVIEW-LEVEL RESULTS
          ===================================================== */}

      {reviewResults.length > 0 && (
        <Panel className="review-level-panel">
          <PanelHeading
            eyebrow="Review-level intelligence"
            title="Review-Level Results"
            icon={FileText}
          />

          <div className="review-filter-row">
            <button
              type="button"
              className={
                reviewFilter === "all"
                  ? "review-filter active"
                  : "review-filter"
              }
              onClick={() =>
                setReviewFilter("all")
              }
            >
              All ({reviewResults.length})
            </button>

            <button
              type="button"
              className={
                reviewFilter === "genuine"
                  ? "review-filter active"
                  : "review-filter"
              }
              onClick={() =>
                setReviewFilter("genuine")
              }
            >
              Genuine ({genuine ?? 0})
            </button>

            <button
              type="button"
              className={
                reviewFilter === "suspicious"
                  ? "review-filter active"
                  : "review-filter"
              }
              onClick={() =>
                setReviewFilter("suspicious")
              }
            >
              Suspicious ({fake ?? 0})
            </button>
          </div>

          <div className="review-results-list">
            {filteredReviews.length > 0 ? (
              filteredReviews.map(
                (item, index) => {
                  const prediction =
                    String(
                      item.prediction ??
                        item.authenticity ??
                        "Unknown"
                    );

                  const suspicious =
                    prediction
                      .toLowerCase()
                      .includes("fake") ||
                    prediction
                      .toLowerCase()
                      .includes("suspicious");

                  const reviewText =
                    String(
                      item.review ??
                        (item as unknown as Record<string, unknown>).text ??
                        "Review text unavailable."
                    );

                  const confidence =
                    toNumber(
                      item.authenticity_confidence
                    ) ??
                    toNumber(
                      item.confidence
                    );

                  const suspiciousness =
                    toNumber(
                      item.suspiciousness_score
                    );

                  return (
                    <div
                      key={`${index}-${reviewText.slice(
                        0,
                        20
                      )}`}
                      className={
                        suspicious
                          ? "review-result-item suspicious"
                          : "review-result-item genuine"
                      }
                    >
                      <div className="review-result-header">
                        <strong>
                          Review {index + 1}
                        </strong>

                        <span
                          className={
                            suspicious
                              ? "review-status suspicious"
                              : "review-status genuine"
                          }
                        >
                          {suspicious
                            ? "Suspicious"
                            : "Genuine"}
                        </span>
                      </div>

                      <p className="review-result-text">
                        {reviewText}
                      </p>

                      <div className="review-result-meta">
                        {confidence !==
                          undefined && (
                          <span>
                            Confidence:{" "}
                            {Math.round(
                              percentValue(
                                confidence
                              ) ?? confidence
                            )}
                            %
                          </span>
                        )}

                        {suspiciousness !==
                          undefined && (
                          <span>
                            Suspiciousness:{" "}
                            {Math.round(
                              suspiciousness
                            )}
                            /100
                          </span>
                        )}
                      </div>
                    </div>
                  );
                }
              )
            ) : (
              <div className="review-results-empty">
                No reviews match this filter.
              </div>
            )}
          </div>
        </Panel>
      )}
    </motion.div>
  );
}

/* =========================================================
   MAIN ANALYZE PAGE
   ========================================================= */

function AnalyzePage({
  mode,
  setMode,
  reviewInput,
  setReviewInput,
  rating,
  setRating,
  batchInput,
  setBatchInput,
  loading,
  error,
  result,
  batchResult,
  onAnalyze,
  onAnalyzeBatch,
  onClear,
  onSample,
}: {
  mode: AnalyzeMode;
  setMode: (mode: AnalyzeMode) => void;
  reviewInput: string;
  setReviewInput: (value: string) => void;
  rating: string;
  setRating: (value: string) => void;
  batchInput: string;
  setBatchInput: (value: string) => void;
  loading: boolean;
  error: string;
  result: ReviewAnalysis | null;
  batchResult: ReviewSetAnalysis | null;
  onAnalyze: () => void;
  onAnalyzeBatch: () => void;
  onClear: () => void;
  onSample: () => void;
}) {
  return (
    <>
      <SectionTitle
        eyebrow="Review intelligence"
        title={
          <>
            Analyze{" "}
            <span>Reviews</span>
          </>
        }
        description="Detect suspicious patterns, understand sentiment, and evaluate review reliability."
      />

      <div className="mode-tabs">
        <button
          className={
            mode === "single"
              ? "mode-tab active"
              : "mode-tab"
          }
          onClick={() =>
            setMode("single")
          }
        >
          <div className="mode-icon">
            <FileText size={21} />
          </div>

          <div>
            <strong>
              Single Review
            </strong>

            <span>
              Analyze one customer review
            </span>
          </div>
        </button>

        <button
          className={
            mode === "batch"
              ? "mode-tab active"
              : "mode-tab"
          }
          onClick={() =>
            setMode("batch")
          }
        >
          <div className="mode-icon">
            <Database size={21} />
          </div>

          <div>
            <strong>
              Batch Reviews
            </strong>

            <span>
              Analyze a complete review set
            </span>
          </div>
        </button>
      </div>

      {mode === "single" ? (
        <>
          <SingleReviewInput
            value={reviewInput}
            rating={rating}
            loading={loading}
            onChange={setReviewInput}
            onRatingChange={setRating}
            onAnalyze={onAnalyze}
            onClear={onClear}
            onSample={onSample}
          />

          {error && (
            <div className="error-banner">
              <XCircle size={18} />

              <span>{error}</span>
            </div>
          )}

          {result ? (
            <SingleReviewResult
              result={result}
              text={reviewInput}
            />
          ) : (
            <EmptyState
              title="Ready for analysis"
              description="Paste a customer review above. Verifai will analyze the text using the project backend."
              icon={ShieldCheck}
            />
          )}
        </>
      ) : (
        <>
          <BatchInput
            value={batchInput}
            loading={loading}
            onChange={setBatchInput}
            onAnalyze={onAnalyzeBatch}
            onClear={onClear}
          />

          {error && (
            <div className="error-banner">
              <XCircle size={18} />

              <span>{error}</span>
            </div>
          )}

          {batchResult ? (
            <BatchResult
              result={batchResult}
            />
          ) : (
            <EmptyState
              title="Review-set analysis"
              description="Enter multiple reviews to analyze authenticity distribution, duplicates, sentiment, consistency and other available signals."
              icon={Database}
            />
          )}
        </>
      )}
    </>
  );
}

/* =========================================================
   PRODUCT PAGE
   ========================================================= */

function ProductPage({
  onOpenBatch,
}: {
  onOpenBatch: () => void;
}) {
  return (
    <>
      <SectionTitle
        eyebrow="Product intelligence"
        title={
          <>
            Review Set{" "}
            <span>Analysis</span>
          </>
        }
        description="Analyze a collection of reviews and identify patterns across the complete review set."
      />

      <div className="feature-grid">
        <div className="feature-card">
          <div className="feature-card-icon blue">
            <ShieldCheck size={21} />
          </div>

          <span className="feature-number">
            01
          </span>

          <h3>
            Authenticity Distribution
          </h3>

          <p>
            Understand the proportion of
            genuine and suspicious indicators
            across a review set.
          </p>
        </div>

        <div className="feature-card">
          <div className="feature-card-icon red">
            <Database size={21} />
          </div>

          <span className="feature-number">
            02
          </span>

          <h3>
            Duplicate Detection
          </h3>

          <p>
            Identify exact and near-duplicate
            review patterns within the supplied
            review set.
          </p>
        </div>

        <div className="feature-card">
          <div className="feature-card-icon blue">
            <Activity size={21} />
          </div>

          <span className="feature-number">
            03
          </span>

          <h3>
            Sentiment Analysis
          </h3>

          <p>
            See how positive, negative and
            neutral sentiment is distributed
            across reviews.
          </p>
        </div>

        <div className="feature-card">
          <div className="feature-card-icon black">
            <BarChart3 size={21} />
          </div>

          <span className="feature-number">
            04
          </span>

          <h3>
            Reliability Signal
          </h3>

          <p>
            Combine available evidence into an
            indicative product-level signal.
          </p>
        </div>
      </div>

      <div className="product-callout">
        <div>
          <span className="eyebrow">
            Ready to analyze
          </span>

          <h3>
            Start with a review set
          </h3>

          <p>
            Verifai works with review text
            directly and does not depend on a
            live marketplace URL.
          </p>
        </div>

        <button
          className="primary-button"
          onClick={onOpenBatch}
        >
          Open Batch Analyzer

          <ChevronRight size={17} />
        </button>
      </div>
    </>
  );
}

/* =========================================================
   INSIGHTS PAGE
   ========================================================= */

function InsightsPage({
  history,
}: {
  history: HistoryItem[];
}) {
  const singleHistory =
  history.filter(
    (item) => item.type === "single"
  );

const suspicious =
  singleHistory.filter(
    (item) =>
      isSuspiciousResult(
        item.result
      )
  ).length;

const genuine =
  Math.max(
    0,
    singleHistory.length -
      suspicious
  );

const averageConfidence =
  singleHistory.length > 0
    ? singleHistory.reduce(
        (sum, item) => {
          const value =
            percentValue(
              item.result
                .authenticity_confidence ??
                item.result
                  .authenticityConfidence ??
                item.result.confidence
            ) ?? 0;

          return sum + value;
        },
        0
      ) / singleHistory.length
    : undefined;

  return (
    <>
      <SectionTitle
        eyebrow="Local intelligence"
        title={
          <>
            Project{" "}
            <span>Insights</span>
          </>
        }
        description="Operational statistics based only on reviews analyzed in this browser."
      />

      <div className="metric-grid">
        <MetricCard
          icon={FileText}
          label="Reviews analyzed"
          value={String(
            history.length
          )}
          tone="black"
        />

        <MetricCard
          icon={ShieldAlert}
          label="Suspicious results"
          value={String(suspicious)}
          tone="red"
        />

        <MetricCard
          icon={ShieldCheck}
          label="Genuine indicators"
          value={String(genuine)}
          tone="green"
        />

        <MetricCard
          icon={Activity}
          label="Average confidence"
          value={
            averageConfidence !==
            undefined
              ? `${Math.round(
                  averageConfidence
                )}%`
              : "N/A"
          }
          detail="From saved analyses"
          tone="blue"
        />
      </div>

      <div className="insights-layout">
        <Panel>
          <PanelHeading
            eyebrow="How to interpret"
            title="Evidence, not accusation"
            icon={Info}
          />

          <div className="interpretation-content">
            <p>
              Verifai combines model predictions
              with supporting review signals.
              These signals help identify reviews
              that deserve closer attention.
            </p>

            <p>
              A suspicious result should not be
              interpreted as proof that a review
              was deliberately fabricated.
            </p>

            <div className="interpretation-points">
              <div>
                <CheckCircle2 size={17} />

                <span>
                  Fake/Genuine model prediction
                </span>
              </div>

              <div>
                <CheckCircle2 size={17} />

                <span>
                  Suspicious writing patterns
                </span>
              </div>

              <div>
                <CheckCircle2 size={17} />

                <span>
                  Sentiment and text signals
                </span>
              </div>

              <div>
                <CheckCircle2 size={17} />

                <span>
                  Duplicate and consistency
                  indicators
                </span>
              </div>
            </div>
          </div>
        </Panel>

        <Panel>
          <PanelHeading
            eyebrow="System"
            title="Current Architecture"
            icon={Database}
          />

          <div className="architecture">
            <div>
              <span>01</span>

              <strong>React UI</strong>
            </div>

            <ChevronRight />

            <div>
              <span>02</span>

              <strong>Flask API</strong>
            </div>

            <ChevronRight />

            <div>
              <span>03</span>

              <strong>
                ML + ReviewAnalyzer
              </strong>
            </div>
          </div>
        </Panel>
      </div>
    </>
  );
}

/* =========================================================
   HISTORY PAGE
   ========================================================= */

function HistoryPage({
  history,
  onSelect,
  onClear,
}: {
  history: HistoryItem[];
  onSelect: (item: HistoryItem) => void;
  onClear: () => void;
}) {
  return (
    <>
      <div className="page-heading-row">
        <SectionTitle
          eyebrow="Local audit trail"
          title={
            <>
              Analysis{" "}
              <span>History</span>
            </>
          }
          description="Previous single-review and batch analyses saved locally in this browser."
        />

        {history.length > 0 && (
          <button
            className="secondary-button"
            onClick={onClear}
          >
            <Trash2 size={16} />

            Clear history
          </button>
        )}
      </div>

      {history.length === 0 ? (
        <EmptyState
          title="No saved analyses"
          description="Run a single-review or batch analysis and it will appear here."
          icon={History}
        />
      ) : (
        <div className="history-list">
          {history.map((item) => {
            /* -------------------------------------------------
               BATCH HISTORY
               ------------------------------------------------- */

            if (item.type === "batch") {
              const batchResult =
                item.batchResult;

              const total =
                toNumber(
                  batchResult.total_reviews
                ) ??
                toNumber(
                  batchResult.total
                ) ??
                item.reviews.length;

              const genuine =
                toNumber(
                  batchResult.genuine_reviews
                ) ??
                toNumber(
                  batchResult.genuine_count
                ) ??
                0;

              const suspicious =
                toNumber(
                  batchResult.fake_reviews
                ) ??
                toNumber(
                  batchResult.suspicious_reviews
                ) ??
                toNumber(
                  batchResult.fake_count
                ) ??
                0;

              const duplicates =
                toNumber(
                  batchResult
                    .duplicate_analysis
                    ?.duplicate_review_count
                ) ??
                toNumber(
                  batchResult.duplicate_count
                ) ??
                0;

              const trust =
                toNumber(
                  batchResult
                    .trust_analysis
                    ?.trust_score
                ) ??
                toNumber(
                  batchResult.trust_score
                ) ??
                toNumber(
                  batchResult.reliability_score
                );

              return (
                <button
                  className="history-item"
                  key={item.id}
                  onClick={() =>
                    onSelect(item)
                  }
                >
                  <div className="history-result-icon history-safe">
                    <Database size={19} />
                  </div>

                  <div className="history-content">
                    <div>
                      <strong>
                        Batch Analysis
                      </strong>

                      <span>
                        {total} reviews
                      </span>
                    </div>

                    <p>
                      {genuine} genuine ·{" "}
                      {suspicious} suspicious ·{" "}
                      {duplicates} duplicates
                      {trust !== undefined
                        ? ` · Reliability ${Math.round(
                            trust
                          )}/100`
                        : ""}
                    </p>

                    <small>
                      <Clock3 size={13} />

                      {new Date(
                        item.createdAt
                      ).toLocaleString()}
                    </small>
                  </div>

                  <ChevronRight
                    size={18}
                  />
                </button>
              );
            }

            /* -------------------------------------------------
               SINGLE REVIEW HISTORY
               ------------------------------------------------- */

            const suspicious =
              isSuspiciousResult(
                item.result
              );

            const confidence =
              item.result
                .authenticity_confidence ??
              item.result
                .authenticityConfidence ??
              item.result.confidence;

            return (
              <button
                className="history-item"
                key={item.id}
                onClick={() =>
                  onSelect(item)
                }
              >
                <div
                  className={`history-result-icon ${
                    suspicious
                      ? "history-danger"
                      : "history-safe"
                  }`}
                >
                  {suspicious ? (
                    <ShieldAlert size={19} />
                  ) : (
                    <ShieldCheck size={19} />
                  )}
                </div>

                <div className="history-content">
                  <div>
                    <strong>
                      {suspicious
                        ? "Likely Suspicious"
                        : "Likely Genuine"}
                    </strong>

                    <span>
                      {formatPercent(
                        confidence
                      )}
                    </span>
                  </div>

                  <p>
                    {item.text}
                  </p>

                  <small>
                    <Clock3 size={13} />

                    {new Date(
                      item.createdAt
                    ).toLocaleString()}
                  </small>
                </div>

                <ChevronRight
                  size={18}
                />
              </button>
            );
          })}
        </div>
      )}
    </>
  );
}
/* =========================================================
   ABOUT PAGE
   ========================================================= */

function AboutPage() {
  const pipeline = [
    "Fake / Genuine Detection",
    "Suspicious Pattern Detection",
    "Sentiment Analysis",
    "Exact Duplicate Detection",
    "Rating vs Text Consistency",
    "Product-Level Analysis",
    "Indicative Reliability Signal",
  ];

  return (
    <>
      <SectionTitle
        eyebrow="Project information"
        title={
          <>
            About{" "}
            <span>Verifai</span>
          </>
        }
        description="AI Review Intelligence for identifying suspicious review signals."
      />

      <div className="about-grid">
        <Panel>
          <PanelHeading
            eyebrow="Core pipeline"
            title="Review → Evidence → Insight"
            icon={Activity}
          />

          <div className="pipeline-list">
            {pipeline.map(
              (item, index) => (
                <div
                  className="pipeline-item"
                  key={item}
                >
                  <span>
                    {String(
                      index + 1
                    ).padStart(2, "0")}
                  </span>

                  <strong>
                    {item}
                  </strong>

                  {index <
                    pipeline.length -
                      1 && (
                    <ChevronRight
                      size={15}
                    />
                  )}
                </div>
              )
            )}
          </div>
        </Panel>

        <Panel>
          <PanelHeading
            eyebrow="Architecture"
            title="Real backend analysis"
            icon={Database}
          />

          <p className="about-text">
            The frontend is designed to
            consume the project's Flask API
            and display analysis returned by
            the actual ML and review-analysis
            pipeline.
          </p>

          <div className="architecture vertical">
            <div>
              <span>01</span>

              <strong>React Frontend</strong>
            </div>

            <div>
              <span>02</span>

              <strong>Flask API</strong>
            </div>

            <div>
              <span>03</span>

              <strong>
                Trained ML Model
              </strong>
            </div>

            <div>
              <span>04</span>

              <strong>
                ReviewAnalyzer
              </strong>
            </div>
          </div>
        </Panel>
      </div>

      <div className="scope-note">
        <div className="scope-note-icon">
          <Info size={20} />
        </div>

        <div>
          <strong>
            Project scope
          </strong>

          <p>
            Verifai focuses on review
            authenticity and supporting
            evidence. It does not claim that
            any individual review is
            definitely fraudulent.
          </p>
        </div>
      </div>
    </>
  );
}

/* =========================================================
   APP
   ========================================================= */

export default function App() {
  const [page, setPage] =
    useState<Page>("analyze");

  const [mode, setMode] =
    useState<AnalyzeMode>("single");

  const [reviewInput, setReviewInput] =
    useState("");

  const [rating, setRating] =
    useState("");

  const [batchInput, setBatchInput] =
    useState(
      SAMPLE_REVIEWS.join("\n")
    );

  const [currentResult, setCurrentResult] =
    useState<ReviewAnalysis | null>(
      null
    );

  const [batchResult, setBatchResult] =
    useState<ReviewSetAnalysis | null>(
      null
    );

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const [history, setHistory] =
    useState<HistoryItem[]>([]);

  /* -------------------------------------------------------
     LOAD HISTORY
     ------------------------------------------------------- */

  useEffect(() => {
    try {
      const saved =
        localStorage.getItem(
          "verifai_history"
        );

      if (!saved) {
        return;
      }

      const parsed: unknown =
        JSON.parse(saved);

      if (Array.isArray(parsed)) {
        setHistory(
          parsed as HistoryItem[]
        );
      }
    } catch {
      localStorage.removeItem(
        "verifai_history"
      );
    }
  }, []);

  /* -------------------------------------------------------
     SAVE HISTORY
     ------------------------------------------------------- */

  useEffect(() => {
    localStorage.setItem(
      "verifai_history",
      JSON.stringify(history)
    );
  }, [history]);

  /* -------------------------------------------------------
     STATS
     ------------------------------------------------------- */

  const historyStats = useMemo(() => {
  const singleHistory =
    history.filter(
      (item) => item.type === "single"
    );

  const suspicious =
    singleHistory.filter(
      (item) =>
        isSuspiciousResult(
          item.result
        )
    ).length;

  return {
    total: history.length,
    suspicious,
  };
}, [history]);

  /* -------------------------------------------------------
     NAVIGATION
     ------------------------------------------------------- */

  const navigate = (nextPage: Page) => {
    setPage(nextPage);
    setError("");
  };

  /* -------------------------------------------------------
     SINGLE REVIEW ANALYSIS
     ------------------------------------------------------- */

  const handleAnalyze = async () => {
    const text =
      reviewInput.trim();

    if (!text) {
      setError(
        "Please enter a review before analyzing."
      );

      return;
    }

    setLoading(true);
    setError("");

    try {
      const result =
        await analyzeReview(
          text,
          rating
            ? Number(rating)
            : undefined
        );

      setCurrentResult(result);

      const item: HistoryItem = {
        id: crypto.randomUUID(),
        type: "single",
        text,
        rating: rating
          ? Number(rating)
          : undefined,
        result,
        createdAt: Date.now(),
      };

      setHistory((previous) =>
        [item, ...previous].slice(
          0,
          50
        )
      );
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Analysis failed. Make sure the Flask backend is running on port 5000."
      );
    } finally {
      setLoading(false);
    }
  };

  /* -------------------------------------------------------
     BATCH ANALYSIS
     ------------------------------------------------------- */

  const handleAnalyzeBatch =
    async () => {
      const reviews =
        batchInput
          .split(/\n+/)
          .map((review) =>
            review
              .replace(
                /^\s*(?:\d+[.)]|[-•])\s*/,
                ""
              )
              .trim()
          )
          .filter(Boolean);

      if (!reviews.length) {
        setError(
          "Please enter at least one review."
        );

        return;
      }

      setLoading(true);
      setError("");

      try {
        const result =
          await analyzeReviewSet(
            reviews
          );

        setBatchResult(result);

        const item: HistoryItem = {
          id: crypto.randomUUID(),
          type: "batch",
          text: `Batch Analysis - ${reviews.length} reviews`,
          reviews,
          batchResult: result,
          createdAt: Date.now(),
        };

        setHistory((previous) =>
          [item, ...previous].slice(
            0,
            50
          )
        );
      } catch (err) {
        setError(
          err instanceof ApiError
            ? err.message
            : "Batch analysis failed. Make sure the Flask backend is running."
        );
      } finally {
        setLoading(false);
      }
    };

  /* -------------------------------------------------------
     CLEAR
     ------------------------------------------------------- */

  const clearAnalysis = () => {
    setReviewInput("");
    setRating("");
    setCurrentResult(null);
    setBatchResult(null);
    setError("");
  };

  /* -------------------------------------------------------
     SAMPLE
     ------------------------------------------------------- */

  const loadSample = () => {
    setMode("single");
    setReviewInput(
      SAMPLE_REVIEW
    );
    setRating("4");
    setCurrentResult(null);
    setError("");
  };

  /* -------------------------------------------------------
     SELECT HISTORY
     ------------------------------------------------------- */

 const selectHistory = (
  item: HistoryItem
) => {
  if (item.type === "batch") {
    setBatchInput(
      item.reviews.join("\n")
    );

    setReviewInput("");
    setRating("");
    setCurrentResult(null);
    setBatchResult(
      item.batchResult
    );
    setMode("batch");
    setPage("analyze");
    setError("");

    return;
  }

  setReviewInput(item.text);

  setRating(
    item.rating !== undefined
      ? String(item.rating)
      : ""
  );

  setCurrentResult(item.result);
  setBatchResult(null);
  setMode("single");
  setPage("analyze");
  setError("");
};
  /* -------------------------------------------------------
     RENDER
     ------------------------------------------------------- */

  return (
    <div className="app-shell">
      <Sidebar
        page={page}
        onNavigate={navigate}
      />

      <div className="main-area">
        <Header />

        <main className="page-content">
          <AnimatePresence
            mode="wait"
          >
            {page === "analyze" && (
              <motion.div
                key="analyze"
                initial={{
                  opacity: 0,
                  y: 8,
                }}
                animate={{
                  opacity: 1,
                  y: 0,
                }}
                exit={{
                  opacity: 0,
                  y: -8,
                }}
              >
                <AnalyzePage
                  mode={mode}
                  setMode={setMode}
                  reviewInput={
                    reviewInput
                  }
                  setReviewInput={
                    setReviewInput
                  }
                  rating={rating}
                  setRating={setRating}
                  batchInput={batchInput}
                  setBatchInput={
                    setBatchInput
                  }
                  loading={loading}
                  error={error}
                  result={currentResult}
                  batchResult={
                    batchResult
                  }
                  onAnalyze={
                    handleAnalyze
                  }
                  onAnalyzeBatch={
                    handleAnalyzeBatch
                  }
                  onClear={
                    clearAnalysis
                  }
                  onSample={
                    loadSample
                  }
                />
              </motion.div>
            )}

            {page === "product" && (
              <motion.div
                key="product"
                initial={{
                  opacity: 0,
                  y: 8,
                }}
                animate={{
                  opacity: 1,
                  y: 0,
                }}
                exit={{
                  opacity: 0,
                  y: -8,
                }}
              >
                <ProductPage
                  onOpenBatch={() => {
                    setMode("batch");
                    setPage("analyze");
                  }}
                />
              </motion.div>
            )}

            {page === "insights" && (
              <motion.div
                key="insights"
                initial={{
                  opacity: 0,
                  y: 8,
                }}
                animate={{
                  opacity: 1,
                  y: 0,
                }}
                exit={{
                  opacity: 0,
                  y: -8,
                }}
              >
                <InsightsPage
                  history={history}
                />
              </motion.div>
            )}

            {page === "history" && (
              <motion.div
                key="history"
                initial={{
                  opacity: 0,
                  y: 8,
                }}
                animate={{
                  opacity: 1,
                  y: 0,
                }}
                exit={{
                  opacity: 0,
                  y: -8,
                }}
              >
                <HistoryPage
                  history={history}
                  onSelect={
                    selectHistory
                  }
                  onClear={() =>
                    setHistory([])
                  }
                />
              </motion.div>
            )}

            {page === "about" && (
              <motion.div
                key="about"
                initial={{
                  opacity: 0,
                  y: 8,
                }}
                animate={{
                  opacity: 1,
                  y: 0,
                }}
                exit={{
                  opacity: 0,
                  y: -8,
                }}
              >
                <AboutPage />
              </motion.div>
            )}
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}