# import argparse
# import csv
# import os
# import re
# import sys
# import time
# from urllib.parse import urljoin, quote_plus

# import pandas as pd
# import requests
# from bs4 import BeautifulSoup

# BASE_LISTING = "https://www.ftc.gov/news-events/news/press-releases"

# HEADERS = {
#     "User-Agent": "Mozilla/5.0 (compatible; FTCPressScraper/1.2; +https://example.com)"
# }


# def get_listing_url(page_idx: int) -> str:
#     """
#     Fallback: plain listing by page number (no keyword filter).
#     """
#     return BASE_LISTING if page_idx <= 0 else f"{BASE_LISTING}?page={page_idx}"


# def get_search_url(keyword: str, page_idx: int) -> str:
#     """
#     Simulate typing a keyword into the FTC 'Press Releases' search bar.

#     First page:  https://www.ftc.gov/news-events/news/press-releases?search=<keyword>
#     Next pages:  https://www.ftc.gov/news-events/news/press-releases?search=<keyword>&page=N
#     """
#     kw = quote_plus((keyword or "").strip())
#     if not kw:
#         # If no keyword was provided, just fall back to normal listing.
#         return get_listing_url(page_idx)

#     if page_idx <= 0:
#         return f"{BASE_LISTING}?search={kw}"
#     else:
#         return f"{BASE_LISTING}?search={kw}&page={page_idx}"


# def fetch_soup(url: str, session: requests.Session, retries: int = 3, delay: float = 0.6):
#     for attempt in range(retries):
#         try:
#             resp = session.get(url, headers=HEADERS, timeout=20)
#             if resp.status_code == 200:
#                 return BeautifulSoup(resp.text, "lxml")
#             time.sleep(delay * (attempt + 1))
#         except requests.RequestException:
#             time.sleep(delay * (attempt + 1))
#     return None


# def clean_text(s: str | None) -> str:
#     return re.sub(r"\s+", " ", (s or "")).strip()


# def _find_card_container(a_tag):
#     card = a_tag
#     for _ in range(6):
#         if not card:
#             break
#         if card.name in ("article", "li", "div"):
#             return card
#         card = card.parent
#     return a_tag.parent if a_tag else None


# def _extract_description(card: BeautifulSoup) -> str:
#     if not card:
#         return ""
#     body_div = card.select_one(
#         ".field--name-body, .field.field--name-body, .field--type-text-with-summary"
#     )
#     if body_div:
#         desc = clean_text(body_div.get_text(" "))
#         if desc:
#             return desc
#     teaser = card.select_one(".teaser, .summary, .field-content .summary")
#     if teaser:
#         desc = clean_text(teaser.get_text(" "))
#         if desc:
#             return desc
#     p = card.find("p")
#     if p:
#         return clean_text(p.get_text(" "))
#     return ""


# def extract_cards(listing_soup: BeautifulSoup):
#     """
#     Extract press-release 'cards' from a listing/search page.
#     """
#     results = []
#     seen = set()
#     for a in listing_soup.select('a[href^="/news-events/news/press-releases/"]'):
#         href = a.get("href", "")
#         url = urljoin("https://www.ftc.gov", href)
#         if url in seen:
#             continue
#         seen.add(url)

#         card = _find_card_container(a)

#         title = clean_text(a.get_text())
#         if not title and card:
#             h = card.find(["h2", "h3"])
#             if h:
#                 title = clean_text(h.get_text())

#         date_text = ""
#         if card:
#             time_tag = card.find("time")
#             if time_tag:
#                 date_text = clean_text(time_tag.get_text())
#             else:
#                 date_div = card.select_one(".field--name-field-date")
#                 if date_div:
#                     date_text = clean_text(date_div.get_text())

#         description = _extract_description(card)

#         results.append(
#             {
#                 "title": title,
#                 "date": date_text,
#                 "url": url,
#                 "description": description,
#             }
#         )
#     return results


# def matches_keyword_in_card(
#     card: dict,
#     keyword: str,
#     full_text: str | None = None
# ) -> tuple[bool, str]:
#     """
#     Case-insensitive phrase search that handles:
#     - 'multi-level marketing'
#     - 'multi level marketing'
#     - uppercase/lowercase
#     - hyphen OR space between words

#     Looks for the keyword in:
#     - title
#     - description
#     - full_text (body), if provided

