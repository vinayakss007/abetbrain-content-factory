"""
AI Ebook Generator - Creates sellable digital products
"""

import json
import os
from datetime import datetime
from typing import Dict, Optional

PROFITABLE_NICHES = {
    "ai_automation": {"avg_price": 19, "competition": "medium", "demand": "high"},
    "notion_templates": {"avg_price": 29, "competition": "medium", "demand": "very high"},
    "prompt_engineering": {"avg_price": 17, "competition": "high", "demand": "very high"},
    "side_hustle": {"avg_price": 24, "competition": "high", "demand": "high"},
    "freelance_business": {"avg_price": 29, "competition": "medium", "demand": "high"},
    "productivity": {"avg_price": 19, "competition": "high", "demand": "high"},
    "investing_beginners": {"avg_price": 22, "competition": "high", "demand": "very high"}
}

PRODUCT_BLUEPRINTS = {
    "ebook": {
        "format": "PDF",
        "pages": "30-50",
        "delivery": "Gumroad / Lemon Squeezy",
        "gumroad_fee": "3.5% + $0.30"
    },
    "prompt_pack": {
        "format": "PDF + txt files",
        "count": "50-200 prompts",
        "delivery": "Gumroad / Email",
        "avg_price": 12
    },
    "notion_template": {
        "format": "Notion template link",
        "delivery": "Duplicatable Notion page",
        "avg_price": 29
    },
    "mini_course": {
        "format": "PDF + video scripts + worksheets",
        "lessons": "5-10",
        "delivery": "Teachable / Gumroad",
        "avg_price": 49
    }
}

def generate_ebook(llm, topic: str, niche: str = "ai_automation", target_price: float = 19.0) -> Dict:
    prompt = f"""You are a digital product creator. Write a complete {target_price} ebook on "{topic}" in the {niche} niche.

Requirements:
- 30-50 pages of actionable content
- Target audience: beginners/intermediates
- Include worksheets, checklists, templates
- Sellable on Gumroad/Lemon Squeezy

STRUCTURE:
1. Title Page
2. Table of Contents
3. Introduction (why this matters)
4. Chapter 1-7 (each with actionable steps)
5. Worksheets section (3-5 worksheets)
6. Resource list
7. About the author

For each chapter include:
- Key takeaway
- Step-by-step instructions
- Examples/case studies
- Action items

Also generate:
- Sales page copy (headline, bullets, CTA)
- Email sequence (5 emails for launch)
- Social media posts (5 posts)
- Pricing strategy
- Upsell opportunities

Output as complete JSON with chapters, sales_copy, email_sequence, social_posts, pricing_strategy.
"""

    result = llm.complete(prompt, task="ebook_writing")

    try:
        ebook = json.loads(result)
    except json.JSONDecodeError:
        ebook = {"title": topic, "content": result}

    ebook["niche"] = niche
    ebook["target_price"] = target_price
    ebook["type"] = "ebook"
    ebook["generated_at"] = datetime.now().isoformat()
    ebook["revenue_model"] = calculate_revenue_model(target_price)

    return ebook

def generate_prompt_pack(llm, niche: str = "chatgpt_prompts", count: int = 100) -> Dict:
    prompt = f"""Create a sellable prompt pack with {count} prompts for the "{niche}" niche.

Each prompt should be:
- Specific and actionable
- Include variables in [brackets]
- Organized by category (5-10 categories)
- Ready to copy-paste

Output JSON:
{{
  "product_name": "...",
  "tagline": "...",
  "description": "...",
  "categories": [{{"name": "...", "prompts": [{{"title": "...", "prompt": "..."}}]}}],
  "bonus_content": "...",
  "sales_copy": {{"headline": "...", "bullets": [...], "cta": "..."}}
}}
"""
    result = llm.complete(prompt, task="ebook_writing")
    try:
        return json.loads(result)
    except json.JSONDecodeError:
        return {"product_name": f"{niche} Prompt Pack", "description": result}

def calculate_revenue_model(price: float) -> Dict:
    """Project revenue at different sales volumes"""
    gumroad_fee = 0.035 * price + 0.30
    profit_per_sale = price - gumroad_fee

    return {
        "price": price,
        "profit_per_sale": round(profit_per_sale, 2),
        "monthly_projections": {
            "10_sales": round(profit_per_sale * 10, 2),
            "50_sales": round(profit_per_sale * 50, 2),
            "100_sales": round(profit_per_sale * 100, 2),
            "500_sales": round(profit_per_sale * 500, 2)
        },
        "annual_at_100_monthly": round(profit_per_sale * 100 * 12, 2)
    }


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from scripts.llm_client import LLMClient
    llm = LLMClient()
    product_type = sys.argv[1] if len(sys.argv) > 1 else "ebook"
    topic = sys.argv[2] if len(sys.argv) > 2 else "AI Automation for Small Business"
    niche = sys.argv[3] if len(sys.argv) > 3 else "ai_automation"

    if product_type == "prompt_pack":
        product = generate_prompt_pack(llm, niche)
    else:
        product = generate_ebook(llm, topic, niche)

    print(json.dumps(product, indent=2))
