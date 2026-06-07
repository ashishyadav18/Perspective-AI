from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
from dotenv import load_dotenv

# Initialize
load_dotenv()

app = Flask(__name__)
CORS(app)

# Ollama Client
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"  # Dummy key for Ollama
)

# Fake News Detection
FAKE_NEWS_TRIGGERS = [
    "hoax",
    "fake",
    "conspiracy",
    "false flag",
    "deep state",
    "pizzagate",
    "qanon"
]

# Bias Analysis
BIAS_LEXICON = {
    # Left-leaning
    "woke": -2,
    "progressive": -1,
    "social justice": -2,
    "climate emergency": -1,
    "defund the police": -2,

    # Right-leaning
    "maga": 2,
    "conservative values": 1,
    "border security": 1,
    "fake news": 1,
    "traditional family": 1
}


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_input = data.get("message", "")

        prompt = f"""
You are Perspective AI.

Your role is to:

- Answer questions clearly and accurately.
- Encourage critical thinking.
- Help users understand different viewpoints.
- Promote evidence-based reasoning.
- Remain neutral on controversial topics.

Always identify yourself as Perspective AI if asked who you are.
Avoid presenting opinions as facts.

User:
{user_input}
"""

        response = client.chat.completions.create(
            model="llama3",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=300
        )

        ai_response = response.choices[0].message.content

        fake_alert = any(
            trigger in user_input.lower()
            for trigger in FAKE_NEWS_TRIGGERS
        )

        return jsonify({
            "ai_response": ai_response,
            "fake_alert": fake_alert
        })

    except Exception as e:
        print("\n===== CHAT ERROR =====")
        print(str(e))
        print("======================\n")

        return jsonify({
            "error": str(e)
        }), 500


@app.route("/check_bias", methods=["POST"])
def check_bias():
    try:
        data = request.get_json()
        text = data.get("text", "")

        bias_score = 0
        biased_phrases = []

        text_lower = text.lower()

        for phrase, score in BIAS_LEXICON.items():
            if phrase in text_lower:
                bias_score += score
                biased_phrases.append(phrase)

        return jsonify({
            "bias_score": bias_score,
            "biased_phrases": biased_phrases,
            "level": (
                "Left"
                if bias_score < 0
                else "Right"
                if bias_score > 0
                else "Neutral"
            )
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "Perspective AI Backend"
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )