#!/usr/bin/env python3
"""Generate static SEO / GEO pages, sitemap.xml, robots.txt, and llms.txt
for https://va-ranking.vercel.app/ from the actual verified disclosure datasets."""
import html
import json
import os
import re
import statistics
from pathlib import Path

BASE_URL = "https://va-ranking.vercel.app"
ROOT = Path(__file__).resolve().parent

INSURER_SLUGS = {
    "ABL생명": "abl-life",
    "AIA생명": "aia-life",
    "BNP파리바카디프생명": "cardif-life",
    "DB생명": "db-life",
    "IBK연금보험": "ibk-pension",
    "KB라이프생명": "kb-life",
    "KDB생명": "kdb-life",
    "iM라이프": "im-life",
    "교보생명": "kyobo-life",
    "동양생명": "tongyang-life",
    "라이나생명": "lina-life",
    "메트라이프생명": "metlife",
    "미래에셋생명": "miraeasset-life",
    "삼성생명": "samsung-life",
    "신한라이프생명": "shinhan-life",
    "처브라이프생명": "chubb-life",
    "푸본현대생명": "fubon-hyundai-life",
    "하나생명": "hana-life",
    "한화생명": "hanwha-life",
    "흥국생명": "heungkuk-life",
}

BROKER_SLUGS = {
    "KB증권": "kb-sec",
    "NH투자증권": "nh-sec",
    "대신증권": "daishin-sec",
    "미래에셋증권": "miraeasset-sec",
    "삼성증권": "samsung-sec",
    "신영증권": "shinyoung-sec",
    "신한투자증권": "shinhan-sec",
    "아이엠증권": "im-sec",
    "우리투자증권": "woori-sec",
    "유안타증권": "yuanta-sec",
    "하나증권": "hana-sec",
    "한국투자증권": "korea-inv-sec",
    "한화투자증권": "hanwha-sec",
    "현대차증권": "hyundai-motor-sec",
}

COMMON_CSS = """
  :root {
    --ground: #F5F7FA;
    --card: #FFFFFF;
    --fill: #F2F4F7;
    --line: #E5E8EB;
    --text: #111214;
    --sub: #4E5968;
    --quiet: #6B7684;
    --brand: #254F99;
    --brand-soft: #EEF3FB;
    --up: #D93025;
    --down: #1769E0;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Apple SD Gothic Neo", "Noto Sans KR", sans-serif;
    background: var(--ground);
    color: var(--text);
    line-height: 1.55;
    -webkit-font-smoothing: antialiased;
  }
  a { color: var(--brand); text-decoration: none; }
  a:hover { text-decoration: underline; }
  .wrap { max-width: 960px; margin: 0 auto; padding: 0 18px 48px; }
  .topbar {
    background: #fff;
    border-bottom: 1px solid var(--line);
    position: sticky; top: 0; z-index: 20;
  }
  .topbar-inner {
    max-width: 960px; margin: 0 auto; padding: 12px 18px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  .brand { font-weight: 800; font-size: 15px; color: var(--text); }
  .brand span { color: var(--brand); }
  .nav { display: flex; gap: 14px; font-size: 13px; font-weight: 600; flex-wrap: wrap; }
  .nav a { color: var(--sub); }
  .nav a.active { color: var(--brand); }
  .crumb { font-size: 12.5px; color: var(--quiet); margin: 18px 0 8px; }
  .crumb a { color: var(--quiet); }
  .hero {
    background: #fff; border: 1px solid var(--line); border-radius: 16px;
    padding: 24px 22px; margin-bottom: 16px;
  }
  .badge {
    display: inline-block; font-size: 11.5px; font-weight: 700;
    color: var(--brand); background: var(--brand-soft);
    padding: 4px 10px; border-radius: 999px; margin-bottom: 10px;
  }
  h1 { margin: 0 0 8px; font-size: clamp(22px, 4vw, 30px); letter-spacing: -0.02em; line-height: 1.28; }
  .lead { margin: 0 0 16px; color: var(--sub); font-size: 14.5px; }
  .cta-row { display: flex; gap: 10px; flex-wrap: wrap; }
  .btn {
    display: inline-flex; align-items: center; justify-content: center;
    padding: 11px 18px; border-radius: 10px; font-weight: 700; font-size: 14px;
    border: 1px solid transparent; cursor: pointer; text-decoration: none !important;
  }
  .btn-primary { background: var(--brand); color: #fff; }
  .btn-outline { background: #fff; color: var(--brand); border-color: #cbd5e1; }
  .stats {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 16px;
  }
  @media (max-width: 680px) { .stats { grid-template-columns: repeat(2, 1fr); } }
  .stat {
    background: #fff; border: 1px solid var(--line); border-radius: 14px; padding: 14px 16px;
  }
  .stat-label { font-size: 12px; color: var(--quiet); margin-bottom: 4px; }
  .stat-val { font-size: 20px; font-weight: 800; letter-spacing: -0.02em; }
  .up { color: var(--up); }
  .down { color: var(--down); }
  .card {
    background: #fff; border: 1px solid var(--line); border-radius: 16px;
    padding: 20px 20px; margin-bottom: 16px;
  }
  .card h2 { margin: 0 0 6px; font-size: 18px; letter-spacing: -0.015em; }
  .card .sub { margin: 0 0 14px; font-size: 13px; color: var(--quiet); }
  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
  th, td { padding: 10px 8px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: middle; }
  th { font-size: 12px; color: var(--quiet); font-weight: 700; background: #fafbfc; white-space: nowrap; }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  td.rank { width: 42px; font-weight: 800; color: var(--sub); text-align: center; }
  tr:last-child td { border-bottom: none; }
  .tag {
    display: inline-block; font-size: 11px; padding: 2px 6px; border-radius: 6px;
    background: var(--fill); color: var(--sub); margin-left: 4px; font-weight: 600;
  }
  .grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
  @media (max-width: 680px) { .grid { grid-template-columns: 1fr; } }
  .comp-link {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    padding: 13px 14px; border: 1px solid var(--line); border-radius: 12px;
    background: #fff; color: var(--text); text-decoration: none !important;
    transition: border-color .15s, background .15s;
  }
  .comp-link:hover { border-color: var(--brand); background: var(--brand-soft); }
  .comp-name { font-weight: 700; font-size: 14.5px; }
  .comp-meta { font-size: 12px; color: var(--quiet); margin-top: 2px; }
  .comp-ret { font-weight: 800; font-size: 14px; white-space: nowrap; }
  .faq details { border-top: 1px solid var(--line); padding: 12px 0; }
  .faq details:first-of-type { border-top: none; padding-top: 4px; }
  .faq summary { font-weight: 700; font-size: 14px; cursor: pointer; list-style: none; }
  .faq p { margin: 8px 0 0; font-size: 13.5px; color: var(--sub); }
  .notice {
    background: #fafbfc; border: 1px solid var(--line); border-radius: 12px;
    padding: 14px 16px; font-size: 12.5px; color: var(--quiet); line-height: 1.6;
  }
  .footer {
    margin-top: 28px; padding-top: 18px; border-top: 1px solid var(--line);
    font-size: 12px; color: var(--quiet); line-height: 1.65;
  }
  .footer-links { display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 10px; font-weight: 600; }
  .footer-links a { color: var(--sub); }
  .checklist li { margin-bottom: 8px; font-size: 13.5px; color: var(--sub); }
  .placeholder {
    display: inline-block; background: #fff7ed; border: 1px dashed #fdba74; color: #c2410c;
    padding: 1px 6px; border-radius: 6px; font-size: 12px; font-weight: 700;
  }
"""


