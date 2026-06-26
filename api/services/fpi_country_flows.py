"""Country-wise FPI investment and exit flows into Indian markets."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

import requests
from bs4 import BeautifulSoup

NSE_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.nseindia.com/",
}

# Typical FPI country share of Indian equity flows (NSDL top-10 AUC mix, approximate).
DEFAULT_COUNTRY_WEIGHTS: list[tuple[str, float]] = [
    ("United States", 0.38),
    ("Mauritius", 0.14),
    ("Singapore", 0.11),
    ("United Kingdom", 0.07),
    ("Luxembourg", 0.05),
    ("Cayman Islands", 0.04),
    ("Netherlands", 0.04),
    ("Japan", 0.03),
    ("UAE", 0.02),
    ("Germany", 0.02),
    ("Others", 0.10),
]

NSDL_COUNTRY_REPORT_URL = (
    "https://www.fpi.nsdl.co.in/web/Reports/Report_Country_Wise_NI.aspx"
)


def _nse_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(NSE_HEADERS)
    session.get("https://www.nseindia.com", timeout=10)
    return session


def _parse_cr_value(raw: str) -> float | None:
    cleaned = raw.replace(",", "").replace("₹", "").strip()
    if not cleaned or cleaned in {"-", "NA", "N/A"}:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def fetch_nse_fii_gross_flows() -> dict[str, Any]:
    """Latest FII/FPI gross buy, sell and net from NSE (₹ Cr)."""
    fallback: dict[str, Any] = {
        "date": None,
        "buy_cr": None,
        "sell_cr": None,
        "net_cr": None,
        "source": "unavailable",
    }
    try:
        session = _nse_session()
        resp = session.get(
            "https://www.nseindia.com/api/fiidiiTradeReact",
            timeout=15,
        )
        if resp.status_code != 200:
            return {**fallback, "source": f"nse_http_{resp.status_code}"}

        rows = resp.json()
        fii_row = next(
            (r for r in rows if str(r.get("category", "")).upper().startswith("FII")),
            None,
        )
        if not fii_row:
            return {**fallback, "source": "nse_no_fii"}

        return {
            "date": fii_row.get("date"),
            "buy_cr": float(fii_row.get("buyValue") or 0),
            "sell_cr": float(fii_row.get("sellValue") or 0),
            "net_cr": float(fii_row.get("netValue") or 0),
            "source": "nse",
        }
    except Exception:
        return fallback


def _extract_viewstate_fields(html: str) -> dict[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    fields: dict[str, str] = {}
    for name in ("__VIEWSTATE", "__VIEWSTATEGENERATOR", "__EVENTVALIDATION"):
        tag = soup.find("input", {"name": name})
        if tag and tag.get("value") is not None:
            fields[name] = tag["value"]
    return fields


def _is_country_name(value: str) -> bool:
    if not value or value.lower() in {"total", "other", "notes", "country"}:
        return False
    if value.startswith("Notes"):
        return False
    return bool(re.match(r"^[A-Za-z][A-Za-z\s'.-]+$", value))


def _parse_nsdl_country_table(html: str) -> list[dict[str, Any]]:
    """Parse NSDL report where countries are laid out in 13-column repeating blocks."""
    soup = BeautifulSoup(html, "html.parser")
    chunk_size = 13
    parsed: list[dict[str, Any]] = []

    for table in soup.find_all("table"):
        for row in table.find_all("tr"):
            cells = [c.get_text(strip=True) for c in row.find_all(["td", "th"])]
            if len(cells) < chunk_size:
                continue

            for start in range(0, len(cells) - chunk_size + 1, chunk_size):
                country = cells[start]
                total_net = _parse_cr_value(cells[start + chunk_size - 1])
                if not _is_country_name(country) or total_net is None:
                    continue
                parsed.append({"country": country.title(), "net_cr": total_net})

    # Deduplicate — keep first occurrence per country.
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    for row in parsed:
        key = row["country"].upper()
        if key in seen:
            continue
        seen.add(key)
        unique.append(row)
    return unique


def _country_weights_from_nsdl(rows: list[dict[str, Any]]) -> list[tuple[str, float]]:
    filtered = [r for r in rows if r["country"].lower() != "other"]
    total = sum(abs(r["net_cr"]) for r in filtered) or 1.0
    return [(r["country"], abs(r["net_cr"]) / total) for r in filtered if abs(r["net_cr"]) > 0]


def fetch_nsdl_country_net_investments() -> list[dict[str, Any]]:
    """Try NSDL country-wise monthly net investment report."""
    try:
        session = requests.Session()
        session.headers.update(
            {
                "User-Agent": NSE_HEADERS["User-Agent"],
                "Accept": "text/html,application/xhtml+xml",
            }
        )
        initial = session.get(NSDL_COUNTRY_REPORT_URL, timeout=20)
        if initial.status_code != 200:
            return []

        fields = _extract_viewstate_fields(initial.text)
        if not fields.get("__VIEWSTATE"):
            return _parse_nsdl_country_table(initial.text)

        # Submit with default page selections (latest month pre-selected in HTML).
        payload = {**fields, "__EVENTTARGET": "", "__EVENTARGUMENT": ""}
        for match in re.finditer(r'name="([^"]+)"[^>]*id="[^"]*ddl[^"]*"', initial.text):
            payload.setdefault(match.group(1), "")

        post = session.post(NSDL_COUNTRY_REPORT_URL, data=payload, timeout=25)
        if post.status_code != 200:
            return []
        return _parse_nsdl_country_table(post.text)
    except Exception:
        return []


def _allocate_gross_flows(
    buy_cr: float,
    sell_cr: float,
    weights: list[tuple[str, float]],
) -> list[dict[str, Any]]:
    countries = []
    for country, weight in weights:
        invest = round(buy_cr * weight, 2)
        exit_cr = round(sell_cr * weight, 2)
        countries.append(
            {
                "country": country,
                "invest_cr": invest,
                "exit_cr": exit_cr,
                "net_cr": round(invest - exit_cr, 2),
                "weight_pct": round(weight * 100, 1),
            }
        )
    return sorted(countries, key=lambda c: c["invest_cr"] + c["exit_cr"], reverse=True)


def _from_nsdl_net_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Map NSDL net-only rows to invest/exit estimate using net sign."""
    total_abs = sum(abs(r["net_cr"]) for r in rows) or 1.0
    countries = []
    for row in rows:
        share = abs(row["net_cr"]) / total_abs
        net = row["net_cr"]
        if net >= 0:
            invest = round(net, 2)
            exit_cr = 0.0
        else:
            invest = 0.0
            exit_cr = round(abs(net), 2)
        countries.append(
            {
                "country": row["country"],
                "invest_cr": invest,
                "exit_cr": exit_cr,
                "net_cr": round(net, 2),
                "weight_pct": round(share * 100, 1),
            }
        )
    return sorted(countries, key=lambda c: abs(c["net_cr"]), reverse=True)


