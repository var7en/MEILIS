#!/usr/bin/env python3
"""HEAD-check Buildroot's configured source archives without downloading them."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
INFO = ROOT / "output" / "show-info.json"
REPORT = ROOT / "logs" / "buildroot-download-manifest.tsv"


def main() -> int:
    if not INFO.is_file():
        print(f"Missing Buildroot metadata: {INFO}", file=sys.stderr)
        print("Run `make show-info` after configuration; this script does not build.", file=sys.stderr)
        return 2

    data = json.loads(INFO.read_text(encoding="utf-8"))
    candidates = {}
    for package, metadata in data.items():
        for item in metadata.get("downloads") or []:
            filename = item.get("source", "")
            uris = item.get("uris") or []
            if not filename or any(uri.startswith("local+") for uri in uris):
                continue
            mirror = next(
                (uri for uri in uris if "sources.buildroot.net" in uri),
                None,
            )
            if mirror is None:
                candidates.setdefault(filename, {"packages": set(), "url": ""})
            else:
                base = mirror.split("+", 1)[-1]
                url = base.rstrip("/") + "/" + filename
                entry = candidates.setdefault(
                    filename, {"packages": set(), "url": url}
                )
                if not entry["url"]:
                    entry["url"] = url
            candidates[filename]["packages"].add(package)

    def check(item):
        filename, entry = item
        url = entry["url"]
        if not url:
            return filename, entry, None, "no Buildroot mirror URL"
        request = Request(
            url,
            method="HEAD",
            headers={"User-Agent": "MEILIS-buildroot-source-size-audit"},
        )
        try:
            with urlopen(request, timeout=30) as response:
                size = response.headers.get("Content-Length")
                return filename, entry, int(size) if size else None, str(response.status)
        except Exception as error:  # Network availability is part of the report.
            return filename, entry, None, str(error)

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(check, sorted(candidates.items())))

    known_total = sum(size for _, _, size, _ in results if size is not None)
    lines = [
        "status\tbytes\tpackage(s)\tfilename\tURL",
    ]
    for filename, entry, size, status in results:
        package_names = ",".join(sorted(entry["packages"]))
        lines.append(
            f"{status}\t{size if size is not None else 'UNKNOWN'}\t"
            f"{package_names}\t{filename}\t{entry['url']}"
        )
    lines.extend(
        [
            "",
            f"unique_remote_archives\t{len(candidates)}",
            f"known_compressed_bytes\t{known_total}",
            f"known_compressed_MB_decimal\t{known_total / 1_000_000:.1f}",
            f"unknown_size_archives\t{sum(size is None for _, _, size, _ in results)}",
            "Note: HEAD only; no source archive bodies are downloaded.",
        ]
    )
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Checked {len(candidates)} unique remote archives using HTTP HEAD only.")
    print(f"Known compressed total: {known_total / 1_000_000:.1f} MB (decimal).")
    print(f"Unknown sizes: {sum(size is None for _, _, size, _ in results)}.")
    print(f"Report: {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
