# 四大安全顶会论文 PDF 链接收录

## 收录范围

| 会议 | 爬虫脚本 | 收录年份 | 链接来源 |
|------|---------|---------|---------|
| IEEE S&P | `sp_pdf_crawler.py` | 2023–2026 | IEEE Xplore REST API |
| ACM CCS | `ccs_pdf_crawler.py` | 2023–2025 | ACM DL / Crossref API |
| NDSS | `ndss_pdf_crawler.py` | 2023–2026 | NDSS Symposium 官网 |
| USENIX Security | `usenixsec_pdf_crawler.py` | 2023–2026 | USENIX.org 官网 |

## IEEE S&P

| 年份 | 论文总数 | 已收录 | 缺失 | 缺失原因 |
|------|---------|-------|------|---------|
| 2023 | 196 | 196 | 0 | — |
| 2024 | 261 | 260 | **1** | `INTFAIL: Using Spurious #VC Interrupts to Break AMD SEV-SNP` — 该论文在 IEEE Xplore 中无对应记录 |
| 2025 | 255 | 255 | 0 | — |
| 2026 | 254 | 102 | **152** | S&P 2026 于 2026 年 5 月举办，距现在仅约 2 个月，绝大多数论文尚未被 IEEE Xplore 收录 |

爬取策略: 通过 IEEE Xplore REST API 按出版标题 (`"2024 IEEE Symposium on Security and Privacy (SP)"`) 批量拉取全部论文题录，再与 accepted-papers 页面标题逐一匹配。未匹配到的论文降级为单篇标题搜索。

## ACM CCS

| 年份 | 已收录 | 数据来源 |
|------|-------|---------|
| 2023 | 292 | 官方 TOC 页面直接包含 ACM DOI 链接 |
| 2024 | 328 | 页面仅列标题，通过 Crossref API 检索 DOI |
| 2025 | 316 | 官方 JSON 端点直接包含 DOI 链接 |

说明:
- CCS 各年 accepted-papers 页面格式差异较大，采用逐年适配策略。所有 DOIs 通过 ACM DL 的 `https://dl.acm.org/doi/pdf/{DOI}?download=true` 转换为 PDF 下载链接。
- **CCS 2023** 的 292 篇中约含 **40 篇 Poster** 和 **3 篇 Demo**（共约 43 篇非长文），正式研究论文约 249 篇。这些 Poster/Demo 是官方 TOC 页面列出的内容，一并收录。

## NDSS

| 年份 | 已收录 |
|------|-------|
| 2023 | 94 |
| 2024 | 140 |
| 2025 | 211 |
| 2026 | 265 |

数据来源: NDSS Symposium 官网 `https://www.ndss-symposium.org/ndss{year}/accepted-papers/`。每篇论文页面包含直接 PDF 下载链接。

## USENIX Security

| 阶段 | 论文总数 | 已收录 | 缺失 |
|------|---------|-------|------|
| 2023-summer | 91 | 91 | 0 |
| 2023-fall | 155 | 155 | 0 |
| 2024-summer | 82 | 82 | 0 |
| 2024-fall | 145 | 145 | 0 |
| 2025-cycle1 | 245 | 245 | 0 |
| 2026-cycle1 | 162 | 156 | **6** |

缺失详情 (2026-cycle1):

| 论文 | 原因 |
|------|------|
| `DMGuard: Safeguarding Kernels from Physical-Page Use-After-Free Vulnerabilities` | USENIX 论文详情页尚无 PDF 链接 |
| `Estimating the Amount of Script-generated Traffic in a Mixture` | 同上 |
| `Sliding into the Flight Deck's DMs: Practical Message Attacks on CPDLC` | 同上 |
| `SONIC: Concurrent Oblivious RAM & Data Structures for Low-Latency and High-Throughput` | 同上 |
| `TAT: Attesting Trajectory Integrity of Industrial Robotic Arms` | 同上 |
| 另有 4 篇 "Paper Title Under Embargo" | 处于官方案件 embargo 状态，标题和 PDF 均未公开 |

USENIX Security 2026 各轮次论文的 PDF 链接通常随会议临近陆续开放，待后续重新爬取。

数据来源: USENIX.org 各轮次 accepted-papers 页面。

## 文件格式

所有 `{会议}{年份}-Paper-Link.txt` 文件格式一致:

```
第一行: 论文总数
后续每行: 论文标题\tPDF链接
```

字段之间使用 **制表符 (\t)** 分隔，避免论文标题中的逗号导致解析错误。

## 已知限制

1. **IEEE S&P 2026**: 约 152 篇论文尚未入库，待 IEEE Xplore 索引完成后需重新爬取
2. **IEEE S&P 2024**: `INTFAIL: Using Spurious #VC Interrupts to Break AMD SEV-SNP` 一篇在 IEEE Xplore 中无对应记录
3. **ACM CCS 2024**: 通过 Crossref API 检索 DOI，存在少量误匹配风险（已通过 DOI 序号连续性验证校正）
4. **ACM CCS 2026**: 尚未推出 accepted-papers 页面，待官方发布后添加支持

## 免责声明

本项目通过自动化爬虫批量获取论文 PDF 链接，**未对每一篇论文与链接的对应正确性做逐条人工校验**。可能存在少量以下情况：

- 标题相似但论文不同的误匹配
- 链接失效或跳转至错误页面
- Poster / Demo /  Workshop 论文与正式长文的混入

本项目适用于 **大样本统计分析**（如历年论文主题演化、引用网络分析等），以及 **建立索引后的进一步人工验证**。如需精确的单篇论文链接，建议与官方 proceedings 逐一核对。

---

> 欢迎提交 **Issue** 或 **PR** 修正错误或补充缺失论文。
