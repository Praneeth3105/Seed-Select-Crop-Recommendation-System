"""SeedSelect: real mandi prices, cached observations, and experimental trends."""
import os
import re
import threading
import time
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd
import requests

from services import STORAGE, analytics, normalise_crop, records

ENDPOINT = "https://api.data.gov.in/resource/"
DEFAULT_RESOURCE = "9ef84268-d588-465a-a308-a864a43d0070"
HISTORY = STORAGE / "government_mandi_v2.csv"
LOCK = threading.RLock()
# Alternatives are tried separately, not pooled: e.g. Paddy is not milled rice.
COMMODITIES = {
    "rice": ["Rice", "Paddy(Dhan)(Common)", "Paddy(Dhan)(Basmati)"],
    "maize": ["Maize"],
    "wheat": ["Wheat"],
    "cotton": ["Cotton"],
    "chickpea": ["Bengal Gram(Gram)(Whole)"],
    "mungbean": ["Green Gram (Moong)(Whole)"],
    "blackgram": ["Black Gram (Urd Beans)(Whole)"],
    "pigeonpeas": ["Arhar (Tur/Red Gram)(Whole)"],
    "lentil": ["Lentil (Masur)(Whole)"],
    "kidneybeans": ["Rajma"],
    "banana": ["Banana"],
    "potato": ["Potato"],
    "tomato": ["Tomato"],
    "groundnut": ["Groundnut"],
    "onion": ["Onion"],
    "coconut": ["Coconut"],
    "sugarcane": ["Sugarcane"],
    "orange": ["Orange"],
    "apple": ["Apple"],
    "mango": ["Mango"],
    "grapes": ["Grapes"],
    "watermelon": ["Water Melon"],
    "muskmelon": ["Musk Melon"],
    "pomegranate": ["Pomegranate"],
    "papaya": ["Papaya"],
    "coffee": ["Coffee"],
}
KEY_COLS = ["state", "district", "market", "crop", "variety", "grade", "date"]
PRICE_COL = "modal_price_inr_per_quintal"


def norm(value):
    return str(value or "").strip().casefold()


def crop_names(crop):
    crop = str(crop or "").strip()
    return COMMODITIES.get(normalise_crop(crop), [crop.title()]) if crop else []


def blank(status, note):
    return {"status": status, "note": note, "rows": [], "series": [],
            "prediction": None, "prediction_note": ""}


def settings():
    key = os.getenv("DATA_GOV_IN_API_KEY", "").strip()
    resource = os.getenv("MARKET_RESOURCE_ID", DEFAULT_RESOURCE).strip()
    if not key:
        return None, None, "API key missing. Set DATA_GOV_IN_API_KEY in .env and restart Flask."
    if not re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", resource):
        return None, None, "MARKET_RESOURCE_ID must be a dataset UUID, not your API key."
    return key, resource, None


def api_error(exc):
    # Do not return or log the exception URL, as it contains the API key.
    if isinstance(exc, requests.HTTPError):
        code = exc.response.status_code if exc.response is not None else None
        tips = {
            400: "Check API resource, filters and request limit.",
            401: "Check the personal API key.",
            403: "Check the API key, permissions or daily request quota.",
            404: "Check the resource ID using the government dataset's API page.",
            429: "Government rate limit reached. Try again later.",
        }
        return f"Government API HTTP {code}. " + tips.get(code, "The service may be temporarily unavailable.")
    if isinstance(exc, requests.Timeout):
        return "Government API timed out. Check your internet connection or try later."
    if isinstance(exc, requests.ConnectionError):
        return "Could not reach api.data.gov.in. Check internet, TLS and firewall settings."
    return "Government API did not return a valid records response. Verify the dataset and API key."


def get_page(key, resource, state="", district="", commodity="", offset=0, limit=10):
    params = {"api-key": key, "format": "json", "limit": limit, "offset": offset}
    for name, value in (("state", state), ("district", district), ("commodity", commodity)):
        if value:
            params[f"filters[{name}]"] = value
    # response = requests.get(ENDPOINT + resource, params=params, timeout=(5, 10))
    response = requests.get(
    ENDPOINT + resource,
    params=params,
    timeout=(15, 60)
)
    response.raise_for_status()
    body = response.json()
    if not isinstance(body, dict) or not isinstance(body.get("records"), list):
        raise ValueError("Unexpected API response")
    return body


