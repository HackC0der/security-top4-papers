#!/usr/bin/env uv run
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "requests>=2.28",
#     "beautifulsoup4>=4.11",
# ]
# ///

"""
NDSS论文PDF链接爬虫 - 爬取2023~2026年NDSS论文PDF链接

用法:
  uv run ndss_pdf_crawler.py

输出:
  ./NDSS2023-Paper-Link.txt   (第一行为论文总数，每行一个PDF链接)
  ./NDSS2024-Paper-Link.txt
  ./NDSS2025-Paper-Link.txt
  ./NDSS2026-Paper-Link.txt
"""

import os
import sys
import time
import random
import requests
from bs4 import BeautifulSoup

# 项目根目录
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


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


def get_paper_links(year):
    """从 accepted-papers 页面获取所有论文 (标题, 详情页链接)"""
    list_url = f"https://www.ndss-symposium.org/ndss{year}/accepted-papers/"
    print(f"\n获取 {year} 年论文列表: {list_url}")
    html = fetch(list_url)
    if not html:
        print(f"  [错误] 无法获取论文列表页")
        return []

    soup = BeautifulSoup(html, "html.parser")
    items = soup.select("div.pt-cv-content-item h2.pt-cv-title a")
    papers = [(item.get_text(strip=True), item.get("href", "")) for item in items if item.get("href")]
    print(f"  找到 {len(papers)} 篇论文")
    return papers


def get_pdf_url(detail_url):
    """从论文详情页提取PDF链接"""
    html = fetch(detail_url)
    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")
    pdf_btn = soup.select_one("a.pdf-button")
    if pdf_btn:
        return pdf_btn.get("href", "")

    # 后备：查找任意 .pdf 链接
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "paper.pdf" in href or href.endswith(".pdf"):
            return href
    return None


def crawl_year(year):
    """爬取指定年份的所有论文 (标题, PDF链接)"""
    papers = get_paper_links(year)
    if not papers:
        return []

    results = []
    total = len(papers)
    for i, (title, link) in enumerate(papers, 1):
        print(f"  [{i}/{total}] 获取PDF链接...", end=" ", flush=True)
        pdf_url = get_pdf_url(link)
        if pdf_url:
            results.append((title, pdf_url))
            print(f"OK")
        else:
            results.append((title, ""))
            print(f"未找到")
        if i % 20 == 0 and i < total:
            time.sleep(random.uniform(2.0, 4.0))

    return results


def save_results(year, results):
    """保存为 NDSS{year}-Paper-Link.txt，第一行为总数，每行: 论文名,链接"""
    valid = [(t, u) for t, u in results if u]
    filename = os.path.join(PROJECT_DIR, f"NDSS{year}-Paper-Link.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"{len(valid)}\n")
        for title, url in valid:
            f.write(f"{title}\t{url}\n")
    print(f"\n  已保存 {len(valid)} 个PDF链接 -> {filename}")
    return filename


def main():
    years = [2023, 2024, 2025, 2026]
    print("=" * 60)
    print("NDSS 论文PDF链接爬虫 (2023-2026)")
    print("=" * 60)

    for year in years:
        print(f"\n{'=' * 50}")
        print(f"  开始爬取 NDSS {year}")
        print(f"{'=' * 50}")
        try:
            pdf_urls = crawl_year(year)
            if pdf_urls:
                save_results(year, pdf_urls)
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
