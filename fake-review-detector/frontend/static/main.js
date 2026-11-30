/* =========================================================
   VERIFAI
   AI REVIEW INTELLIGENCE & TRUST ANALYZER
   ========================================================= */

const API_BASE = "";

const HISTORY_KEY = "reviewguard_history";
const ANALYSIS_KEY = "reviewguard_analysis_count";
const REVIEW_KEY = "reviewguard_review_count";

let currentMethod = "single";

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];


/* =========================================================
   INITIALIZATION
   ========================================================= */

document.addEventListener("DOMContentLoaded", () => {

    initializeNavigation();

    initializeMethodTabs();

    initializeButtons();

    initializeExamples();

    initializeCounters();

    updateStatistics();

    loadHistory();

});


/* =========================================================
   NAVIGATION
   ========================================================= */

function initializeNavigation() {

    $$(".nav-item").forEach(button => {

        button.addEventListener("click", () => {

            switchSection(button.dataset.section);

        });

    });

}


function switchSection(sectionName) {

    /* Update active sidebar item */

    $$(".nav-item").forEach(item => {

        item.classList.toggle(
            "active",
            item.dataset.section === sectionName
        );

    });


    /* Hide all sections */

    $$(".page-section").forEach(section => {

        section.classList.remove(
            "active-section"
        );

    });


    /* Show selected section */

    const target =
        $(`#${sectionName}-section`);

    if (target) {

        target.classList.add(
            "active-section"
        );

    }


    /* Update page heading */

    const titles = {

        analyze: {
            title: "Analyze Reviews",

            description:
                "Detect suspicious review patterns and understand customer feedback."
        },

        insights: {
            title: "Insights",

            description:
                "Understand the signals used by Verifai to assess review reliability."
        },

        history: {
            title: "Analysis History",

            description:
                "Review your previous analysis results."
        },

        about: {
            title: "About Verifai",

            description:
                "An academic project for review intelligence and trust analysis."
        }

    };


    const information =
        titles[sectionName];


    if (!information) {
        return;
    }


    $("#page-title").textContent =
        information.title;


    $("#page-description").textContent =
        information.description;

}


/* =========================================================
   METHOD TABS
   ========================================================= */

function initializeMethodTabs() {

    $$(".method-tab").forEach(tab => {

        tab.addEventListener("click", () => {

            switchMethod(
                tab.dataset.method
            );

        });

    });

}


function switchMethod(method) {

    currentMethod = method;


    /* Active tab */

    $$(".method-tab").forEach(tab => {

        tab.classList.toggle(
            "active",
            tab.dataset.method === method
        );

    });


    /* Hide method panels */

    $$(".method-panel").forEach(panel => {

        panel.classList.remove(
            "active-panel"
        );

    });


    /* Show selected method */

    const target =
        $(`#${method}-method`);


    if (target) {

        target.classList.add(
            "active-panel"
        );

    }


    hideError();

}


/* =========================================================
   BUTTONS
   ========================================================= */

function initializeButtons() {

    $("#analyze-single-btn")
        ?.addEventListener(
            "click",
            analyzeSingleReview
        );


    $("#analyze-batch-btn")
        ?.addEventListener(
            "click",
            analyzeBatchReviews
        );


    $("#new-analysis-btn")
        ?.addEventListener(
            "click",
            resetAnalysis
        );

}


/* =========================================================
   EXAMPLE REVIEWS
   ========================================================= */

function initializeExamples() {

    $$(".example-card").forEach(card => {

        card.addEventListener(
            "click",
            () => {

                const example =
                    card.dataset.example || "";


                $("#review-text").value =
                    example;


                updateCharacterCount();


                switchSection(
                    "analyze"
                );


                switchMethod(
                    "single"
                );


                $("#review-text").focus();

            }
        );

    });

}


/* =========================================================
   INPUT COUNTERS
   ========================================================= */

function initializeCounters() {

    $("#review-text")
        ?.addEventListener(
            "input",
            updateCharacterCount
        );


    $("#batch-text")
        ?.addEventListener(
            "input",
            updateBatchCount
        );


    /*
       Ctrl + Enter
       Analyze current method
    */

    document.addEventListener(
        "keydown",
        event => {

            if (
                (event.ctrlKey ||
                 event.metaKey) &&
                event.key === "Enter"
            ) {

                event.preventDefault();


                if (
                    currentMethod ===
                    "single"
                ) {

                    analyzeSingleReview();

                } else {

                    analyzeBatchReviews();

                }

            }

        }
    );


    updateCharacterCount();

    updateBatchCount();

}


