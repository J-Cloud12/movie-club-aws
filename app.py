from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

events = [
    {"id": 1, "title": "Friday Movie Night", "movie": "Interstellar", "date": "2026-07-05", "location": "Sydney Community Hall"},
    {"id": 2, "title": "Classic Film Meetup", "movie": "Before Sunrise", "date": "2026-07-12", "location": "Local Cinema Room"}
]

reviews = []
registrations = []

@app.route("/")
def index():
    return render_template("index.html", events=events)

@app.route("/register", methods=["POST"])
def register():
    registrations.append({
        "event_id": request.form.get("event_id"),
        "name": request.form.get("name"),
        "email": request.form.get("email")
    })
    return redirect(url_for("index"))

@app.route("/reviews", methods=["GET", "POST"])
def review():
    if request.method == "POST":
        reviews.append({
            "name": request.form.get("name"),
            "comment": request.form.get("comment")
        })
        return redirect(url_for("review"))
    return render_template("reviews.html", reviews=reviews)

@app.route("/health")
def health():
    return "OK", 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
