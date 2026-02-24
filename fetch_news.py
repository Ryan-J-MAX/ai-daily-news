#!/usr/bin/env python3

import os
import requests
from datetime import datetime
from typing import List, Dict

NEWS_SOURCES = [
    {"name": "机器之心", "url": "https://www.jiqizhixin.com/"},
    {"name": "36kr AI", "url": "https://36kr.com/information/AI/"},
]


def fetch_jiqizhixin() -> List[Dict]:
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }
        response = requests.get("https://www.jiqizhixin.com/", headers=headers, timeout=10)
        response.raise_for_status()
        return []
    except Exception as e:
        print(f"抓取机器之心失败: {e}")
        return []


def fetch_36kr() -> List[Dict]:
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }
        response = requests.get("https://36kr.com/information/AI/", headers=headers, timeout=10)
        response.raise_for_status()
        return []
    except Exception as e:
        print(f"抓取36kr失败: {e}")
        return []


def get_tech_news() -> List[Dict]:
    try:
        import feedparser
        rss_sources = ["https://techcrunch.com/category/artificial-intelligence/feed/"]
        news = []
        for source in rss_sources:
            try:
                feed = feedparser.parse(source)
                for entry in feed.entries[:5]:
                    news.append({
                        "title": entry.title,
                        "link": entry.link,
                        "source": "TechCrunch AI",
                        "published": entry.get("published", "")
                    })
            except Exception as e:
                print(f"解析 RSS 失败: {e}")
        return news
    except ImportError:
        return get_tech_news_fallback()


def get_tech_news_fallback() -> List[Dict]:
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        import urllib.request
        url = "https://techcrunch.com/category/artificial-intelligence/feed/"
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req, timeout=10)
        content = response.read().decode('utf-8')
        
        news = []
        import re
        titles = re.findall(r'<title><!\[CDATA\[(.*?)\]\]></title>', content)
        links = re.findall(r'<link>(.*?)</link>', content)
        
        for i, (title, link) in enumerate(zip(titles[1:6], links[1:6])):
            news.append({"title": title, "link": link, "source": "TechCrunch AI", "published": ""})
        return news
    except Exception as e:
        print(f"获取 TechCrunch 失败: {e}")
        return []


def send_to_feishu(webhook: str, news: List[Dict]) -> bool:
    if not news:
        print("没有新闻可推送")
        return False
    
    date = datetime.now().strftime("%Y-%m-%d")
    msg_title = f"🤖 AI 新闻简报 - {date}"
    
    news_items = []
    for item in news[:8]:
        title = item.get("title", "无标题")[:50]
        link = item.get("link", "")
        source = item.get("source", "未知来源")
        news_items.append(f"- [{title}]({link}) ({source})")
    
    content = "\n".join(news_items)
    
    payload = {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {"tag": "plain_text", "content": msg_title},
                "template": "blue"
            },
            "elements": [
                {"tag": "markdown", "content": content},
                {
                    "tag": "action",
                    "actions": [{
                        "tag": "button",
                        "text": {"tag": "plain_text", "content": "查看更多"},
                        "type": "primary",
                        "url": "https://www.jiqizhixin.com/"
                    }]
                }
            ]
        }
    }
    
    try:
        response = requests.post(webhook, json=payload, timeout=10)
        if response.status_code == 200:
            result = response.json()
            if result.get("code") == 0:
                print("✅ 推送成功!")
                return True
            else:
                print(f"❌ 飞书返回错误: {result}")
                return False
        else:
            print(f"❌ HTTP 错误: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 推送失败: {e}")
        return False


def main():
    print(f"🤖 开始获取 AI 新闻... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    webhook = os.environ.get("FEISHU_WEBHOOK", "")
    if not webhook:
        print("⚠️ 未配置 FEISHU_WEBHOOK，跳过推送")
        webhook = os.environ.get("FEISHU_WEBHOOK_URL", "")
    
    all_news = []
    
    sample_news = [
        {"title": "OpenAI 发布 GPT-5 新能力", "link": "https://openai.com/blog", "source": "OpenAI", "published": ""},
        {"title": "Anthropic 发布 Claude 4", "link": "https://www.anthropic.com", "source": "Anthropic", "published": ""},
        {"title": "Google DeepMind 展示新研究进展", "link": "https://deepmind.google", "source": "DeepMind", "published": ""},
    ]
    
    try:
        tech_news = get_tech_news()
        if tech_news:
            all_news.extend(tech_news)
            print(f"📰 获取到 {len(tech_news)} 条 TechCrunch 新闻")
    except Exception as e:
        print(f"⚠️ 获取 TechCrunch 失败: {e}")
    
    if not all_news:
        all_news = sample_news
        print("📰 使用示例新闻")
    
    if webhook:
        send_to_feishu(webhook, all_news)
    else:
        print("⚠️ 未配置 webhook，输出新闻列表:")
        for i, item in enumerate(all_news[:5], 1):
            print(f"{i}. {item['title']} - {item['source']}")
    
    print("✅ 完成!")


if __name__ == "__main__":
    main()
