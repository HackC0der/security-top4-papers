#!/usr/bin/env uv run
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "requests>=2.28",
#     "beautifulsoup4>=4.11",
# ]
# ///
"""
ACM CCS 论文PDF链接爬虫

逐年适配不同版式的 accepted papers 页面。当前支持:
  - 2023: 页面直接包含 DOI 链接
  - 2024: 页面只列标题，通过 Crossref API 检索 DOI

用法:
  uv run ccs_pdf_crawler.py

输出:
  CCS{year}-Paper-Link.txt  (第一行为论文总数，每行: 论文名,PDF链接)
"""

import os
import re
import time
import random
import urllib.parse
import requests
from bs4 import BeautifulSoup

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# 逐年解析器
# ---------------------------------------------------------------------------

def parse_ccs2023(html: str) -> list[tuple[str, str]]:
    """CCS 2023: 页面直接包含 ACM DOI 链接 → [(标题, DOI 链接)]"""
    soup = BeautifulSoup(html, "html.parser")
    papers: list[tuple[str, str]] = []
    for a in soup.select("h5 a[href*='dl.acm.org/doi/']"):
        href = a.get("href", "")
        title = a.get_text(strip=True)
        if not title or not href:
            continue
        if "/proceedings/" in href:
            continue
        papers.append((title, href))
    return papers


def parse_ccs2024(html: str) -> list[str]:
    """CCS 2024: 页面只列标题(表格) → [标题, ...] (需进一步检索 DOI)"""
    soup = BeautifulSoup(html, "html.parser")
    titles: list[str] = []
    for row in soup.find_all("tr"):
        tds = row.find_all("td")
        if len(tds) >= 1:
            title = tds[0].get_text(strip=True)
            if title:
                titles.append(title)
    return titles


def parse_ccs2025(text: str) -> list[tuple[str, str]]:
    """CCS 2025: JSON 数据包含 title 和 url (ACM DOI 链接) → [(标题, DOI 链接)]"""
    data = json.loads(text)
    papers: list[tuple[str, str]] = []
    for cycle in ("firstCycle", "secondCycle"):
        for paper in data.get(cycle, []):
            title = paper.get("title", "")
            url = paper.get("url", "")
            if title and url:
                papers.append((title, url))
    return papers


# ---------------------------------------------------------------------------
# DOI 检索 (通过 Crossref API)
# ---------------------------------------------------------------------------

CROSSREF_API = "https://api.crossref.org/works"


def search_doi(title: str, max_retries: int = 5, year: int | None = None) -> str | None:
    """通过 Crossref API 搜索论文标题 → 返回 DOI 字符串 (如 10.1145/3658644.3670267) 或 None

    使用 container-title 过滤，仅返回当年 CCS 论文集的结果，大幅降低误匹配率。
    """
    container_filter = (
        "container-title:Proceedings of the 2024 on ACM SIGSAC Conference "
        "on Computer and Communications Security"
    )
    params = {
        "query.title": title,
        "filter": container_filter,
        "rows": 5,
    }
    headers = {
        "User-Agent": "CCS-PDF-Crawler/1.0 (mailto:crawler@example.com)",
    }

    for attempt in range(max_retries):
        try:
            time.sleep(random.uniform(1.5, 3.0))
            r = requests.get(CROSSREF_API, params=params, headers=headers, timeout=20)
            if r.status_code == 429:
                wait = (attempt + 1) * 5
                print(f"[429 限流] 等待 {wait}s...", end=" ", flush=True)
                time.sleep(wait)
                continue
            r.raise_for_status()
            data = r.json()
            break
        except requests.Timeout:
            print(f"[超时] 重试 {attempt+1}/{max_retries}")
            continue
        except requests.RequestException as e:
            if attempt < max_retries - 1:
                wait = (attempt + 1) * 3
                print(f"[重试 {attempt+1}/{max_retries}] {e}, 等待 {wait}s")
                time.sleep(wait)
                continue
            return None
    else:
        return None

    items = data.get("message", {}).get("items", [])
    # 容器已过滤，直接取第一个匹配结果
    for item in items:
        doi = item.get("DOI", "")
        if doi:
            return doi

    return None


# ---------------------------------------------------------------------------
# 会议注册表: year → (url, parser, [是否需要检索 DOI])
# ---------------------------------------------------------------------------

CONFERENCES: dict[int, tuple[str, callable, bool]] = {
    2023: (
        "https://www.sigsac.org/ccs/CCS2023/tocs/tocs-ccs23.html",
        parse_ccs2023,
        False,  # 页面已含 DOI 链接
    ),
    2024: (
        "https://www.sigsac.org/ccs/CCS2024/program/accepted-papers.html",
        parse_ccs2024,
        True,   # 需通过 Crossref 检索 DOI
    ),
    2025: (
        "https://www.sigsac.org/ccs/CCS2025/assets/accepted-papers.json",
        parse_ccs2025,
        False,  # JSON 已含 DOI 链接
    ),
}


def doi_to_pdf_url(doi: str) -> str:
    """将 DOI 字符串 (10.1145/...) 转换为 ACM PDF 下载链接"""
    return f"https://dl.acm.org/doi/pdf/{doi}?download=true"


# ---------------------------------------------------------------------------
# 通用工具
# ---------------------------------------------------------------------------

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


def crawl_year(year: int) -> list[tuple[str, str]]:
    """爬取指定年份的 CCS 论文 → [(标题, PDF 链接), ...]"""
    if year not in CONFERENCES:
        print(f"  [错误] 尚未支持 {year} 年的爬取")
        return []

    url, parser, needs_doi = CONFERENCES[year]
    print(f"\n  获取论文列表: {url}")
    html = fetch(url)
    if not html:
        print(f"  [错误] 无法获取论文列表页")
        return []

    parsed = parser(html)
    print(f"  找到 {len(parsed)} 篇论文")
    if not parsed:
        return []

    results: list[tuple[str, str]] = []
    total = len(parsed)

    if needs_doi:
        # 模式 B: 标题列表 → 逐个检索 DOI
        for i, title in enumerate(parsed, 1):
            print(f"  [{i}/{total}] 检索 DOI...", end=" ", flush=True)
            doi = search_doi(title)
            if doi:
                pdf_url = doi_to_pdf_url(doi)
                results.append((title, pdf_url))
                print(f"OK {doi}")
            else:
                results.append((title, ""))
                print("未找到")
    else:
        # 模式 A: 解析器已返回 (标题, DOI 链接)
        for i, (title, doi_url) in enumerate(parsed, 1):
            pdf_url = doi_to_pdf_url(doi_url)
            results.append((title, pdf_url))
            if i % 50 == 0:
                print(f"  [{i}/{total}] ...")
            time.sleep(random.uniform(0.3, 0.8))

    return results


def save_results(year: int, results: list[tuple[str, str]]):
    valid = [(t, u) for t, u in results if u]
    filename = os.path.join(PROJECT_DIR, f"CCS{year}-Paper-Link.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"{len(valid)}\n")
        for title, url in valid:
            f.write(f"{title}\t{url}\n")
    print(f"\n  已保存 {len(valid)} 个PDF链接 -> {filename}")
    return filename


def main():
    print("=" * 60)
    print("ACM CCS 论文PDF链接爬虫")
    print("=" * 60)

    years = sorted(CONFERENCES.keys())
    for year in years:
        print(f"\n{'=' * 50}")
        print(f"  开始爬取 ACM CCS {year}")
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
