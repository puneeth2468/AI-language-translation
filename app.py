from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
from groq import Groq
from dotenv import load_dotenv

# ✅ Load environment variables
load_dotenv()

# ✅ Create Flask app
app = Flask(__name__)
CORS(app)

# ✅ Get API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
print("Loaded Key:", GROQ_API_KEY)

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not set in environment variables")

# ✅ Create Groq client
client = Groq(api_key=GROQ_API_KEY)


# ------------------ HOME ROUTE ------------------
@app.route("/")
def home():
    return render_template("index.html")


# ------------------ TRANSLATE ROUTE ------------------
@app.route("/translate", methods=["POST"])
def translate():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No JSON data received"}), 400

        text = data.get("text")
        source_lang = data.get("source")
        target_lang = data.get("target")

        if not text:
            return jsonify({"error": "Text is required"}), 400

        prompt = f"""
        Translate the following text from {source_lang} to {target_lang}.
        Only return the translated text.

        Text:
        {text}
        """

        # ✅ Updated Working Groq Model (2026)
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a professional language translator."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        translated_text = completion.choices[0].message.content.strip()

        return jsonify({
            "original_text": text,
            "translated_text": translated_text
        })

    except Exception as e:
        print("🔥 ERROR FROM GROQ:", e)
        return jsonify({"error": str(e)}), 500


# ------------------ RUN APP ------------------
if __name__ == "__main__":
    app.run()