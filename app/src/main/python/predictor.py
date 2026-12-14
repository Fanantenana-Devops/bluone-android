from dataclasses import dataclass
from datetime import date, timedelta
from statistics import mean, pstdev


@dataclass(frozen=True)
class DailyUsage:
    day: date
    mobile_bytes: int
    wifi_bytes: int


@dataclass(frozen=True)
class Prediction:
    avg_daily_mobile: int
    trend_factor: float
    projected_monthly: int
    suggested_budget: int
    confidence: str
    narrative: str


class Predictor:
    """
    Prediction simple et explicable.
        - Moyenne ponderee (7 derniers jours, recent = plus lourd)
        - Facteur de tendance (compare 2e moitie vs 1e moitie)
        - Marge de securite 15%
    """

    WEIGHTS = (1.0, 1.0, 1.5, 1.5, 2.0, 2.0, 3.0)
    SAFETY_MARGIN = 1.15

    def __init__(self, history: list[DailyUsage]):
        self.history = sorted(history, key=lambda d: d.day)

    def predict(self) -> Prediction:
        window = self._last_n_days(7)

        # Compte les jours avec de vraies donnees
        real_days = sum(1 for d in window if d.mobile_bytes > 0 or d.wifi_bytes > 0)
        if real_days < 3:
            return self._empty()

        values = [d.mobile_bytes for d in window]
        weights = self.WEIGHTS[-len(window):]
        avg = self._weighted_mean(values, weights)
        trend = self._trend_factor(window)

        projected = int(avg * trend * 30)
        budget = int(projected * self.SAFETY_MARGIN)
        conf = self._confidence(values)       # corrige: self.confidence -> self._confidence

        return Prediction(
            avg_daily_mobile=int(avg),
            trend_factor=round(trend, 3),
            projected_monthly=projected,
            suggested_budget=budget,
            confidence=conf,
            narrative=self._narrative(avg, trend, projected, budget, conf),
        )

    def _last_n_days(self, n: int) -> list[DailyUsage]:
        by_day = {d.day: d for d in self.history}
        today = date.today()
        cutoff = today - timedelta(days=n - 1)
        return [
            by_day.get(
                cutoff + timedelta(days=i),
                DailyUsage(cutoff + timedelta(days=i), 0, 0),
            )
            for i in range(n)
        ]

    @staticmethod
    def _weighted_mean(values: list[int], weights: list[float]) -> float:
        return sum(v * w for v, w in zip(values, weights)) / sum(weights)

    @staticmethod
    def _trend_factor(window: list[DailyUsage]) -> float:
        half = len(window) // 2
        old = mean(d.mobile_bytes for d in window[:half]) or 1
        recent = mean(d.mobile_bytes for d in window[half:]) or 1
        return max(0.7, min(1.6, recent / old))

    @staticmethod
    def _confidence(values: list[int]) -> str:
        if not values:
            return "low"
        cv = pstdev(values) / (mean(values) or 1)
        return "high" if cv < 0.3 else "medium" if cv < 0.7 else "low"

    @staticmethod
    def _narrative(avg, trend, projected, budget, conf) -> str:
        gb = lambda b: f"{b / 1e9:.2f} Go"
        trend_txt = (
            "en hausse" if trend > 1.15
            else "en baisse" if trend < 0.9
            else "stable"
        )
        conf_txt = {"high": "fiable", "medium": "raisonnable", "low": "prudente"}[conf]
        return (
            f"Conso mobile quotidienne {trend_txt} "
            f"({gb(avg)}/jour). "                    # corrige: gb(avg)/jour -> gb(avg)
            f"Projection mensuelle : {gb(projected)}. "
            f"Budget conseille : {gb(budget)}. "
            f"Fiabilite : {conf_txt}."
        )

    @staticmethod
    def _empty() -> Prediction:
        return Prediction(0, 1.0, 0, 0, "low", "Pas assez de donnees pour predire.")