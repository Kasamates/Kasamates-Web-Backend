"""
Compatibility scoring engine.
Extended from the original db.py algorithm to cover all quiz dimensions.
"""
from typing import Optional


DELHI_NCR_LOCATIONS = [
    "Noida Sector 62", "Noida Sector 18", "Noida Sector 15",
    "Gurgaon Cyber City", "Gurgaon MG Road", "Gurgaon Sector 49",
    "Dwarka Sector 12", "Dwarka Sector 10",
    "Rohini", "Pitampura",
    "Lajpat Nagar", "Hauz Khas", "Saket", "Vasant Kunj",
    "Faridabad", "Greater Noida", "Ghaziabad",
    "South Delhi", "West Delhi", "North Delhi", "Central Delhi",
]


def calculate_compatibility(p1: dict, p2: dict) -> int:
    """
    Returns a compatibility score 0-100 between two profiles.
    Covers: budget, cleanliness, smoking, drinking, sleep, food,
    vibes, pets, social energy, noise tolerance, cooking frequency.
    """
    if not p1 or not p2:
        return 0

    score = 0
    total = 0

    # ── Budget overlap (20 pts) ────────────────────────────────────────────────
    b1_min = p1.get("budget_min") or 0
    b1_max = p1.get("budget_max") or 0
    b2_min = p2.get("budget_min") or 0
    b2_max = p2.get("budget_max") or 0
    if b1_max and b2_max:
        total += 20
        overlap = min(b1_max, b2_max) - max(b1_min, b2_min)
        if overlap > 0:
            score += 20

    # ── Cleanliness (15 pts) ───────────────────────────────────────────────────
    c1 = p1.get("cleanliness_level") or p1.get("cleanliness") or 0
    c2 = p2.get("cleanliness_level") or p2.get("cleanliness") or 0
    if c1 and c2:
        total += 15
        diff = abs(c1 - c2)
        # For 0-100 scale
        if c1 <= 5 and c2 <= 5:  # Legacy 1-5 scale
            score += max(0, 15 - diff * 4)
        else:  # New 0-100 scale
            score += max(0, 15 - int(diff / 10))

    # ── Smoking (10 pts) ───────────────────────────────────────────────────────
    s1, s2 = p1.get("smoking"), p2.get("smoking")
    if s1 and s2:
        total += 10
        if s1 == s2:
            score += 10
        elif "no" in s1.lower() or "no" in s2.lower():
            score += 3

    # ── Drinking (10 pts) ──────────────────────────────────────────────────────
    d1, d2 = p1.get("drinking"), p2.get("drinking")
    if d1 and d2:
        total += 10
        if d1 == d2:
            score += 10
        elif "no" in d1.lower() or "no" in d2.lower():
            score += 3

    # ── Sleep schedule (10 pts) ───────────────────────────────────────────────
    ss1 = p1.get("sleep_schedule") or p1.get("sleep_time")
    ss2 = p2.get("sleep_schedule") or p2.get("sleep_time")
    ws1 = p1.get("wake_time")
    ws2 = p2.get("wake_time")
    if ss1 and ss2:
        total += 10
        if ss1 == ss2:
            score += 10
    if ws1 and ws2:
        total += 5
        if ws1 == ws2:
            score += 5

    # ── Food preference (10 pts) ──────────────────────────────────────────────
    f1, f2 = p1.get("food_pref"), p2.get("food_pref")
    if f1 and f2:
        total += 10
        if f1 == f2 or "preference" in f1.lower() or "preference" in f2.lower():
            score += 10
        elif f1 == "Vegetarian" and f2 == "Vegan":
            score += 7
        elif f1 == "Vegan" and f2 == "Vegetarian":
            score += 7

    # ── Vibes overlap (10 pts) ────────────────────────────────────────────────
    v1 = set(_to_list(p1.get("vibes")))
    v2 = set(_to_list(p2.get("vibes")))
    if v1 and v2:
        total += 10
        common = len(v1 & v2)
        score += min(10, common * 3)

    # ── Personality tags overlap (5 pts) ─────────────────────────────────────
    t1 = set(_to_list(p1.get("personality_tags")))
    t2 = set(_to_list(p2.get("personality_tags")))
    if t1 and t2:
        total += 5
        score += min(5, len(t1 & t2) * 2)

    # ── Social energy (5 pts) ─────────────────────────────────────────────────
    se1, se2 = p1.get("social_energy"), p2.get("social_energy")
    if se1 and se2:
        total += 5
        if se1 == se2:
            score += 5
        elif "ambivert" in (se1.lower(), se2.lower()):
            score += 3

    # ── Pets compatibility (5 pts) ────────────────────────────────────────────
    pet1, pet2 = p1.get("pets"), p2.get("pets")
    if pet1 and pet2:
        total += 5
        if pet1 == pet2:
            score += 5
        elif "no" in pet1.lower() and "allergic" not in pet2.lower():
            score += 3

    # ── Noise tolerance proximity (5 pts) ─────────────────────────────────────
    n1, n2 = p1.get("noise_tolerance"), p2.get("noise_tolerance")
    if n1 is not None and n2 is not None:
        total += 5
        diff = abs(int(n1) - int(n2))
        score += max(0, 5 - int(diff / 20))

    if total == 0:
        return 0
    return min(100, int((score / total) * 100))


def _to_list(val) -> list:
    if isinstance(val, list):
        return [v for v in val if v]
    if isinstance(val, str):
        return [v.strip() for v in val.split(",") if v.strip()]
    return []


def get_compatibility_breakdown(p1: dict, p2: dict) -> dict:
    """Returns a per-dimension breakdown of the compatibility score."""
    breakdown = {}

    def pct(got, out_of):
        return int((got / out_of) * 100) if out_of else 0

    b1_min, b1_max = p1.get("budget_min") or 0, p1.get("budget_max") or 0
    b2_min, b2_max = p2.get("budget_min") or 0, p2.get("budget_max") or 0
    if b1_max and b2_max:
        overlap = min(b1_max, b2_max) - max(b1_min, b2_min)
        breakdown["budget"] = pct(20 if overlap > 0 else 0, 20)

    s1, s2 = p1.get("smoking"), p2.get("smoking")
    if s1 and s2:
        breakdown["smoking"] = 100 if s1 == s2 else (30 if "no" in (s1+s2).lower() else 0)

    se1, se2 = p1.get("social_energy"), p2.get("social_energy")
    if se1 and se2:
        breakdown["social"] = 100 if se1 == se2 else (60 if "ambivert" in (se1+se2).lower() else 20)

    return breakdown