def load_js(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.search(r"=\s*(\{.*\})\s*;?\s*$", text, re.S)
    if not m:
        raise ValueError(f"Could not parse JSON in {path}")
    return json.loads(m.group(1))


def fmt_pct(v, decimals=2):
    if v is None:
        return "-"
    sign = "+" if v > 0 else ""
    return f"{sign}{v:.{decimals}f}%"


def pct_cls(v):
    if v is None:
        return ""
    if v > 0:
        return "up"
    if v < 0:
        return "down"
    return ""


def page_shell(title, description, canonical, body_html, nav_active="", ld_blocks=None):
    esc_title = html.escape(title)
    esc_desc = html.escape(description)
    esc_url = html.escape(canonical)
    ld_html = ""
    for b in (ld_blocks or []):
        ld_html += f'\n<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>'
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{esc_title}</title>
<meta name="description" content="{esc_desc}">
<link rel="canonical" href="{esc_url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc_url}">
<meta property="og:title" content="{esc_title}">
<meta property="og:description" content="{esc_desc}">
<meta property="og:image" content="{BASE_URL}/og-image.png?v=4">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc_title}">
<meta name="twitter:description" content="{esc_desc}">
<meta name="twitter:image" content="{BASE_URL}/og-image.png?v=4">
<meta name="theme-color" content="#254F99">
<link rel="icon" href="/icon-192.png">{ld_html}
<style>{COMMON_CSS}</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="/">보험사·증권사 <span>연금 펀드 순위</span></a>
    <nav class="nav">
      <a href="/">보험사 펀드연금</a>
      <a href="/irp/">증권사 퇴직연금</a>
      <a href="/companies/" class="{'active' if nav_active=='companies' else ''}">금융사별 순위</a>
      <a href="/methodology/" class="{'active' if nav_active=='methodology' else ''}">데이터 기준·안내</a>
    </nav>
  </div>
