"""
AI service — wraps Groq/Kimi K2 for Kasamates features.
"""
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)
MODEL = "llama-3.3-70b-versatile"


def _client():
    from groq import Groq
    return Groq(api_key=settings.GROQ_API_KEY)


def _fmt_profile(p: dict, name: str) -> str:
    vibes = ", ".join(p.get("vibes") or []) if isinstance(p.get("vibes"), list) else (p.get("vibes") or "N/A")
    tags  = ", ".join(p.get("personality_tags") or []) if isinstance(p.get("personality_tags"), list) else (p.get("personality_tags") or "N/A")
    return (
        f"**{name}**\n"
        f"- Budget: ₹{p.get('budget_min', '?'):,}–₹{p.get('budget_max', '?'):,}/mo\n"
        f"- Location: {p.get('location', 'N/A')}\n"
        f"- Occupation: {p.get('occupation', 'N/A')}\n"
        f"- Wake time: {p.get('wake_time', 'N/A')} | Sleep: {p.get('sleep_time') or p.get('sleep_schedule', 'N/A')}\n"
        f"- Cleanliness: {p.get('cleanliness_level') or p.get('cleanliness', 'N/A')}/100\n"
        f"- Noise tolerance: {p.get('noise_tolerance', 'N/A')}/100\n"
        f"- Social energy: {p.get('social_energy', 'N/A')}\n"
        f"- Smoking: {p.get('smoking', 'N/A')} | Drinking: {p.get('drinking', 'N/A')}\n"
        f"- Pets: {p.get('pets', 'N/A')}\n"
        f"- Food: {p.get('food_pref', 'N/A')}\n"
        f"- Guests: {p.get('guest_frequency') or p.get('guest_policy', 'N/A')}\n"
        f"- Vibes: {vibes}\n"
        f"- Personality: {tags}\n"
        f"- Values: {', '.join(p.get('important_values') or [])}\n"
        f"- Bio: {p.get('bio', 'N/A')}\n"
    )


def predict_conflict(p1: dict, p2: dict, name1: str, name2: str) -> str:
    if not settings.GROQ_API_KEY:
        return (
            "⚠️ **AI analysis not configured.**\n\n"
            "Add your GROQ_API_KEY to the .env file to enable AI compatibility analysis.\n"
            "Get a free key at [console.groq.com](https://console.groq.com)."
        )
    prompt = f"""You are a professional roommate compatibility consultant specialising in urban India.
Analyse these two profiles and give a concise, friendly, actionable report.

{_fmt_profile(p1, name1)}

{_fmt_profile(p2, name2)}

Provide your analysis in this exact format:

## 🚦 Conflict Risk Level
<Low / Medium / High> — one sentence reason

## ⚠️ Top 3 Potential Friction Points
1. ...
2. ...
3. ...

## ✅ Top 3 Compatibility Strengths
1. ...
2. ...
3. ...

## 💡 Conflict Resolution Tips
1. ...
2. ...

## 🏠 Overall Verdict
2–3 friendly sentences summarising whether these two would make good roommates.

Keep the tone warm, practical, and non-judgmental. Be specific to their actual profiles."""
    try:
        resp = _client().chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=900,
            temperature=0.65,
        )
        return resp.choices[0].message.content
    except Exception as exc:
        logger.error(f"Groq conflict predict error: {exc}")
        return f"⚠️ **AI analysis unavailable right now.**\n\nError: `{exc}`"


def get_match_blurb(user_profile: dict, match_profile: dict, match_name: str, score: int) -> str:
    if not settings.GROQ_API_KEY:
        return ""
    prompt = (
        f"In exactly 2 sentences, explain why {match_name} "
        f"(cleanliness {match_profile.get('cleanliness_level')}/100, "
        f"sleep '{match_profile.get('sleep_time')}', "
        f"vibes '{match_profile.get('vibes')}', food '{match_profile.get('food_pref')}') "
        f"is a {score}% compatibility match for someone with cleanliness "
        f"{user_profile.get('cleanliness_level')}/100, sleep '{user_profile.get('sleep_time')}', "
        f"vibes '{user_profile.get('vibes')}', food '{user_profile.get('food_pref')}'. "
        f"Be direct and friendly. No bullet points."
    )
    try:
        resp = _client().chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=120,
            temperature=0.6,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return ""


def get_roommate_suggestions(profile: dict) -> str:
    if not settings.GROQ_API_KEY:
        return ""
    prompt = (
        f"You are a roommate matching expert. Based on this profile, give 3 short tips "
        f"(1-2 sentences each) on what to look for in a good roommate and what to discuss "
        f"before moving in together.\n\nProfile: {_fmt_profile(profile, 'User')}"
    )
    try:
        resp = _client().chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.7,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return ""
