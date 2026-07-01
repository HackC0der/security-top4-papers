# 四大安全顶会论文数据基座

安全四大顶会（IEEE S&P、ACM CCS、NDSS、USENIX Security）论文收录，包含 PDF 链接与摘要。

## 收录范围

| 会议 | 爬虫脚本 | 收录年份 | 数据来源 |
|------|---------|---------|---------|
| IEEE S&P | `sp_pdf_crawler.py` | 2023–2026 | IEEE Xplore REST API |
| ACM CCS | `ccs_pdf_crawler.py` | 2023–2025 | ACM DL / Crossref API |
| NDSS | `ndss_pdf_crawler.py` | 2023–2026 | NDSS Symposium 官网 |
| USENIX Security | `usenixsec_pdf_crawler.py` | 2023–2026 | USENIX.org 官网 |

## 数据文件

每个会议、每年份包含两类文件：

### `*Paper-Link.txt`（原始格式，标题 + PDF 链接）

```
第一行: 论文总数
后续每行: 论文标题\tPDF链接
```

### `*Paper-Data.txt`（增强格式，标题 + PDF 链接 + 摘要）

```
第一行: 论文总数
后续每行: 论文标题\tPDF链接\t摘要文本
```

摘要来源于各会议官方页面，新行已替换为空格以保持单行记录格式。

## 覆盖率

**总览: 3,347 篇论文 | 3,218 篇含摘要 (96%)**  *(若排除尚未完全索引的 S&P 2026，覆盖率为 99.3%)*

| 会议 | 年份范围 | 论文数 | 含摘要 | 覆盖率 |
|------|---------|-------|-------|-------|
| NDSS | 2023–2026 | 710 | 710 | **100%** |
| IEEE S&P | 2023–2026 | 818 | 698 | **85%** |
| ACM CCS | 2023–2025 | 936 | 931 | **99.5%** |
| USENIX Security | 2023–2026 | 883 | 879 | **99.5%** |
| **合计** | | **3,347** | **3,218** | **96%** |

### IEEE S&P

| 年份 | 论文总数 | 已收录 | 含摘要 | 备注 |
|------|---------|-------|-------|------|
| 2023 | 196 | 196 | 193 | — |
| 2024 | 261 | 260 | 256 | `INTFAIL: Using Spurious #VC Interrupts to Break AMD SEV-SNP` 在 IEEE Xplore 中无记录 |
| 2025 | 255 | 255 | 249 | — |
| 2026 | 254 | 107 | 0 | S&P 2026 论文尚未被 IEEE Xplore 完全索引 |

摘要来源: IEEE Xplore REST API 返回的 `abstract` 字段，通过标题模糊匹配对齐。
摘要覆盖率: **698/711 (98%)**

### ACM CCS

| 年份 | 已收录 | 含摘要 | 数据来源 |
|------|-------|-------|---------|
| 2023 | 292 | 290 | Official TOC 含 ACM DOI，通过 Semantic Scholar API 获取摘要 |
| 2024 | 328 | 328 | 从 PDF URL 提取 DOI，通过 Semantic Scholar API 获取摘要 |
| 2025 | 316 | 313 | 从 PDF URL 提取 DOI，通过 Semantic Scholar API 获取摘要 |
| 2026 | — | — | 尚未推出 accepted-papers 页面 |

摘要覆盖率: **931/936 (99.5%)**

说明:
- CCS 2023 的 292 篇中约含 **40 篇 Poster** 和 **3 篇 Demo**，正式研究论文约 249 篇
- CCS 2024 通过 Crossref API 检索 DOI 存在少量误匹配风险（已通过 DOI 序号连续性验证校正）
- 摘要通过语义学者（Semantic Scholar）免费 API 获取，未直接爬取 ACM DL（已被反爬机制拦截）

### NDSS

| 年份 | 已收录 | 含摘要 |
|------|-------|-------|
| 2023 | 94 | 94 |
| 2024 | 140 | 140 |
| 2025 | 211 | 211 |
| 2026 | 265 | 265 |

摘要覆盖率: **710/710 (100%)**
摘要来源: NDSS Symposium 官网论文详情页（`div.paper-data`）。

### USENIX Security

| 阶段 | 论文总数 | 已收录 | 含摘要 |
|------|---------|-------|-------|
| 2023-summer | 91 | 91 | 91 |
| 2023-fall | 155 | 155 | 155 |
| 2024-summer | 82 | 82 | 82 |
| 2024-fall | 145 | 145 | 145 |
| 2025-cycle1 | 245 | 245 | 245 |
| 2026-cycle1 | 162 | 156 | 161 |

