from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from groq import Groq
import os

app = Flask(__name__)

# -------------------------
# DATABASE CONFIG
# -------------------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chat.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------------
# DATABASE MODEL
# -------------------------
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(10))  # user or bot
    content = db.Column(db.Text)

# -------------------------
# CREATE DATABASE
# -------------------------
with app.app_context():
    db.create_all()

# -------------------------
# GROQ CLIENT
# -------------------------
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

@app.route("/")
def home():
    return render_template("myfirstbot.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json["message"]

    # Save user message
    user_msg = Message(role="user", content=user_message)
    db.session.add(user_msg)
    db.session.commit()

    try:
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are an intelligent planning assistant."},
                {"role": "user", "content": user_message}
            ],
            model="llama-3.1-8b-instant",
            temperature=0.7
        )

        reply = response.choices[0].message.content

    except Exception as e:
        reply = "AI Error: " + str(e)

    # Save bot response
    bot_msg = Message(role="bot", content=reply)
    db.session.add(bot_msg)
    db.session.commit()

    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True)