import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """You are an expert code reviewer. Analyze the provided code and return a JSON response with this exact structure:
{
  "language": "detected language",
  "score": 0-100,
  "summary": "one sentence overall assessment",
  "issues": [
    {
      "title": "short issue name",
      "severity": "critical" | "warning" | "info",
      "line": line number or null,
      "explanation": "what is wrong and why",
      "fix": "corrected code snippet"
    }
  ],
  "fixed_code": "the entire corrected version of the code"
}
Return ONLY valid JSON. No markdown, no extra text."""

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/review", methods=["POST"])
def review():
    data = request.get_json()
    code = data.get("code", "").strip()

    if not code:
        return jsonify({"error": "No code provided"}), 400

    try:
        prompt = f"{SYSTEM_PROMPT}\n\nCode to review:\n```\n{code}\n```"

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        raw = response.text.strip()

        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
            raw = raw.rsplit("```", 1)[0]

        import json
        result = json.loads(raw)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)