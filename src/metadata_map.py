import re
from pathlib import Path
from pypdf import PdfReader

STATE_KEYWORDS = {
    "delhi": "Delhi",
    "haryana": "Haryana",
    "uttar pradesh": "Uttar Pradesh",
    "karnataka": "Karnataka",
    "maharashtra": "Maharashtra",
    "telangana": "Telangana",
    "rajasthan": "Rajasthan",
    "madhya pradesh": "Madhya Pradesh",
    "tamil nadu": "Tamil Nadu",
    "odisha": "Odisha",
    "west bengal": "West Bengal",
}

# Order matters: first match wins
CATEGORY_KEYWORDS = [
    ("leave", "leave"),
    ("attendance", "attendance_wfh"),
    ("wfh", "attendance_wfh"),
    ("work from home", "attendance_wfh"),
    ("expense", "expense"),
    ("reimbursement", "expense"),
    ("compensation", "compensation"),
    ("benefit", "compensation"),
    ("resignation", "exit"),
    ("exit", "exit"),
    ("handbook", "handbook"),
]

# Manual fixes if a guess is wrong: {"file.pdf": {"category": "...", "state": "..."}}
OVERRIDES = {}


def _normalize(name: str) -> str:
    return re.sub(r"[_\-\.]+", " ", name.lower())


def detect_state(filename: str) -> str:
    name = _normalize(filename)
    for keyword, state in STATE_KEYWORDS.items():
        if keyword in name:
            return state
    return "ALL"


def detect_category(filename: str) -> str:
    name = _normalize(filename)
    for keyword, category in CATEGORY_KEYWORDS:
        if keyword in name:
            return category
    return "other"


def extract_version_and_date(pdf_path: Path):
    version, effective = "unknown", "unknown"
    try:
        text = PdfReader(str(pdf_path)).pages[0].extract_text() or ""
    except Exception:
        return version, effective

    v = re.search(r"version\s*[:\-]?\s*(v?[\d.]+)", text, re.IGNORECASE)
    if v:
        version = v.group(1)
    e = re.search(r"effective(?:\s+date)?\s*[:\-]?\s*([^\n]{4,30})", text, re.IGNORECASE)
    if e:
        effective = e.group(1).strip()
    return version, effective


def build_metadata(pdf_path: Path) -> dict:
    filename = pdf_path.name
    state = detect_state(filename)
    version, effective = extract_version_and_date(pdf_path)
    meta = {
        "filename": filename,
        "category": detect_category(filename),
        "scope": "location" if state != "ALL" else "common",
        "state": state,
        "version": version,
        "effective_date": effective,
    }
    if meta["scope"] == "location" and meta["category"] == "other":
        meta["category"] = "leave"  # all state addenda are leave policy addenda
    meta.update(OVERRIDES.get(filename, {}))
    if "state" in OVERRIDES.get(filename, {}):
        meta["scope"] = "location" if meta["state"] != "ALL" else "common"
    return meta