function updateCharacterCount() {

    const text =
        $("#review-text")?.value || "";


    const counter =
        $("#character-count");


    if (!counter) {
        return;
    }


    counter.textContent =
        `${text.length} characters`;

}


function updateBatchCount() {

    const text =
        $("#batch-text")?.value || "";


    const reviews =
        text
            .split("\n")
            .map(item => item.trim())
            .filter(Boolean);


    const footerText =
        $("#batch-text")
            ?.closest(".input-card")
            ?.querySelector(
                ".input-footer > span"
            );


    if (!footerText) {
        return;
    }


    footerText.textContent =
        `${reviews.length} review${
            reviews.length === 1
                ? ""
                : "s"
        } entered`;

}


/* =========================================================
   SINGLE REVIEW ANALYSIS
   ========================================================= */

async function analyzeSingleReview() {

    const input =
        $("#review-text");


    if (!input) {
        return;
    }


    const review =
        input.value.trim();


    /* Validation */

    if (!review) {

        showError(
            "Please enter a review to analyze."
        );

        return;

    }


    if (review.length < 10) {

        showError(
            "Review text must be at least 10 characters."
        );

        return;

    }


    setLoading(
        "#analyze-single-btn",
        true
    );


    hideError();


    try {

        const data =
            await postJSON(
                "/predict",
                {
                    review: review
                }
            );


        renderSingleResult(
            data,
            review
        );


        saveHistory(
            "Single Review",
            data,
            review
        );


        incrementStatistics(
            1,
            1
        );


        showToast(
            "Review analysis completed."
        );


    } catch (error) {

        showError(
            error.message
        );


    } finally {

        setLoading(
            "#analyze-single-btn",
            false
        );

    }

}


/* =========================================================
   BATCH REVIEW ANALYSIS
   ========================================================= */

async function analyzeBatchReviews() {

    const input =
        $("#batch-text");


    if (!input) {
        return;
    }


    const text =
        input.value.trim();


    const reviews =
        text
            .split("\n")
            .map(item => item.trim())
            .filter(Boolean);


    /* Validation */

    if (!reviews.length) {

        showError(
            "Please enter at least one review."
        );

        return;

    }


    if (reviews.length > 50) {

        showError(
            "Maximum 50 reviews are allowed per batch."
        );

        return;

    }


    setLoading(
        "#analyze-batch-btn",
        true
    );


    hideError();


    try {

        const data =
            await postJSON(
                "/batch-predict",
                {
                    reviews: reviews
                }
            );


        renderBatchResult(
            data
        );


        saveHistory(
            "Batch Reviews",
            data,
            `${reviews.length} reviews analyzed`
        );


        incrementStatistics(
            1,
            reviews.length
        );


        showToast(
            "Batch analysis completed."
        );


    } catch (error) {

        showError(
            error.message
        );


    } finally {

        setLoading(
            "#analyze-batch-btn",
            false
        );

    }

}


/* =========================================================
   API REQUEST
   ========================================================= */

async function postJSON(
    endpoint,
    payload
) {

    const response =
        await fetch(
            `${API_BASE}${endpoint}`,
            {
                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body:
                    JSON.stringify(
                        payload
                    )
            }
        );


    let data = {};


    try {

        data =
            await response.json();

    } catch (_) {

        data = {};

    }


    if (!response.ok) {

        throw new Error(
            data.error ||
            `Server error: ${response.status}`
        );

    }


    if (data.error) {

        throw new Error(
            data.error
        );

    }


    return data;

}


/* =========================================================
   SINGLE RESULT
   ========================================================= */

