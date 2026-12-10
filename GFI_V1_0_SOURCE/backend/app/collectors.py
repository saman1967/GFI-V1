"""Public data collectors for GFI V1.1.

These connectors store observed reports and forecast-provider output as sourced
records. They do not create GFI predictions or official emergency warnings.
"""
import asyncio
from datetime import datetime, timezone

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models

USGS_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson"
GDELT_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

# Serialize scheduled and manual collection runs in this API process.
_COLLECTION_LOCK = asyncio.Lock()

SRI_LANKA_CITIES = [
    {"name": "Colombo", "lat": 6.9271, "lon": 79.8612},
    {"name": "Galle", "lat": 6.0535, "lon": 80.2210},
    {"name": "Kandy", "lat": 7.2906, "lon": 80.6337},
    {"name": "Jaffna", "lat": 9.6615, "lon": 80.0255},
]

def _source(db: Session, name: str, category: str, url: str):
    row = db.scalar(select(models.Source).where(models.Source.name == name))
    if row is None:
        row = models.Source(name=name, category=category, base_url=url,
                            enabled=True, reliability_weight=0.8)
        db.add(row)
        db.flush()
    return row

def _save_event(db: Session, *, source_name: str, source_category: str,
                base_url: str, title: str, summary: str, category: str,
                country_code: str | None, region: str | None, source_url: str,
                published_at, raw_metadata: dict) -> bool:
    source = _source(db, source_name, source_category, base_url)
    existing = db.scalar(select(models.Event).where(models.Event.source_url == source_url))
    if existing:
        return False
    db.add(models.Event(
        title=title[:500], summary=summary, category=category,
        country_code=country_code, region=region, source_url=source_url,
        published_at=published_at, verification_status="source_reported",
        raw_metadata={**raw_metadata, "source_name": source.name,
                      "source_reliability_weight": source.reliability_weight},
    ))
    return True

def _log_run(db: Session, name: str, status: str, count: int, error: str | None = None):
    db.add(models.SourceRun(source_name=name, status=status,
                            records_ingested=count, error_message=error))
    db.commit()

async def _collect_usgs(db: Session, client: httpx.AsyncClient):
    name = "USGS Earthquake GeoJSON"
    try:
        response = await client.get(USGS_URL)
        response.raise_for_status()
        payload = response.json()
        added = 0
        for feature in payload.get("features", []):
            props = feature.get("properties") or {}
            coords = (feature.get("geometry") or {}).get("coordinates") or []
            event_id = feature.get("id") or str(props.get("time"))
            place = props.get("place") or "Location not supplied"
            magnitude = props.get("mag")
            url = props.get("url") or f"https://earthquake.usgs.gov/earthquakes/eventpage/{event_id}"
            ts = props.get("time")
            published = datetime.fromtimestamp(ts / 1000, tz=timezone.utc) if ts else None
            summary = (f"USGS reported an earthquake at {place}. Magnitude: {magnitude}; "
                       f"depth: {coords[2] if len(coords) > 2 else 'unknown'} km. "
                       "This is an observed report, not a prediction.")
            added += int(_save_event(
                db, source_name=name, source_category="seismic", base_url=USGS_URL,
                title=f"Earthquake M{magnitude if magnitude is not None else 'unknown'} – {place}",
                summary=summary, category="earthquake", country_code=None, region=place,
                source_url=url, published_at=published,
                raw_metadata={"provider": "USGS", "event_id": event_id, "magnitude": magnitude,
                              "coordinates": coords, "tsunami_flag": props.get("tsunami"),
                              "alert": props.get("alert")},
            ))
        _log_run(db, name, "success", added)
        return {"source": name, "status": "success", "new_records": added}
    except Exception as exc:
        db.rollback()
        _log_run(db, name, "error", 0, sasync def _collect_gdelt(db: Session, client: httpx.AsyncClient, query: str,
                         name: str, country_code: str | None):
    params = {"query": query, "mode": "ArtList", "format": "json",
              "maxrecords": "25", "timespan": "24h", "sort": "DateDesc"}
    try:
        response = None
        # GDELT may return non-JSON text for throttling or transient failures.
        for attempt in range(3):
            response = await client.get(GDELT_URL, params=params)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt < 2:
                    retry_after = response.headers.get("Retry-After")
                    try:
                        delay = max(5, min(30, int(retry_after))) if retry_after else (8 * (attempt + 1))
                    except ValueError:
                        delay = 8 * (attempt + 1)
                    await asyncio.sleep(delay)
                    continue
            break

        if response is None:
            raise RuntimeError("GDELT request did not return a response")
        if response.is_error:
            body = (response.text or "").strip()
            raise RuntimeError(
                f"GDELT HTTP {response.status_code}; "
                f"Content-Type={response.headers.get('content-type', 'unknown')}; "
                f"Retry-After={response.headers.get('Retry-After', 'not supplied')}; "
                f"Response={(body[:700] if body else '(empty response body)')}"
            )

        body = (response.text or "").strip()
        try:
            payload = response.json()
        except ValueError as exc:
            raise RuntimeError(
                f"GDELT returned non-JSON data; HTTP {response.status_code}; "
                f"Content-Type={response.headers.get('content-type', 'unknown')}; "
                f"Response={(body[:700] if body else '(empty response body)')}"
            ) from exc

        if not isinstance(payload, dict):
            raise RuntimeError(f"GDELT returned unexpected JSON type: {type(payload).__name__}")
        articles = payload.get("articles") or []
        if not isinstance(articles, list):
            raise RuntimeError(f"GDELT response has no articles list: {str(payload)[:700]}")

        added = 0
        for article in articles:
            url = article.get("url")
            if not url:
                continue
            published = None
            if article.get("seendate"):
                try:
                    published = datetime.strptime(
                        article["seendate"], "%Y%m%dT%H%M%SZ"
                    ).replace(tzinfo=timezone.utc)
                except (ValueError, TypeError):
                    pass
            domain = article.get("domain")
            added += int(_save_event(
                db, source_name=name, source_category="news", base_url=GDELT_URL,
                title=article.get("title") or "Untitled news article",
                summary=f"Indexed by GDELT. Publisher: {domain or 'not supplied'}. Verify at original source.",
                category="news", country_code=country_code,
                region="Sri Lanka" if country_code == "LK" else "Global",
                source_url=url, published_at=published,
                raw_metadata={"provider": "GDELT DOC 2.0", "domain": domain,
                              "language": article.get("language"), "query": query},
            ))
        _log_run(db, name, "success", added)
        return {"source": name, "status": "success", "new_records": added,
                "feed_records": len(articles), "error": None}
    except Exception as exc:
        db.rollback()
        detail = f"{type(exc).__name__}: {exc}"
        _log_run(db, name, "error", 0, detail[:1000])
        return {"source": name, "status": "error", "new_records": 0,
                "feed_records": 0, "error": detail[:1000]}
tr(exc)[:1000])
        return {"source": name, "status": "error", "new_records": 0, "error": str(exc)}

