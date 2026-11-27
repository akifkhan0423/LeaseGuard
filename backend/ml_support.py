"""
LeaseGuard Validation & ML Decision Support Engine
- Input validation for dispute descriptions and monetary/non-monetary amounts
- TF-IDF + Logistic Regression classification with confidence calibration & gating
- Linked agreement clause verification via dynamic TF-IDF cosine similarity
- Evidence-aware, context-aware recommendation synthesis
- Multi-factor risk assessment (Low, Medium, High, Undetermined)
"""
import csv
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity

VOWELS = set("aeiouy")
KEYBOARD_MASH_SUBSTRINGS = (
    "qwerty", "asdfgh", "zxcvbn", "qazwsx", "abcdef",
    "poiulk", "lkjhgf", "mnbvcx", "wertyu", "sdfghj",
)

EMBEDDED_TRAINING_DATA = [
    ("security deposit deduction refund withheld painting charges cleaning fee move out deduction", "Security Deposit"),
    ("landlord refused to return my security deposit after handover and vacating", "Security Deposit"),
    ("deposit was cut without providing any bill receipt or inspection notice", "Security Deposit"),
    ("excessive deduction from deposit for normal wall wear and tear", "Security Deposit"),
    ("delayed deposit refund exceeding 15 days from move out date", "Security Deposit"),
    ("dispute over deposit forfeiture due to unproven carpet stains", "Security Deposit"),
    ("withheld caution deposit despite returning keys and cleared utility bills", "Security Deposit"),
    ("landlord deducting painting cost of entire apartment from deposit", "Security Deposit"),
    ("rent payment disagreement monthly rent not received disputed rent increase", "Rent Payment"),
    ("tenant failed to pay monthly rent by the 5th due date of calendar month", "Rent Payment"),
    ("landlord increased rent without 3 months prior written notice as per clause", "Rent Payment"),
    ("dispute regarding late payment fee and penalty calculation on monthly rent", "Rent Payment"),
    ("rent receipt was not issued after bank NEFT transfer", "Rent Payment"),
    ("disagreement on rental arrears and partial payment calculation", "Rent Payment"),
    ("tenant claimed rent deduction for building maintenance outage", "Rent Payment"),
    ("unauthorized rent hike during existing lease lock in period", "Rent Payment"),
    ("maintenance repair leaking pipe plumbing electrical repair tap broken", "Maintenance"),
    ("landlord refused to repair water seepage and bathroom leakage", "Maintenance"),
    ("ac and geyser breakdown left unrepaired for three weeks in summer", "Maintenance"),
    ("tenant incurred personal expense for emergency plumbing fix", "Maintenance"),
    ("shared building maintenance charges dispute between owner and tenant", "Maintenance"),
    ("broken water pump causing water shortage landlord unresponsive", "Maintenance"),
    ("sewage backup and drainage blockage repair responsibility disagreement", "Maintenance"),
    ("ceiling plaster peeling off due to terrace rainwater leakage", "Maintenance"),
    ("property damage broken window tile cracks damaged door wall peeling", "Property Damage"),
    ("kitchen cabinets destroyed beyond ordinary wear and tear by tenant", "Property Damage"),
    ("floor marble stained and deep scratches on wooden master bedroom flooring", "Property Damage"),
    ("furniture damage in fully furnished rented apartment", "Property Damage"),
    ("shattered glass balcony door caused during shifting", "Property Damage"),
    ("burnt kitchen countertop due to negligence with stove", "Property Damage"),
    ("drilled unauthorized heavy holes in structural walls causing cracks", "Property Damage"),
    ("broken sanitary ware and cracked bathroom basin", "Property Damage"),
    ("termination notice lease ending vacate notice period eviction without notice", "Termination"),
    ("landlord asked tenant to vacate immediately without 30 days notice", "Termination"),
    ("tenant broke lease agreement before the 6 month lock in period", "Termination"),
    ("early termination penalty and notice period compensation dispute", "Termination"),
    ("dispute over extension of lease after 11 month agreement expiry", "Termination"),
    ("refusal to accept 30 days written notice served via email and speed post", "Termination"),
    ("lockout and changing of apartment door locks by landlord before lease expiry", "Termination"),
    ("unreasonable eviction notice served citing personal family use", "Termination"),
]