#     Returns (True/False, "where") where "where" is a comma-separated list
#     containing some of: "title", "description", "body".
#     """
#     if not keyword:
#         return False, ""

#     words = re.split(r"[-\s]+", keyword.strip().lower())
#     pattern_str = r"[-\s]+".join(map(re.escape, words))
#     pattern = re.compile(pattern_str, re.IGNORECASE)

#     title = card.get("title", "") or ""
#     description = card.get("description", "") or ""

#     found_where: list[str] = []

#     if pattern.search(title):
#         found_where.append("title")

#     if pattern.search(description):
#         found_where.append("description")

#     if full_text:
#         if pattern.search(full_text):
#             found_where.append("body")

#     if found_where:
#         return True, ", ".join(found_where)

#     return False, ""


# def extract_page_date(article_soup: BeautifulSoup) -> str:
#     if not article_soup:
#         return ""

#     t = article_soup.find("time")
#     if t:
#         dt = t.get("datetime", "").strip()
#         if dt:
#             return dt
#         txt = clean_text(t.get_text(" "))
#         if txt:
#             return txt

#     date_div = article_soup.select_one(
#         ".field--name-field-date, .published-date, .date"
#     )
#     if date_div:
#         txt = clean_text(date_div.get_text(" "))
#         if txt:
#             return txt

#     return ""


# def extract_tags(article_soup: BeautifulSoup) -> list[str]:
#     if not article_soup:
#         return []

#     candidates = [
#         ".field--name-field-tags a",
#         ".field--name-field-topics a",
#         ".tags a",
#         "a[rel='tag']",
#         ".o-article__tags a",
#         "ul.tags li a",
#     ]
#     tags = []
#     for sel in candidates:
#         for a in article_soup.select(sel):
#             txt = clean_text(a.get_text())
#             if txt and txt not in tags:
#                 tags.append(txt)
#         if tags:
#             break
#     return tags


# def extract_full_article_text(article_soup: BeautifulSoup) -> str:
#     if not article_soup:
#         return ""

#     candidates = [
#         ".field--name-body",
#         "article .o-article__content",
#         "article .article__content",
#         "main .field--name-body",
#         "div.article-body",
#         "div.node__content",
#         "div.region-content",
#     ]
#     for sel in candidates:
#         node = article_soup.select_one(sel)
#         if node:
#             text = clean_text(node.get_text(" "))
#             if text:
#                 return text

#     art = article_soup.find("article")
#     if art:
#         ps = art.find_all("p")
#         if ps:
#             return clean_text(" ".join(p.get_text(" ") for p in ps))

#     main = article_soup.find("main")
#     if main:
#         ps = main.find_all("p")
#         if ps:
#             return clean_text(" ".join(p.get_text(" ") for p in ps))

#     ps = article_soup.find_all("p")
#     if ps:
#         return clean_text(" ".join(p.get_text(" ") for p in ps))

#     return ""


# def fetch_article_bundle(
#     url: str,
#     session: requests.Session,
#     retries: int = 3,
#     delay: float = 0.6
# ):
#     soup = fetch_soup(url, session, retries=retries, delay=delay)
#     if not soup:
#         return "", "", []
#     full_text = extract_full_article_text(soup)
#     page_date = extract_page_date(soup)
#     tags = extract_tags(soup)
#     return full_text, page_date, tags


# def crawl_listing_only(pages: int, keyword: str, delay: float):
#     """
#     Behavior:
#     - For each page index, build a URL as if the user had typed `keyword`
#       into the FTC Press Releases "Search / Keyword" box.
#     - Crawl up to `pages` search-result pages.
#     - For each article card, fetch the full article.
#     - Keep ONLY rows where the keyword appears in title/description/body.
#     """
#     session = requests.Session()
#     session.headers.update(HEADERS)
#     results = []
#     seen_urls = set()

#     for page_idx in range(pages):
#         url = get_search_url(keyword, page_idx)
#         soup = fetch_soup(url, session)
#         if not soup:
#             continue

#         cards = extract_cards(soup)

#         # If a page has no cards at all, assume we're past the last results page.
#         if not cards:
#             break

#         for c in cards:
#             if c["url"] in seen_urls:
#                 continue
#             seen_urls.add(c["url"])

