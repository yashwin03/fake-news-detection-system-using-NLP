from flask import Flask, render_template, request
import pickle
import requests

app = Flask(__name__, template_folder='./templates', static_folder='./static')

# =====================================
# LOAD MACHINE LEARNING MODEL
# =====================================
loaded_model = pickle.load(open("model.pkl", 'rb'))
vector = pickle.load(open("vector.pkl", 'rb'))

# =====================================
# GOOGLE FACT CHECK API KEY
# =====================================
GOOGLE_API_KEY = "AIzaSyAJIUu3Ez4RBgIZWDvV9_6wB-QQDzqCBQw"


# =====================================
# MACHINE LEARNING PREDICTION FUNCTION
# =====================================
def fake_news_det(news):

    input_data = [news]

    vectorized_input_data = vector.transform(input_data)

    prediction = loaded_model.predict(vectorized_input_data)

    return prediction


# =====================================
# FALLBACK LOGIC FUNCTION
# =====================================
def fallback_logic(news):

    news_lower = news.lower()

    # FAKE NEWS INDICATORS
    fake_keywords = [
        "breaking",
        "shocking",
        "secret",
        "viral",
        "exposed",
        "100%",
        "guaranteed",
        "click here",
        "dies suddenly",
        "war started",
        "aliens",
        "miracle cure",
        "massive conspiracy"
    ]

    # REAL NEWS INDICATORS
    real_keywords = [
        "according to",
        "official",
        "government",
        "reported",
        "research",
        "study",
        "data",
        "press release",
        "confirmed"
    ]

    fake_score = 0
    real_score = 0

    # CHECK FAKE WORDS
    for word in fake_keywords:

        if word in news_lower:
            fake_score += 2

    # CHECK REAL WORDS
    for word in real_keywords:

        if word in news_lower:
            real_score += 2

    # EXTRA CONDITIONS
    if "!" in news:
        fake_score += 1

    if news.isupper():
        fake_score += 2

    # FINAL FALLBACK DECISION
    if fake_score > real_score:

        return (
            "⚠️ Likely Fake: Suspicious or sensational language detected."
        )

    elif real_score > fake_score:

        return (
            "✅ Likely Real: Structured and factual reporting style detected."
        )

    else:

        return (
            "⚠️ Uncertain: Could not verify this claim."
        )


# =====================================
# GOOGLE FACT CHECK FUNCTION
# =====================================
def google_fact_check(news):

    url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"

    params = {
        "query": news,
        "key": GOOGLE_API_KEY
    }

    try:

        response = requests.get(url, params=params)

        data = response.json()

        print("API RESPONSE:", data)

        # IF API RETURNS VERIFIED CLAIM
        if "claims" in data:

            claim = data["claims"][0]

            text = claim.get(
                "text",
                "No claim text available"
            )

            rating = claim["claimReview"][0].get(
                "textualRating",
                "No rating"
            )

            return (
                f"✅ GOOGLE API USED → {text} → {rating}"
            )

        # IF NO CLAIM FOUND
        else:

            return (
                "⚠️ No API match → using fallback\n"
                + fallback_logic(news)
            )

    except Exception as e:

        print("API ERROR:", e)

        return (
            "❌ API ERROR → using fallback\n"
            + fallback_logic(news)
        )


# =====================================
# HOME ROUTE
# =====================================
@app.route('/')
def home():

    return render_template('index.html')


# =====================================
# PREDICTION ROUTE
# =====================================
@app.route('/predict', methods=['GET', 'POST'])
def predict():

    if request.method == 'POST':

        # USER INPUT
        message = request.form['news']

        # ML MODEL PREDICTION
        pred = fake_news_det(message)

        # FACT CHECK RESULT
        fact_result = google_fact_check(message)

        # LOWERCASE VERSION
        fact_lower = fact_result.lower()

        # =====================================
        # FINAL DECISION LOGIC
        # =====================================

        # VERIFIED FALSE CLAIM
        if (
            "false" in fact_lower
            or "fake" in fact_lower
            or "misleading" in fact_lower
        ):

            result = (
                "Prediction of the News : Looking Fake News 📰"
            )

        # VERIFIED TRUE CLAIM
        elif (
            "true" in fact_lower
            or "real" in fact_lower
            or "correct" in fact_lower
            or "verified" in fact_lower
        ):

            result = (
                "Prediction of the News : Looking Real News 📰"
            )

        # OTHERWISE USE ML MODEL
        else:

            if pred[0] == 0:

                result = (
                    "Prediction of the News : Looking Fake News 📰"
                )

            else:

                result = (
                    "Prediction of the News : Looking Real News 📰"
                )

        # SEND RESULT TO HTML PAGE
        return render_template(

            "prediction.html",

            prediction_text=result,

            fact_check_result=fact_result

        )

    return render_template(

        "prediction.html",

        prediction="Something went wrong"

    )


# =====================================
# RUN FLASK APPLICATION
# =====================================
if __name__ == '__main__':

    app.run(debug=True)