CONFIDENCE_HIGH_THRESHOLD = 75.0
CONFIDENCE_MIN_THRESHOLD = 50.0
MIN_PROB_MARGIN = 0.06
MIN_VOCAB_HITS = 2
MIN_CLAUSE_SIMILARITY = 0.10


def _load_training_dataset():
    csv_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "LeaseGuard_Tenancy_Dispute_Dataset.csv")
    )
    if os.path.exists(csv_path):
        try:
            with open(csv_path, "r", encoding="utf-8") as f:
                rows = [
                    (r["Dispute_Narrative_Claim_Text"].strip(), r["Dispute_Category"].strip())
                    for r in csv.DictReader(f)
                    if r.get("Dispute_Narrative_Claim_Text") and r.get("Dispute_Category")
                ]
            if len(rows) >= 20:
                return rows
        except Exception:
            pass
    return EMBEDDED_TRAINING_DATA


TRAIN_DATA = _load_training_dataset()
TRAIN_TEXT = [t[0] for t in TRAIN_DATA]
TRAIN_LABELS = [t[1] for t in TRAIN_DATA]

VEC = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
X_TRAIN = VEC.fit_transform(TRAIN_TEXT)
MODEL = LogisticRegression(max_iter=1000, C=5.0).fit(X_TRAIN, TRAIN_LABELS)


def _has_gibberish_token(word: str) -> bool:
    w = word.lower()
    if len(w) >= 4 and re.search(r"(.)\1\1\1", w):
        return True
    if any(sub in w for sub in KEYBOARD_MASH_SUBSTRINGS):
        return True
    if len(w) >= 5 and re.search(r"[bcdfghjklmnpqrstvwxz]{5,}", w):
        return True
    return False


def is_meaningful_text(text: str, min_chars: int = 15, min_words: int = 3) -> bool:
    """Rejects empty, overly short, repetitive, or random/gibberish strings."""
    cleaned = (text or "").strip()
    if len(cleaned) < min_chars:
        return False

    alpha_tokens = re.findall(r"[A-Za-z]+", cleaned)
    valid_words = [t for t in alpha_tokens if len(t) >= 2]
    if len(valid_words) < min_words:
        return False

    unique_words = {w.lower() for w in valid_words}
    if len(unique_words) < min_words:
        return False

    if sum(1 for w in valid_words if len(w) >= 3) < min(2, min_words):
        return False

    all_letters = "".join(alpha_tokens).lower()
    if not all_letters:
        return False
    vowel_ratio = sum(1 for ch in all_letters if ch in VOWELS) / len(all_letters)
    if vowel_ratio < 0.18 or vowel_ratio > 0.78:
        return False

    words_with_vowels = sum(1 for w in valid_words if any(ch in VOWELS for ch in w.lower()))
    if words_with_vowels / len(valid_words) < 0.65:
        return False

    gibberish_count = sum(1 for w in valid_words if _has_gibberish_token(w))
    if gibberish_count > 0 and gibberish_count >= len(valid_words) / 2:
        return False
    if len(valid_words) <= 4 and gibberish_count >= 1:
        return False

    return True


