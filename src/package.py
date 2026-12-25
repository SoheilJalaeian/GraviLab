"""Bundle the redistributable project and compact inputs, excluding local caches."""

from zipfile import ZIP_DEFLATED, ZipFile

import pandas as pd
import yaml

from .common import RAW, ROOT
from .validate import sources


def package():
    sources()
    register = pd.read_csv(ROOT / "data/sources.csv")
    paths = {RAW / r.file_name for r in register.itertuples() if r.kind == "compact"}
    for name in [
        "README.md",
        "ROADMAP.md",
        "CITATION.cff",
        "LICENSE",
        "docs/dashboard.png",
        "requirements.txt",
        "pytest.ini",
        ".gitignore",
        ".gitattributes",
    ]:
        paths.add(ROOT / name)
    paths.update(p for p in (ROOT / "data").iterdir() if p.is_file())
    for folder in ["config", "reports", "data/curated", "src", "tests", "notebooks"]:
        paths.update(
            p
            for p in (ROOT / folder).rglob("*")
            if p.is_file()
            and p.suffix
            in {".csv", ".md", ".yaml", ".ipynb", ".py", ".png", ".html", ".txt", ".css", ".js"}
        )
    version = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf8"))["version"]
    archive = ROOT / f"GraviLab-v{version}.zip"
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as z:
        for p in sorted(paths):
            z.write(p, f"{archive.stem}/{p.relative_to(ROOT).as_posix()}")
    print(len(paths), "files packaged in", archive.name)


if __name__ == "__main__":
    package()
