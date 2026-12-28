import datetime
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
}

def get_weibo():
    # 换移动端热榜接口
    url = "https://m.weibo.cn/api/container/getIndex?containerid=106003type%3D25%26t%3D3%26disable_hot%3D1%26filter_type%3Drealtimehot"
    h = {**HEADERS, "Referer": "https://m.weibo.cn/"}
    r = requests.get(url, headers=h, timeout=15)
    r.raise_for_status()
    cards = r.json().get("data", {}).get("cards", [])
    res = []
    for c in cards:
        for item in c.get("card_group", []):
            if item.get("desc"):
                word = item.get("desc", "")
                hot = item.get("desc_extr", "")
                res.append((word, hot, f"https://s.weibo.com/weibo?q={word}"))
    return res[:20]

def get_zhihu():
    url = "https://api.zhihu.com/topstory/hot-list"
    h = {**HEADERS, "Referer": "https://www.zhihu.com/hot"}
    r = requests.get(url, headers=h, timeout=15)
    r.raise_for_status()
    items = r.json().get("data", [])
    res = []
    for x in items:
        t = x.get("target", {})
        title = t.get("title", "")
        url2 = t.get("url", "").replace("api.zhihu.com/questions", "www.zhihu.com/question")
        detail = t.get("metrics", "")
        res.append((title, detail, url2))
    return res[:20]

def get_baidu():
    url = "https://top.baidu.com/board?tab=realtime"
    h = {**HEADERS, "Referer": "https://top.baidu.com/"}
    r = requests.get(url, headers=h, timeout=15)
    r.raise_for_status()
    # 从 HTML 里正则抓
    import re, json
    m = re.search(r'<!--s-data:(.*?)-->', r.text)
    if m:
        data = json.loads(m.group(1))
        items = data.get("data", {}).get("cards", [])[0].get("content", [])
        res = [(x.get("word", ""), x.get("hotScore", ""), x.get("url", "")) for x in items[:20]]
        return res
    return []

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
