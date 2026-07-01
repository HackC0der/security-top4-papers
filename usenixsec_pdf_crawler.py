#!/usr/bin/env uv run
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "requests>=2.28",
#     "beautifulsoup4>=4.11",
# ]
# ///

"""
USENIX Security 论文PDF链接爬虫 - 爬取2023~2026年各轮次论文PDF链接

用法:
  uv run usenixsec_pdf_crawler.py

输出:
  USENIXSEC2023-summer-Paper-Link.txt
  USENIXSEC2023-fall-Paper-Link.txt
  USENIXSEC2024-summer-Paper-Link.txt
  USENIXSEC2024-fall-Paper-Link.txt
  USENIXSEC2025-cycle1-Paper-Link.txt
  USENIXSEC2026-cycle1-Paper-Link.txt
  每个文件第一行为论文总数，每行: 论文名,PDF链接
"""

import os
import sys
import time
import random
import requests
from bs4 import BeautifulSoup

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# 要爬取的会议列表: (年份, 轮次标签, URL)
CONFERENCES = [
    (2023, "summer", "https://www.usenix.org/conference/usenixsecurity23/summer-accepted-papers"),
    (2023, "fall",   "https://www.usenix.org/conference/usenixsecurity23/fall-accepted-papers"),
    (2024, "summer", "https://www.usenix.org/conference/usenixsecurity24/summer-accepted-papers"),
    (2024, "fall",   "https://www.usenix.org/conference/usenixsecurity24/fall-accepted-papers"),
    (2025, "cycle1", "https://www.usenix.org/conference/usenixsecurity25/cycle1-accepted-papers"),
    (2026, "cycle1", "https://www.usenix.org/conference/usenixsecurity26/cycle1-accepted-papers"),
]


def get_headers():
    return {
        "User-Agent": random.choice([
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        ]),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }


def fetch(url, retries=3):
    for attempt in range(retries):
        try:
            time.sleep(random.uniform(1.0, 2.5))
            r = requests.get(url, headers=get_headers(), timeout=30)
            r.raise_for_status()
            return r.text
        except requests.RequestException as e:
            print(f"  [重试 {attempt + 1}/{retries}] {e}")
            if attempt < retries - 1:
                time.sleep(random.uniform(2.0, 4.0))
    return None


def get_paper_links(url):
    """从accepted-papers页面获取所有论文详情页链接"""
    html = fetch(url)
    if not html:
        print(f"  [错误] 无法获取论文列表页")
        return []

    soup = BeautifulSoup(html, "html.parser")
    papers = set()
    for a in soup.select("div.field-name-field-session-papers a"):
        href = a.get("href", "")
        text = a.get_text(strip=True)
        if text and "/presentation/" in href:
            papers.add((text, href))

    print(f"  找到 {len(papers)} 篇论文")
    return sorted(papers, key=lambda x: x[0])


def get_pdf_url(detail_path):
    """从论文详情页提取主PDF链接（取第一个span.file a）"""
    url = f"https://www.usenix.org{detail_path}"
    html = fetch(url)
    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")
    pdf_link = soup.select_one("span.file a")
    if pdf_link:
        return pdf_link.get("href", "")

    return None


def crawl_conference(year, label, url):
    """爬取指定会议轮次的所有论文PDF链接"""
    print(f"\n  获取论文列表: {url}")
    papers = get_paper_links(url)
    if not papers:
        return []

    results = []
    total = len(papers)
    for i, (title, path) in enumerate(papers, 1):
        print(f"  [{i}/{total}] 获取PDF链接...", end=" ", flush=True)
        pdf_url = get_pdf_url(path)
        if pdf_url:
            results.append((title, pdf_url))
            print("OK")
        else:
            results.append((title, ""))
            print("未找到")
        if i % 20 == 0 and i < total:
            time.sleep(random.uniform(2.0, 4.0))

    return results


def save_results(year, label, results):
    """保存为 USENIXSEC{year}-{label}-Paper-Link.txt，每行: 论文名,链接"""
    valid = [(t, u) for t, u in results if u]
    filename = os.path.join(PROJECT_DIR, f"USENIXSEC{year}-{label}-Paper-Link.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"{len(valid)}\n")
        for title, url in valid:
            f.write(f"{title}\t{url}\n")
    print(f"\n  已保存 {len(valid)} 个PDF链接 -> {filename}")
    return filename


def main():
    print("=" * 60)
    print("USENIX Security 论文PDF链接爬虫 (2023-2026)")
    print("=" * 60)

    for i, (year, label, url) in enumerate(CONFERENCES):
        print(f"\n{'=' * 50}")
        print(f"  开始爬取 USENIX Security {year} {label}")
        print(f"{'=' * 50}")
        try:
            pdf_urls = crawl_conference(year, label, url)
            if pdf_urls:
                save_results(year, label, pdf_urls)
        except Exception as e:
            print(f"  [错误] 爬取出错: {e}")

        if i < len(CONFERENCES) - 1:
            delay = random.uniform(3.0, 5.0)
            print(f"  等待 {delay:.1f} 秒...")
            time.sleep(delay)

    print(f"\n{'=' * 60}")
    print("所有爬取完成！")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
