#!/usr/bin/env uv run
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "requests>=2.28",
#     "beautifulsoup4>=4.11",
# ]
# ///
"""
IEEE S&P 论文PDF链接爬虫

策略:
  1) 通过 IEEE Xplore REST API 批量搜索指定年份的 S&P 论文题录
     (使用 publicationTitle 过滤, 分页拉取全部记录)
  2) 解析 accepted-papers 页面, 逐一匹配 API 记录获取 PDF 链接
  3) 未匹配到的论文降级为单篇标题搜索

用法:
  uv run sp_pdf_crawler.py

输出:
  SP{year}-Paper-Link.txt  (第一行为论文总数，每行: 论文名,PDF链接)
"""

import os
import re
import time
import random
import unicodedata
import requests
from bs4 import BeautifulSoup

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# IEEE Xplore REST API
# ---------------------------------------------------------------------------

IEEE_SEARCH_URL = "https://ieeexplore.ieee.org/rest/search"

API_HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Referer": "https://ieeexplore.ieee.org/",
}

PUBLICATION_QUERIES: dict[int, str] = {
    2023: '"2023 IEEE Symposium on Security and Privacy"',
    2024: '"2024 IEEE Symposium on Security and Privacy"',
    2025: '"2025 IEEE Symposium on Security and Privacy"',
}


def fetch_all_ieee_records(year: int) -> dict[str, str]:
    """通过出版标题批量搜索, 返回 {title: pdf_url} 映射"""
    query = PUBLICATION_QUERIES.get(year)
    if not query:
        return {}

    all_records: list[dict] = []
    page = 1
    total = None

    while True:
        payload = {
            "newsearch": True,
            "queryText": query,
            "highlight": False,
            "returnFacets": ["ALL"],
            "returnType": "SEARCH",
            "matchPubs": True,
            "pageNumber": page,
            "pageSize": 100,
        }
        try:
            time.sleep(random.uniform(1.0, 1.5))
            r = requests.post(IEEE_SEARCH_URL, json=payload, headers=API_HEADERS, timeout=30)
            r.raise_for_status()
            data = r.json()
            if total is None:
                total = data.get("totalRecords", 0)
            records = data.get("records", [])
            if not records:
                break
            all_records.extend(records)
            if len(all_records) >= total:
                break
            page += 1
        except requests.RequestException as e:
            print(f"  [IEEE API 错误] 第 {page} 页: {e}")
            break

    result: dict[str, str] = {}
    for rec in all_records:
        title = rec.get("articleTitle", "")
        pdf = rec.get("pdfLink", "")
        if title and pdf:
            result[title] = f"https://ieeexplore.ieee.org{pdf}"
    return result


def search_pdf_link(title: str, max_retries: int = 3) -> str | None:
    """单篇标题搜索 — 作为批量搜索的降级方案"""
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
        "Referer": "https://ieeexplore.ieee.org/",
    }

    def _search(query: str) -> str | None:
        payload = {
            "newsearch": True,
            "queryText": query,
            "highlight": True,
            "returnFacets": ["ALL"],
            "returnType": "SEARCH",
            "matchPubs": True,
        }
        for attempt in range(max_retries):
            try:
                time.sleep(random.uniform(1.5, 2.5))
                r = requests.post(IEEE_SEARCH_URL, json=payload, headers=headers, timeout=20)
                if r.status_code == 429:
                    wait = (attempt + 1) * 5
                    print(f"[429 限流] 等待 {wait}s...", end=" ", flush=True)
                    time.sleep(wait)
                    continue
                r.raise_for_status()
                data = r.json()
                for rec in data.get("records", []):
                    pdf_link = rec.get("pdfLink", "")
                    if pdf_link:
                        return f"https://ieeexplore.ieee.org{pdf_link}"
                return None
            except requests.Timeout:
                print(f"[超时] 重试 {attempt+1}/{max_retries}")
                continue
            except requests.RequestException as e:
                if attempt < max_retries - 1:
                    wait = (attempt + 1) * 3
                    print(f"[重试 {attempt+1}/{max_retries}] {e}, 等待 {wait}s")
                    time.sleep(wait)
        return None

    import html as html_mod
    clean = html_mod.unescape(title)
    clean = clean.replace("“", "'").replace("”", "'")
    clean = clean.replace("‘", "'").replace("’", "'")
    clean = clean.replace("–", "-").replace("—", "--")
    result = _search(clean)
    if result:
        return result

    if ":" in clean:
        short = clean.split(":")[0].strip()
        result = _search(short)
        if result:
            return result

    return None


# ---------------------------------------------------------------------------
# 页面解析
# ---------------------------------------------------------------------------

def _normalize(text: str) -> str:
    """去重音、小写、去非字母数字 — 用于标题模糊匹配"""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]", "", text.lower())


