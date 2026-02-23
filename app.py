import os
import json
import threading
from datetime import datetime, timedelta
from flask import (
    Flask, render_template, request, redirect,
    flash, make_response
)

app = Flask(__name__)
app.secret_key = "tabcensus-local-2025"

VOTES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "votes.json")
RESET_TOKEN = os.environ.get("RESET_TOKEN", "secret123")
_lock = threading.Lock()

# How long before the same browser can vote again (1 day)
VOTE_COOLDOWN_HOURS = 24

QUESTION = "How many browser tabs do you have open right now?"
OPTIONS = {
    "a": "1–5 tabs (I'm basically a monk)",
    "b": "6–20 tabs (Totally reasonable)",
    "c": "21–60 tabs (It's called multitasking)",
    "d": "60+ tabs (RAM is just a number)",
}


# ── storage ───────────────────────────────────────────────────────────────────

def read_votes():
    try:
        with open(VOTES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for k in OPTIONS:
            data.setdefault(k, 0)
        return data
    except Exception:
        return {k: 0 for k in OPTIONS}


def write_votes(votes):
    with open(VOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(votes, f, indent=2)


def cast_vote(choice):
    with _lock:
        v = read_votes()
        v[choice] = v.get(choice, 0) + 1
        write_votes(v)


def reset_votes():
    with _lock:
        write_votes({k: 0 for k in OPTIONS})


def get_stats():
    v = read_votes()
    total = sum(v.values())
    rows = []
    for k, label in OPTIONS.items():
        count = v.get(k, 0)
        pct = round(count / total * 100, 1) if total else 0
        rows.append({"key": k, "label": label, "count": count, "pct": pct})
    return rows, total


# ── cookie helpers ────────────────────────────────────────────────────────────

def has_voted(req):
    """Return the option they voted for, or None."""
    return req.cookies.get("voted_choice")


def set_vote_cookie(response, choice):
    """Set a cookie that expires after VOTE_COOLDOWN_HOURS hours."""
    expires = datetime.utcnow() + timedelta(hours=VOTE_COOLDOWN_HOURS)
    response.set_cookie(
        "voted_choice",
        value=choice,
        expires=expires,
        httponly=True,
        samesite="Lax",
    )
    return response


def clear_vote_cookie(response):
    response.delete_cookie("voted_choice")
    return response


# ── routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    previous = has_voted(request)
    return render_template(
        "index.html",
        question=QUESTION,
        options=OPTIONS,
        previous=previous,          # pass their previous choice so we can show it
    )


@app.route("/vote", methods=["POST"])
def vote():
    # Already voted?
    if has_voted(request):
        flash("You already voted! Come back tomorrow to vote again.", "error")
        return redirect("/results")

    choice = request.form.get("choice")

    # Invalid option
    if choice not in OPTIONS:
        flash("Please select a valid option.", "error")
        return redirect("/")

    cast_vote(choice)

    # Redirect to results and set cookie
    response = make_response(redirect("/results"))
    set_vote_cookie(response, choice)
    flash(f"Vote cast for: {OPTIONS[choice]}", "success")
    return response


@app.route("/results")
def results():
    rows, total = get_stats()
    previous = has_voted(request)
    return render_template(
        "results.html",
        question=QUESTION,
        rows=rows,
        total=total,
        previous=previous,
    )


@app.route("/reset", methods=["POST"])
def reset():
    token = request.form.get("token", "").strip()

    # Empty token
    if not token:
        flash("Please enter the reset token.", "error")
        return redirect("/results")

    # Wrong token — add a small delay to slow down brute force
    if token != RESET_TOKEN:
        import time; time.sleep(1)
        flash("Wrong token. Nothing was reset.", "error")
        return redirect("/results")

    # Correct token
    reset_votes()

    # Also clear the admin's own vote cookie so they can vote again
    response = make_response(redirect("/results"))
    clear_vote_cookie(response)
    flash("All votes have been reset.", "success")
    return response


@app.route("/about")
def about():
    return render_template("about.html")


# ── run ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not os.path.exists(VOTES_FILE):
        write_votes({k: 0 for k in OPTIONS})
    print("\n" + "=" * 45)
    print("  TabCensus running!")
    print("  Open: http://localhost:5000")
    print("  Stop: Ctrl+C")
    print("=" * 45 + "\n")
    app.run(debug=True, host="127.0.0.1", port=5000)
