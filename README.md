# AbetBrain Content Factory

**Autonomous AI content system that generates 3 revenue streams 24/7**

Build once. Generate forever. Three automated income pipelines powered by LLMs.

```
                      ┌─────────────────┐
                      │  Content Factory │
                      │  (Orchestrator)  │
                      └────────┬────────┘
                               │
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │  SEO Blog    │  │   YouTube    │  │   Digital    │
    │  Pipeline    │  │   Pipeline   │  │   Products   │
    ├──────────────┤  ├──────────────┤  ├──────────────┤
    │• Keywords    │  │• Scripts     │  │• Ebooks      │
    │• Content gen │  │• Voiceovers  │  │• Prompt packs│
    │• Affiliate   │  │• Thumbnails  │  │• Templates   │
    │• Auto-pub    │  │• SEO tags    │  │• Courses     │
    └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
           │                 │                  │
           ▼                 ▼                  ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │  Monetize    │  │  Monetize    │  │  Monetize    │
    │• Ads $20-50  │  │• AdSense     │  │• Gumroad     │
    │• Affiliates  │  │• Affiliates  │  │• LemonSqueezy│
    │• $5-15K/mo   │  │• Sponsors    │  │• $19-99 each │
    └──────────────┘  └──────────────┘  └──────────────┘
```

---

## 🚀 Quick Start

```bash
# 1. Clone and setup
git clone <your-repo-url> content-factory
cd content-factory
cp config/.env.example .env
# Edit .env with your API keys

# 2. Install dependencies
pip install httpx python-wordpress-xmlrpc

# 3. Run the full pipeline
python scripts/orchestrator.py
```

---

## 📦 What You Get

### 1. SEO Blog Pipeline (`blog/`)
Generates affiliate-optimized blog posts and publishes them automatically.

| Feature | File |
|---------|------|
| Keyword research (buyer intent) | `blog/seo-pipeline/keyword-research.py` |
| AI content writer | `blog/seo-pipeline/content-generator.py` |
| WordPress auto-publisher | `blog/seo-pipeline/auto-publisher.py` |
| Blog templates | `blog/templates/*.md` |
| 5 content types | best-of, comparison, review, guide, listicle |

**Revenue math:** 50K visitors/month × $12 RPM = $600 ads + $2,000+ affiliate = **$2,600+/mo**

### 2. Faceless YouTube Pipeline (`youtube/`)
Generates scripts for faceless YouTube channels optimized for retention.

| Feature | File |
|---------|------|
| Script writer | `youtube/video-pipeline/script-writer.py` |
| 4 niche profiles | finance, AI tools, history, self-improvement |
| Script templates | `youtube/templates/*.md` |
| Thumbnail generator | Built into script-writer |
| Revenue projections | Timeline from month 1 to year 2 |

**Revenue math:** 100K views/month × $12 RPM = **$1,200+/mo** AdSense + affiliates

### 3. Digital Products Pipeline (`digital-products/`)
Creates sellable digital products — build once, sell forever.

| Product | Price | Build Time | Est. Monthly |
|---------|-------|------------|-------------|
| Ebooks | $19-29 | 2-4 hrs | $1,900-2,900 |
| Prompt packs | $9-17 | 1 hr | $900-1,700 |
| Notion templates | $29-49 | 2 hrs | $2,900-4,900 |
| Mini-courses | $49-99 | 1-3 days | $4,900-9,900 |

---

## 💰 Monetization Strategy

### Blog Monetization
```
$20-50 RPM display ads  +  $50-500 per affiliate sale  +  Digital product sales
```

**Top niches by RPM:**
| Niche | RPM | Affiliate Avg |
|-------|-----|---------------|
| Personal Finance | $15-20 | $50-200 |
| Software Reviews | $12-18 | $50-300 (recurring) |
| AI Tools | $10-14 | $20-150 (recurring) |
| Health & Wealth | $10-15 | $10-100 |

### YouTube Monetization
```
AdSense ($12-18 RPM)  +  Affiliate links (20-40% recurring)  +  Sponsorships ($500-5K)
```

### Digital Products
```
Gumroad (3.5% + $0.30)  or  Lemon Squeezy (5% + $0.50)
```

---

## 🔧 Infrastructure

### Local Development
```bash
python scripts/orchestrator.py
```

### Docker (Production)
```bash
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

### n8n Workflows
Automated workflows in `infrastructure/n8n-workflows/`:
- `blog-to-youtube.json` — Auto-repurpose blog posts to YouTube scripts
- `stripe-delivery.json` — Auto-deliver digital products after payment

---

## 📊 Revenue Projection

| Month | Blog | YouTube | Products | Total |
|-------|------|---------|----------|-------|
| 1-3 | $0 | $0 | $200 | $200 |
| 4-6 | $300 | $200 | $800 | $1,300 |
| 7-12 | $2,000 | $1,500 | $2,000 | $5,500 |
| Year 2 | $8,000 | $5,000 | $5,000 | $18,000+ |

---

## 🗺️ Roadmap

- [ ] **Week 1:** Set up .env, run blog pipeline → publish 3 posts
- [ ] **Week 2:** Generate 5 YouTube scripts → record/assemble first video
- [ ] **Week 3:** Create and list 1 digital product on Gumroad
- [ ] **Week 4:** Set up n8n cron schedules for full automation
- [ ] **Month 2:** Scale to 3 blog posts/week + 2 YouTube videos/week
- [ ] **Month 3:** Add 2 more digital products, start email list
- [ ] **Month 6:** Full autonomous operation with weekly human review

---

## 📁 Project Structure

```
abetbrain-content-factory/
├── blog/                    # SEO Blog Pipeline
│   ├── seo-pipeline/        # Keyword research, content gen, publisher
│   ├── templates/           # Blog post templates (5 types)
│   └── wordpress-config/    # WordPress setup guide
├── youtube/                 # Faceless YouTube Pipeline
│   ├── video-pipeline/      # Script writer, SEO tag generator
│   ├── templates/           # Script template, thumbnail guide
│   └── niches/              # Niche-specific strategies
├── digital-products/        # Digital Products Creator
│   ├── product-generator/   # Ebook, prompt pack, template builder
│   └── templates/           # Sales copy, landing page templates
├── infrastructure/          # Docker, n8n workflows, deployment
│   ├── n8n-workflows/       # Pre-built automation workflows
│   └── docker-compose.yml   # Full stack deployment
├── scripts/                 # Core scripts
│   ├── orchestrator.py      # Master controller
│   ├── llm_client.py        # Unified LLM client (multi-provider)
│   └── deploy.sh            # One-click deployment
├── config/                  # Configuration
│   ├── .env.example         # All required API keys
│   └── llm-config.json      # Model routing per task
└── output/                  # Generated content
    ├── blog/
    ├── youtube/
    └── digital_products/
```

---

## 🔑 Required API Keys

| Service | Required For | Free Tier? |
|---------|-------------|------------|
| OpenAI / Anthropic / DeepSeek | Content generation | No (pay per token) |
| WordPress | Auto-publishing | Self-hosted |
| ElevenLabs | YouTube voiceovers | Limited free |
| Stripe | Digital product sales | Free to start |
| Gumroad/LemonSqueezy | Digital product hosting | Free to start |
| YouTube API | Auto-upload (future) | Free with quota |

---

## 📝 License

MIT — Build your autonomous content business and keep 100% of revenue.