def validate_dispute_input(
    title: str,
    category: str,
    description: str,
    amount_raw,
    is_non_monetary: bool = False,
    zero_amount_reason: str = "",
):
    """Validates title, meaningful description, and monetary/non-monetary amount."""
    clean_title = (title or "").strip()
    clean_desc = (description or "").strip()
    clean_reason = (zero_amount_reason or "").strip()

    if not clean_title:
        return "Dispute title is required.", None
    if not is_meaningful_text(clean_title, min_chars=5, min_words=2):
        return (
            "Please enter a clear, meaningful dispute title (at least 2 real words).",
            None,
        )

    if not clean_desc:
        return "A detailed dispute description is required.", None
    if not is_meaningful_text(clean_desc, min_chars=15, min_words=3):
        return (
            "Please provide a meaningful dispute description (at least 15 characters and 3 real words explaining what happened, dates, and the issue).",
            None,
        )

    try:
        amount = float(0.0 if amount_raw in (None, "") else amount_raw)
    except (TypeError, ValueError):
        return "Disputed amount must be a valid number.", None

    if amount < 0:
        return "Disputed amount cannot be negative.", None

    if amount == 0:
        if not bool(is_non_monetary) and not is_meaningful_text(clean_reason, min_chars=10, min_words=2):
            return (
                "For monetary disputes, enter a positive amount (> ₹0), explain why ₹0 is entered, or mark this as a genuine non-monetary dispute.",
                None,
            )

    return None, {
        "title": clean_title,
        "category": (category or "General").strip(),
        "description": clean_desc,
        "amount": amount,
        "is_non_monetary": bool(is_non_monetary),
        "zero_amount_reason": clean_reason,
    }


def _normalize_for_clause_match(text: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9]+", (text or "").lower())
    norm = []
    for t in tokens:
        if len(t) > 4 and t.endswith("ing"):
            t = t[:-3]
        elif len(t) > 4 and t.endswith("ies"):
            t = t[:-3] + "y"
        elif len(t) > 3 and t.endswith("es"):
            t = t[:-2]
        elif len(t) > 3 and t.endswith("ed"):
            t = t[:-2]
        elif len(t) > 3 and t.endswith("s"):
            t = t[:-1]
        norm.append(t)
    return " ".join(norm)


def _match_agreement_clauses(full_text: str, clauses: list):
    """Computes cosine similarity directly against the linked agreement's clauses."""
    if not clauses:
        return [], None, 0.0

    norm_query = _normalize_for_clause_match(full_text)
    clause_texts = [
        _normalize_for_clause_match(f"{c.get('title', '')} {c.get('clause_text', '')}")
        for c in clauses
    ]
    corpus = [norm_query] + clause_texts
    clause_vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 1))
    matrix = clause_vec.fit_transform(corpus)
    sim_scores = cosine_similarity(matrix[0:1], matrix[1:])[0]

    clause_matches = []
    best_clause = None
    best_sim = 0.0

    for idx, c in enumerate(clauses):
        score = round(float(sim_scores[idx]), 3)
        clause_matches.append({
            "clause_id": c.get("clause_id"),
            "clause_no": c.get("clause_no"),
            "title": c.get("title"),
            "category": c.get("category"),
            "similarity_score": score,
        })
        if score > best_sim:
            best_sim = score
            best_clause = c

    clause_matches.sort(key=lambda x: x["similarity_score"], reverse=True)
    if best_sim < MIN_CLAUSE_SIMILARITY:
        best_clause = None

    return clause_matches, best_clause, best_sim


def _recommended_evidence_for_dispute(full_text: str, category: str):
    lower = full_text.lower()
    required = ["Agreement"]

    if any(k in lower for k in ("water", "electricity", "utility", "bill", "meter", "dues")):
        required.extend(["Financial", "Communication"])
    elif category == "Security Deposit":
        required.extend(["Financial", "Visual", "Temporal"])
    elif category == "Rent Payment":
        required.extend(["Financial", "Communication"])
    elif category == "Maintenance":
        required.extend(["Visual", "Communication", "Financial"])
    elif category == "Property Damage":
        required.extend(["Visual", "Financial"])
    elif category == "Termination":
        required.extend(["Communication", "Temporal"])
    else:
        required.extend(["Communication", "Financial"])

    # Deduplicate preserving order
    seen = set()
    ordered = []
    for item in required:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def _evidence_label(ev_type: str, full_text: str) -> str:
    lower = full_text.lower()
    if ev_type == "Financial":
        if any(k in lower for k in ("water", "electricity", "utility", "bill", "meter")):
            return "Financial (utility/meter bills, payment receipts)"
        return "Financial (bank receipts, itemized invoices)"
    if ev_type == "Visual":
        return "Visual (timestamped move-in/out or condition photos)"
    if ev_type == "Communication":
        return "Communication (written notices, WhatsApp/email logs)"
    if ev_type == "Temporal":
        return "Temporal (handover slip, dated notice proof)"
    return "Agreement (signed lease / relevant addendum)"


