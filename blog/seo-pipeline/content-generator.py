"""
AI Content Generator for SEO Blog Posts
Generates affiliate-optimized content with embedded revenue hooks
"""

import json
import os
import re
from datetime import datetime
from typing import List, Dict, Optional

AFFILIATE_NETWORKS = {
    "amazon": {"tag_env": "AMAZON_ASSOCIATES_TAG", "commission": "1-10%", "link_format": "https://www.amazon.com/dp/{asin}?tag={tag}"},
    "shareasale": {"tag_env": "SHAREASALE_API_KEY", "commission": "5-30%"},
    "impact": {"tag_env": "IMPACT_API_KEY", "commission": "5-50%"},
    "direct": {"commission": "20-40% recurring", "notes": "SaaS tools, software, hosting"}
}

AFFILIATE_KEYWORDS = [
    "check price", "best deal", "discount", "coupon code", "free trial",
    "get started", "sign up", "learn more", "buy now", "try for free"
]

BLOG_TEMPLATES = {
    "best_of": {
        "title": "Best [TOPIC] in [YEAR]: Top [N] Picks Tested & Reviewed",
        "structure": ["intro", "quick comparison table", "pick 1", "pick 2", "pick 3", "pick 4", "pick 5", "how to choose", "faq", "conclusion with affiliate link"],
        "intent": "buyer",
        "avg_affiliate_clicks": "high"
    },
    "comparison": {
        "title": "[PRODUCT_A] vs [PRODUCT_B]: Which One Should You Choose? ([YEAR])",
        "structure": ["intro", "what each offers", "head-to-head comparison table", "pricing", "pros and cons", "verdict", "faq"],
        "intent": "buyer",
        "avg_affiliate_clicks": "very high"
    },
    "review": {
        "title": "[PRODUCT] Review [YEAR]: Honest Thoughts After [TIME] of Testing",
        "structure": ["intro", "what is it", "features breakdown", "pros", "cons", "pricing", "alternatives", "verdict", "rating"],
        "intent": "buyer",
        "avg_affiliate_clicks": "very high"
    },
    "guide": {
        "title": "How to [ACHIEVE_GOAL]: Complete [YEAR] Guide for Beginners",
        "structure": ["intro", "what you need", "step 1", "step 2", "step 3", "step 4", "step 5", "tools recommended", "faq"],
        "intent": "mixed",
        "avg_affiliate_clicks": "medium"
    },
    "listicle": {
        "title": "[N] [TOPIC] You Need to Know About in [YEAR]",
        "structure": ["intro", "item 1", "item 2", "item 3", "item 4", "item 5", "item 6", "item 7", "item 8", "item 9", "item 10", "bonus", "conclusion"],
        "intent": "informational",
        "avg_affiliate_clicks": "medium"
    }
}

def generate_blog_post(
    llm,
    keyword: str,
    template_type: str = "best_of",
    niche: str = "software_reviews",
    affiliate_product: Optional[str] = None,
    word_count: int = 2000
) -> Dict:
    template = BLOG_TEMPLATES.get(template_type, BLOG_TEMPLATES["guide"])
    year = datetime.now().year
    title = template["title"].replace("[YEAR]", str(year)).replace("[TOPIC]", keyword)

    if "[N]" in title:
        title = title.replace("[N]", str(random.randint(5, 10)))

    prompt = f"""You are an expert content writer creating SEO-optimized affiliate content.

Write a {word_count}-word blog post for the keyword: "{keyword}"

Title: {title}
Template Type: {template_type}
Structure: {json.dumps(template['structure'])}
Niche: {niche}
Year: {year}
Affiliate Product: {affiliate_product or 'Mention relevant products with affiliate links naturally'}

RULES:
- Write in natural, helpful tone (not salesy)
- Include the target keyword in H1, first paragraph, and naturally throughout
- Use LSI keywords and semantic variations
- Include a comparison table for "best of" and "comparison" types
- Add FAQ schema at the end
- Naturally integrate affiliate links (mark them as [AFFILIATE_LINK:ProductName])
- Keep paragraphs short (2-3 sentences max)
- Include pros/cons where relevant
- Target featured snippets (answer questions directly)
- Minimum 5 internal linking opportunities
- Include a "quick summary" box at the top

Output as structured JSON:
{{
  "title": "...",
  "meta_description": "...",
  "slug": "...",
  "content": "full HTML content",
  "faq_schema": "...",
  "target_keyword": "{keyword}",
  "lsi_keywords": [...],
  "internal_links": [...],
  "affiliate_links": [{{"product": "...", "url": "[AFFILIATE_LINK:...]"}}],
  "estimated_read_time": "...",
  "seo_score_tips": [...]
}}
"""

    result = llm.complete(prompt, task="blog_writing")

    try:
        post = json.loads(result)
    except json.JSONDecodeError:
        post = {"title": title, "content": result, "meta_description": keyword, "slug": keyword.lower().replace(" ", "-")}

    post["template_type"] = template_type
    post["niche"] = niche
    post["generated_at"] = datetime.now().isoformat()
    return post


def inject_affiliate_links(content: str, niche: str) -> str:
    """Replace [AFFILIATE_LINK:X] markers with real affiliate links"""
    matches = re.findall(r'\[AFFILIATE_LINK:([^\]]+)\]', content)
    for product in matches:
        slug = product.lower().replace(" ", "-")
        tag = os.getenv("AMAZON_ASSOCIATES_TAG", "")
        if tag:
            link = f'<a href="https://www.amazon.com/s?k={slug}&tag={tag}" target="_blank" rel="nofollow sponsored">{product}</a>'
        else:
            link = f'<a href="/go/{slug}" target="_blank" rel="nofollow sponsored">{product}</a>'
        content = content.replace(f"[AFFILIATE_LINK:{product}]", link)
    return content


def estimate_revenue(post: Dict, rpm: float = 12.0) -> Dict:
    """Estimate monthly revenue for a blog post"""
    avg_monthly_visitors = {
        "low": 100, "medium": 500, "high": 2000, "very_high": 5000
    }.get(post.get("traffic_potential", "medium"), 500)

    affiliate_links = len(post.get("affiliate_links", []))
    affiliate_ctr = 0.03
    affiliate_conversion = 0.05
    avg_commission = 25.0

    ad_revenue = (avg_monthly_visitors / 1000) * rpm
    affiliate_clicks = avg_monthly_visitors * affiliate_ctr * affiliate_links
    affiliate_sales = affiliate_clicks * affiliate_conversion
    affiliate_revenue = affiliate_sales * avg_commission

    return {
        "post_title": post.get("title", ""),
        "estimated_monthly_visitors": avg_monthly_visitors,
        "monthly_ad_revenue": round(ad_revenue, 2),
        "monthly_affiliate_revenue": round(affiliate_revenue, 2),
        "total_monthly_revenue": round(ad_revenue + affiliate_revenue, 2),
        "annual_revenue_est": round((ad_revenue + affiliate_revenue) * 12, 2),
        "affiliate_links": affiliate_links
    }


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from scripts.llm_client import LLMClient
    llm = LLMClient()
    keyword = sys.argv[1] if len(sys.argv) > 1 else "best project management software"
    niche = sys.argv[2] if len(sys.argv) > 2 else "software_reviews"
    post = generate_blog_post(llm, keyword, niche=niche)
    post["content"] = inject_affiliate_links(post["content"], niche)
    rev = estimate_revenue(post)
    print(json.dumps({"post": post, "revenue_estimate": rev}, indent=2))