def fetch_commodity(key, resource, state, district, commodity):
    # Small pages are compatible with the public sample's 10-record limit.
    # A bounded request keeps a slow or very large upstream response manageable.
    try:
        limit = max(1, min(100, int(os.getenv("MARKET_PAGE_SIZE", "10"))))
    except ValueError:
        limit = 10
    raw, offset, seen = [], 0, set()
    complete = False
    deadline = time.monotonic() + 24
    for _ in range(8):
        if time.monotonic() > deadline:
            break
        try:
            body = get_page(key, resource, state, district, commodity, offset, limit)
        except (requests.RequestException, ValueError):
            if raw:
                break
            raise
        page = body["records"]
        if not page:
            complete = True
            break
        identity = repr(page)
        if identity in seen:
            break
        seen.add(identity)
        raw.extend(page)
        offset += len(page)
        try:
            total = int(body.get("total", 0) or 0)
        except (ValueError, TypeError):
            total = 0
        if total > 0 and offset >= total:
            complete = True
            break
        if total <= 0 and len(page) < limit:
            complete = True
            break
    return raw, complete


def price_number(value):
    try:
        n = float(str(value).replace(",", "").strip())
        return n if np.isfinite(n) and n > 0 else None
    except (ValueError, TypeError):
        return None


def arrival(value):
    # The API uses day-month-year; preserve ISO strings without day/month swapping.
    s = str(value or "").strip()
    for pattern in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            d = datetime.strptime(s, pattern).date()
            if d <= date.today():
                return d.isoformat()
        except ValueError:
            continue
    return None


def parse_rows(raw, state, district, commodity):
    out = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        r = {norm(k): v for k, v in item.items()}
        if norm(r.get("state")) != norm(state):
            continue
        if district and norm(r.get("district")) != norm(district):
            continue
        if norm(r.get("commodity")) != norm(commodity):
            continue
        dt, price = arrival(r.get("arrival_date")), price_number(r.get("modal_price"))
        if not dt or price is None or not norm(r.get("market")):
            continue
        out.append({
            "state": str(r.get("state") or "").strip(),
            "district": str(r.get("district") or "").strip(),
            "market": str(r.get("market") or "").strip(),
            "crop": str(r.get("commodity") or "").strip(),
            "variety": str(r.get("variety") or "").strip(),
            "grade": str(r.get("grade") or "").strip(),
            "date": dt,
            "min_price_inr_per_quintal": price_number(r.get("min_price")),
            "max_price_inr_per_quintal": price_number(r.get("max_price")),
            PRICE_COL: price,
            "source": "Government of India AGMARKNET via data.gov.in",
        })
    return tidy(pd.DataFrame(out))


def tidy(f):
    if f.empty:
        return f
    f = f.copy()
    for c in KEY_COLS:
        f[c] = f[c].fillna("").astype(str).str.strip()
    f[PRICE_COL] = pd.to_numeric(f[PRICE_COL], errors="coerce")
    f = f[f[PRICE_COL].notna() & (f[PRICE_COL] > 0) & np.isfinite(f[PRICE_COL])]
    # Price revisions replace the previous value for the same dated observation.
    f = f.loc[~f[KEY_COLS].apply(lambda col: col.str.casefold()).duplicated(keep="last")]
    return f.sort_values("date", ascending=False)


def read_history():
    if not HISTORY.exists():
        return pd.DataFrame()
    return tidy(pd.read_csv(HISTORY, keep_default_na=False))


def save_history(f):
    with LOCK:
        HISTORY.parent.mkdir(parents=True, exist_ok=True)
        merged = tidy(pd.concat([read_history(), f], ignore_index=True))
        tmp = HISTORY.with_suffix(".tmp")
        merged.head(100000).to_csv(tmp, index=False)
        tmp.replace(HISTORY)


def history_for(state, district, commodity):
    with LOCK:
        f = read_history()
    if f.empty:
        return f
    mask = f.state.map(norm).eq(norm(state)) & f.crop.map(norm).eq(norm(commodity))
    if district:
        mask &= f.district.map(norm).eq(norm(district))
    return f.loc[mask].copy()


def forecast(series, kind):
    # Simple baseline extrapolation, not a validated ML or field-level prediction.
    if not series:
        return None, "No historical observations for a forecast."
    f = pd.DataFrame(series).dropna(subset=["period", "value"])
    if kind == "market":
        d = pd.to_datetime(f.period, format="%Y-%m-%d", errors="coerce")
        f = f.assign(day=d).dropna(subset=["day"]).sort_values("day")
        if f.empty:
            return None, "No valid dated price observations."
        last = f.day.max()
        f = f[f.day >= last - timedelta(days=90)]
        if f.day.nunique() < 14 or (f.day.max() - f.day.min()).days < 28:
            return None, "Price forecast requires at least 14 distinct dates spanning 28 days. Save more live observations or import historical prices."
        if (pd.Timestamp(date.today()) - last).days > 14:
            return None, "Latest historical price is too old for a current short-term estimate."
        x = (f.day - f.day.min()).dt.days.to_numpy(dtype=float)
        y = pd.to_numeric(f.value).to_numpy(dtype=float)
        slope, intercept = np.polyfit(x, y, 1)
        target = last + timedelta(days=7)
        estimate = float(slope * (target - f.day.min()).days + intercept)
        if not np.isfinite(estimate) or estimate <= 0:
            return None, "Price trend produced an invalid estimate."
        return {"date": target.strftime("%Y-%m-%d"),
                "estimated_modal_price_inr_per_quintal": round(estimate, 2),
                "warning": "Experimental regional trend only; changing market/variety mix can affect values. Not a validated prediction."}, ""
    if kind == "production":
        f = f.assign(year=pd.to_numeric(f.period, errors="coerce")).dropna(subset=["year"]).sort_values("year")
        if f.year.nunique() < 4:
            return None, "Yield forecast requires at least four observed years."
        x = f.year.to_numpy(dtype=float)
        y = pd.to_numeric(f.value).to_numpy(dtype=float)
        a, b = np.polyfit(x - x.min(), y, 1)
        target = int(x.max()) + 1
        estimate = float(a * (target - x.min()) + b)
        if not np.isfinite(estimate) or estimate <= 0:
            return None, "Yield trend produced an invalid estimate."
        return {"year": target, "estimated_yield_tonnes_per_ha": round(estimate, 3),
                "warning": "Experimental next-recorded-year regional trend, not a validated field-level yield prediction."}, ""
    return None, ""