</header>
<main class="wrap">
{body_html}
  <footer class="footer">
    <div class="footer-links">
      <a href="/">보험사 펀드연금 전체 순위</a>
      <a href="/irp/">증권사 퇴직연금 전체 순위</a>
      <a href="/companies/">34개 금융사별 순위</a>
      <a href="/methodology/">데이터 기준 · 이용 안내</a>
    </div>
    <div>운영: 심원에셋매니지먼트 · 사업자등록번호 527-15-01906 · 대표 심재환</div>
    <div>주소: 서울특별시 강남구 테헤란로52길 6, 511·512호</div>
    <div>본 페이지는 공개 공시자료를 비교하기 쉽게 정리한 참고 정보이며, 특정 금융사·상품의 가입 권유나 수익 보장을 의미하지 않습니다. 투자 실적에 따라 원금 손실이 발생할 수 있습니다.</div>
  </footer>
</main>
</body>
</html>
"""


def write_page(rel_path: str, content: str):
    out = ROOT / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def main():
    va = load_js(ROOT / "data.js")
    irp = load_js(ROOT / "irp" / "data.js")
    va_asof = va["asOf"]
    irp_asof = irp["asOf"]
    va_items = va["items"]
    irp_brokers = irp["brokers"]
    irp_funds = irp["funds"]

    # Group VA by insurer
    va_by_ins = {}
    for x in va_items:
        va_by_ins.setdefault(x["i"], []).append(x)

    # Group IRP by broker index
    irp_by_broker = {b: [] for b in irp_brokers}
    for f in irp_funds:
        for bi in f.get("s", []):
            if 0 <= bi < len(irp_brokers):
                irp_by_broker[irp_brokers[bi]].append(f)

    urls = [
        (f"{BASE_URL}/", va_asof, "1.0"),
        (f"{BASE_URL}/irp/", f"{irp_asof}-28", "0.95"),
        (f"{BASE_URL}/companies/", va_asof, "0.9"),
        (f"{BASE_URL}/methodology/", va_asof, "0.7"),
    ]

    va_cards = []
    llms_va_lines = []
    for ins in sorted(va_by_ins.keys()):
        slug = INSURER_SLUGS[ins]
        items = va_by_ins[ins]
        cum_vals = [x["r"][6] for x in items if isinstance(x["r"][6], (int, float))]
        cum_sorted = sorted(items, key=lambda x: x["r"][6] if isinstance(x["r"][6], (int, float)) else -99999, reverse=True)
        top10 = cum_sorted[:10]
        top_val = max(cum_vals) if cum_vals else None
        low_val = min(cum_vals) if cum_vals else None
        avg_val = statistics.mean(cum_vals) if cum_vals else None
        gap = (top_val - low_val) if (top_val is not None and low_val is not None) else None
        over20 = sum(1 for x in items if x.get("d") and x["d"] <= "2006-12-28")

        canonical = f"{BASE_URL}/companies/{slug}/"
        urls.append((canonical, va_asof, "0.8"))
        llms_va_lines.append(f"- [{ins}]({canonical}): {len(items)}개 펀드, 누적 최고 {fmt_pct(top_val)}, 평균 {fmt_pct(avg_val)}")

        va_cards.append({
            "name": ins,
            "slug": slug,
            "count": len(items),
            "top": top_val,
            "avg": avg_val,
        })

        rows_html = []
        for idx, it in enumerate(top10, 1):
            r0 = it["r"][0] if len(it["r"]) > 0 else None
            r2 = it["r"][2] if len(it["r"]) > 2 else None
            r4 = it["r"][4] if len(it["r"]) > 4 else None
            r6 = it["r"][6] if len(it["r"]) > 6 else None
            rows_html.append(
                f"<tr>"
                f"<td class='rank'>{idx}</td>"
                f"<td><strong>{html.escape(it['n'])}</strong><span class='tag'>{html.escape(it.get('ct',''))}</span></td>"
                f"<td class='num {pct_cls(r0)}'>{fmt_pct(r0)}</td>"
                f"<td class='num {pct_cls(r2)}'>{fmt_pct(r2)}</td>"
                f"<td class='num {pct_cls(r4)}'>{fmt_pct(r4)}</td>"
                f"<td class='num {pct_cls(r6)}'><strong>{fmt_pct(r6)}</strong></td>"
                f"</tr>"
            )

        faqs = [
            (
                f"{ins} 펀드연금 수익률 1위 펀드는 무엇인가요?",
                f"생명보험협회 공시실 {va_asof} 기준 누적 수익률 상위 1위는 {top10[0]['n']} ({fmt_pct(top10[0]['r'][6])})입니다. 펀드 유형과 설정일에 따라 성과가 다르므로 1년·5년·10년 기간별 수익률과 본인 계약 조건을 함께 확인해야 합니다."
            ),
            (
                f"{ins} 공시 펀드 수익률과 내 실제 계좌 수익률이 다른 이유는 무엇인가요?",
                "공시 수익률은 펀드 자체 기준가 변동입니다. 개인 계약의 실제 적립금과 수익률은 가입 시점, 납입 방식(월납·거치), 사업비, 위험보험료, 과거 펀드 변경 이력에 따라 달라질 수 있습니다."
            ),
            (
                f"내가 가입한 {ins} 펀드가 전체에서 상위 몇 %인지 어떻게 확인하나요?",
                "전체 20개 생명보험사 1,814개 공시 펀드와 비교하는 ‘내 펀드연금 확인하기’ 기능에서 보험사와 펀드(또는 분산 비중)를 선택하면 전체 순위와 상위 %를 바로 확인할 수 있습니다."
            ),
        ]

        ld_blocks = [
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "홈", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "금융사별 순위", "item": f"{BASE_URL}/companies/"},
                    {"@type": "ListItem", "position": 3, "name": f"{ins} 연금 펀드 수익률", "item": canonical},
                ],
            },
            {
                "@context": "https://schema.org",
                "@type": "Dataset",
                "name": f"{ins} 연금 펀드 공시 수익률 순위 ({va_asof})",
                "description": f"생명보험협회 공시실 {va_asof} 기준 {ins} {len(items)}개 펀드의 1년·5년·10년·누적 수익률 비교 데이터",
                "url": canonical,
                "dateModified": va_asof,
                "creator": {"@type": "Organization", "name": "심원에셋매니지먼트"},
                "isBasedOn": "https://pub.insure.or.kr/",
            },
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faqs
                ],
            },
        ]

        faq_html = "\n".join(
            f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>"
            for q, a in faqs
        )

        body = f"""
  <div class="crumb"><a href="/">홈</a> › <a href="/companies/">금융사별 순위</a> › {html.escape(ins)}</div>
  <section class="hero">
    <span class="badge">생명보험협회 공시실 · {va_asof} 기준</span>
    <h1>{html.escape(ins)} 연금 펀드 수익률 순위 TOP 10</h1>
    <p class="lead">{html.escape(ins)} 공시 펀드 총 <strong>{len(items)}개</strong>를 누적 수익률 순으로 정리했습니다. 같은 보험사 안에서도 1등과 최하위 격차가 <strong>{gap:.1f}%p</strong>에 달합니다.</p>
    <div class="cta-row">
      <a class="btn btn-primary" href="/">내 펀드연금 상위 몇%? 확인하기 →</a>
      <a class="btn btn-outline" href="/companies/">다른 금융사 비교하기</a>
    </div>
  </section>

  <section class="stats">
    <div class="stat"><div class="stat-label">공시 펀드 수</div><div class="stat-val">{len(items)}개</div></div>
    <div class="stat"><div class="stat-label">누적 최고</div><div class="stat-val {pct_cls(top_val)}">{fmt_pct(top_val, 1)}</div></div>
    <div class="stat"><div class="stat-label">펀드 평균(누적)</div><div class="stat-val {pct_cls(avg_val)}">{fmt_pct(avg_val, 1)}</div></div>
    <div class="stat"><div class="stat-label">1등-최하위 격차</div><div class="stat-val">{f"{gap:.1f}%p" if gap is not None else "-"}</div></div>
  </section>

  <section class="card">
    <h2>{html.escape(ins)} 누적 수익률 TOP 10</h2>
    <p class="sub">공시 기준일 {va_asof} · 20년 이상 운용 펀드 {over20}개 포함 · 실제 계약 수익률과 다를 수 있음</p>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>순위</th><th>펀드명</th><th class="num">1년</th><th class="num">5년</th><th class="num">10년</th><th class="num">누적</th></tr>
        </thead>
        <tbody>
          {''.join(rows_html)}
        </tbody>
      </table>
    </div>
  </section>

  <section class="card faq">
    <h2>자주 묻는 질문</h2>
    <p class="sub">{html.escape(ins)} 펀드 수익률을 해석할 때 꼭 알아야 할 기준입니다.</p>
    {faq_html}
  </section>

  <div class="notice">
    본 자료는 생명보험협회 변액보험 공시실({va_asof}) 공개 데이터를 바탕으로 정리한 참고용 비교표입니다. 특정 보험사·펀드의 가입을 권유하거나 미래 수익을 보장하지 않으며, 투자 결과에 따라 원금 손실이 발생할 수 있습니다. <a href="/methodology/">데이터 기준 및 이용 안내 보기 →</a>
  </div>
