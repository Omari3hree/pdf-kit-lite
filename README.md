<p align="center"><img src="assets/banner.png" alt="PDF Kit Lite" width="900"></p>

# PDF Kit Lite

Two small command-line tools for everyday PDF chores:

- **merge** – combine all `.pdf` files in a folder into one PDF, in **natural file-name order** (`doc2.pdf` before `doc10.pdf`).
- **split** – split one PDF by **page ranges** (e.g. `1-3,5`), or into **single-page PDFs**.

Everything runs locally on Windows, macOS and Linux. Your files are never uploaded, and your original files are never modified.

Free and open source under the [MIT license](LICENSE). *(中文说明见 [README_zh.md](README_zh.md))*

---

## Quickstart

1. Install **Python 3.9 or newer** from <https://www.python.org/downloads/> (on Windows, tick *"Add python.exe to PATH"*).
2. Download this repository (**Code → Download ZIP**) and unzip it, or clone it:
   ```
   git clone https://github.com/Omari3hree/pdf-kit-lite.git
   cd pdf-kit-lite
   ```
3. Install the only dependency:
   ```
   pip install -r requirements.txt
   ```
   (macOS/Linux: use `pip3` and `python3` if `pip` / `python` are not found.)
4. Try it on the included sample data:
   ```
   python pdfkit_lite.py merge examples/sample_data -o merged.pdf
   python pdfkit_lite.py split examples/sample_data/doc_02.pdf --ranges 1-2,4
   ```

Run `python pdfkit_lite.py <command> -h` to see all options of a command.

## merge – a folder of PDFs into one

```
python pdfkit_lite.py merge examples/sample_data -o examples/sample_output/docs_merged.pdf
```

Output:

```
  OK    doc_01.pdf: 2 page(s)
  OK    doc_02.pdf: 4 page(s)
  OK    doc_03.pdf: 1 page(s)
Saved examples/sample_output/docs_merged.pdf (7 pages from 3 files, 0 skipped)
```

| Option | Meaning |
|---|---|
| `-o, --output FILE` | output PDF (default: `<folder>_merged.pdf` next to the folder) |
| `--overwrite` | replace the output file if it already exists |

How it behaves:

- Only `.pdf` files directly in the folder are merged (case-insensitive, so `.PDF` works too). Hidden files are ignored.
- Files are merged in natural file-name order: `doc1`, `doc2`, `doc10`.
- A damaged PDF is **skipped** with a `SKIP` message; the other files are still merged.
- Without `-o`, the result is saved next to the folder, so it is never picked up as an input.

## split – page ranges or single pages

```
# pages 1-2 in one file, page 4 in another
python pdfkit_lite.py split examples/sample_data/doc_02.pdf --ranges 1-2,4 -o examples/sample_output/doc_02_ranges

# one PDF per page
python pdfkit_lite.py split examples/sample_data/doc_01.pdf -o examples/sample_output/doc_01_pages
```

Output of the first command:

```
  OK    doc_02_1_p1-2.pdf: 2 page(s)
  OK    doc_02_2_p4.pdf: 1 page(s)
Saved 2 range file(s) to examples/sample_output/doc_02_ranges (source: doc_02.pdf, 4 pages)
```

| Option | Meaning |
|---|---|
| `-r, --ranges SPEC` | page ranges, e.g. `1-3,5`; each comma-separated part becomes one file. `3-` = page 3 to the end, `-2` = start to page 2. Without this option, every page becomes its own PDF |
| `-o, --output DIR` | output folder (default: `<file>_split` next to the file) |
| `--overwrite` | replace existing output files |

Page numbers start at 1. Ranges are written in the order you give them, and a page may appear in more than one range.

## Safety

- Original files are **never modified**. Results are always written to a new file or folder.
- Existing output files are not replaced unless you add `--overwrite`.
- The tool refuses to write its output over one of the input PDFs, even with `--overwrite`.

## Limits

- Password-protected PDFs are skipped (merge) or rejected (split).
- Lite does not add bookmarks, reorder files by date, or include sub-folders. See the Pro Kit below.

## Troubleshooting

| Problem | Fix |
|---|---|
| `python` is not recognized | Reinstall Python and tick "Add python.exe to PATH", or try `py pdfkit_lite.py ...` on Windows. |
| `pypdf is not installed` | Run `pip install -r requirements.txt`. |
| `Output already exists` | Add `--overwrite`, or choose another output name. |
| `Refusing to overwrite the input file` | Choose an output name that is not one of the input PDFs. |
| `Range ... goes past the last page` | Check the page count of the PDF and fix the range. |

## Lite vs Pro

This repository is the free edition. The **PDF Automation Kit (Pro)** adds four more tools, more options, and a friendlier interface for people who would rather not type commands.

| | **Lite (Free, MIT)** | **[PDF Automation Kit ($9 on Gumroad)](https://5836123617810.gumroad.com/l/pdf-automation-kit)** |
|---|---|---|
| merge all PDFs in a folder (natural order) | ✅ | ✅ |
| split by page ranges / into single pages | ✅ | ✅ |
| merge options: bookmarks, sort by date or size, custom order file, sub-folders | – | ✅ |
| split options: every N pages, odd/even pages, reverse ranges | – | ✅ |
| **watermark**: text watermarks, diagonal / tiled / center, Chinese supported | – | ✅ |
| **compress**: optimize PDFs with a before/after size report | – | ✅ |
| **extract**: text to `.txt` / `.md` plus a CSV summary | – | ✅ |
| **images2pdf**: JPG / PNG / WEBP images into one PDF | – | ✅ |
| Interactive question-and-answer menu (English / 中文) | – | ✅ |
| One-click launchers for Windows and Mac | – | ✅ |
| License | MIT (open source) | Personal and internal use |

If Lite does what you need, enjoy it. If you need the extra tools, the Pro Kit is here: [PDF Automation Kit on Gumroad](https://5836123617810.gumroad.com/l/pdf-automation-kit).

> **Need both Excel and PDF tools?** The [Python Office Automation Bundle (Excel + PDF Kits — 12 Tools + Menus)](https://5836123617810.gumroad.com/l/office-automation-bundle) includes both Pro kits (Excel Automation Kit $9 + PDF Automation Kit $9, $18 separately) for **$14**, saving $4 (22% off).

Related tools: working with spreadsheets? Try [Excel Kit Lite](https://github.com/Omari3hree/excel-kit-lite).

## License

[MIT](LICENSE) © 2026 Zihao Gao