#             # Fetch full article first
#             full_text, page_date, tags = fetch_article_bundle(
#                 c["url"], session, retries=2, delay=delay
#             )
#             if not full_text:
#                 full_text = c.get("description", "") or ""

#             # Only keep it if the keyword actually appears somewhere
#             ok, where = matches_keyword_in_card(c, keyword, full_text)
#             if not ok:
#                 continue

#             results.append(
#                 {
#                     "title": c["title"],
#                     "date": page_date or "",
#                     "listing_date": c["date"],
#                     "url": c["url"],
#                     "where_found": where,  # e.g. "title, body"
#                     "description": c["description"],
#                     "tags": tags,
#                     "full_text": full_text,
#                 }
#             )

#         time.sleep(delay)

#     return results


# def parse_date_to_ymd(date_str: str) -> tuple[str, str, str] | None:
#     if not date_str:
#         return None

#     # ISO-like: 2024-04-23
#     m = re.match(r"^\s*(\d{4})-(\d{1,2})-(\d{1,2})\s*$", date_str)
#     if m:
#         y, mth, d = m.groups()
#         return y, f"{int(mth):02d}", f"{int(d):02d}"

#     # Loose numeric: 2024 ... 4 ... 23
#     m = re.search(r"(\d{4}).*?(\d{1,2}).*?(\d{1,2})", date_str)
#     if m:
#         y, mth, d = m.groups()
#         return y, f"{int(mth):02d}", f"{int(d):02d}"

#     # Month name: April 23, 2024
#     months = {
#         "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
#         "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12
#     }
#     m = re.search(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", date_str)
#     if m:
#         mon_name, d, y = m.groups()
#         mon = months.get(mon_name.lower())
#         if mon:
#             return y, f"{mon:02d}", f"{int(d):02d}"

#     return None


# def safe_keyword_for_fs(s: str) -> str:
#     s = s.strip()
#     s = re.sub(r"\s+", "_", s)
#     s = re.sub(r'[\\/:*?"<>|\[\]]', "", s)
#     return s[:60] if len(s) > 60 else s


# def write_txt_files(df: pd.DataFrame, out_dir: str) -> pd.Series:
#     """
#     Write ONE .txt file per article row, including:
#     - title
#     - date (listing_date or article date)
#     - full article text

#     Returns a Series of absolute paths aligned with df index.
#     """
#     os.makedirs(out_dir, exist_ok=True)
#     paths = []

#     base_counts: dict[str, int] = {}

#     for idx, row in df.iterrows():
#         raw_date = str(
#             row.get("listing_date", "") or row.get("date", "") or ""
#         ).strip()

#         ymd = parse_date_to_ymd(raw_date)

#         if ymd:
#             y, mth, d = ymd
#             base = f"ftc_{y}_{mth}_{d}"
#         else:
#             base = f"ftc_nodate_{idx:03d}"

#         count = base_counts.get(base, 0) + 1
#         base_counts[base] = count

#         if count == 1:
#             filename = f"{base}.txt"
#         else:
#             filename = f"{base}_{count:02d}.txt"

#         path = os.path.join(out_dir, filename)

#         title = row.get("title", "") or ""
#         date_line = raw_date
#         article = row.get("full_text", "") or ""

#         with open(path, "w", encoding="utf-8") as f:
#             if title:
#                 f.write(title.strip() + "\n")
#             if date_line:
#                 f.write(date_line.strip() + "\n")
#             if title or date_line:
#                 f.write("\n")
#             f.write(article.strip())
#             f.write("\n")

#         paths.append(os.path.abspath(path))

#     return pd.Series(paths, index=df.index, name="txt_path")


# def main():
#     parser = argparse.ArgumentParser(
#         description="FTC Press Releases search scraper (uses keyword search and writes per-article .txt files)"
#     )
#     parser.add_argument(
#         "--pages", type=int, default=5,
#         help="Number of keyword-search result pages to scan (default 5)"
#     )
#     parser.add_argument(
#         "--keyword", type=str, default="CEO",
#         help='Keyword to search for (as if typed into the site search box, default "CEO")'
#     )
#     parser.add_argument(
#         "--out", type=str, default="ftc_press_releases_from_listing.csv",
#         help="Base output CSV filename (we will also create an XLSX that includes the keyword)"
#     )
#     parser.add_argument(
#         "--delay", type=float, default=0.6,
#         help="Delay (seconds) between page requests"
#     )
#     parser.add_argument(
#         "--save-txt", action="store_true",
#         help="Also write a .txt file for each row (full article) and add a txt_path column"
#     )
#     parser.add_argument(
#         "--txt-dir", type=str, default="ftc_txt",
#         help="Directory to store per-row .txt files (default: ftc_txt)"
#     )

