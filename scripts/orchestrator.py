"""
Master Orchestrator - Runs all content pipelines on schedule
Generates blog posts, YouTube scripts, and digital products autonomously
"""

import json
import os
import sys
import time
from datetime import datetime
from typing import Dict, List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class ContentOrchestrator:
    def __init__(self):
        from llm_client import LLMClient
        self.llm = LLMClient()
        self.niche = os.getenv("TARGET_NICHE", "software_reviews")
        self.output_dir = "output"
        os.makedirs(f"{self.output_dir}/blog", exist_ok=True)
        os.makedirs(f"{self.output_dir}/youtube", exist_ok=True)
        os.makedirs(f"{self.output_dir}/digital_products", exist_ok=True)
        self.revenue_log = []

    def run_blog_pipeline(self, count: int = 3):
        """Generate blog posts"""
        from blog.seo_pipeline.keyword_research import generate_keywords_by_intent, filter_commercial_keywords
        from blog.seo_pipeline.content_generator import generate_blog_post, inject_affiliate_links, estimate_revenue

        print(f"[{datetime.now().isoformat()}] Running blog pipeline for {self.niche}...")

        keywords = generate_keywords_by_intent(self.niche, self.llm)
        commercial = filter_commercial_keywords(keywords if isinstance(keywords, list) else keywords.get("keywords", []))
        posts = []

        for kw in commercial[:count]:
            post = generate_blog_post(self.llm, kw.get("keyword", str(kw)), niche=self.niche)
            post["content"] = inject_affiliate_links(post["content"], self.niche)
            rev = estimate_revenue(post)
            post["revenue_estimate"] = rev
            self.revenue_log.append(rev)
            posts.append(post)

            filename = f"{self.output_dir}/blog/{post.get('slug', 'post')}.json"
            with open(filename, "w") as f:
                json.dump(post, f, indent=2)

            print(f"  Generated: {post.get('title', '')} -> Est. ${rev['total_monthly_revenue']}/mo")

        return posts

    def run_youtube_pipeline(self, topics: List[str]):
        """Generate YouTube scripts"""
        from youtube.video_pipeline.script_writer import generate_script, generate_thumbnail_script

        print(f"[{datetime.now().isoformat()}] Running YouTube pipeline...")

        scripts = []
        for topic in topics:
            script = generate_script(self.llm, topic, self.niche)
            script["thumbnail"] = generate_thumbnail_script(self.llm, script["title"], self.niche)
            scripts.append(script)

            filename = f"{self.output_dir}/youtube/{script['title'][:30].replace(' ', '-').lower()}.json"
            with open(filename, "w") as f:
                json.dump(script, f, indent=2)

            rev = script.get("revenue_estimate", {})
            timeline = rev.get("revenue_timeline", {})
            if timeline:
                yr2 = timeline.get("year_2", {})
                print(f"  Script: {script['title']} -> Est. ${yr2.get('total', 0)}/mo by year 2")

        return scripts

    def run_digital_products_pipeline(self, products: List[Dict]):
        """Generate digital products"""
        from digital_products.product_generator.ebook_writer import generate_ebook, generate_prompt_pack

        print(f"[{datetime.now().isoformat()}] Running digital products pipeline...")

        results = []
        for product in products:
            ptype = product.get("type", "ebook")
            topic = product.get("topic", "")
            niche = product.get("niche", self.niche)

            if ptype == "prompt_pack":
                result = generate_prompt_pack(self.llm, niche, product.get("count", 100))
            else:
                result = generate_ebook(self.llm, topic, niche, product.get("price", 19))

            results.append(result)
            filename = f"{self.output_dir}/digital_products/{ptype}-{topic[:20].replace(' ', '-').lower()}.json"
            with open(filename, "w") as f:
                json.dump(result, f, indent=2)

            print(f"  Created {ptype}: {result.get('product_name', result.get('title', topic))}")

        return results

    def generate_report(self):
        """Generate monthly revenue report"""
        total_monthly = sum(r.get("total_monthly_revenue", r.get("total_monthly_est", 0)) for r in self.revenue_log)
        report = {
            "generated_at": datetime.now().isoformat(),
            "niche": self.niche,
            "llm_stats": self.llm.get_stats(),
            "content_generated": {
                "blog_posts": len([f for f in os.listdir(f"{self.output_dir}/blog") if f.endswith(".json")]),
                "youtube_scripts": len([f for f in os.listdir(f"{self.output_dir}/youtube") if f.endswith(".json")]),
                "digital_products": len([f for f in os.listdir(f"{self.output_dir}/digital_products") if f.endswith(".json")])
            },
            "estimated_monthly_revenue": round(total_monthly, 2),
            "estimated_annual_revenue": round(total_monthly * 12, 2)
        }
        with open(f"{self.output_dir}/revenue_report.json", "w") as f:
            json.dump(report, f, indent=2)
        return report

    def run_all(self, blog_count: int = 3, video_topics: list = None, digital_products: list = None):
        print("=" * 60)
        print(f"ABETBRAIN CONTENT FACTORY — Starting Full Pipeline")
        print(f"Niche: {self.niche}")
        print(f"Time: {datetime.now().isoformat()}")
        print("=" * 60)

        if blog_count:
            self.run_blog_pipeline(blog_count)

        if video_topics:
            self.run_youtube_pipeline(video_topics)

        if digital_products:
            self.run_digital_products_pipeline(digital_products)

        report = self.generate_report()

        print("=" * 60)
        print("PIPELINE COMPLETE")
        print(f"Estimated Monthly Revenue: ${report['estimated_monthly_revenue']}")
        print(f"Estimated Annual Revenue:  ${report['estimated_annual_revenue']}")
        print(f"Total LLM Cost:            ${report['llm_stats']['total_cost']:.4f}")
        print("=" * 60)

        return report


if __name__ == "__main__":
    orchestrator = ContentOrchestrator()

    # Default: generate content for all 3 streams
    report = orchestrator.run_all(
        blog_count=3,
        video_topics=[
            "5 tools that save 10 hours weekly",
            "How to automate your business with AI agents",
            "Top mistakes beginners make"
        ],
        digital_products=[
            {"type": "ebook", "topic": "AI Automation for Small Business", "niche": "ai_automation", "price": 19},
            {"type": "prompt_pack", "niche": "chatgpt_business", "count": 100},
            {"type": "ebook", "topic": "Notion Productivity System", "niche": "productivity", "price": 29}
        ]
    )

    print(json.dumps(report, indent=2))
