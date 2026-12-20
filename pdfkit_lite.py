#!/usr/bin/env python3
"""PDF Kit Lite - merge a folder of PDFs, or split one PDF. Free, MIT licensed.

Usage:
    python pdfkit_lite.py merge FOLDER [-o OUTPUT.pdf] [--overwrite]
    python pdfkit_lite.py split FILE.pdf [--ranges 1-3,5] [-o OUTPUT_DIR] [--overwrite]

Runs locally; original files are never modified.
"""
from __future__ import annotations

import argparse
import logging
import os
import re
import sys
from pathlib import Path

__version__ = "1.0.0"

# pypdf prints parser warnings for damaged files; we report those ourselves.
logging.getLogger("pypdf").setLevel(logging.ERROR)

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:  # pragma: no cover
    sys.stderr.write("Error: pypdf is not installed. Run: pip install -r requirements.txt\n")
    raise SystemExit(2)


class LiteError(Exception):
    """An error shown to the user as a short message."""


# ---------------------------------------------------------------- helpers

def natural_key(name: str):
    """Sort key so that doc2.pdf comes before doc10.pdf."""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", name)]


def same_file(a: Path, b: Path) -> bool:
    try:
        return os.path.samefile(a, b)
    except OSError:
        return a.resolve() == b.resolve()


def open_reader(path: Path) -> PdfReader:
    if not path.is_file():
        raise LiteError(f"File not found: {path}")
    try:
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            # try the empty password (some files are "encrypted" without a real password)
            if not reader.decrypt(""):
                raise LiteError(f"Password-protected PDF, skipped: {path.name}")
        _ = len(reader.pages)
    except LiteError:
        raise
    except Exception as exc:  # damaged or not a PDF
        raise LiteError(f"Cannot read {path.name}: {exc}") from exc
    return reader


def check_output_safe(out: Path, inputs: list[Path], overwrite: bool) -> None:
    for src in inputs:
        if out.exists() and same_file(out, src):
            raise LiteError(f"Refusing to overwrite the input file {src.name}. Choose another output name.")
        if out.resolve() == src.resolve():
            raise LiteError(f"Refusing to overwrite the input file {src.name}. Choose another output name.")
    if out.exists() and not overwrite:
        raise LiteError(f"Output already exists: {out} (add --overwrite to replace it, or choose another name)")