#     args = parser.parse_args()

#     if args.pages < 1:
#         print("Pages must be >= 1", file=sys.stderr)
#         sys.exit(1)

#     # Crawl keyword-search result pages.
#     rows = crawl_listing_only(
#         pages=args.pages, keyword=args.keyword, delay=args.delay
#     )
#     dedup = {r["url"]: r for r in rows}
#     final = list(dedup.values())

#     df = pd.DataFrame(
#         final,
#         columns=[
#             "title",
#             "date",
#             "listing_date",
#             "url",
#             "where_found",
#             "description",
#             "tags",
#             "full_text",
#         ],
#     )

#     # Add search keyword column for tracking.
#     df["search_keyword"] = args.keyword

#     if args.save_txt and not df.empty:
#         txt_paths = write_txt_files(df, args.txt_dir)
#         df["txt_path"] = txt_paths

#     if "tags" in df.columns:
#         df["tags"] = df["tags"].apply(
#             lambda xs: "; ".join(xs) if isinstance(xs, list) else (xs or "")
#         )

#     csv_cols = [
#         c
#         for c in [
#             "title",
#             "date",
#             "listing_date",
#             "url",
#             "where_found",
#             "description",
#             "tags",
#             "txt_path",
#             "search_keyword",
#         ]
#         if c in df.columns
#     ]

#     df[csv_cols].to_csv(args.out, index=False, quoting=csv.QUOTE_ALL)
#     print(f"Saved {len(df)} rows to {args.out}")

#     safe_kw = safe_keyword_for_fs(args.keyword or "keyword")
#     xlsx_name = f"ftc_press_releases_{safe_kw}_from_listing.xlsx"
#     sheet_name = safe_kw[:31] if safe_kw else "Results"
#     sheet_name = re.sub(r"[:\\/?*\[\]]", "", sheet_name) or "Results"

#     with pd.ExcelWriter(xlsx_name, engine="xlsxwriter") as writer:
#         df[csv_cols].to_excel(writer, index=False, sheet_name=sheet_name)
#     print(f"Saved Excel workbook to {xlsx_name} (sheet: {sheet_name})")


# if __name__ == "__main__":
#     main()
import argparse
import csv
import os
import re
import sys
import time
from urllib.parse import urljoin, quote_plus

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_LISTING = "https://www.ftc.gov/news-events/news/press-releases"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; FTCPressScraper/1.2; +https://example.com)"
}


def get_listing_url(page_idx: int) -> str:
    """
    Fallback: plain listing by page number (no keyword filter).
    """
    return BASE_LISTING if page_idx <= 0 else f"{BASE_LISTING}?page={page_idx}"


def get_search_url(keyword: str, page_idx: int) -> str:
    """
    Simulate typing a keyword into the FTC 'Press Releases' search bar.

    First page:  https://www.ftc.gov/news-events/news/press-releases?search=<keyword>
    Next pages:  https://www.ftc.gov/news-events/news/press-releases?search=<keyword>&page=N
    """
    kw = quote_plus((keyword or "").strip())
    if not kw:
        # If no keyword was provided, just fall back to normal listing.
        return get_listing_url(page_idx)

    if page_idx <= 0:
        return f"{BASE_LISTING}?search={kw}"
    else:
        return f"{BASE_LISTING}?search={kw}&page={page_idx}"


def fetch_soup(url: str, session: requests.Session, retries: int = 3, delay: float = 0.6):
    for attempt in range(retries):
        try:
            resp = session.get(url, headers=HEADERS, timeout=20)
            if resp.status_code == 200:
                return BeautifulSoup(resp.text, "lxml")
            time.sleep(delay * (attempt + 1))
        except requests.RequestException:
            time.sleep(delay * (attempt + 1))
    return None


def clean_text(s: str | None) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()


def _find_card_container(a_tag):
    card = a_tag
    for _ in range(6):
        if not card:
            break
        if card.name in ("article", "li", "div"):
            return card
        card = card.parent
    return a_tag.parent if a_tag else None