def _assess_risk(
    full_text: str,
    amount: float,
    pred_category: str,
    user_category: str,
    is_reliable: bool,
    meaningful_desc: bool,
    is_non_monetary: bool,
    zero_amount_reason: str,
    evidence_list: list,
    missing_evidence: list,
    best_clause,
):
    """Multi-factor risk engine; returns Undetermined when information is insufficient."""
    reasons = []
    lower = full_text.lower()

    if not meaningful_desc or not is_reliable:
        if not meaningful_desc:
            reasons.append("Dispute description is missing or lacks meaningful detail")
        if not is_reliable:
            reasons.append("ML classification confidence is below the reliability threshold")
        if amount <= 0 and not is_non_monetary and not zero_amount_reason:
            reasons.append("Disputed amount is ₹0 without non-monetary justification")
        return "Undetermined", reasons

    if amount <= 0 and not is_non_monetary and not zero_amount_reason:
        reasons.append("Disputed amount is ₹0 with no explanation provided")
        return "Undetermined", reasons

    score = 0
    if amount > 30000:
        score += 3
        reasons.append(f"High financial claim (₹{amount:,.0f})")
    elif amount > 10000:
        score += 2
        reasons.append(f"Moderate financial claim (₹{amount:,.0f})")
    elif amount > 0:
        score += 1
        reasons.append(f"Claim value ₹{amount:,.0f}")
    else:
        reasons.append("Non-monetary / ₹0 claim evaluated on contractual & service impact")

    if len(evidence_list) == 0:
        score += 2
        reasons.append("No supporting evidence uploaded yet")
    elif missing_evidence:
        score += 1
        reasons.append(f"Missing supporting evidence types: {', '.join(missing_evidence)}")

    high_severity_terms = (
        "lockout", "evict", "eviction", "water shortage", "no water",
        "electricity cut", "sewage", "without notice", "withheld", "forfeit",
        "structural", "uninhabitable", "harassment",
    )
    if any(term in lower for term in high_severity_terms) or pred_category == "Termination":
        score += 2
        reasons.append("Involves essential habitability, possession, or statutory notice rights")

    if user_category and user_category != pred_category:
        score += 1
        reasons.append(f"Category mismatch: filed as '{user_category}', text aligns with '{pred_category}'")

    if best_clause is None:
        score += 1
        reasons.append("No matching clause found in the linked rental agreement")

    if score >= 5:
        return "High", reasons
    if score >= 3:
        return "Medium", reasons
    return "Low", reasons


