import datetime
import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

def get_weibo():
    r = requests.get("https://weibo.com/ajax/side/hotSearch", headers=HEADERS, timeout=15)
    r.raise_for_status()
    items = r.json().get("data", {}).get("realtime", [])[:20]
    return [(x.get("word", ""), x.get("num", 0), f"https://s.weibo.com/weibo?q={x.get('word','')}") for x in items]

def get_zhihu():
    r = requests.get("https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=20", headers=HEADERS, timeout=15)
    r.raise_for_status()
    items = r.json().get("data", [])
    res = []
    for x in items:
        t = x.get("target", {})
        res.append((t.get("title", ""), t.get("detail_text", ""), t.get("url", "")))
    return res

def get_baidu():
    r = requests.get("https://top.baidu.com/api/board?platform=wise&tab=realtime", headers=HEADERS, timeout=15)
    r.raise_for_status()
    cards = r.json().get("data", {}).get("cards", [])
    res = []
    if cards:
        for x in cards[0].get("content", [])[:20]:
            res.append((x.get("word", ""), x.get("hotScore", ""), x.get("url", "")))
    return res

def get_toutiao():
    r = requests.get("https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc", headers=HEADERS, timeout=15)
    r.raise_for_status()
    items = r.json().get("data", [])[:20]
    return [(x.get("Title", ""), x.get("HotValue", ""), x.get("Url", "")) for x in items]

SOURCES = [
    ("微博热搜", get_weibo),
    ("知乎热榜", get_zhihu),
    ("百度热搜", get_baidu),
    ("今日头条", get_toutiao),
]

def main():
    now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
    lines = [f"# 每日热榜 {now.strftime('%Y-%m-%d %H:%M')} (北京时间)", ""]
    for name, fn in SOURCES:
        lines.append(f"## {name}")
        lines.append("")
        try:
            items = fn()
            if not items:
                lines.append("- 暂无数据")
            for i, (title, hot, url) in enumerate(items, 1):
                title = (title or "").replace("\n", " ").strip()
                hot = str(hot or "").strip()
                if url:
                    lines.append(f"{i}. [{title}]({url}) - {hot}")
                else:
                    lines.append(f"{i}. {title} - {hot}")
        except Exception as e:
            lines.append(f"- 抓取失败: {e}")
        lines.append("")
    with open("hot.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("hot.md generated")

if __name__ == "__main__":
    main()