def write_pdf(writer: PdfWriter, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    with open(tmp, "wb") as fh:
        writer.write(fh)
    os.replace(tmp, out)


# ---------------------------------------------------------------- merge

def list_pdfs(folder: Path) -> list[Path]:
    files = [
        p for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() == ".pdf" and not p.name.startswith(".")
    ]
    return sorted(files, key=lambda p: natural_key(p.name))


def cmd_merge(args) -> int:
    folder = Path(args.folder)
    if not folder.is_dir():
        raise LiteError(f"Folder not found: {folder}")
    out = Path(args.output) if args.output else folder.parent / f"{folder.resolve().name}_merged.pdf"
    if out.suffix.lower() != ".pdf":
        raise LiteError("The output file must end with .pdf")

    all_pdfs = list_pdfs(folder)
    # An output that sits inside the input folder is not merged into itself,
    # but it must never be an existing input that would be silently replaced.
    if any(p.resolve() == out.resolve() or (out.exists() and same_file(p, out)) for p in all_pdfs):
        raise LiteError(f"Refusing to overwrite the input file {out.name}. Choose another output name.")
    files = all_pdfs
    if not files:
        raise LiteError(f"No PDF files found in {folder}")
    check_output_safe(out, files, args.overwrite)

    writer = PdfWriter()
    merged, skipped, total_pages = 0, 0, 0
    for p in files:
        try:
            reader = open_reader(p)
            n = len(reader.pages)
            for page in reader.pages:
                writer.add_page(page)
        except LiteError as exc:
            print(f"  SKIP  {p.name}: {str(exc).split(': ', 1)[-1] if p.name in str(exc) else exc}")
            skipped += 1
            continue
        merged += 1
        total_pages += n
        print(f"  OK    {p.name}: {n} page(s)")

    if merged == 0:
        raise LiteError("None of the PDF files could be read; nothing was written.")
    writer.add_metadata({"/Producer": f"PDF Kit Lite {__version__}", "/Creator": "PDF Kit Lite"})
    write_pdf(writer, out)
    print(f"Saved {out} ({total_pages} pages from {merged} files, {skipped} skipped)")
    return 0


# ---------------------------------------------------------------- split

def parse_ranges(spec: str, page_count: int) -> list[tuple[str, list[int]]]:
    """'1-3,5' -> [('1-3', [0,1,2]), ('5', [4])] (zero-based page indexes)."""
    parts = [s.strip() for s in spec.replace("，", ",").split(",")]
    parts = [s for s in parts if s]
    if not parts:
        raise LiteError("Empty page range.")
    result = []
    for part in parts:
        m = re.fullmatch(r"(\d+)(?:\s*-\s*(\d+)?)?", part)
        m2 = re.fullmatch(r"-\s*(\d+)", part)
        if m2:
            start, end = 1, int(m2.group(1))
        elif m:
            start = int(m.group(1))
            if m.group(2):
                end = int(m.group(2))
            elif "-" in part:  # "4-" means page 4 to the end
                end = page_count
            else:
                end = start
        else:
            raise LiteError(f"Invalid page range '{part}'. Use forms like 1-3,5 or 4-.")
        if start < 1 or end < 1:
            raise LiteError(f"Page numbers start at 1 (in '{part}').")
        if end < start:
            raise LiteError(f"Range '{part}': the end page is before the start page.")
        if end > page_count:
            raise LiteError(f"Range '{part}' goes past the last page ({page_count}).")
        label = f"{start}-{end}" if end != start else f"{start}"
        result.append((label, list(range(start - 1, end))))
    return result


def cmd_split(args) -> int:
    src = Path(args.file)
    if src.suffix.lower() != ".pdf":
        raise LiteError(f"Not a PDF file: {src}")
    reader = open_reader(src)
    total = len(reader.pages)
    if total == 0:
        raise LiteError(f"{src.name} has no pages.")

    if args.ranges:
        chunks = parse_ranges(args.ranges, total)
    else:
        chunks = [(str(i), [i - 1]) for i in range(1, total + 1)]

    out_dir = Path(args.output) if args.output else src.parent / f"{src.stem}_split"
    if out_dir.exists() and not out_dir.is_dir():
        raise LiteError(f"Output path is a file, not a folder: {out_dir}")

    width = len(str(total))
    planned = []
    for idx, (label, pages) in enumerate(chunks, start=1):
        if args.ranges:
            name = f"{src.stem}_{idx}_p{label}.pdf"
        else:
            name = f"{src.stem}_p{int(label):0{width}d}.pdf"
        planned.append((out_dir / name, pages, label))

    for out, _pages, _label in planned:
        check_output_safe(out, [src], args.overwrite)

    for out, pages, label in planned:
        writer = PdfWriter()
        for i in pages:
            writer.add_page(reader.pages[i])
        writer.add_metadata({"/Producer": f"PDF Kit Lite {__version__}", "/Creator": "PDF Kit Lite"})
        write_pdf(writer, out)
        print(f"  OK    {out.name}: {len(pages)} page(s)")
    kind = "range" if args.ranges else "single-page"
    print(f"Saved {len(planned)} {kind} file(s) to {out_dir} (source: {src.name}, {total} pages)")
    return 0


# ---------------------------------------------------------------- CLI

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdfkit_lite.py",
        description="PDF Kit Lite: merge a folder of PDFs, or split one PDF. Originals are never modified.",
    )
    parser.add_argument("--version", action="version", version=f"PDF Kit Lite {__version__}")
    sub = parser.add_subparsers(dest="command", required=True, metavar="{merge,split}")

    m = sub.add_parser("merge", help="merge all PDFs in a folder into one PDF (natural file-name order)")
    m.add_argument("folder", help="folder containing the PDF files")
    m.add_argument("-o", "--output", help="output PDF (default: <folder>_merged.pdf next to the folder)")
    m.add_argument("--overwrite", action="store_true", help="replace the output file if it already exists")
    m.set_defaults(func=cmd_merge)

    s = sub.add_parser("split", help="split a PDF by page ranges, or into single pages")
    s.add_argument("file", help="PDF file to split")
    s.add_argument("-r", "--ranges", help="page ranges, e.g. 1-3,5 ; each part becomes one file (default: one file per page)")
    s.add_argument("-o", "--output", help="output folder (default: <file>_split next to the file)")
    s.add_argument("--overwrite", action="store_true", help="replace existing output files")
    s.set_defaults(func=cmd_split)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except LiteError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