摘要覆盖率: **879/883 (99.5%)**
PDF 缺失详情 (2026-cycle1):
- 6 篇论文 PDF 尚未开放下载
- 4 篇处于官方案件 embargo 状态

摘要来源: USENIX.org 论文详情页（`div.field-name-field-paper-description`）。

## 工具脚本

| 脚本 | 功能 | 使用方法 |
|------|------|---------|
| `enrich_abstracts.py` | 为已有论文补充摘要 | `uv run enrich_abstracts.py` |
| `verify_links.py` | 验证所有 PDF 链接有效性 | `uv run verify_links.py` |
| `export_all.py` | 导出统一 JSON 数据集 | `uv run export_all.py` |
| `ndss_pdf_crawler.py` | NDSS 爬虫 | `uv run ndss_pdf_crawler.py` |
| `sp_pdf_crawler.py` | S&P 爬虫 | `uv run sp_pdf_crawler.py` |
| `ccs_pdf_crawler.py` | CCS 爬虫 | `uv run ccs_pdf_crawler.py` |
| `usenixsec_pdf_crawler.py` | USENIX 爬虫 | `uv run usenixsec_pdf_crawler.py` |

### enrich_abstracts.py 用法

```bash
# 全部会议
uv run enrich_abstracts.py

# 按会议筛选
uv run enrich_abstracts.py --venue ndss
uv run enrich_abstracts.py --venue sp
uv run enrich_abstracts.py --venue ccs
uv run enrich_abstracts.py --venue usenix

# 按年份筛选
uv run enrich_abstracts.py --venue ndss --year 2024
```

### verify_links.py 用法

```bash
# 验证全部
uv run verify_links.py

# 快速抽查（每文件前 50 篇）
uv run verify_links.py --sample 50 --timeout 10

# 验证特定会议
uv run verify_links.py --venue ndss
```

### export_all.py 用法

```bash
# 导出为 security-top4-papers.json
uv run export_all.py

# 自定义输出路径
uv run export_all.py --output dataset.json

# 美化输出
uv run export_all.py --pretty
```

## 统一 JSON 格式

`security-top4-papers.json` 包含完整数据集，格式：

```json
{
  "meta": {
    "version": "2.0",
    "generated": "2026-07-01",
    "total_papers": 3391,
    "description": "Security top-4 conference papers dataset"
  },
  "stats": { },
  "papers": [
    {
      "venue": "NDSS",
      "venue_full_name": "Network and Distributed System Security Symposium",
      "year": 2024,
      "label": "",
      "title": "Paper Title",
      "pdf_url": "https://...",
      "abstract": "Abstract text..."
    }
  ]
}
```

## CI/CD

GitHub Actions 每周自动验证 PDF 链接有效性并生成 JSON 导出。

## 更新日志

### v2.0 (2026-07-01)
- 新增摘要增强（所有会议：NDSS 100%, S&P 98%, CCS 99.5%, USENIX 99.5% 覆盖率）
- 新增 `enrich_abstracts.py` 统一摘要补全脚本
- 新增 `verify_links.py` 链接验证脚本
- 新增 `export_all.py` 统一 JSON 导出
- 新增 `*Paper-Data.txt` 增强格式（含摘要）
- 新增 GitHub Actions 自动化工作流

### v1.0
- 初始版本，收录四大会议 PDF 链接

## 已知限制

1. **IEEE S&P 2026**: 约 152 篇论文尚未入库，待 IEEE Xplore 索引完成
2. **IEEE S&P 2024**: `INTFAIL: Using Spurious #VC Interrupts to Break AMD SEV-SNP` 在 IEEE Xplore 中无对应记录
3. **ACM CCS 2024**: 通过 Crossref API 检索 DOI 存在少量误匹配风险
4. **ACM CCS 2026**: 尚未推出 accepted-papers 页面
5. **USENIX 2026**: 10 篇论文暂缺（6 篇无 PDF 链接，4 篇处于 embargo）
6. **Semantic Scholar API 依赖**: CCS 摘要通过 Semantic Scholar API 获取，该 API 可能有更新延迟或限流

## 免责声明

本项目通过自动化爬虫批量获取论文信息，**未对每一篇论文与链接的对应正确性做逐条人工校验**。可能存在以下情况：

- 标题相似但论文不同的误匹配
- 链接失效或跳转至错误页面
- Poster / Demo / Workshop 论文与正式长文的混入
- 摘要提取不完全或匹配错误

本项目适用于 **大样本统计分析**（如历年论文主题演化、引用网络分析等），以及 **建立索引后的进一步人工验证**。如需精确的单篇论文信息，建议与官方 proceedings 逐一核对。

---

> 欢迎提交 **Issue** 或 **PR** 修正错误或补充缺失数据。