def price_result(f, history, status, note):
    series = []
    if not history.empty:
        daily = history.groupby("date", as_index=False)[PRICE_COL].median()
        daily = daily.sort_values("date").rename(columns={"date": "period", PRICE_COL: "value"})
        series = records(daily.tail(90))
    prediction, reason = forecast(series, "market")
    return {"status": status, "note": note, "rows": records(f.head(100)),
            "series": series[-36:], "prediction": prediction, "prediction_note": reason}


def live_market(state, crop, district=""):
    names = crop_names(crop)
    if not names:
        return blank("no_records", "Select a crop.")
    key, resource, error = settings()
    status = "not_configured" if error else "no_records"
    note = error or "No matching government records for the selected state, district and commodity."
    if not error:
        try:
            for commodity in names:
                raw, complete = fetch_commodity(key, resource, state, district, commodity)
                f = parse_rows(raw, state, district, commodity)
                if f.empty:
                    continue
                try:
                    save_history(f)
                    hist = history_for(state, district, commodity)
                except (OSError, ValueError):
                    hist = f
                note = (f"Government response: {len(f)} distinct {commodity} observations. "
                        "Dates are recorded arrival dates; they may not be today. "
                        "Prices are INR/quintal; chart uses saved observations for this commodity only.")
                if commodity != names[0]:
                    note += " Alternative commodity returned: " + commodity + ". Its prices are NOT combined with " + names[0] + "."
                if not complete:
                    note += " Bounded page retrieval; results may be incomplete."
                return price_result(f, hist, "live", note)
        except (requests.RequestException, ValueError) as exc:
            status, note = "unavailable", api_error(exc)
    # If the live API is down, return real saved observations, clearly labelled.
    for commodity in names:
        try:
            hist = history_for(state, district, commodity)
        except (OSError, ValueError):
            continue
        if not hist.empty:
            return price_result(hist, hist, "cached", note + f" Showing previously fetched {commodity} records, not a live response.")
    return blank(status, note + " Try leaving district blank, or import an actual official price CSV.")


def real_analytics(kind, state, crop, district="", demo=False):
    # Market & Yield is real-data only. Never return a synthetic fallback.
    if kind not in ("market", "production", "demand"):
        raise ValueError("Choose a valid analysis.")
    if kind == "market":
        # Imported history is useful for forecasts; live button always attempts the API.
        imported = analytics(kind, state, crop, demo=False, district=district)
        if imported["series"]:
            # Never combine paddy and milled rice in a price forecast.
            p, why = forecast(imported["series"], "market")
            imported.update(prediction=p, prediction_note=why)
            return imported
        return live_market(state, crop, district)
    result = analytics(kind, state, crop, demo=False, district=district)
    prediction, reason = forecast(result["series"], kind)
    result.update(prediction=prediction, prediction_note=reason)
    return result


if __name__ == "__main__":
    # Run: python agri_live.py — diagnose connectivity without printing the API key.
    from dotenv import load_dotenv
    from pathlib import Path
    load_dotenv(Path(__file__).resolve().parent / ".env")
    key, resource, error = settings()
    if error:
        print(error)
        raise SystemExit(1)
    print("API key configured: yes")
    print("Resource:", resource)
    try:
        body = get_page(key, resource, limit=10)
        print("HTTP status: 200")
        print("Records returned:", len(body["records"]))
        for row in body["records"][:3]:
            print({k: row.get(k) for k in
                   ("state", "district", "market", "commodity", "arrival_date", "modal_price")})
        if not body["records"]:
            print("API replied successfully but returned no records.")
    except (requests.RequestException, ValueError) as exc:
        print(api_error(exc))
        raise SystemExit(1)