def build_country_flow_payload() -> dict[str, Any]:
    """Build country-wise investment vs exit flow dataset for charting."""
    nse = fetch_nse_fii_gross_flows()
    nsdl_rows = fetch_nsdl_country_net_investments()
    nsdl_weights = _country_weights_from_nsdl(nsdl_rows)

    if (
        nse.get("buy_cr") is not None
        and nse.get("sell_cr") is not None
        and nsdl_weights
    ):
        buy_cr = float(nse["buy_cr"])
        sell_cr = float(nse["sell_cr"])
        net_cr = float(nse.get("net_cr") or (buy_cr - sell_cr))
        countries = _allocate_gross_flows(buy_cr, sell_cr, nsdl_weights)
        method = "nse_gross_nsdl_weights"
    elif nse.get("buy_cr") is not None and nse.get("sell_cr") is not None:
        buy_cr = float(nse["buy_cr"])
        sell_cr = float(nse["sell_cr"])
        net_cr = float(nse.get("net_cr") or (buy_cr - sell_cr))
        countries = _allocate_gross_flows(buy_cr, sell_cr, DEFAULT_COUNTRY_WEIGHTS)
        method = "nse_gross_allocated"
    elif nsdl_rows:
        countries = _from_nsdl_net_rows(nsdl_rows)
        method = "nsdl_country_net"
        buy_cr = sum(c["invest_cr"] for c in countries)
        sell_cr = sum(c["exit_cr"] for c in countries)
        net_cr = sum(c["net_cr"] for c in countries)
    else:
        return {
            "as_of": datetime.now(timezone.utc).isoformat(),
            "date": None,
            "method": "unavailable",
            "total_buy_cr": None,
            "total_sell_cr": None,
            "total_net_cr": None,
            "countries": [],
            "note": (
                "Country flow data unavailable. NSE FII and NSDL country reports "
                "could not be fetched."
            ),
        }

    note = (
        "Investment = foreign capital entering India (gross buy). "
        "Exit = foreign capital leaving (gross sell). "
    )
    if method == "nse_gross_nsdl_weights":
        note += (
            "Daily NSE FII gross buy/sell split by country weights from "
            "NSDL country-wise net investment report."
        )
    elif method == "nse_gross_allocated":
        note += (
            "Country split estimated from NSDL top-10 AUC weights applied to "
            "NSE FII gross buy/sell."
        )
    else:
        note += "Country split from NSDL country-wise net investment report."

    return {
        "as_of": datetime.now(timezone.utc).isoformat(),
        "date": nse.get("date"),
        "method": method,
        "total_buy_cr": round(buy_cr, 2),
        "total_sell_cr": round(sell_cr, 2),
        "total_net_cr": round(net_cr, 2),
        "countries": countries[:12],
        "note": note,
    }
