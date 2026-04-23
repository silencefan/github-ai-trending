import requests
import json
import os
from datetime import datetime, timedelta

FEISHU_APP_ID = os.environ["FEISHU_APP_ID"]
FEISHU_APP_SECRET = os.environ["FEISHU_APP_SECRET"]
FEISHU_OPEN_ID = os.environ["FEISHU_OPEN_ID"]

AI_KEYWORDS = [
    "llm", "gpt", "ai", "machine-learning", "deep-learning", "neural",
    "transformer", "diffusion", "agent", "rag", "embedding", "nlp",
    "computer-vision", "generative", "chatbot", "fine-tuning", "lora",
    "inference", "openai", "anthropic", "langchain", "llamaindex",
    "stable-diffusion", "comfyui", "ollama", "vllm", "mlops",
]


def get_tenant_token():
    r = requests.post(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        json={"app_id": FEISHU_APP_ID, "app_secret": FEISHU_APP_SECRET},
    )
    return r.json()["tenant_access_token"]


def is_ai_related(repo):
    name = repo.get("name", "").lower()
    desc = (repo.get("description") or "").lower()
    topics = [t.lower() for t in repo.get("topics", [])]
    text = f"{name} {desc} {' '.join(topics)}"
    return any(kw in text for kw in AI_KEYWORDS)


def fetch_trending_repos():
    since = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")
    repos = []
    for page in range(1, 4):
        r = requests.get(
            "https://api.github.com/search/repositories",
            params={
                "q": f"created:>{since} stars:>50",
                "sort": "stars",
                "order": "desc",
                "per_page": 100,
                "page": page,
            },
            headers={"Accept": "application/vnd.github.v3+json"},
        )
        if r.status_code != 200:
            break
        repos.extend(r.json().get("items", []))
    return [r for r in repos if is_ai_related(r)]


def fetch_hot_existing_repos():
    since = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%d")
    r = requests.get(
        "https://api.github.com/search/repositories",
        params={
            "q": f"pushed:>{since} stars:>1000 topic:machine-learning OR topic:deep-learning OR topic:llm OR topic:ai OR topic:artificial-intelligence",
            "sort": "stars",
            "order": "desc",
            "per_page": 30,
        },
        headers={"Accept": "application/vnd.github.v3+json"},
    )
    if r.status_code != 200:
        return []
    return r.json().get("items", [])


def build_card(new_repos, hot_repos):
    today = datetime.now().strftime("%Y-%m-%d")
    elements = [
        {
            "tag": "markdown",
            "content": f"📅 **{today}**\n\n数据来源：GitHub API，每日自动更新",
        },
        {"tag": "hr"},
    ]

    if new_repos:
        elements.append({
            "tag": "markdown",
            "content": "## 🔥 本周新星（新创建 + 高增长）",
        })
        for repo in new_repos[:10]:
            lang = repo.get("language") or "N/A"
            stars = repo["stargazers_count"]
            desc = (repo.get("description") or "暂无描述")[:100]
            elements.append({
                "tag": "markdown",
                "content": (
                    f"**[{repo['full_name']}]({repo['html_url']})**\n"
                    f"⭐ {stars} | 🔤 {lang}\n"
                    f"{desc}"
                ),
            })
            elements.append({"tag": "hr"})

    if hot_repos:
        elements.append({
            "tag": "markdown",
            "content": "## 📈 活跃老牌项目（近24h有更新）",
        })
        for repo in hot_repos[:10]:
            lang = repo.get("language") or "N/A"
            stars = repo["stargazers_count"]
            desc = (repo.get("description") or "暂无描述")[:100]
            elements.append({
                "tag": "markdown",
                "content": (
                    f"**[{repo['full_name']}]({repo['html_url']})**\n"
                    f"⭐ {stars} | 🔤 {lang}\n"
                    f"{desc}"
                ),
            })
            elements.append({"tag": "hr"})

    if not new_repos and not hot_repos:
        elements.append({
            "tag": "markdown",
            "content": "今天没有发现新的热门 AI 项目，明天再看看 🤷",
        })

    return {
        "config": {"wide_screen_mode": True},
        "header": {
            "title": {"tag": "plain_text", "content": "🤖 GitHub AI 热门项目日报"},
            "template": "blue",
        },
        "elements": elements,
    }


def send_feishu_card(token, card):
    r = requests.post(
        "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={
            "receive_id": FEISHU_OPEN_ID,
            "msg_type": "interactive",
            "content": json.dumps(card),
        },
    )
    print(f"Send result: {r.json()}")
    return r.json()


def main():
    print("Fetching trending AI repos...")
    new_repos = fetch_trending_repos()
    print(f"Found {len(new_repos)} new AI repos")

    print("Fetching hot existing AI repos...")
    hot_repos = fetch_hot_existing_repos()
    print(f"Found {len(hot_repos)} hot existing repos")

    card = build_card(new_repos, hot_repos)
    token = get_tenant_token()
    send_feishu_card(token, card)
    print("Done!")


if __name__ == "__main__":
    main()