def _extract_description(card: BeautifulSoup) -> str:
    if not card:
        return ""
    body_div = card.select_one(
        ".field--name-body, .field.field--name-body, .field--type-text-with-summary"
    )
    if body_div:
        desc = clean_text(body_div.get_text(" "))
        if desc:
            return desc
    teaser = card.select_one(".teaser, .summary, .field-content .summary")
    if teaser:
        desc = clean_text(teaser.get_text(" "))
        if desc:
            return desc
    p = card.find("p")
    if p:
        return clean_text(p.get_text(" "))
    return ""


def extract_cards(listing_soup: BeautifulSoup):
    """
    Extract press-release 'cards' from a listing/search page.
    """
    results = []
    seen = set()
    for a in listing_soup.select('a[href^="/news-events/news/press-releases/"]'):
        href = a.get("href", "")
        url = urljoin("https://www.ftc.gov", href)
        if url in seen:
            continue
        seen.add(url)

        card = _find_card_container(a)

        title = clean_text(a.get_text())
        if not title and card:
            h = card.find(["h2", "h3"])
            if h:
                title = clean_text(h.get_text())

        date_text = ""
        if card:
            time_tag = card.find("time")
            if time_tag:
                date_text = clean_text(time_tag.get_text())
            else:
                date_div = card.select_one(".field--name-field-date")
                if date_div:
                    date_text = clean_text(date_div.get_text())

        description = _extract_description(card)

        results.append(
            {
                "title": title,
                "date": date_text,
                "url": url,
                "description": description,
            }
        )
    return results


def matches_keyword_in_card(
    card: dict,
    keyword: str,
    full_text: str | None = None
) -> tuple[bool, str]:
    """
    Case-insensitive phrase search that handles:
    - 'multi-level marketing'
    - 'multi level marketing'
    - uppercase/lowercase
    - hyphen OR space between words

    Looks for the keyword in:
    - title
    - description
    - full_text (body), if provided

    Returns (True/False, "where") where "where" is a comma-separated list
    containing some of: "title", "description", "body".
    """
    if not keyword:
        return False, ""

    words = re.split(r"[-\s]+", keyword.strip().lower())
    pattern_str = r"[-\s]+".join(map(re.escape, words))
    pattern = re.compile(pattern_str, re.IGNORECASE)

    title = card.get("title", "") or ""
    description = card.get("description", "") or ""

    found_where: list[str] = []

    if pattern.search(title):
        found_where.append("title")

    if pattern.search(description):
        found_where.append("description")

    if full_text:
        if pattern.search(full_text):
            found_where.append("body")

    if found_where:
        return True, ", ".join(found_where)

    return False, ""


def extract_page_date(article_soup: BeautifulSoup) -> str:
    if not article_soup:
        return ""

    t = article_soup.find("time")
    if t:
        dt = t.get("datetime", "").strip()
        if dt:
            return dt
        txt = clean_text(t.get_text(" "))
        if txt:
            return txt

    date_div = article_soup.select_one(
        ".field--name-field-date, .published-date, .date"
    )
    if date_div:
        txt = clean_text(date_div.get_text(" "))
        if txt:
            return txt

    return ""


def extract_tags(article_soup: BeautifulSoup) -> list[str]:
    if not article_soup:
        return []

    candidates = [
        ".field--name-field-tags a",
        ".field--name-field-topics a",
        ".tags a",
        "a[rel='tag']",
        ".o-article__tags a",
        "ul.tags li a",
    ]
    tags = []
    for sel in candidates:
        for a in article_soup.select(sel):
            txt = clean_text(a.get_text())
            if txt and txt not in tags:
                tags.append(txt)
        if tags:
            break
    return tags