function renderSingleResult(
    data,
    review
) {

    const results =
        $("#results-section");


    if (!results) {
        return;
    }


    results.hidden =
        false;


    $("#single-result").hidden =
        false;


    $("#batch-result").hidden =
        true;


    $("#result-title").textContent =
        "Review Analysis";


    /*
       AUTHENTICITY
    */

    const authenticity =
        data.authenticity ||
        data.prediction ||
        "Unknown";


    $("#authenticity-value").textContent =
        authenticity;


    const authenticityConfidence =
        data.authenticity_confidence ??
        data.confidence ??
        0;


    $("#authenticity-confidence").textContent =
        `${formatNumber(
            authenticityConfidence
        )}%`;


    /*
       SENTIMENT
    */

    const sentiment =
        data.sentiment ||
        "Neutral";


    $("#sentiment-value").textContent =
        sentiment;


    const sentimentConfidence =
        data.sentiment_confidence ??
        0;


    $("#sentiment-confidence").textContent =
        `${formatNumber(
            sentimentConfidence
        )}%`;


    /*
       SUSPICIOUSNESS
    */

    const suspiciousness =
        Number(
            data.suspiciousness_score
        ) || 0;


    $("#suspiciousness-value").textContent =
        formatNumber(
            suspiciousness
        );


    const bar =
        $("#suspiciousness-bar");


    if (bar) {

        bar.style.width =
            `${Math.max(
                0,
                Math.min(
                    100,
                    suspiciousness
                )
            )}%`;

    }


    /*
       EXPLANATION
    */

    const explanation =
        Array.isArray(
            data.explanation
        )
            ? data.explanation
            : (
                data.explanation
                    ? [data.explanation]
                    : []
            );


    const explanationBox =
        $("#result-explanation");


    if (explanationBox) {

        if (explanation.length) {

            explanationBox.innerHTML =
                explanation
                    .map(
                        item =>
                            `<div>${escapeHTML(
                                String(item)
                            )}</div>`
                    )
                    .join("");

        } else {

            explanationBox.textContent =
                "No specific explanation available.";

        }

    }


    /*
       DETECTED SIGNALS
    */

    const signalBox =
        $("#detected-signals");


    if (signalBox) {

        const signals = [];


        if (
            Array.isArray(
                data.influential_words
            )
        ) {

            data.influential_words
                .slice(0, 10)
                .forEach(word => {

                    signals.push(
                        String(word)
                    );

                });

        }


        if (signals.length) {

            signalBox.innerHTML =
                signals
                    .map(
                        signal =>
                            `<span class="signal-item">
                                ${escapeHTML(
                                    signal
                                )}
                            </span>`
                    )
                    .join("");

        } else {

            signalBox.innerHTML =
                `<span class="signal-item">
                    No additional signals reported
                </span>`;

        }

    }


    scrollToResults();

}


/* =========================================================
   BATCH RESULT
   ========================================================= */

function renderBatchResult(
    data
) {

    $("#results-section").hidden =
        false;


    $("#single-result").hidden =
        true;


    $("#batch-result").hidden =
        false;


    $("#result-title").textContent =
        "Batch Analysis";


    const summary =
        data.summary ||
        data.batch_summary ||
        {};


    const results =
        data.results ||
        data.individual_results ||
        [];


    const total =
        Number(
            summary.total_reviews
        ) ||
        results.length;


    const genuine =
        Number(
            summary.genuine_reviews
        ) || 0;


    const fake =
        Number(
            summary.fake_reviews
        ) || 0;


    $("#batch-total").textContent =
        total;


    $("#batch-genuine").textContent =
        genuine;


    $("#batch-fake").textContent =
        fake;


    /*
       SENTIMENT DISTRIBUTION
    */

    const distribution =
        summary.sentiment_distribution ||
        {};


    const positive =
        Number(
            distribution.Positive ??
            distribution.positive
        ) || 0;


    const negative =
        Number(
            distribution.Negative ??
            distribution.negative
        ) || 0;


    const neutral =
        Number(
            distribution.Neutral ??
            distribution.neutral
        ) || 0;


    const distributionBox =
        $("#batch-distribution");


    if (distributionBox) {

        distributionBox.innerHTML = `

            <div class="batch-stat">

                <span>
                    Positive
                </span>

                <strong>
                    ${positive}
                </strong>

            </div>


            <div class="batch-stat">

                <span>
                    Negative
                </span>

                <strong>
                    ${negative}
                </strong>

            </div>


            <div class="batch-stat">

                <span>
                    Neutral
                </span>

                <strong>
                    ${neutral}
                </strong>

            </div>

        `;

    }


    scrollToResults();

}


/* =========================================================
   RESET
   ========================================================= */

function resetAnalysis() {

    $("#results-section").hidden =
        true;


    $("#single-result").hidden =
        true;


    $("#batch-result").hidden =
        true;


    const review =
        $("#review-text");


    const batch =
        $("#batch-text");


    if (review) {

        review.value =
            "";

    }


    if (batch) {

        batch.value =
            "";

    }


    updateCharacterCount();

    updateBatchCount();

    hideError();


    switchSection(
        "analyze"
    );


    switchMethod(
        currentMethod
    );

}


/* =========================================================
   HISTORY
   ========================================================= */

function saveHistory(
    type,
    data,
    text
) {

    let history = [];


    try {

        history =
            JSON.parse(
                localStorage.getItem(
                    HISTORY_KEY
                ) || "[]"
            );

    } catch (_) {

        history = [];

    }


    let result =
        data.authenticity ||
        data.prediction ||
        "Completed";


    if (
        type ===
        "Batch Reviews"
    ) {

        const summary =
            data.summary ||
            data.batch_summary ||
            {};


        result =
            `${summary.total_reviews ??
                0} reviews`;

    }


    history.unshift({

        type: type,

        text:
            String(text)
                .slice(0, 180),

        result:
            result,

        time:
            new Date()
                .toLocaleString()

    });


    localStorage.setItem(
        HISTORY_KEY,
        JSON.stringify(
            history.slice(0, 20)
        )
    );


    loadHistory();

}