"""
        write_page(
            f"companies/{slug}/index.html",
            page_shell(
                f"{ins} 연금 펀드 수익률 순위 TOP 10 ({va_asof} 공시 기준)",
                f"생명보험협회 공시실 {va_asof} 기준 {ins} {len(items)}개 펀드 누적·10년·5년·1년 수익률 TOP 10과 최고·평균 비교. 내 펀드 상위 % 확인.",
                canonical,
                body,
                nav_active="companies",
                ld_blocks=ld_blocks,
            ),
        )

    # Generate 14 IRP broker pages
    irp_cards = []
    llms_irp_lines = []
    for br in sorted(irp_brokers):
        slug = BROKER_SLUGS[br]
        funds = irp_by_broker[br]
        r5_vals = [f["r5"] for f in funds if isinstance(f.get("r5"), (int, float))]
        sorted_f = sorted(funds, key=lambda x: x["r5"] if isinstance(x.get("r5"), (int, float)) else -99999, reverse=True)
        top10 = sorted_f[:10]
        top_val = max(r5_vals) if r5_vals else None
        avg_val = statistics.mean(r5_vals) if r5_vals else None
        etf_cnt = sum(1 for f in funds if f.get("etf"))
        tdf_cnt = sum(1 for f in funds if f.get("tdf"))

        canonical = f"{BASE_URL}/companies/{slug}/"
        urls.append((canonical, f"{irp_asof}-28", "0.8"))
        llms_irp_lines.append(f"- [{br}]({canonical}): {len(funds)}개 퇴직연금 상품(ETF {etf_cnt}개·TDF {tdf_cnt}개), 5년 연평균 최고 {fmt_pct(top_val)}")

        irp_cards.append({
            "name": br,
            "slug": slug,
            "count": len(funds),
            "etf": etf_cnt,
            "top": top_val,
            "avg": avg_val,
        })

        rows_html = []
        for idx, f in enumerate(top10, 1):
            badge = "ETF" if f.get("etf") else ("TDF" if f.get("tdf") else f.get("type", ""))
            rows_html.append(
                f"<tr>"
                f"<td class='rank'>{idx}</td>"
                f"<td><strong>{html.escape(f['name'])}</strong><span class='tag'>{html.escape(badge)}</span></td>"
                f"<td class='num {pct_cls(f.get('r1'))}'>{fmt_pct(f.get('r1'))}</td>"
                f"<td class='num {pct_cls(f.get('r3'))}'>{fmt_pct(f.get('r3'))}</td>"
                f"<td class='num {pct_cls(f.get('r5'))}'><strong>{fmt_pct(f.get('r5'))}</strong></td>"
                f"<td class='num {pct_cls(f.get('r10'))}'>{fmt_pct(f.get('r10'))}</td>"
                f"</tr>"
            )

        faqs = [
            (
                f"{br} 퇴직연금(DC·IRP) 5년 수익률 상위 상품은 무엇인가요?",
                f"금융감독원 통합연금포털 {irp_asof} 공시 기준 5년 연평균 수익률 1위는 {top10[0]['name']} ({fmt_pct(top10[0].get('r5'))})입니다. 위험등급과 총보수, ETF/펀드 유형을 함께 비교해 보시는 것이 좋습니다."
            ),
            (
                f"{br}에서 ETF·TDF는 몇 개나 비교할 수 있나요?",
                f"{irp_asof} 공시 기준 {br}에서 조회되는 퇴직연금 상품은 총 {len(funds)}개이며, 그중 ETF {etf_cnt}개, 적격 TDF {tdf_cnt}개가 포함돼 있습니다."
            ),
            (
                "증권사 퇴직연금 수익률은 누적 수익률인가요, 연평균인가요?",
                "금융감독원 통합연금포털 퇴직연금 비교공시의 1·3·5·7·10년 수치는 연평균 수익률 기준이며, 신설되어 경과 기간이 짧은 상품의 빈 값은 0%가 아닌 미표기(-)로 처리합니다."
            ),
        ]

        ld_blocks = [
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "홈", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "금융사별 순위", "item": f"{BASE_URL}/companies/"},
                    {"@type": "ListItem", "position": 3, "name": f"{br} 퇴직연금 수익률", "item": canonical},
                ],
            },
            {
                "@context": "https://schema.org",
                "@type": "Dataset",
                "name": f"{br} 퇴직연금(DC·IRP) 펀드·ETF 수익률 순위 ({irp_asof})",
                "description": f"금융감독원 통합연금포털 {irp_asof} 기준 {br} {len(funds)}개 퇴직연금 상품의 1·3·5·10년 연평균 수익률 비교",
                "url": canonical,
                "dateModified": f"{irp_asof}-28",
                "creator": {"@type": "Organization", "name": "심원에셋매니지먼트"},
                "isBasedOn": "https://www.fss.or.kr/fss/lifeplan/insecGoods/list.do?menuNo=201246",
            },
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faqs
                ],
            },
        ]

        faq_html = "\n".join(
            f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>"
            for q, a in faqs
        )

        body = f"""
  <div class="crumb"><a href="/">홈</a> › <a href="/companies/">금융사별 순위</a> › {html.escape(br)}</div>
  <section class="hero">
    <span class="badge">금융감독원 통합연금포털 · {irp_asof} 공시</span>
    <h1>{html.escape(br)} 퇴직연금(DC·IRP) 수익률 순위 TOP 10</h1>
    <p class="lead">{html.escape(br)} 퇴직연금 상품 총 <strong>{len(funds):,}개</strong>(ETF {etf_cnt:,}개 · TDF {tdf_cnt:,}개)를 5년 연평균 수익률 순으로 정리했습니다.</p>
    <div class="cta-row">
      <a class="btn btn-primary" href="/irp/">증권사 4,769개 전체 비교하기 →</a>
      <a class="btn btn-outline" href="/">보험사 펀드연금 보기</a>
    </div>
  </section>

  <section class="stats">
    <div class="stat"><div class="stat-label">공시 상품 수</div><div class="stat-val">{len(funds):,}개</div></div>
    <div class="stat"><div class="stat-label">5년 연평균 최고</div><div class="stat-val {pct_cls(top_val)}">{fmt_pct(top_val, 2)}</div></div>
    <div class="stat"><div class="stat-label">5년 연평균 평균</div><div class="stat-val {pct_cls(avg_val)}">{fmt_pct(avg_val, 2)}</div></div>
    <div class="stat"><div class="stat-label">ETF / TDF</div><div class="stat-val">{etf_cnt} / {tdf_cnt}</div></div>
  </section>

  <section class="card">
    <h2>{html.escape(br)} 5년 연평균 수익률 TOP 10</h2>
    <p class="sub">공시 기준 {irp_asof} · 연평균 수익률(%) · 실제 계좌 수익률 및 매매 가능 여부는 증권사 앱 확인 필요</p>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>순위</th><th>상품명</th><th class="num">1년</th><th class="num">3년</th><th class="num">5년</th><th class="num">10년</th></tr>
        </thead>
        <tbody>
          {''.join(rows_html)}
        </tbody>
      </table>
    </div>
  </section>

  <section class="card faq">
    <h2>자주 묻는 질문</h2>
    <p class="sub">{html.escape(br)} 퇴직연금 공시 데이터를 읽는 기준입니다.</p>
    {faq_html}
  </section>

  <div class="notice">
    본 자료는 금융감독원 통합연금포털({irp_asof} 공시) 공개 데이터를 정리한 참고용 비교표입니다. 특정 증권사·상품의 가입 권유나 수익 보장을 의미하지 않으며, 투자 실적에 따라 원금 손실이 발생할 수 있습니다. <a href="/methodology/">데이터 기준 및 이용 안내 보기 →</a>
  </div>
