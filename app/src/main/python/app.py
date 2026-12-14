import random
from datetime import date
from pathlib import Path
from flask import Flask, render_template, jsonify
from database import init_db, get_db
from predictor import Predictor, DailyUsage

BASE_DIR = Path(__file__).parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)


@app.get('/')
def dashboard():
    return render_template("dashboard.html")


@app.get('/api/stats')
def stats():
    with get_db() as db:
        rows = db.execute(
            """SELECT date, mobile_bytes, wifi_bytes
               FROM usage_daily
               WHERE user_id = 1 AND date >= date('now','-30 days')
               ORDER BY date"""
        ).fetchall()

    today = date.today().isoformat()
    today_row = next((r for r in rows if r["date"] == today), None)

    return jsonify({
        "today": {
            "mobile": today_row["mobile_bytes"] if today_row else 0,
            "wifi":   today_row["wifi_bytes"]   if today_row else 0,
        },
        "history": [{k: r[k] for k in r.keys()} for r in rows],
        "instant_down_bps": _mock_rate("down"),
        "instant_up_bps":   _mock_rate("up"),
    })


@app.get('/api/predict')
def predict():
    with get_db() as db:
        rows = db.execute(
            """SELECT date, mobile_bytes, wifi_bytes
               FROM usage_daily
               WHERE user_id = 1
               ORDER BY date DESC LIMIT 30"""
        ).fetchall()

    history = [
        DailyUsage(date.fromisoformat(r["date"]), r["mobile_bytes"], r["wifi_bytes"])
        for r in rows
    ]
    p = Predictor(history).predict()

    return jsonify({
        "avg_daily_mobile_bytes":  p.avg_daily_mobile,
        "trend_factor":            p.trend_factor,
        "projected_monthly_bytes": p.projected_monthly,
        "suggested_budget_bytes":  p.suggested_budget,
        "confidence":              p.confidence,
        "narrative":               p.narrative,
    })


def _mock_rate(direction: str) -> int:
    base = random.randint(50_000, 800_000)
    return base if direction == "down" else int(base * 0.2)


def run_local_server(port: int = 5000):
    """Appelé depuis MainActivity.java (Chaquopy)."""
    import threading
    from werkzeug.serving import make_server

    init_db()
    _seed_if_empty()

    server = make_server('127.0.0.1', port, app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def _seed_if_empty():
    with get_db() as db:
        n = db.execute("SELECT COUNT(*) FROM usage_daily").fetchone()[0]
    if n == 0:
        from seed import seed
        seed()


if __name__ == "__main__":
    # Lancement desktop (developpement)
    
    init_db()
        try:
            from seed import seed
            with get_db() as db:
                n = db.execute("SELECT COUNT(*) FROM usage_daily").fetchone()[0]
            if n == 0:
                seed()
        except Exception as e:
            print("Seed skipped:", e)

    #_seed_if_empty()
    app.run(debug=False, port=5000)