async def _collect_weather(db: Session, client: httpx.AsyncClient, city: dict):
    name = f"Open-Meteo Sri Lanka – {city['name']}"
    params = {
        "latitude": city["lat"], "longitude": city["lon"],
        "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,wind_speed_10m_max",
        "forecast_days": 3, "timezone": "Asia/Colombo",
    }
    try:
        response = await client.get(OPEN_METEO_URL, params=params)
        response.raise_for_status()
        payload = response.json()
        current, daily = payload.get("current") or {}, payload.get("daily") or {}
        date = (daily.get("time") or [None])[0]
        high = (daily.get("temperature_2m_max") or [None])[0]
        low = (daily.get("temperature_2m_min") or [None])[0]
        rain = (daily.get("precipitation_probability_max") or [None])[0]
        rainfall = (daily.get("precipitation_sum") or [None])[0]
        wind = (daily.get("wind_speed_10m_max") or [None])[0]
        summary = (f"Open-Meteo for {city['name']}. Current temperature {current.get('temperature_2m')} °C, "
                   f"humidity {current.get('relative_humidity_2m')}%, precipitation {current.get('precipitation')} mm. "
                   f"{date} forecast: {low}–{high} °C; precipitation probability {rain}%; "
                   f"precipitation total {rainfall} mm; max wind {wind} km/h. Not an official warning.")
        url = f"https://open-meteo.com/en/docs?latitude={city['lat']}&longitude={city['lon']}"
        added = int(_save_event(
            db, source_name=name, source_category="weather", base_url=OPEN_METEO_URL,
            title=f"Sri Lanka weather update – {city['name']}", summary=summary,
            category="weather_forecast", country_code="LK", region=city["name"],
            source_url=f"{url}&forecast_date={date}", published_at=datetime.now(timezone.utc),
            raw_metadata={"provider": "Open-Meteo", "coordinates": [city["lat"], city["lon"]],
                          "current": current, "daily": daily, "timezone": payload.get("timezone")},
        ))
        _log_run(db, name, "success", added)
        return {"source": name, "status": "success", "new_records": added}
    except Exception as exc:
        db.rollback()
        _log_run(db, name, "error", 0, sasync def collect_all(db: Session):
    # Scheduled startup collection and manual API calls must not overlap.
    async with _COLLECTION_LOCK:
        timeout = httpx.Timeout(30.0, connect=12.0)
        headers = {
            "User-Agent": "GFI-Global-Future-Intelligence/1.1 (public-data-collector)",
            "Accept": "application/json",
        }
        results = []
        async with httpx.AsyncClient(
            timeout=timeout, headers=headers, follow_redirects=True
        ) as client:
            results.append(await _collect_usgs(db, client))
            results.append(await _collect_gdelt(
                db, client,
                "(crisis OR disaster OR conflict OR election OR economy OR outbreak)",
                "GDELT Global News", None,
            ))
            # Keep requests to the public GDELT endpoint separated.
            await asyncio.sleep(8)
            results.append(await _collect_gdelt(
                db, client,
                '"Sri Lanka" (economy OR weather OR flood OR landslide OR politics OR energy)',
                "GDELT Sri Lanka News", "LK",
            ))
            for city in SRI_LANKA_CITIES:
                results.append(await _collect_weather(db, client, city))
        return {
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "sources_attempted": len(results),
            "new_records": sum(item.get("new_records", 0) for item in results),
            "results": results,
        }
