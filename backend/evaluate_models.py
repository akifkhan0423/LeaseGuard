"""
LeaseGuard ML Pipeline Evaluation
Comparative Study of 3 Text Classification Models on Rental Dispute Text
Metrics: Accuracy, Precision, Recall, F1-Score, Latency
"""
import time
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, classification_report
from sklearn.model_selection import StratifiedKFold

# Rental Dispute Dataset (5 Core Classes matching Capstone PPT)
DATASET = [
    # Security Deposit
    ("security deposit deduction refund withheld painting charges cleaning fee move out deduction", "Security Deposit"),
    ("landlord refused to return my security deposit after handover and vacating", "Security Deposit"),
    ("deposit was cut without providing any bill receipt or inspection notice", "Security Deposit"),
    ("excessive deduction from deposit for normal wall wear and tear", "Security Deposit"),
    ("delayed deposit refund exceeding 15 days from move out date", "Security Deposit"),
    ("dispute over deposit forfeiture due to unproven carpet stains", "Security Deposit"),
    ("withheld caution deposit despite returning keys and cleared utility bills", "Security Deposit"),
    ("landlord deducting painting cost of entire apartment from deposit", "Security Deposit"),

    # Rent Payment
    ("rent payment disagreement monthly rent not received disputed rent increase", "Rent Payment"),
    ("tenant failed to pay monthly rent by the 5th due date of calendar month", "Rent Payment"),
    ("landlord increased rent without 3 months prior written notice as per clause", "Rent Payment"),
    ("dispute regarding late payment fee and penalty calculation on monthly rent", "Rent Payment"),
    ("rent receipt was not issued after bank NEFT transfer", "Rent Payment"),
    ("disagreement on rental arrears and partial payment calculation", "Rent Payment"),
    ("tenant claimed rent deduction for building maintenance outage", "Rent Payment"),
    ("unauthorized rent hike during existing lease lock in period", "Rent Payment"),

    # Maintenance & Repairs
    ("maintenance repair leaking pipe plumbing electrical repair tap broken", "Maintenance"),
    ("landlord refused to repair water seepage and bathroom leakage", "Maintenance"),
    ("ac and geyser breakdown left unrepaired for three weeks in summer", "Maintenance"),
    ("tenant incurred personal expense for emergency plumbing fix", "Maintenance"),
    ("shared building maintenance charges dispute between owner and tenant", "Maintenance"),
    ("broken water pump causing water shortage landlord unresponsive", "Maintenance"),
    ("sewage backup and drainage blockage repair responsibility disagreement", "Maintenance"),
    ("ceiling plaster peeling off due to terrace rainwater leakage", "Maintenance"),

    # Property Damage
    ("property damage broken window tile cracks damaged door wall peeling", "Property Damage"),
    ("kitchen cabinets destroyed beyond ordinary wear and tear by tenant", "Property Damage"),
    ("floor marble stained and deep scratches on wooden master bedroom flooring", "Property Damage"),
    ("furniture damage in fully furnished rented apartment", "Property Damage"),
    ("shattered glass balcony door caused during shifting", "Property Damage"),
    ("burnt kitchen countertop due to negligence with stove", "Property Damage"),
    ("drilled unauthorized heavy holes in structural walls causing cracks", "Property Damage"),
    ("broken sanitary ware and cracked bathroom basin", "Property Damage"),

    # Notice Period & Termination
    ("termination notice lease ending vacate notice period eviction without notice", "Termination"),
    ("landlord asked tenant to vacate immediately without 30 days notice", "Termination"),
    ("tenant broke lease agreement before the 6 month lock in period", "Termination"),
    ("early termination penalty and notice period compensation dispute", "Termination"),
    ("dispute over extension of lease after 11 month agreement expiry", "Termination"),
    ("refusal to accept 30 days written notice served via email and speed post", "Termination"),
    ("lockout and changing of apartment door locks by landlord before lease expiry", "Termination"),
    ("unreasonable eviction notice served citing personal family use", "Termination")
]

X = [t[0] for t in DATASET]
y = [t[1] for t in DATASET]

models = {
    "Multinomial Naive Bayes": MultinomialNB(alpha=0.5),
    "Logistic Regression": LogisticRegression(max_iter=1000, C=1.5, solver="liblinear"),
    "Linear Support Vector Machine (LinearSVC)": LinearSVC(C=1.0, max_iter=2000, random_state=42)
}

vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
X_vec = vec.fit_transform(X)

print("=" * 80)
print("LEASEGUARD ML MODEL EVALUATION & PERFORMANCE BENCHMARK")
print(f"Dataset Size: {len(X)} samples across 5 Classes: {sorted(list(set(y)))}")
print("Validation Scheme: 5-Fold Stratified Cross-Validation")
print("=" * 80)

results = {}

for name, clf in models.items():
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    accs, precs, recs, f1s, latencies = [], [], [], [], []
    
    t_start = time.perf_counter()
    for train_idx, test_idx in skf.split(X_vec, y):
        X_tr, X_te = X_vec[train_idx], X_vec[test_idx]
        y_tr, y_te = np.array(y)[train_idx], np.array(y)[test_idx]
        
        clf.fit(X_tr, y_tr)
        
        t0 = time.perf_counter()
        y_pred = clf.predict(X_te)
        lat = (time.perf_counter() - t0) * 1000 / len(test_idx)  # ms per sample
        latencies.append(lat)
        
        accs.append(accuracy_score(y_te, y_pred))
        p, r, f, _ = precision_recall_fscore_support(y_te, y_pred, average="weighted", zero_division=0)
        precs.append(p)
        recs.append(r)
        f1s.append(f)
        
    train_time = (time.perf_counter() - t_start) * 1000  # ms
    
    results[name] = {
        "Accuracy": np.mean(accs) * 100,
        "Precision": np.mean(precs) * 100,
        "Recall": np.mean(recs) * 100,
        "F1-Score": np.mean(f1s) * 100,
        "Latency_ms": np.mean(latencies),
        "Training_Time_ms": train_time
    }

print("\n" + "-" * 88)
print(f"{'Model Architecture':<35} | {'Accuracy':<9} | {'Precision':<9} | {'Recall':<9} | {'F1-Score':<9} | {'Latency'}")
print("-" * 88)
for name, m in results.items():
    print(f"{name:<35} | {m['Accuracy']:>7.2f}% | {m['Precision']:>7.2f}% | {m['Recall']:>7.2f}% | {m['F1-Score']:>7.2f}% | {m['Latency_ms']:>6.3f} ms")
print("-" * 88)

# Final Selected Model In-depth Evaluation
selected_clf = models["Logistic Regression"]
selected_clf.fit(X_vec, y)
y_all_pred = selected_clf.predict(X_vec)
print("\nDetailed Classification Report for Selected Production Model (Logistic Regression):")
print(classification_report(y, y_all_pred, zero_division=0))