def extract_full_article_text(article_soup: BeautifulSoup) -> str:
    """
    Extract the article body while preserving paragraph breaks.
    Each <p> becomes one paragraph, separated by a blank line.
    """
    if not article_soup:
        return ""

    # Helper to turn a container node into paragraphs
    def paragraphs_from_node(node: BeautifulSoup) -> str:
        ps = node.find_all("p")
        paras = []
        for p in ps:
            txt = clean_text(p.get_text(" "))
            if txt:
                paras.append(txt)
        if paras:
            return "\n\n".join(paras)
        return ""

    candidates = [
        ".field--name-body",
        "article .o-article__content",
        "article .article__content",
        "main .field--name-body",
        "div.article-body",
        "div.node__content",
        "div.region-content",
    ]
    for sel in candidates:
        node = article_soup.select_one(sel)
        if node:
            text = paragraphs_from_node(node)
            if text:
                return text

    # Fallback: article tag
    art = article_soup.find("article")
    if art:
        text = paragraphs_from_node(art)
        if text:
            return text

    # Fallback: main tag
    main = article_soup.find("main")
    if main:
        text = paragraphs_from_node(main)
        if text:
            return text

    # Last resort: all <p> in the document
    ps = article_soup.find_all("p")
    paras = []
    for p in ps:
        txt = clean_text(p.get_text(" "))
        if txt:
            paras.append(txt)
    if paras:
        return "\n\n".join(paras)

    return ""


def fetch_article_bundle(
    url: str,
    session: requests.Session,
    retries: int = 3,
    delay: float = 0.6
):
    soup = fetch_soup(url, session, retries=retries, delay=delay)
    if not soup:
        return "", "", []
    full_text = extract_full_article_text(soup)
    page_date = extract_page_date(soup)
    tags = extract_tags(soup)
    return full_text, page_date, tags


def crawl_listing_only(pages: int, keyword: str, delay: float):
    """
    Behavior:
    - For each page index, build a URL as if the user had typed `keyword`
      into the FTC Press Releases "Search / Keyword" box.
    - Crawl up to `pages` search-result pages.
    - For each article card, fetch the full article.
    - Keep ONLY rows where the keyword appears in title/description/body.
    """
    session = requests.Session()
    session.headers.update(HEADERS)
    results = []
    seen_urls = set()

    for page_idx in range(pages):
        url = get_search_url(keyword, page_idx)
        soup = fetch_soup(url, session)
        if not soup:
            continue

        cards = extract_cards(soup)

        # If a page has no cards at all, assume we're past the last results page.
        if not cards:
            break

        for c in cards:
            if c["url"] in seen_urls:
                continue
            seen_urls.add(c["url"])

            # Fetch full article first
            full_text, page_date, tags = fetch_article_bundle(
                c["url"], session, retries=2, delay=delay
            )
            if not full_text:
                full_text = c.get("description", "") or ""

            # Only keep it if the keyword actually appears somewhere
            ok, where = matches_keyword_in_card(c, keyword, full_text)
            if not ok:
                continue

            results.append(
                {
                    "title": c["title"],
                    "date": page_date or "",
                    "listing_date": c["date"],
                    "url": c["url"],
                    "where_found": where,  # e.g. "title, body"
                    "description": c["description"],
                    "tags": tags,
                    "full_text": full_text,
                }
            )

        time.sleep(delay)

    return results


def parse_date_to_ymd(date_str: str) -> tuple[str, str, str] | None:
    if not date_str:
        return None

    # ISO-like: 2024-04-23
    m = re.match(r"^\s*(\d{4})-(\d{1,2})-(\d{1,2})\s*$", date_str)
    if m:
        y, mth, d = m.groups()
        return y, f"{int(mth):02d}", f"{int(d):02d}"

    # Loose numeric: 2024 ... 4 ... 23
    m = re.search(r"(\d{4}).*?(\d{1,2}).*?(\d{1,2})", date_str)
    if m:
        y, mth, d = m.groups()
        return y, f"{int(mth):02d}", f"{int(d):02d}"

    # Month name: April 23, 2024
    months = {
        "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
        "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12
    }
    m = re.search(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", date_str)
    if m:
        mon_name, d, y = m.groups()
        mon = months.get(mon_name.lower())
        if mon:
            return y, f"{mon:02d}", f"{int(d):02d}"

    return None


def safe_keyword_for_fs(s: str) -> str:
    s = s.strip()
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r'[\\/:*?"<>|\[\]]', "", s)
    return s[:60] if len(s) > 60 else s