function loadHistory() {

    const list =
        $("#history-list");


    if (!list) {
        return;
    }


    let history = [];


    try {

        history =
            JSON.parse(
                localStorage.getItem(
                    HISTORY_KEY
                ) || "[]"
            );

    } catch (_) {

        history = [];

    }


    if (!history.length) {

        list.innerHTML =
            `<div class="history-empty">
                No analyses yet.
            </div>`;

        return;

    }


    list.innerHTML =
        history
            .map(item => `

                <div class="history-item">

                    <div>

                        <strong>
                            ${escapeHTML(
                                item.type
                            )}
                            ·
                            ${escapeHTML(
                                item.result
                            )}
                        </strong>

                        <p>
                            ${escapeHTML(
                                item.text
                            )}
                        </p>

                    </div>


                    <time>
                        ${escapeHTML(
                            item.time
                        )}
                    </time>

                </div>

            `)
            .join("");

}


/* =========================================================
   STATISTICS
   ========================================================= */

function incrementStatistics(
    analyses,
    reviews
) {

    const analysisCount =
        (
            Number(
                localStorage.getItem(
                    ANALYSIS_KEY
                )
            ) || 0
        ) + analyses;


    const reviewCount =
        (
            Number(
                localStorage.getItem(
                    REVIEW_KEY
                )
            ) || 0
        ) + reviews;


    localStorage.setItem(
        ANALYSIS_KEY,
        analysisCount
    );


    localStorage.setItem(
        REVIEW_KEY,
        reviewCount
    );


    updateStatistics();

}


function updateStatistics() {

    const analyses =
        Number(
            localStorage.getItem(
                ANALYSIS_KEY
            )
        ) || 0;


    const reviews =
        Number(
            localStorage.getItem(
                REVIEW_KEY
            )
        ) || 0;


    /*
       Store values on body for
       compatibility with existing UI.
    */

    document.body.dataset.analysisCount =
        analyses;


    document.body.dataset.reviewCount =
        reviews;

}


/* =========================================================
   LOADING STATE
   ========================================================= */

function setLoading(
    selector,
    loading
) {

    const button =
        $(selector);


    if (!button) {
        return;
    }


    if (
        !button.dataset.originalText
    ) {

        button.dataset.originalText =
            button.innerHTML;

    }


    button.disabled =
        loading;


    button.classList.toggle(
        "loading",
        loading
    );


    if (loading) {

        button.innerHTML =
            `<span>
                Analyzing...
            </span>`;

    } else {

        button.innerHTML =
            button.dataset.originalText;

    }

}


/* =========================================================
   ERROR MESSAGE
   ========================================================= */

function showError(
    message
) {

    const box =
        $("#error-box");


    if (!box) {
        return;
    }


    box.textContent =
        message ||
        "Something went wrong.";


    box.hidden =
        false;


    box.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });

}


function hideError() {

    const box =
        $("#error-box");


    if (box) {

        box.hidden =
            true;

    }

}


/* =========================================================
   TOAST
   ========================================================= */

function showToast(
    message
) {

    const toast =
        $("#toast");


    const text =
        $("#toast-message");


    if (!toast) {
        return;
    }


    if (text) {

        text.textContent =
            message;

    } else {

        toast.textContent =
            message;

    }


    toast.classList.add(
        "show"
    );


    setTimeout(
        () => {

            toast.classList.remove(
                "show"
            );

        },
        2200
    );

}


/* =========================================================
   SCROLL TO RESULT
   ========================================================= */

function scrollToResults() {

    const results =
        $("#results-section");


    if (!results) {
        return;
    }


    setTimeout(
        () => {

            results.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        },
        100
    );

}


/* =========================================================
   NUMBER FORMAT
   ========================================================= */

function formatNumber(
    value
) {

    const number =
        Number(value);


    if (
        !Number.isFinite(
            number
        )
    ) {

        return "0";

    }


    return String(
        Math.round(
            number * 100
        ) / 100
    );

}


/* =========================================================
   HTML SAFETY
   ========================================================= */

function escapeHTML(
    value
) {

    return String(value)
        .replace(
            /[&<>"']/g,
            character => ({

                "&": "&amp;",

                "<": "&lt;",

                ">": "&gt;",

                '"': "&quot;",

                "'": "&#039;"

            }[character])
        );

}