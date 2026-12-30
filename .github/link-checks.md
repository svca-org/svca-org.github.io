# Checking SVCA links

Run `python3 .github/check_local.py` from the repository root with Python 3.
The check reads the static HTML tree without network access. It prints source
paths and line numbers and exits with a failure for missing pages or assets,
empty links, and links to missing or ambiguous fragments. Directory URLs need
an index.html. The check uses the source HTML and skips Liquid expressions.

For an external report, download the Link check run's `link-reports` artifact.
Run the following from the repository root with the extracted report available.
Use status 2 for a completed Lychee scan with link findings or 0 for a clean scan.

```sh
python3 .github/external_report.py 2 path/to/link-report.md
```

The summary groups HTTP and HTTPS URLs by destination. Missing pages (404 or 410)
and unclassified errors cause failure. Access denials, rate limits and network
failures remain visible for manual review. Use the original report to locate
each occurrence. A successful HTTP response still needs a content check if a
URL may redirect to an unrelated page.
