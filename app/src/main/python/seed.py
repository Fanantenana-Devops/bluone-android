import random
from datetime import date, timedelta
from database import init_db, get_db


def seed():
    init_db()
    with get_db() as db:
        db.execute(
            """INSERT OR IGNORE INTO users (id, email, password_hash)
               VALUES (1, 'demo@bluone.mg', 'x')"""
        )

        today = date.today()
        for i in range(30):
            d = today - timedelta(days=i)
            base = 80_000_000 + (40_000_000 if i < 7 else 0)
            db.execute(
                """INSERT OR REPLACE INTO usage_daily
                   (user_id, date, mobile_bytes, wifi_bytes)
                   VALUES (1, ?, ?, ?)""",
                (
                    d.isoformat(),
                    int(base * random.uniform(0.7, 1.3)),
                    int(300_000_000 * random.uniform(0.5, 1.5)),
                ),
            )
    print("(/..) 30 jours de donnees inseres.")


if __name__ == "__main__":                  
    seed()