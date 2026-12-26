import argparse
import csv
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urldefrag, urljoin, urlparse

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; link-checker/1.0)"}


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        for name, value in attrs:
            if name == "href" and value:
                self.links.append(value.strip())


def fetch(url, timeout):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return res.status, res.geturl(), res.read()


def check(url, timeout):
    # some sites reject HEAD but open fine in a browser, so retry with GET
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=HEADERS, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                return res.status, res.geturl(), ""
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return e.code, url, e.reason or ""
        except Exception as e:
            return 0, url, str(e)


def main():
    parser = argparse.ArgumentParser(description="Check links on a public web page")
    parser.add_argument("url", help="page url to check")
    parser.add_argument("-o", "--output", default="links.csv")
    parser.add_argument("--limit", type=int, default=50, help="max links to check")
    parser.add_argument("--timeout", type=float, default=10)
    args = parser.parse_args()

    try:
        status, final_url, body = fetch(args.url, args.timeout)
    except Exception as e:
        print(f"could not open page: {e}")
        return 2

    page = LinkParser()
    page.feed(body.decode("utf-8", errors="ignore"))

    links = []
    for href in page.links:
        if href.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        # /page#part1 and /page#part2 are the same page, check it once
        full = urldefrag(urljoin(final_url, href))[0]
        if urlparse(full).scheme not in ("http", "https"):
            continue
        if full not in links:
            links.append(full)

    links = links[: args.limit]
    print(f"page {final_url} status {status}")
    print(f"checking {len(links)} links")

    rows = []
    broken = 0
    for link in links:
        code, final, note = check(link, args.timeout)
        ok = 200 <= code < 400
        if not ok:
            broken += 1
        rows.append({
            "url": link,
            "status": code,
            "ok": "yes" if ok else "no",
            "final_url": final,
            "note": note,
        })
        print(code, link)

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["url", "status", "ok", "final_url", "note"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"saved {len(rows)} rows to {args.output}, broken {broken}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
