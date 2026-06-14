"""
YouTube Script Writer - Generates faceless video scripts optimized for retention
"""

import json
import os
from datetime import datetime
from typing import Dict, Optional

NICHE_PROFILES = {
    "personal_finance": {
        "style": "educational + motivational",
        "hook_types": ["shocking stat", "money mistake", "success story"],
        "avg_rpm": 15.0,
        "cta": "Subscribe for more money tips. Link in description for [affiliate]."
    },
    "ai_tools": {
        "style": "review + tutorial",
        "hook_types": ["new tool alert", "life hack", "comparison"],
        "avg_rpm": 10.0,
        "cta": "Try [tool] free at link in description. Like if this helped!"
    },
    "history": {
        "style": "documentary storytelling",
        "hook_types": ["unknown story", "hidden truth", "turning point"],
        "avg_rpm": 6.0,
        "cta": "Follow for more untold history. Patreon link in description."
    },
    "self_improvement": {
        "style": "actionable advice",
        "hook_types": ["common mistake", "life-changing habit", "scientific fact"],
        "avg_rpm": 8.0,
        "cta": "Apply this today. Share with someone who needs to hear this."
    }
}

def generate_script(llm, topic: str, niche: str = "personal_finance", duration_min: int = 8) -> Dict:
    profile = NICHE_PROFILES.get(niche, NICHE_PROFILES["personal_finance"])
    word_count = duration_min * 150

    prompt = f"""You are a YouTube scriptwriter for a faceless channel in the {niche} niche.

Write a {word_count}-word video script about: "{topic}"

Style: {profile['style']}
Target Duration: {duration_min} minutes
Hook Options: {json.dumps(profile['hook_types'])}

STRUCTURE:
1. HOOK (first 15 seconds) - Start with a shocking stat, bold claim, or rhetorical question
2. INTRO (30 seconds) - What this video will cover, why viewer should stay
3. BODY (main content in 5-7 sections) - Each section: point, evidence/example, visual suggestion
4. OUTRO (30 seconds) - Summary + CTA

FORMAT:
Timestamp | Visual | Script | Duration

Include [AFFILIATE:ProductName] where relevant products should be mentioned.
Include [VISUAL:description] for stock footage suggestions.
Include [ON_SCREEN_TEXT:text] for text overlays.

Also output SEO metadata:
- Title (clickable, includes keyword)
- Description (SEO optimized with timestamps)
- Tags (15-20 relevant tags)
- Thumbnail idea (what image + text)

Output as JSON with keys: script_sections, title, description, tags, thumbnail_idea, affiliate_opportunities
"""

    result = llm.complete(prompt, task="youtube_script")

    try:
        script_data = json.loads(result)
    except json.JSONDecodeError:
        script_data = {"script_sections": [{"text": result}], "title": topic}

    script_data["niche"] = niche
    script_data["topic"] = topic
    script_data["duration_min"] = duration_min
    script_data["generated_at"] = datetime.now().isoformat()
    script_data["revenue_estimate"] = estimate_video_revenue(script_data, niche)

    return script_data

def estimate_video_revenue(script: Dict, niche: str) -> Dict:
    profile = NICHE_PROFILES.get(niche, NICHE_PROFILES["personal_finance"])
    rpm = profile["avg_rpm"]

    # Conservative estimates for a new channel
    projections = {
        "month_1_3": {"views_per_video": 500, "videos_published": 12},
        "month_4_6": {"views_per_video": 2000, "videos_published": 24},
        "month_7_12": {"views_per_video": 8000, "videos_published": 48},
        "year_2": {"views_per_video": 30000, "videos_published": 96}
    }

    revenue_timeline = {}
    for period, data in projections.items():
        monthly_views = data["views_per_video"] * (data["videos_published"] / max(len(projections), 1))
        adsense = (monthly_views / 1000) * rpm
        affiliate = monthly_views * 0.01 * 25  # 1% click rate, $25 avg commission
        revenue_timeline[period] = {
            "monthly_views": int(monthly_views),
            "adsense": round(adsense, 2),
            "affiliate": round(affiliate, 2),
            "total": round(adsense + affiliate, 2)
        }

    return {"rpm": rpm, "revenue_timeline": revenue_timeline}

def generate_thumbnail_script(llm, title: str, niche: str) -> Dict:
    prompt = f"""Generate a thumbnail concept for a YouTube video titled "{title}" in the {niche} niche.

Include:
1. Main image description (what to show - person expression, object, text)
2. Text overlay (3-5 words max)
3. Color scheme
4. Font suggestions
5. A/B test variation

Output as JSON."""
    result = llm.complete(prompt, task="thumbnail_ideas")
    try:
        return json.loads(result)
    except json.JSONDecodeError:
        return {"thumbnail_text": title[:40], "image_description": niche}


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from scripts.llm_client import LLMClient
    llm = LLMClient()
    topic = sys.argv[1] if len(sys.argv) > 1 else "5 money mistakes keeping you poor"
    niche = sys.argv[2] if len(sys.argv) > 2 else "personal_finance"
    script = generate_script(llm, topic, niche)
    script["thumbnail"] = generate_thumbnail_script(llm, script["title"], niche)
    print(json.dumps(script, indent=2))