"""
        write_page(
            f"companies/{slug}/index.html",
            page_shell(
                f"{br} 퇴직연금(DC·IRP) 수익률 순위 TOP 10 ({irp_asof} 공시)",
                f"금융감독원 통합연금포털 {irp_asof} 기준 {br} {len(funds)}개 퇴직연금 펀드·ETF 5년·1년·3년·10년 연평균 수익률 TOP 10 비교.",
                canonical,
                body,
                nav_active="companies",
                ld_blocks=ld_blocks,
            ),
        )

    # Hub page: /companies/
    va_grid = "\n".join(
        f"<a class='comp-link' href='/companies/{c['slug']}/'>"
        f"<div><div class='comp-name'>{html.escape(c['name'])}</div>"
        f"<div class='comp-meta'>{c['count']}개 펀드 · 평균 {fmt_pct(c['avg'],1)}</div></div>"
        f"<div class='comp-ret {pct_cls(c['top'])}'>최고 {fmt_pct(c['top'],1)}</div></a>"
        for c in va_cards
    )
    irp_grid = "\n".join(
        f"<a class='comp-link' href='/companies/{c['slug']}/'>"
        f"<div><div class='comp-name'>{html.escape(c['name'])}</div>"
        f"<div class='comp-meta'>{c['count']:,}개 · ETF {c['etf']:,}개</div></div>"
        f"<div class='comp-ret {pct_cls(c['top'])}'>5년 {fmt_pct(c['top'],1)}</div></a>"
        for c in irp_cards
    )
    hub_body = f"""
  <div class="crumb"><a href="/">홈</a> › 금융사별 순위</div>
  <section class="hero">
    <span class="badge">20개 보험사 · 14개 증권사 · 총 6,583개</span>
    <h1>금융사별 연금 펀드 수익률 비교</h1>
    <p class="lead">생명보험협회 공시실({va_asof}) 20개 보험사와 금융감독원 통합연금포털({irp_asof}) 14개 증권사의 TOP 10 순위를 한눈에 찾아볼 수 있습니다.</p>
    <div class="cta-row">
      <a class="btn btn-primary" href="/">보험사 전체 1,814개 검색 →</a>
      <a class="btn btn-outline" href="/irp/">증권사 전체 4,769개 검색</a>
    </div>
  </section>

  <section class="card">
    <h2>생명보험사 펀드연금 (20개사)</h2>
    <p class="sub">생명보험협회 공시실 {va_asof} 기준 · 누적 수익률 최고·평균 요약</p>
    <div class="grid">{va_grid}</div>
  </section>

  <section class="card">
    <h2>증권사 퇴직연금 DC·IRP (14개사)</h2>
    <p class="sub">금융감독원 통합연금포털 {irp_asof} 공시 기준 · 5년 연평균 최고 요약</p>
    <div class="grid">{irp_grid}</div>
  </section>
