import datetime
import requests

HEADERS = {"User-Agent": "DailyHistoryBot/1.0 (https://github.com/10xuefei/my-actions-demo)"}

def get_wiki_history(month, day):
    url = f"https://zh.wikipedia.org/api/rest_v1/feed/onthisday/events/{month}/{day}"
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    data = r.json()
    events = data.get("events", [])
    res = []
    for e in events[:15]:
        year = e.get("year", "")
        text = e.get("text", "")
        pages = e.get("pages", [])
        link = ""
        if pages:
            link = pages[0].get("content_urls", {}).get("desktop", {}).get("page", "")
        res.append((year, text, link))
    return res

def main():
    now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
    month, day = now.month, now.day
    lines = [f"# 历史上的今天 {now.strftime('%Y-%m-%d')}", ""]
    try:
        events = get_wiki_history(month, day)
        if not events:
            lines.append("- 暂无数据")
        for year, text, link in events:
            text = (text or "").replace("\n", " ").strip()
            if link:
                lines.append(f"- **{year}年**：[{text}]({link})")
            else:
                lines.append(f"- **{year}年**：{text}")
    except Exception as e:
        lines.append(f"- 抓取失败: {e}")
    with open("stories.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("stories.md generated")

if __name__ == "__main__":
    main()