def write_txt_files(df: pd.DataFrame, out_dir: str) -> pd.Series:
    """
    Write ONE .txt file per article row, including:
    - title
    - date (listing_date or article date)
    - full article text (with paragraph breaks preserved)

    Returns a Series of absolute paths aligned with df index.
    """
    os.makedirs(out_dir, exist_ok=True)
    paths = []

    base_counts: dict[str, int] = {}

    for idx, row in df.iterrows():
        raw_date = str(
            row.get("listing_date", "") or row.get("date", "") or ""
        ).strip()

        ymd = parse_date_to_ymd(raw_date)

        if ymd:
            y, mth, d = ymd
            base = f"ftc_{y}_{mth}_{d}"
        else:
            base = f"ftc_nodate_{idx:03d}"

        count = base_counts.get(base, 0) + 1
        base_counts[base] = count

        if count == 1:
            filename = f"{base}.txt"
        else:
            filename = f"{base}_{count:02d}.txt"

        path = os.path.join(out_dir, filename)

        title = row.get("title", "") or ""
        date_line = raw_date
        article = row.get("full_text", "") or ""

        with open(path, "w", encoding="utf-8") as f:
            if title:
                f.write(title.strip() + "\n")
            if date_line:
                f.write(date_line.strip() + "\n")
            if title or date_line:
                f.write("\n")
            # article already has \n\n between paragraphs; just write it
            f.write(article.strip())
            f.write("\n")

        paths.append(os.path.abspath(path))

    return pd.Series(paths, index=df.index, name="txt_path")


def main():
    parser = argparse.ArgumentParser(
        description="FTC Press Releases search scraper (uses keyword search and writes per-article .txt files)"
    )
    parser.add_argument(
        "--pages", type=int, default=5,
        help="Number of keyword-search result pages to scan (default 5)"
    )
    parser.add_argument(
        "--keyword", type=str, default="CEO",
        help='Keyword to search for (as if typed into the site search box, default "CEO")'
    )
    parser.add_argument(
        "--out", type=str, default="ftc_press_releases_from_listing.csv",
        help="Base output CSV filename (we will also create an XLSX that includes the keyword)"
    )
    parser.add_argument(
        "--delay", type=float, default=0.6,
        help="Delay (seconds) between page requests"
    )
    parser.add_argument(
        "--save-txt", action="store_true",
        help="Also write a .txt file for each row (full article) and add a txt_path column"
    )
    parser.add_argument(
        "--txt-dir", type=str, default="ftc_txt",
        help="Directory to store per-row .txt files (default: ftc_txt)"
    )

    args = parser.parse_args()

    if args.pages < 1:
        print("Pages must be >= 1", file=sys.stderr)
        sys.exit(1)

    # Crawl keyword-search result pages.
    rows = crawl_listing_only(
        pages=args.pages, keyword=args.keyword, delay=args.delay
    )
    dedup = {r["url"]: r for r in rows}
    final = list(dedup.values())

    df = pd.DataFrame(
        final,
        columns=[
            "title",
            "date",
            "listing_date",
            "url",
            "where_found",
            "description",
            "tags",
            "full_text",
        ],
    )

    # Add search keyword column for tracking.
    df["search_keyword"] = args.keyword

    if args.save_txt and not df.empty:
        txt_paths = write_txt_files(df, args.txt_dir)
        df["txt_path"] = txt_paths

    if "tags" in df.columns:
        df["tags"] = df["tags"].apply(
            lambda xs: "; ".join(xs) if isinstance(xs, list) else (xs or "")
        )

    csv_cols = [
        c
        for c in [
            "title",
            "date",
            "listing_date",
            "url",
            "where_found",
            "description",
            "tags",
            "txt_path",
            "search_keyword",
        ]
        if c in df.columns
    ]

    df[csv_cols].to_csv(args.out, index=False, quoting=csv.QUOTE_ALL)
    print(f"Saved {len(df)} rows to {args.out}")

    safe_kw = safe_keyword_for_fs(args.keyword or "keyword")
    xlsx_name = f"ftc_press_releases_{safe_kw}_from_listing.xlsx"
    sheet_name = safe_kw[:31] if safe_kw else "Results"
    sheet_name = re.sub(r"[:\\/?*\[\]]", "", sheet_name) or "Results"

    with pd.ExcelWriter(xlsx_name, engine="xlsxwriter") as writer:
        df[csv_cols].to_excel(writer, index=False, sheet_name=sheet_name)
    print(f"Saved Excel workbook to {xlsx_name} (sheet: {sheet_name})")


if __name__ == "__main__":
    main()