def _build_context_aware_recommendation(
    disp: dict,
    pred_category: str,
    confidence: float,
    vocab_hits: int,
    is_reliable: bool,
    meaningful_desc: bool,
    clauses: list,
    best_clause,
    best_sim: float,
    evidence_list: list,
    missing_evidence: list,
):
    title = (disp.get("title") or "").strip()
    desc = (disp.get("description") or "").strip()
    amount = float(disp.get("amount") or 0.0)
    user_category = (disp.get("category") or "").strip()
    full_text = f"{title} {desc}".strip()
    lower = full_text.lower()

    if not meaningful_desc or not is_reliable:
        reasons = []
        if not meaningful_desc:
            reasons.append("the dispute description lacks sufficient meaningful detail")
        if confidence < CONFIDENCE_MIN_THRESHOLD:
            reasons.append(f"model confidence is low ({confidence}% < {CONFIDENCE_MIN_THRESHOLD:.0f}%)")
        if vocab_hits < MIN_VOCAB_HITS:
            reasons.append(f"too few recognized tenancy terms matched ({vocab_hits})")
        reason_text = "; ".join(reasons) if reasons else "insufficient signal"
        missing_labels = [_evidence_label(t, full_text) for t in missing_evidence]
        ev_note = (
            f" Missing supporting records: {', '.join(missing_labels)}."
            if missing_labels
            else ""
        )
        return (
            f"Insufficient Confidence – Manual Review Required. Automated mediation guidance is withheld because {reason_text}.{ev_note} "
            "Request clarification of the claim and supporting documents before evaluating liability."
        )

    parts = []

    # 1. Ground in actual linked agreement clauses (never invent clauses or thresholds)
    if best_clause:
        snippet = (best_clause.get("clause_text") or "").strip()
        if len(snippet) > 180:
            snippet = snippet[:177].rstrip() + "..."
        parts.append(
            f"Relevant linked clause: Clause {best_clause.get('clause_no')} ('{best_clause.get('title')}', similarity {best_sim}) — \"{snippet}\""
        )
    elif clauses:
        parts.append(
            f"No clause in the linked rental agreement directly addresses '{title}' (highest lexical match {best_sim} < {MIN_CLAUSE_SIMILARITY}); verify applicable statutory tenancy terms manually without assuming unstated contract limits."
        )
    else:
        parts.append(
            "The linked rental agreement has no recorded clauses on file; verify the signed lease document directly before determining contractual obligations."
        )

    # 2. Specific claim context (derived from actual text & amount, never generic assumptions)
    amount_phrase = f"₹{amount:,.0f}" if amount > 0 else "₹0 (clarify financial valuation or non-monetary relief)"
    if any(k in lower for k in ("water", "electricity", "utility", "bill", "meter")):
        parts.append(
            f"For claim '{title}' ({amount_phrase}), examine utility meter readings, municipal/society billing period dates, and occupancy dates rather than repair norms."
        )
    elif pred_category == "Security Deposit":
        parts.append(
            f"For deposit claim '{title}' ({amount_phrase}), compare move-in vs. move-out condition records and check whether itemized bills/notices justify any deduction."
        )
    elif pred_category == "Maintenance":
        parts.append(
            f"For maintenance claim '{title}' ({amount_phrase}), check prior repair notice timestamps, defect nature, and the linked agreement's maintenance responsibility terms."
        )
    elif pred_category == "Rent Payment":
        parts.append(
            f"For rent claim '{title}' ({amount_phrase}), reconcile bank transfer/NEFT timestamps, rent receipts, and any written rent-revision notice."
        )
    elif pred_category == "Property Damage":
        parts.append(
            f"For property damage claim '{title}' ({amount_phrase}), distinguish documented tenant-caused damage from ordinary wear and tear using dated photos and repair estimates."
        )
    else:
        parts.append(
            f"For termination/notice claim '{title}' ({amount_phrase}), verify written notice delivery dates and any lock-in or notice-period terms in the signed lease."
        )

    # 3. Category contradiction check
    if user_category and user_category != pred_category:
        parts.append(
            f"Note: Claim was filed under '{user_category}', whereas narrative text aligns more closely with '{pred_category}'."
        )

    # 4. Evidence-based gating (never assign liability without evidence)
    if len(evidence_list) == 0:
        needed = [_evidence_label(t, full_text) for t in missing_evidence]
        parts.append(
            f"Insufficient evidence on record (0 files uploaded). Do not assign liability yet; request {', '.join(needed)} from the parties."
        )
    elif missing_evidence:
        present_types = sorted({e.get("type", "Document") for e in evidence_list})
        needed = [_evidence_label(t, full_text) for t in missing_evidence]
        parts.append(
            f"Current record has {len(evidence_list)} evidence file(s) ({', '.join(present_types)}). Request {', '.join(needed)} to complete verification."
        )
    else:
        present_types = sorted({e.get("type", "Document") for e in evidence_list})
        parts.append(
            f"All key evidence categories are present ({len(evidence_list)} file(s): {', '.join(present_types)}); cross-check SHA-256 verified files before issuing settlement terms."
        )

    return " ".join(parts)


