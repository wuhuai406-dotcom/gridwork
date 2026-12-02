"""格物 Gridwork 爬蟲示範：抓 books.toscrape.com（專供爬蟲練習的公開網站）全部書籍，整理成 Excel。

做了什麼：
1. 從首頁讀出 50 個分類，逐一翻頁抓書名、價格、評分、庫存、連結
2. 清理資料：價格轉數字、星等文字轉 1～5、去重複
3. 輸出 Excel：「明細」可篩選排序、「分類統計」每類本數／平均價／平均評分
4. 每次請求間隔 0.3 秒，不對網站造成負擔

用法：python scraper.py   → 產生 書籍資料_YYYYMMDD.xlsx
"""
from __future__ import annotations

import datetime as dt
import time
import warnings
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin

warnings.filterwarnings("ignore")
import requests  # noqa: E402
from bs4 import BeautifulSoup  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

BASE = "https://books.toscrape.com/"
STARS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
DELAY = 0.3
HERE = Path(__file__).resolve().parent

s = requests.Session()
s.headers["User-Agent"] = "GridworkDemoScraper/1.0 (practice site)"


def get(url: str) -> BeautifulSoup:
    for attempt in range(3):
        try:
            r = s.get(url, timeout=20)
            r.raise_for_status()
            r.encoding = "utf-8"
            time.sleep(DELAY)
            return BeautifulSoup(r.text, "html.parser")
        except requests.RequestException as e:
            print(f"  重試 {attempt + 1}/3：{e}")
            time.sleep(2)
    raise RuntimeError(f"抓不到 {url}")


def categories() -> list[tuple[str, str]]:
    soup = get(BASE)
    links = soup.select("div.side_categories ul li ul li a")
    return [(a.get_text(strip=True), urljoin(BASE, a["href"])) for a in links]


def books_in(cat: str, url: str) -> list[dict]:
    rows = []
    while url:
        soup = get(url)
        for art in soup.select("article.product_pod"):
            a = art.select_one("h3 a")
            price = art.select_one("p.price_color").get_text(strip=True)
            rating = next((c for c in art.select_one("p.star-rating")["class"] if c in STARS), None)
            rows.append({
                "分類": cat,
                "書名": a["title"],
                "價格(£)": float(price.replace("£", "").replace("Â", "")),
                "評分": STARS.get(rating, 0),
                "庫存": "有貨" if "In stock" in art.select_one("p.availability").get_text() else "缺貨",
                "連結": urljoin(url, a["href"]),
            })
        nxt = soup.select_one("li.next a")
        url = urljoin(url, nxt["href"]) if nxt else None
    return rows


def to_excel(rows: list[dict], path: Path) -> None:
    wb = Workbook()
    head_fill = PatternFill("solid", fgColor="0F1B2D")
    head_font = Font(bold=True, color="FFFFFF")

    ws = wb.active
    ws.title = "明細"
    cols = list(rows[0].keys())
    ws.append(cols)
    for r in rows:
        ws.append([r[c] for c in cols])
    for c in ws[1]:
        c.fill, c.font, c.alignment = head_fill, head_font, Alignment(horizontal="center")
    for row in ws.iter_rows(min_row=2, min_col=3, max_col=3):
        row[0].number_format = "0.00"
    for row in ws.iter_rows(min_row=2, min_col=6, max_col=6):
        row[0].hyperlink = row[0].value
        row[0].font = Font(color="0E7C74", underline="single")
    for i, w in enumerate([18, 52, 10, 8, 8, 60], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    st = wb.create_sheet("分類統計")
    st.append(["分類", "本數", "平均價格(£)", "平均評分", "缺貨本數"])
    agg = defaultdict(list)
    for r in rows:
        agg[r["分類"]].append(r)
    for cat, items in sorted(agg.items(), key=lambda kv: -len(kv[1])):
        st.append([cat, len(items),
                   round(sum(i["價格(£)"] for i in items) / len(items), 2),
                   round(sum(i["評分"] for i in items) / len(items), 2),
                   sum(1 for i in items if i["庫存"] == "缺貨")])
    for c in st[1]:
        c.fill, c.font, c.alignment = head_fill, head_font, Alignment(horizontal="center")
    for i, w in enumerate([20, 8, 14, 10, 10], 1):
        st.column_dimensions[get_column_letter(i)].width = w
    st.freeze_panes = "A2"
    wb.save(path)


def main() -> None:
    t0 = time.time()
    cats = categories()
    print(f"找到 {len(cats)} 個分類")
    rows, seen = [], set()
    for i, (name, url) in enumerate(cats, 1):
        got = books_in(name, url)
        for r in got:
            if r["連結"] not in seen:      # 去重複
                seen.add(r["連結"])
                rows.append(r)
        print(f"[{i:02d}/{len(cats)}] {name}：{len(got)} 本")
    out = HERE / f"書籍資料_{dt.date.today():%Y%m%d}.xlsx"
    to_excel(rows, out)
    print(f"完成：共 {len(rows)} 本，用時 {time.time() - t0:.0f} 秒 → {out.name}")


if __name__ == "__main__":
    main()
