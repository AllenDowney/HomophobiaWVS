"""Code labels from a pdt dataset repo's variable page.

Workaround for planning/issues.md #2: pdt documents no way to get a code's label in code, so this
reads the first table of docs/variables/<name>.html (Code, Label, Status, ...). Remove when pdt has one.
"""
import html
import re
from pathlib import Path


def site_labels(repo, name):
    t = (Path(repo) / "docs/variables" / f"{name}.html").read_text()
    t = re.search(r"<table.*?</table>", t, re.S).group(0)
    out = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        cells = [html.unescape(re.sub("<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) >= 2 and cells[0].lstrip("-").isdigit():
            out[int(cells[0])] = cells[1]
    return out