"""
    write_page(
        "companies/index.html",
        page_shell(
            "34개 금융사별 연금 펀드 수익률 순위 (보험사 20 · 증권사 14)",
            "생명보험협회(20개사 1,814개)와 금융감독원 통합연금포털(14개사 4,769개) 공시 기준 금융사별 연금 펀드 수익률 TOP 10 디렉터리.",
            f"{BASE_URL}/companies/",
            hub_body,
            nav_active="companies",
            ld_blocks=[{
                "@context": "https://schema.org",
                "@type": "CollectionPage",
                "name": "34개 금융사별 연금 펀드 수익률 비교",
                "url": f"{BASE_URL}/companies/",
                "description": "20개 생명보험사 및 14개 증권사 퇴직연금 공시 수익률 TOP 10 모음",
            }],
        ),
    )

    # Methodology & Compliance page: /methodology/
    meth_faqs = [
        ("공시 수익률과 내 계좌 수익률은 왜 다른가요?", "공시 수익률은 펀드 자체 기준가의 기간 변동률입니다. 실제 계약 적립금은 가입 시점, 납입 방식, 사업비·위험보험료, 펀드 변경 이력에 따라 다르게 계산됩니다."),
        ("수익률 순위는 보험사 전체를 평가하는 점수인가요?", "아닙니다. 특정 시점 기준 공시된 개별 펀드 수익률을 내림차순으로 정렬한 참고 자료이며, 보험사나 증권사의 건전성·서비스 평가가 아닙니다."),
        ("신설 펀드의 수익률이 비어 있는(-) 이유는 무엇인가요?", "운용 기간이 짧아 해당 기간 데이터가 없는 경우 가짜 0.00%로 왜곡하지 않고 미표기(-)로 처리합니다."),
        ("카카오 로그인 시 어떤 정보가 저장되나요?", "닉네임(마스킹 표시)과 선택한 펀드 공시 비교 정보만 저장되며, 개인 계좌 수익률을 임의로 직접 입력받는 기능은 운영하지 않습니다."),
    ]
    meth_faq_html = "\n".join(
        f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>"
        for q, a in meth_faqs
    )
    meth_body = f"""
  <div class="crumb"><a href="/">홈</a> › 데이터 기준 · 이용 안내</div>
  <section class="hero">
    <span class="badge">투명한 데이터 기준 · 소비자 보호 안내</span>
    <h1>데이터 출처 · 계산 기준 및 이용 안내</h1>
    <p class="lead">보험사·증권사 연금 펀드 수익률 순위 서비스는 공식 공개 공시자료를 가공해 소비자가 쉽게 비교하도록 돕는 정보 도구입니다.</p>
  </section>

  <section class="card">
    <h2>1. 원천 데이터 출처 및 기준일</h2>
    <div class="table-wrap">
      <table>
        <thead><tr><th>구분</th><th>공식 출처</th><th>공시 기준일</th><th>건수</th></tr></thead>
        <tbody>
          <tr><td><strong>생명보험사 펀드연금</strong></td><td><a href="https://pub.insure.or.kr/" target="_blank" rel="noopener">생명보험협회 공시실</a></td><td>{va_asof}</td><td>20개사 · 1,814개</td></tr>
          <tr><td><strong>증권사 퇴직연금(DC·IRP)</strong></td><td><a href="https://www.fss.or.kr/fss/lifeplan/insecGoods/list.do?menuNo=201246" target="_blank" rel="noopener">금융감독원 통합연금포털</a></td><td>{irp_asof}</td><td>14개사 · 4,769개</td></tr>
        </tbody>
      </table>
    </div>
  </section>

  <section class="card">
    <h2>2. 수익률 표기 및 데이터 정제 원칙</h2>
    <ul class="checklist">
      <li><strong>보험사(누적·기간별) vs 증권사(연평균)</strong>: 두 공시 기준이 다르므로 한 순위표에 섞지 않고 탭과 페이지를 분리해 비교합니다.</li>
      <li><strong>결측치 왜곡 방지</strong>: 경과 기간이 짧은 신설 펀드의 <code>0.00%</code> 미산출 값은 임의로 계산하거나 0%로 두지 않고 <code>-</code>로 표기합니다.</li>
      <li><strong>직접 입력 금지</strong>: 회원 순위의 신뢰도를 위해 수익률을 직접 입력받지 않고 공시 데이터만 자동 매칭합니다.</li>
      <li><strong>분산투자 가중평균</strong>: 여러 펀드를 선택한 경우 입력한 비중(%) 합계 기준 가중평균 공시 수익률을 참고치로 산출합니다.</li>
    </ul>
  </section>

  <section class="card">
    <h2>3. 금융소비자보호법(금소법) 안내 및 심의 표기</h2>
    <p class="sub">상담 신청이 연결된 페이지는 법령상 업무광고 기준을 따르며, 아래 공식 확인 정보를 유지해야 합니다.</p>
    <ul class="checklist">
      <li><strong>운영 사업자</strong>: 심원에셋매니지먼트 (사업자등록번호 527-15-01906 · 대표 심재환)</li>
      <li><strong>소속 GA / 협회 등록번호</strong>: <span class="placeholder">소속 GA 명칭·등록번호 입력 예정</span></li>
      <li><strong>준법감시인 심의필 / 유효기간</strong>: <span class="placeholder">사전 심의 후 심의번호·기간 표기</span></li>
      <li><strong>계약 전 필수 확인</strong>: 금융상품 계약 체결 전 상품설명서 및 약관을 반드시 읽어보시기 바랍니다.</li>
      <li><strong>원금 손실 가능성</strong>: 투자형 연금 및 퇴직연금 펀드는 운용 실적에 따라 원금 손실이 발생할 수 있으며, 과거 수익률이 미래 수익을 보장하지 않습니다.</li>
      <li><strong>개인정보 이용 제한</strong>: 상담 신청 시 수집된 정보는 자사 상담 안내 목적으로만 사용하며, 제3자에게 유상 판매하지 않습니다.</li>
    </ul>
  </section>

  <section class="card faq">
    <h2>자주 묻는 질문</h2>
    {meth_faq_html}
  </section>