def analyze_dispute(disp: dict, agr: dict, evidence_list: list) -> dict:
    """Runs the full validation, ML classification, clause matching, risk, and recommendation pipeline."""
    clauses = agr.get("clauses", []) if agr else []
    title = (disp.get("title") or "").strip()
    desc = (disp.get("description") or "").strip()
    amount = float(disp.get("amount") or 0.0)
    user_category = (disp.get("category") or "").strip()
    is_non_monetary = bool(disp.get("is_non_monetary", False))
    zero_amount_reason = (disp.get("zero_amount_reason") or "").strip()

    full_text = f"{title} {desc}".strip()
    meaningful_desc = is_meaningful_text(desc, min_chars=15, min_words=3)

    # 1. ML Category Classification
    vec_input = VEC.transform([full_text])
    vocab_hits = int(vec_input.nnz)
    probs = MODEL.predict_proba(vec_input)[0]
    sorted_probs = sorted([float(p) for p in probs], reverse=True)
    top_prob = sorted_probs[0]
    second_prob = sorted_probs[1] if len(sorted_probs) > 1 else 0.0
    prob_margin = top_prob - second_prob
    pred_category = str(MODEL.predict(vec_input)[0])
    confidence = round(top_prob * 100, 1)

    is_reliable = (
        meaningful_desc
        and confidence >= CONFIDENCE_MIN_THRESHOLD
        and vocab_hits >= MIN_VOCAB_HITS
        and prob_margin >= MIN_PROB_MARGIN
    )

    if not is_reliable or confidence < CONFIDENCE_MIN_THRESHOLD:
        confidence_band = "low"
        status_label = "Insufficient Confidence – Manual Review Required"
    elif confidence < CONFIDENCE_HIGH_THRESHOLD:
        confidence_band = "moderate"
        status_label = "Moderate Confidence – Verify Clause & Evidence"
    else:
        confidence_band = "high"
        status_label = "High Confidence Decision Support"

    # 2. Linked Agreement Clause Verification
    clause_matches, best_clause, best_sim = _match_agreement_clauses(full_text, clauses)

    # 3. Evidence Availability Audit
    recommended_types = _recommended_evidence_for_dispute(full_text, pred_category)
    uploaded_types = {e.get("type") for e in evidence_list if e.get("type")}
    missing_evidence = [t for t in recommended_types if t not in uploaded_types]

    # 4. Multi-Factor Risk Assessment
    risk_level, risk_factors = _assess_risk(
        full_text=full_text,
        amount=amount,
        pred_category=pred_category,
        user_category=user_category,
        is_reliable=is_reliable,
        meaningful_desc=meaningful_desc,
        is_non_monetary=is_non_monetary,
        zero_amount_reason=zero_amount_reason,
        evidence_list=evidence_list,
        missing_evidence=missing_evidence,
        best_clause=best_clause,
    )

    # 5. Context-Aware, Evidence-Grounded Recommendation
    recommendation = _build_context_aware_recommendation(
        disp=disp,
        pred_category=pred_category,
        confidence=confidence,
        vocab_hits=vocab_hits,
        is_reliable=is_reliable,
        meaningful_desc=meaningful_desc,
        clauses=clauses,
        best_clause=best_clause,
        best_sim=best_sim,
        evidence_list=evidence_list,
        missing_evidence=missing_evidence,
    )

    return {
        "category": pred_category,
        "confidence": confidence,
        "confidence_band": confidence_band,
        "is_reliable": is_reliable,
        "status_label": status_label,
        "vocab_hits": vocab_hits,
        "risk_level": risk_level,
        "risk_factors": risk_factors,
        "recommendation": recommendation,
        "matched_clause": best_clause,
        "clause_verified": best_clause is not None,
        "clause_matches": clause_matches,
        "evidence_count": len(evidence_list),
        "missing_evidence": missing_evidence,
        "model": "TF-IDF + Logistic Regression + Cosine Similarity",
        "review_status": "Pending",
    }
