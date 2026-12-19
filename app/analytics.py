"""Explainable smoothing and safety-stock calculations; no fabricated data."""
import math
import statistics
from datetime import date,timedelta

def forecast(history, lead_days, on_hand, incoming, as_of, alpha=0.35):
    # Missing days are unknown rather than silently interpreted as zero.
    by_day = {date.fromisoformat(r["day"]):r["qty"] for r in history}
    expected = [as_of-timedelta(days=i) for i in range(28,0,-1)]
    values = [by_day[d] for d in expected if d in by_day]
    if len(values)<7:
        return {"status":"insufficient_history","observations":len(values),"forecast_daily":None,"reorder_point":None,"recommended_qty":None}
    level=values[0]
    for v in values[1:]: level=alpha*v+(1-alpha)*level
    safety=1.65*statistics.stdev(values)*math.sqrt(lead_days)
    reorder=math.ceil(level*lead_days+safety)
    target=math.ceil(level*(lead_days+7)+safety)
    position=on_hand+incoming
    return {"status":"low_stock" if position<reorder else "healthy","observations":len(values),
            "forecast_daily":round(level,2),"safety_stock":math.ceil(safety),"reorder_point":reorder,
            "recommended_qty":max(0,target-position) if position<reorder else 0}
