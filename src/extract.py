"""Optional re-extraction of the compact offline inputs from original archives."""

import re
import zipfile

import pandas as pd
from bs4 import BeautifulSoup

from .common import CFG, LEVELS, LIGHTS, LINES, RAW, ROOT, digest, require, save


def growth():
    doc = BeautifulSoup(
        (RAW / "growth.html").read_bytes(), "html.parser", from_encoding="utf-8"
    )
    rows = []
    for table, t in enumerate(doc.select("table")[:2], 1):
        tr = t.select("tr")
        require(
            len(tr) == 19
            and [float(x.text.strip().strip("g")) for x in tr[0].select("th,td")[-6:]]
            == LEVELS,
            "gravity header",
        )
        for j in range(9):
            cells = [c.get_text(" ", strip=True) for c in tr[2 * j + 1].select("td")]
            if j % 3 == 0:
                require(cells[0].startswith(LINES[j // 3]), "line label")
            require(cells[-7].replace("→", "then") == LIGHTS[j % 3], "light label")
            for col, (val, n) in enumerate(
                zip(cells[-6:], tr[2 * j + 2].select("td")[-6:], strict=True), 1
            ):
                mean, se = re.match(r"(\d+\.\d+) \(±([\d.]+)\)", val).groups()
                count = n.get_text(" ", strip=True)
                rows.append(
                    [
                        table,
                        j + 1,
                        col,
                        float(mean),
                        float(se),
                        count.split()[-1],
                        count,
                    ]
                )
    check = pd.read_csv(RAW / "author_check.csv")
    parsed = pd.DataFrame(rows, columns=[*check.columns, "printed_count"])
    pd.testing.assert_frame_equal(parsed[check.columns], check)
    save(parsed, RAW / "growth_cells.csv")


def nasa():
    for i in (251, 314, 480):
        with zipfile.ZipFile(RAW / f"{i}.zip") as z:
            table = pd.read_csv(z.open(f"s_OSD-{i}.txt"), sep="\t")
        if i != 480:
            st = pd.read_csv(
                RAW / ("SampleTable.csv" if i == 251 else "314.csv"), index_col=0
            )
            require(set(table["Sample Name"]) == set(st.index), "sample IDs")
        keep = [
            x
            for x in table
            if x.startswith("Factor Value")
            or x
            in [
                "Sample Name",
                "Source Name",
                "Characteristics[Organism]",
                "Characteristics[ecotype]",
                "Characteristics[Ecotype]",
                "Characteristics[Run Number]",
                "Characteristics[Material Type]",
                "Characteristics[Strain]",
            ]
        ]
        save(table[keep], RAW / f"samples{i}.csv")
    # Freeze membership from annotation alone before selecting any effect sizes.
    file = RAW / "differential_expression.csv"
    annotations = pd.read_csv(file, usecols=["TAIR", "GOSLIM_IDS"])
    members = []
    for go in CFG["gene_sets"]:
        genes = annotations.loc[
            annotations.GOSLIM_IDS.fillna("")
            .str.split("|", regex=False)
            .map(lambda terms, go=go: go in terms),
            "TAIR",
        ]
        members.extend((go, x) for x in sorted(set(genes)))
    save(pd.DataFrame(members, columns=["go", "TAIR"]), RAW / "sets.csv")
    contrasts = [
        c
        for c in pd.read_csv(file, nrows=0)
        if c.startswith("Log2fc_")
        and c.endswith("v(Space Flight & 1G by centrifugation)")
    ]
    require(len(contrasts) == 5, "contrast count")
    chunks = pd.read_csv(file, usecols=["TAIR", *contrasts], chunksize=3000)
    ids = {x[1] for x in members}
    df = pd.concat([chunk[chunk.TAIR.isin(ids)] for chunk in chunks])
    require(df.TAIR.is_unique, "gene ID collision")
    save(df, RAW / "effects.csv")


def fetch():
    # PMC HTML includes dynamic markup. Verify all numeric fields against
    # the frozen second transcription in growth() after downloading.
    path = RAW / "growth.html"
    if not path.exists():
        import requests

        response = requests.get(
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC5748516/", timeout=45
        )
        response.raise_for_status()
        require(b"<table" in response.content, "PMC did not serve the article")
        path.write_bytes(response.content)
    import requests

    for source in pd.read_csv(ROOT / "data/sources.csv").itertuples():
        if source.kind != "archive":
            continue
        path = RAW / source.file_name
        if not path.exists():
            response = requests.get(source.url, timeout=120)
            response.raise_for_status()
            import hashlib

            require(
                hashlib.sha256(response.content).hexdigest() == source.checksum,
                "Upstream changed. Review " + source.file_name,
            )
            path.write_bytes(response.content)
        require(digest(path) == source.checksum, "Archive checksum " + source.file_name)


if __name__ == "__main__":
    import sys

    if "--fetch" in sys.argv:
        fetch()
    growth()
    nasa()
