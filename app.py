from flask import Flask, render_template, request, redirect, url_for
import pymysql
import os

app = Flask(__name__)


def get_connection():
    return pymysql.connect(
        host=os.environ.get("DB_HOST"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
        database=os.environ.get("DB_NAME"),
        port=3306,
        cursorclass=pymysql.cursors.DictCursor
    )


events = [
    {
        "id": 1,
        "title": "Friday Movie Night",
        "movie": "Interstellar",
        "date": "2026-07-05",
        "location": "Sydney Community Hall",
        "description": "Join us for a casual movie night and discussion."
    },
    {
        "id": 2,
        "title": "Classic Film Meetup",
        "movie": "Before Sunrise",
        "date": "2026-07-12",
        "location": "Local Cinema Room",
        "description": "Watch a classic film together with fellow members."
    }
]


@app.route("/")
def index():
    return render_template("index.html", events=events)


@app.route("/register", methods=["POST"])
def register():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO registrations (event_id, name, email)
        VALUES (%s, %s, %s)
        """,
        (
            request.form.get("event_id"),
            request.form.get("name"),
            request.form.get("email")
        )
    )

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("index"))


@app.route("/reviews", methods=["GET", "POST"])
def review():

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        cursor.execute(
            """
            INSERT INTO reviews (name, comment)
            VALUES (%s, %s)
            """,
            (
                request.form.get("name"),
                request.form.get("comment")
            )
        )

        conn.commit()

        cursor.close()
        conn.close()

        return redirect(url_for("review"))

    cursor.execute(
        """
        SELECT *
        FROM reviews
        ORDER BY created_at DESC
        """
    )

    reviews = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("reviews.html", reviews=reviews)


@app.route("/health")
def health():
    return "OK", 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
