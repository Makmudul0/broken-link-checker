# broken-link-checker

Small script to check links on a public web page. It opens the page, collects the links and checks each one. The result saves to a csv file with url, status and final url.

No extra packages needed. It uses only the Python standard library.

## Usage

```bash
python3 check_links.py https://www.python.org/ -o links.csv --limit 50
```

Options:

- `--limit` sets the max number of links to check
- `--timeout` sets how many seconds to wait for each link
- `-o` sets the output csv file name

Exit code is 0 when all links are ok. It is 1 when some link is broken and 2 when the main page does not open.

Sample output is in `sample_links.csv`. That one came from the python.org home page.

## Notes

Mail links and phone links are skipped. The same page with a different section part is checked only once. Some sites reject a HEAD request, so the script tries a normal GET request after that.
