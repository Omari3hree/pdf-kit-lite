<p align="center"><img src="assets/banner.png" alt="PDF Kit Lite" width="900"></p>

# PDF Kit Lite（免费开源版）

两个处理日常 PDF 的小命令行工具：

- **merge（合并）**：把一个文件夹里的所有 `.pdf` 合并成一个 PDF，按**自然文件名顺序**排列（`doc2.pdf` 排在 `doc10.pdf` 前面）。
- **split（拆分）**：按**页码范围**拆分一个 PDF（例如 `1-3,5`），或者拆成**每页一个 PDF**。

在 Windows、macOS、Linux 上本地运行，文件不会上传到任何地方，也不会修改你的原始文件。

免费开源，采用 [MIT 许可证](LICENSE)。*(English version: [README.md](README.md))*

---

## 快速开始

1. 从 <https://www.python.org/downloads/> 安装 **Python 3.9 或更新版本**（Windows 安装时勾选 *"Add python.exe to PATH"*）。
2. 下载本仓库（**Code → Download ZIP**）并解压，或者克隆：
   ```
   git clone https://github.com/Omari3hree/pdf-kit-lite.git
   cd pdf-kit-lite
   ```
3. 安装唯一的依赖：
   ```
   pip install -r requirements.txt
   ```
   （macOS/Linux 如果找不到 `pip` / `python`，请改用 `pip3` 和 `python3`。）
4. 用自带的示例数据试一下：
   ```
   python pdfkit_lite.py merge examples/sample_data -o merged.pdf
   python pdfkit_lite.py split examples/sample_data/doc_02.pdf --ranges 1-2,4
   ```

运行 `python pdfkit_lite.py <命令> -h` 可以查看某个命令的全部选项。

## merge：把文件夹里的 PDF 合并成一个

```
python pdfkit_lite.py merge examples/sample_data -o examples/sample_output/docs_merged.pdf
```

运行输出：

```
  OK    doc_01.pdf: 2 page(s)
  OK    doc_02.pdf: 4 page(s)
  OK    doc_03.pdf: 1 page(s)
Saved examples/sample_output/docs_merged.pdf (7 pages from 3 files, 0 skipped)
```

| 选项 | 含义 |
|---|---|
| `-o, --output 文件` | 输出 PDF（默认保存在文件夹旁边，名为 `<文件夹名>_merged.pdf`） |
| `--overwrite` | 输出文件已存在时覆盖它 |

合并规则：

- 只合并文件夹**直接包含**的 `.pdf` 文件（不区分大小写，`.PDF` 也可以）；忽略隐藏文件。
- 按自然文件名顺序合并：`doc1`、`doc2`、`doc10`。
- 损坏的 PDF 会被**跳过**并显示 `SKIP`，其他文件照常合并。
- 不写 `-o` 时，结果保存在文件夹旁边，不会被当作输入。

## split：按页码范围或每页拆分

```
# 第 1-2 页存成一个文件，第 4 页存成另一个文件
python pdfkit_lite.py split examples/sample_data/doc_02.pdf --ranges 1-2,4 -o examples/sample_output/doc_02_ranges

# 每页一个 PDF
python pdfkit_lite.py split examples/sample_data/doc_01.pdf -o examples/sample_output/doc_01_pages
```

第一条命令的输出：

```
  OK    doc_02_1_p1-2.pdf: 2 page(s)
  OK    doc_02_2_p4.pdf: 1 page(s)
Saved 2 range file(s) to examples/sample_output/doc_02_ranges (source: doc_02.pdf, 4 pages)
```

| 选项 | 含义 |
|---|---|
| `-r, --ranges 范围` | 页码范围，例如 `1-3,5`；每个用逗号隔开的部分生成一个文件。`3-` 表示第 3 页到最后一页，`-2` 表示第 1 页到第 2 页。不写这个选项时，每页单独生成一个 PDF |
| `-o, --output 文件夹` | 输出文件夹（默认在文件旁边新建 `<文件名>_split`） |
| `--overwrite` | 覆盖已存在的输出文件 |

页码从 1 开始。按你写的顺序输出，同一页也可以出现在多个范围里。

## 安全说明

- **绝不修改原始文件**，结果总是写入新的文件或文件夹。
- 已存在的输出文件不会被替换，除非加上 `--overwrite`。
- 即使加了 `--overwrite`，工具也会拒绝把输出写到输入 PDF 上。

## 使用限制

- 有密码保护的 PDF 在合并时会被跳过，拆分时会报错。
- 免费版不提供书签、按日期排序、包含子文件夹等功能，详见下面的专业版。

## 常见问题

| 问题 | 解决办法 |
|---|---|
| 提示 `python` 不是内部或外部命令 | 重新安装 Python 并勾选 "Add python.exe to PATH"，或在 Windows 上试试 `py pdfkit_lite.py ...`。 |
| 提示 `pypdf is not installed` | 运行 `pip install -r requirements.txt`。 |
| 提示 `Output already exists` | 加上 `--overwrite`，或换一个输出文件名。 |
| 提示 `Refusing to overwrite the input file` | 换一个不是输入 PDF 的输出文件名。 |
| 提示 `Range ... goes past the last page` | 检查 PDF 的总页数，修改页码范围。 |

## 免费版与专业版对比

本仓库是免费版。**PDF Automation Kit（专业版）** 另外提供 4 个工具、更多选项，以及不用敲命令的操作方式。

| | **Lite 免费版（MIT 开源）** | **[PDF Automation Kit 专业版（Gumroad，$9）](https://5836123617810.gumroad.com/l/pdf-automation-kit)** |
|---|---|---|
| 合并文件夹里的所有 PDF（自然顺序） | ✅ | ✅ |
| 按页码范围拆分 / 每页拆分 | ✅ | ✅ |
| 合并高级选项：书签、按日期或大小排序、自定义顺序文件、包含子文件夹 | – | ✅ |
| 拆分高级选项：每 N 页拆分、奇数/偶数页、倒序范围 | – | ✅ |
| **watermark 水印**：文字水印，斜向 / 平铺 / 居中，支持中文 | – | ✅ |
| **compress 压缩**：优化 PDF 并输出前后大小对比报告 | – | ✅ |
| **extract 提取文字**：导出 `.txt` / `.md`，并生成 CSV 汇总 | – | ✅ |
| **images2pdf 图片转 PDF**：JPG / PNG / WEBP 图片合成一个 PDF | – | ✅ |
| 问答式交互菜单（English / 中文） | – | ✅ |
| Windows / Mac 一键启动脚本 | – | ✅ |
| 许可证 | MIT（开源） | 个人及内部使用 |

如果免费版已经够用，欢迎直接使用。如果需要更多工具，可以看看专业版：[Gumroad 上的 PDF Automation Kit](https://5836123617810.gumroad.com/l/pdf-automation-kit)。

> **表格和 PDF 都要处理？** [Python Office Automation Bundle（Excel + PDF 办公自动化合集，12 个工具 + 菜单）](https://5836123617810.gumroad.com/l/office-automation-bundle) 同时包含两套专业版（Excel Automation Kit $9 + PDF Automation Kit $9，分开买共 $18），合集价 **$14**，立省 $4（约 22% off）。

相关工具：需要处理表格？可以试试 [Excel Kit Lite](https://github.com/Omari3hree/excel-kit-lite)。

国内用户也可以在爱发电关注中文版动态：[爱发电主页](https://afdian.com/a/omari3hree)。

## 许可证

[MIT](LICENSE) © 2026 Zihao Gao
