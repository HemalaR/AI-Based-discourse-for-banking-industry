from flask import Flask, render_template, request, jsonify
from ibm_watson import AssistantV2
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
import config

app = Flask(__name__)

authenticator = IAMAuthenticator(config.WATSON_API_KEY)
assistant = AssistantV2(
    version='2021-11-27',
    authenticator=authenticator
)
assistant.set_service_url(config.WATSON_URL)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/watson-message", methods=["POST"])
def watson_message():
    try:
        user_msg = request.json["message"]
        session = assistant.create_session(
            assistant_id=config.ASSISTANT_ID
        ).get_result()
        session_id = session["session_id"]
        response = assistant.message(
            assistant_id=config.ASSISTANT_ID,
            session_id=session_id,
            input={"message_type": "text", "text": user_msg}
        ).get_result()
        reply = response["output"]["generic"][0]["text"]
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/emi", methods=["POST"])
def calculate_emi():
    data = request.json
    P = float(data['amount'])
    R = float(data['rate']) / 1200
    N = int(data['tenure']) * 12
    emi = P * R * (1 + R)**N / ((1 + R)**N - 1)
    return jsonify({"emi": round(emi, 2)})

@app.route("/loan-eligibility", methods=["POST"])
def loan_eligibility():
    data = request.json
    income = data["income"]
    credit = data["credit_score"]
    if income >= 30000 and credit >= 650:
        return jsonify({"eligible": True, "score": 0.85})
    else:
        return jsonify({"eligible": False, "score": 0.42})

if __name__ == "__main__":
    app.run(debug=True)