"""
    write_page(
        "methodology/index.html",
        page_shell(
            "데이터 기준 · 출처 및 금소법 안내 | 연금 펀드 수익률 순위",
            "생명보험협회·금융감독원 통합연금포털 공시 기준, 결측치 정제 원칙, 공시 수익률과 실제 계약 수익률 차이, 금융소비자보호법 필수 안내.",
            f"{BASE_URL}/methodology/",
            meth_body,
            nav_active="methodology",
            ld_blocks=[{
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in meth_faqs
                ],
            }],
        ),
    )

    # sitemap.xml
    sm_entries = []
    for u, lastmod, prio in urls:
        sm_entries.append(
            f"  <url>\n"
            f"    <loc>{html.escape(u)}</loc>\n"
            f"    <lastmod>{lastmod}</lastmod>\n"
            f"    <priority>{prio}</priority>\n"
            f"  </url>"
        )
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(sm_entries) + "\n</urlset>\n"
    write_page("sitemap.xml", sitemap)

    # robots.txt
    robots = f"""User-agent: *
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""
    write_page("robots.txt", robots)

    # llms.txt (for AI search engines)
    llms = f"""# 보험사·증권사 내 연금 펀드 수익률 순위 (va-ranking.vercel.app)

> 한국 생명보험협회 공시실({va_asof}, 20개 보험사 1,814개) 및 금융감독원 통합연금포털({irp_asof}, 14개 증권사 4,769개)의 공개 데이터를 정리해 비교하는 무료 조회 서비스입니다.

## 주요 페이지
- [보험사 펀드연금 전체 순위]({BASE_URL}/) — 20개 생명보험사 1,814개 펀드 (1년·5년·10년·15년·누적)
- [증권사 퇴직연금 DC·IRP 전체 순위]({BASE_URL}/irp/) — 14개 증권사 4,769개 펀드·ETF·TDF (1·3·5·7·10년 연평균)
- [34개 금융사별 TOP 10 디렉터리]({BASE_URL}/companies/)
- [데이터 출처 · 계산 기준 · 금소법 안내]({BASE_URL}/methodology/)

## 주의 사항 (인용 시)
- 공시 펀드 수익률은 개인 계약의 실제 적립금·수익률과 다릅니다(가입 시점, 사업비, 납입 방식, 펀드 변경 이력 차이).
- 과거 수익률은 미래 수익을 보장하지 않으며 투자 실적에 따라 원금 손실이 발생할 수 있습니다.

## 생명보험사 (20개사 · {va_asof})
""" + "\n".join(llms_va_lines) + f"""

## 증권사 퇴직연금 (14개사 · {irp_asof})
""" + "\n".join(llms_irp_lines) + "\n"
    write_page("llms.txt", llms)

    print(f"Generated {len(urls)} total URLs (hub + methodology + {len(va_cards)} insurers + {len(irp_cards)} brokers).")
    print("Wrote sitemap.xml, robots.txt, llms.txt")


if __name__ == "__main__":
    main()
