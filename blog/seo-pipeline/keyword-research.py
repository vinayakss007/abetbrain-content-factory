"""
SEO Keyword Research Pipeline
Finds high-intent keywords with buyer commercial value
"""

import json
import os
from typing import List, Dict

def load_llm_client():
    from scripts.llm_client import LLMClient
    return LLMClient()

NICHES = {
    "personal_finance": {
        "seed_keywords": ["best credit cards", "investing for beginners", "side hustle", "passive income", "savings account"],
        "affiliate_programs": ["credit cards", "brokerages", "bank accounts"],
        "avg_rpm": 15.0
    },
    "ai_tools": {
        "seed_keywords": ["best AI tools", "ChatGPT alternatives", "AI writing tools", "automation software"],
        "affiliate_programs": ["SaaS", "AI software", "courses"],
        "avg_rpm": 12.0
    },
    "health_wealth": {
        "seed_keywords": ["best supplements", "weight loss", "fitness tracker", "meal prep"],
        "affiliate_programs": ["Amazon", "health brands", "supplements"],
        "avg_rpm": 10.0
    },
    "software_reviews": {
        "seed_keywords": ["best CRM", "email marketing", "project management", "VPN review"],
        "affiliate_programs": ["SaaS recurring", "hosting", "software"],
        "avg_rpm": 18.0
    }
}

COMMERCIAL_INTENT_KEYWORDS = [
    "best", "vs", "review", "alternative", "discount", "coupon",
    "pricing", "cost", "worth it", "top", "compared", "comparison",
    "vs", "buy", "cheap", "affordable", "deals"
]

def generate_keywords_by_intent(niche: str, llm) -> Dict:
    niche_info = NICHES.get(niche, NICHES["software_reviews"])
    seeds = niche_info["seed_keywords"]

    prompt = f"""You are an SEO keyword researcher. For the niche "{niche}", generate 50 high-intent keywords.

Rules:
- Focus on BUYER intent: "best X", "X vs Y", "X review", "X pricing", "X alternative"
- Include comparison keywords (competitor vs competitor)
- Include long-tail variations
- Estimate monthly search volume (low/med/high)
- Mark commercial intent score (1-10)

Output JSON array:
[{{"keyword": "...", "volume": "low|med|high", "intent_score": 8, "type": "commercial|informational", "suggested_affiliate": "..."}}]

Seeds: {json.dumps(seeds)}
"""

    result = llm.complete(prompt, task="seo_keywords")
    return result

def filter_commercial_keywords(keywords: List[Dict], min_intent: int = 6) -> List[Dict]:
    return [k for k in keywords if k.get("intent_score", 0) >= min_intent]

def calculate_revenue_potential(keyword: Dict, rpm: float, affiliate_avg: float) -> Dict:
    volume_mult = {"low": 100, "med": 1000, "high": 5000}
    monthly_visits = volume_mult.get(keyword.get("volume", "low"), 100)
    ad_revenue = (monthly_visits / 1000) * rpm
    affiliate_revenue = monthly_visits * 0.02 * affiliate_avg
    return {
        "keyword": keyword["keyword"],
        "monthly_visits_est": monthly_visits,
        "ad_revenue_est": round(ad_revenue, 2),
        "affiliate_revenue_est": round(affiliate_revenue, 2),
        "total_monthly_est": round(ad_revenue + affiliate_revenue, 2)
    }

if __name__ == "__main__":
    llm = load_llm_client()
    niche = os.getenv("TARGET_NICHE", "software_reviews")
    results = generate_keywords_by_intent(niche, llm)
    with open(f"output/{niche}_keywords.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"Generated keywords for {niche}")
