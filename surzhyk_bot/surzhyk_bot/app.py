from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from corrector import SurzhykCorrector
from db_manager import DBManager

app = Flask(__name__)
CORS(app)

db = DBManager("surzhyk.db")
corrector = SurzhykCorrector(db)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/correct", methods=["POST"])
def api_correct():
    data = request.get_json()
    text = (data.get("text") or "").strip()
    mode = data.get("mode", "correct")

    if not text:
        return jsonify({"error": "Порожній текст"}), 400

    result = corrector.correct(text)
    db.save_stats(1, result["replacements"])   # user_id=1 для веб-версії

    return jsonify({
        "original":     result["original"],
        "corrected":    result["corrected"],
        "replacements": result["replacements"],
        "mode":         mode,
    })


@app.route("/api/stats", methods=["GET"])
def api_stats():
    data = db.get_user_stats(1)
    return jsonify(data)


if __name__ == "__main__":
    print(" Сервер запущено: http://127.0.0.1:5000")
    app.run(debug=True)