def parse_sp_papers(html: str) -> list[str]:
    """S&P accepted-papers 页面: 标题在 div.list-group-item → b 标签中"""
    soup = BeautifulSoup(html, "html.parser")
    titles: list[str] = []
    for item in soup.find_all("div", class_="list-group-item"):
        b_tag = item.find("b")
        if b_tag:
            title = b_tag.get_text(strip=True)
            if title:
                titles.append(title)
    return titles


# ---------------------------------------------------------------------------
# 会议注册表
# ---------------------------------------------------------------------------

CONFERENCES: dict[int, tuple[str, callable]] = {
    2023: (
        "https://sp2023.ieee-security.org/program-papers.html",
        parse_sp_papers,
    ),
    2024: (
        "https://sp2024.ieee-security.org/accepted-papers.html",
        parse_sp_papers,
    ),
    2025: (
        "https://sp2025.ieee-security.org/accepted-papers.html",
        parse_sp_papers,
    ),
    2026: (
        "https://sp2026.ieee-security.org/accepted-papers.html",
        parse_sp_papers,
    ),
}


def fetch(url, retries=3):
    for attempt in range(retries):
        try:
            time.sleep(random.uniform(1.0, 2.0))
            r = requests.get(url, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml",
            }, timeout=30)
            r.raise_for_status()
            # 页面声明 charset=UTF-8 但 response headers 不含编码, 强制使用 UTF-8
            r.encoding = "utf-8"
            return r.text
        except requests.RequestException as e:
            print(f"  [重试 {attempt + 1}/{retries}] {e}")
            if attempt < retries - 1:
                time.sleep(random.uniform(2.0, 4.0))
    return None


def crawl_year(year: int) -> list[tuple[str, str]]:
    if year not in CONFERENCES:
        print(f"  [错误] 尚未支持 {year} 年的爬取")
        return []

    url, parser = CONFERENCES[year]
    print(f"\n  获取论文列表: {url}")
    html = fetch(url)
    if not html:
        print(f"  [错误] 无法获取论文列表页")
        return []

    titles = parser(html)
    if not titles:
        return []

    # Step 1: 批量获取 IEEE Xplore 记录
    print(f"  批量搜索 IEEE Xplore ({year})...", flush=True)
    ieee_map = fetch_all_ieee_records(year)
    print(f"  获取到 {len(ieee_map)} 条 IEEE 记录", flush=True)

    # Step 2: 构建标准名索引
    ieee_norm: dict[str, str] = {}
    for ieee_title, pdf_url in ieee_map.items():
        ieee_norm[_normalize(ieee_title)] = pdf_url

    results: list[tuple[str, str]] = []
    total = len(titles)
    fallback_count = 0

    for i, title in enumerate(titles, 1):
        n = _normalize(title)
        if n in ieee_norm:
            results.append((title, ieee_norm[n]))
            if i % 30 == 0:
                print(f"  [{i}/{total}] ... {len(results)} OK")
        else:
            # Step 3: 降级为单篇搜索
            fallback_count += 1
            print(f"  [{i}/{total}] 降级搜索...", end=" ", flush=True)
            pdf_url = search_pdf_link(title)
            if pdf_url:
                results.append((title, pdf_url))
                print("OK")
            else:
                results.append((title, ""))
                print("未找到")

    if fallback_count:
        print(f"  共 {fallback_count} 篇降级搜索 ({total - fallback_count - sum(1 for _, u in results if not u)}/{fallback_count} 成功)")

    return results


def save_results(year: int, results: list[tuple[str, str]]):
    valid = [(t, u) for t, u in results if u]
    filename = os.path.join(PROJECT_DIR, f"SP{year}-Paper-Link.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"{len(valid)}\n")
        for title, url in valid:
            f.write(f"{title}\t{url}\n")
    print(f"\n  已保存 {len(valid)} 个PDF链接 -> {filename}")
    return filename


def main():
    print("=" * 60)
    print("IEEE S&P 论文PDF链接爬虫")
    print("=" * 60)

    years = sorted(CONFERENCES.keys())
    for year in years:
        print(f"\n{'=' * 50}")
        print(f"  开始爬取 IEEE S&P {year}")
        print(f"{'=' * 50}")
        try:
            pdf_links = crawl_year(year)
            if pdf_links:
                save_results(year, pdf_links)
        except Exception as e:
            print(f"  [错误] 爬取 {year} 年时出错: {e}")

        if year != years[-1]:
            delay = random.uniform(3.0, 5.0)
            print(f"  等待 {delay:.1f} 秒...")
            time.sleep(delay)

    print(f"\n{'=' * 60}")
    print("所有年份爬取完成！")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
