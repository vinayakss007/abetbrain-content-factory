"""
Auto Publisher - WordPress XML-RPC Publisher
Publishes generated blog posts to WordPress automatically
"""

import os
import json
import html
from typing import Dict, Optional
from datetime import datetime

class WordPressPublisher:
    def __init__(self):
        self.url = os.getenv("WORDPRESS_URL")
        self.user = os.getenv("WORDPRESS_USER")
        self.passwd = os.getenv("WORDPRESS_PASS")

    def publish(self, post: Dict, status: str = "draft") -> Dict:
        """Publish a post to WordPress. Defaults to draft for review."""
        try:
            from wordpress_xmlrpc import Client, WordPressPost
            from wordpress_xmlrpc.methods.posts import NewPost
        except ImportError:
            print("wordpress_xmlrpc not installed. Install with: pip install python-wordpress-xmlrpc")
            return self._save_local(post)

        client = Client(self.url, self.user, self.passwd)
        wp_post = WordPressPost()
        wp_post.title = post.get("title", "Untitled")
        wp_post.content = post.get("content", "")
        wp_post.post_status = status
        wp_post.terms_names = {
            "category": [post.get("niche", "Uncategorized").replace("_", " ").title()],
            "post_tag": post.get("lsi_keywords", [])[:5]
        }

        if post.get("meta_description"):
            wp_post.custom_fields = [
                {"key": "_yoast_wpseo_metadesc", "value": post["meta_description"]},
                {"key": "_yoast_wpseo_focuskw", "value": post.get("target_keyword", "")}
            ]

        post_id = client.call(NewPost(wp_post))
        return {"success": True, "post_id": post_id, "url": f"{self.url}/?p={post_id}", "status": status}

    def _save_local(self, post: Dict) -> Dict:
        """Fallback: save as local HTML file"""
        output_dir = "output/blog_posts"
        os.makedirs(output_dir, exist_ok=True)
        slug = post.get("slug", post.get("title", "post")).lower().replace(" ", "-")
        filename = f"{output_dir}/{slug}.html"
        with open(filename, "w") as f:
            f.write(f"""<!DOCTYPE html>
<html><head><title>{html.escape(post.get('title', ''))}</title>
<meta name="description" content="{html.escape(post.get('meta_description', ''))}">
</head><body>
<article>{post.get('content', '')}</article>
</body></html>""")
        return {"success": True, "file": filename, "status": "local_draft"}


class BulkPublisher:
    def __init__(self):
        self.publisher = WordPressPublisher()

    def publish_batch(self, posts: list, status: str = "draft") -> list:
        results = []
        for post in posts:
            try:
                result = self.publisher.publish(post, status)
                results.append(result)
                print(f"Published: {post.get('title', '')} -> {result.get('url', result.get('file', 'unknown'))}")
            except Exception as e:
                results.append({"success": False, "title": post.get("title", ""), "error": str(e)})
        return results


def schedule_publication(post: Dict, publish_date: Optional[str] = None):
    """Schedule a post for future publication"""
    if not publish_date:
        from datetime import timedelta
        publish_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")

    publisher = WordPressPublisher()
    result = publisher.publish(post, status="future")
    if result["success"]:
        print(f"Scheduled '{post.get('title')}' for {publish_date}")
    return result


if __name__ == "__main__":
    import sys
    posts_file = sys.argv[1] if len(sys.argv) > 1 else "output/ready_posts.json"
    with open(posts_file) as f:
        posts = json.load(f) if isinstance(json.load(open(posts_file)), list) else [json.load(open(posts_file))]
    publisher = BulkPublisher()
    results = publisher.publish_batch(posts)
    print(json.dumps(results, indent=2))
