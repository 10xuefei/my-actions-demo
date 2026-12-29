import datetime
import feedparser

FEEDS = {
    "36氪": "https://36kr.com/feed",
    "少数派": "https://sspai.com/feed",
    "虎嗅": "https://www.huxiu.com/rss/0.xml",
    "澎湃新闻": "https://www.thepaper.cn/rss_newsList.jsp",
    "阮一峰博客": "https://www.ruanyifeng.com/blog/atom.xml",
}
}

def main():
    now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
    lines = [f"# 每日选题简报 {now.strftime('%Y-%m-%d %H:%M')} (北京时间)", ""]
    for name, url in FEEDS.items():
        lines.append(f"## {name}")
        lines.append("")
        try:
            feed = feedparser.parse(url)
            entries = feed.entries[:10]
            if not entries:
                lines.append("- 暂无数据")
            for e in entries:
                title = (e.get("title", "") or "").replace("\n", " ").strip()
                link = e.get("link", "")
                summary = (e.get("summary", "") or "").replace("\n", " ").strip()[:120]
                lines.append(f"- [{title}]({link})")
                if summary:
                    lines.append(f"  - {summary}")
        except Exception as ex:
            lines.append(f"- 抓取失败: {ex}")
        lines.append("")
    with open("brief.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("brief.md generated")

if __name__ == "__main__":
    main()
