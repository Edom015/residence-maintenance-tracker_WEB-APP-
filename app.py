import os
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from db import get_connection

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")


def query(sql, params=(), one=False):
    """Run a SELECT and return the rows (or a single row)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, params)
    result = cur.fetchone() if one else cur.fetchall()
    cur.close()
    conn.close()
    return result


def get_residences():
    return query("SELECT residence_id, name FROM residences ORDER BY name;")


def get_user(username):
    return query(
        """
        SELECT user_id, password_hash, full_name, role, residence_id
        FROM users WHERE LOWER(username) = LOWER(%s)
        """,
        (username,),
        one=True,
    )


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if session.get("role") != role:
                return redirect(url_for("home"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


def get_own_room(room_id):
    """Return the room only if it belongs to the logged-in house parent's residence."""
    return query(
        "SELECT room_id, room_number FROM rooms WHERE room_id = %s AND residence_id = %s",
        (room_id, session["residence_id"]),
        one=True,
    )


@app.route("/")
def index():
    return redirect(url_for("home" if "user_id" in session else "login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    residences = get_residences()
    error = None

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        residence_choice = request.form.get("residence", "")

        user = get_user(username)
        if user is None or not check_password_hash(user[1], password):
            error = "Wrong username or password."
        elif user[3] == "maintenance" and residence_choice != "maintenance":
            error = "Select Maintenance Team for this account."
        elif user[3] == "house_parent" and str(user[4]) != residence_choice:
            error = "That residence does not match this account."
        else:
            session.clear()
            session["user_id"] = user[0]
            session["full_name"] = user[2]
            session["role"] = user[3]
            session["residence_id"] = user[4]
            session["residence_name"] = next(
                (r[1] for r in residences if r[0] == user[4]), None
            )
            return redirect(url_for("home"))

    return render_template("login.html", residences=residences, error=error)


@app.route("/home")
@login_required
def home():
    return render_template("home.html")


# ---------- Report a new issue (house parent) ----------

@app.route("/report")
@login_required
@role_required("house_parent")
def report():
    rooms = query(
        """
        SELECT room_id, room_number, floor FROM rooms
        WHERE residence_id = %s ORDER BY room_number
        """,
        (session["residence_id"],),
    )
    floors = {}
    for room_id, room_number, floor in rooms:
        floors.setdefault(floor, []).append((room_id, room_number))
    return render_template("report_rooms.html", floors=floors)


@app.route("/report/<int:room_id>")
@login_required
@role_required("house_parent")
def report_items(room_id):
    room = get_own_room(room_id)
    if room is None:
        return redirect(url_for("report"))
    items = query("SELECT item_id, item_name FROM items ORDER BY item_id;")
    return render_template(
        "report_items.html", room_id=room[0], room_number=room[1], items=items
    )


@app.route("/report/<int:room_id>/<int:item_id>", methods=["GET", "POST"])
@login_required
@role_required("house_parent")
def report_form(room_id, item_id):
    room = get_own_room(room_id)
    item = query(
        "SELECT item_id, item_name FROM items WHERE item_id = %s", (item_id,), one=True
    )
    if room is None or item is None:
        return redirect(url_for("report"))

    error = None
    if request.method == "POST":
        description = request.form.get("description", "").strip()[:500]
        if not description:
            error = "Please describe the problem."
        else:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO issues (room_id, item_id, reported_by, description)
                VALUES (%s, %s, %s, %s) RETURNING issue_id
                """,
                (room_id, item_id, session["user_id"], description),
            )
            issue_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            return redirect(url_for("report_done", issue_id=issue_id))

    return render_template(
        "report_form.html",
        room_id=room[0],
        room_number=room[1],
        item_name=item[1],
        error=error,
    )


@app.route("/report/done/<int:issue_id>")
@login_required
@role_required("house_parent")
def report_done(issue_id):
    issue = query(
        """
        SELECT i.issue_id, rm.room_number, it.item_name, i.description,
               i.status, i.created_at
        FROM issues i
        JOIN rooms rm ON rm.room_id = i.room_id
        JOIN items it ON it.item_id = i.item_id
        WHERE i.issue_id = %s AND i.reported_by = %s
        """,
        (issue_id, session["user_id"]),
        one=True,
    )
    if issue is None:
        return redirect(url_for("home"))
    return render_template("report_done.html", issue=issue)


# ---------- Still placeholders ----------

@app.route("/updates")
@login_required
@role_required("house_parent")
def updates():
    return render_template("placeholder.html", title="Check updates on reported issues")


@app.route("/inbox")
@login_required
@role_required("maintenance")
def inbox():
    return render_template("placeholder.html", title="Incoming issues")


@app.route("/history")
@login_required
def history():
    return render_template("placeholder.html", title="History")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)