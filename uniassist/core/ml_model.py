import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression


# =========================
# GENERATE SYNTHETIC DATA (FOR RISK MODEL)
# =========================

def generate_data(n=1000):
    X = []
    y = []

    for _ in range(n):
        study = np.random.uniform(0, 8)         # hours/day
        attendance = np.random.uniform(40, 100) # %
        habit = np.random.uniform(0, 100)       # %

        risk_score = 0

        if study < 2:
            risk_score += 1
        if attendance < 75:
            risk_score += 1
        if habit < 50:
            risk_score += 1

        label = 1 if risk_score >= 2 else 0

        X.append([study, attendance, habit])
        y.append(label)

    return np.array(X), np.array(y)


# =========================
# TRAIN RISK MODEL
# =========================

def train_model():
    X, y = generate_data(1000)

    model = LogisticRegression()
    model.fit(X, y)

    return model


# =========================
# RISK PREDICTION (ML)
# =========================

def predict_risk(study, attendance, habit):
    model = train_model()

    prediction = model.predict([[study, attendance, habit]])[0]
    probability = model.predict_proba([[study, attendance, habit]])[0][1]

    # =========================
    # EXPLANATION
    # =========================
    reasons = []

    if study < 2:
        reasons.append("Low study hours (< 2 hrs/day)")
    if attendance < 75:
        reasons.append("Low attendance (< 75%)")
    if habit < 50:
        reasons.append("Poor habit consistency (< 50%)")

    if not reasons:
        reasons.append("Good academic behavior")

    # =========================
    # FINAL OUTPUT
    # =========================
    if prediction == 1:
        if probability > 0.7:
            level = "🚨 High Risk"
        else:
            level = "⚠️ Moderate Risk"
    else:
        level = "✅ Safe"

    return {
        "level": level,
        "probability": round(probability, 2),
        "reasons": reasons
    }


# =========================
# STUDY FORECAST MODEL (REAL DATA + FALLBACK)
# =========================

def predict_study_trend(hours_list):

    # =========================
    # FALLBACK (NO DATA CASE)
    # =========================
    if len(hours_list) < 2:
        hours_list = list(np.random.uniform(1, 5, 5))

    # =========================
    # TRAIN LINEAR REGRESSION
    # =========================
    X = np.array(range(len(hours_list))).reshape(-1, 1)
    y = np.array(hours_list)

    model = LinearRegression()
    model.fit(X, y)

    # Predict next day
    next_day = np.array([[len(hours_list)]])
    predicted = model.predict(next_day)[0]

    # =========================
    # TREND DETECTION
    # =========================
    if predicted > hours_list[-1]:
        trend = "📈 Improving"
    elif predicted < hours_list[-1]:
        trend = "📉 Declining"
    else:
        trend = "⚖️ Stable"

    return {
        "prediction": round(predicted, 2),
        "trend": trend
    }