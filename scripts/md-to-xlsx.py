#!/usr/bin/env python3
"""Rebuild the Excel workbooks and the generated summary blocks from the Markdown sources.

The Markdown files are the source of truth:

    docs/test-design/test-case-catalogue.md  -> docs/test-design/test-case-catalogue.xlsx
    docs/traceability/traceability-matrix.md -> docs/traceability/traceability-matrix.xlsx
    defects/defect-register.md               -> read for the defect counts only

What it does, in this order:
  1. parses the pipe tables of the catalogue, the matrix and the register;
  2. rewrites the blocks between <!-- name:start --> and <!-- name:end --> markers in the two
     Markdown files (catalogue summary, matrix coverage, matrix automated run map), so counts are
     never typed by hand;
  3. writes both .xlsx files, with a "Read me" first sheet that says the .md is the source.

Usage (from the repository root):  python scripts/md-to-xlsx.py [--check]
--check changes nothing and exits 1 if a generated Markdown block would change (workbooks are not compared).
Needs: pip install openpyxl
"""
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
CAT_MD = ROOT / "docs/test-design/test-case-catalogue.md"
CAT_XLSX = ROOT / "docs/test-design/test-case-catalogue.xlsx"
MAT_MD = ROOT / "docs/traceability/traceability-matrix.md"
MAT_XLSX = ROOT / "docs/traceability/traceability-matrix.xlsx"
REG_MD = ROOT / "defects/defect-register.md"

STATUS_ORDER = ["Not run", "Pass", "Fail", "Fail (expected)", "Skipped (blocked)"]
RUN_STATUSES = {"Pass", "Fail", "Fail (expected)"}  # statuses that mean the case was executed
FILL = {
    "Pass": "C6EFCE", "Fail": "FFC7CE", "Fail (expected)": "FFEB9C",
    "Skipped (blocked)": "D9D9D9", "Not run": "FFFFFF",
}


# ----------------------------------------------------------------- Markdown parsing
def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split(" | ")]


def parse_tables(text):
    """Return a list of {heading, header, rows} for every pipe table in the text."""
    tables, heading, lines, i = [], "", text.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("#"):
            heading = line.lstrip("# ").strip()
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|(\s*-+\s*\|)+\s*$", lines[i + 1]):
            header = split_row(line)
            rows, i = [], i + 2
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            tables.append({"heading": heading, "header": header, "rows": rows})
            continue
        i += 1
    return tables


def find_table(text, first_cell, second_cell=None):
    for t in parse_tables(text):
        if t["header"][0] == first_cell and (second_cell is None or t["header"][1] == second_cell):
            return t
    raise SystemExit(f"table starting with {first_cell!r} not found")


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def replace_block(text, name, body):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    a, b = text.find(start), text.find(end)
    if a < 0 or b < 0 or b < a:
        raise SystemExit(f"markers {start} / {end} missing")
    return text[: a + len(start)] + "\n" + body.strip("\n") + "\n" + text[b:]


def version_of(text):
    m = re.search(r"\*\*Version:\*\*\s*([^·\n]+)", text)
    return m.group(1).strip() if m else "unknown"


# ----------------------------------------------------------------------- catalogue
def id_count(tc_id):
    m = re.match(r"^(TC-.*?-)(\d+)\.\.(\d+)$", tc_id)
    return int(m.group(3)) - int(m.group(2)) + 1 if m else 1


def technique_of(cell):
    c = cell.lower()
    for key, name in (("decision", "Decision table"), ("state", "State transition"),
                      ("bva", "BVA"), ("ep", "EP")):
        if c.startswith(key):
            return name
    return cell


def catalogue_rows(text):
    t = find_table(text, "ID", "Feature")
    return t["header"], [dict(zip(t["header"], r)) for r in t["rows"]]


def counter_table(title, counter, order=None):
    keys = order if order else sorted(counter)
    keys = [k for k in keys if k in counter] + [k for k in counter if k not in keys]
    return md_table([title, "Rows"], [(k, counter[k]) for k in keys])


def catalogue_summary(rows):
    tech = Counter(technique_of(r["Technique"]) for r in rows)
    feat = Counter(r["Feature"] for r in rows)
    status = Counter(r["Status"] for r in rows)
    ids = sum(id_count(r["ID"]) for r in rows)
    planned = sum(id_count(r["ID"]) for r in rows if "planned" in r["Technique"].lower())
    extra = ids - len(rows)
    ran = [r for r in rows if r["Status"] in RUN_STATUSES]
    auto = [r for r in ran if r.get("Automated test", "-") != "-"]
    feat_order = sorted(feat, key=lambda f: (f == "Catalog", f))
    body = "\n\n".join([
        counter_table("Technique", tech, ["EP", "BVA", "Decision table", "State transition"]),
        counter_table("Feature", feat, feat_order),
        counter_table("Status", status, STATUS_ORDER),
    ])
    body += (
        f"\n\nTotal rows: {len(rows)}. Total IDs: {ids} (the {len(rows)} rows plus {extra} more, because the "
        f"range rows stand for several IDs). {ids - planned} IDs are fully specified"
        + (f" and {planned} are still planned (password and e-mail length)" if planned else "")
        + f". Executed rows: {len(ran)} ({status['Pass']} Pass, "
        f"{status['Fail']} Fail, {status['Fail (expected)']} Fail (expected)); {len(auto)} of them by an automated "
        f"test. Skipped (blocked): {status['Skipped (blocked)']}. Not run: {status['Not run']}.\n\n"
        "_This section is generated by `scripts/md-to-xlsx.py` from the table below; do not edit it by hand._"
    )
    return body, {"tech": tech, "feat": feat, "status": status, "ids": ids, "planned": planned,
                  "ran": len(ran), "auto": len(auto)}


# ------------------------------------------------------------------------- matrix
def req_numbers(req_field):
    m = re.match(r"^REQ-((?:\d{2}[a-z]?)(?:/\d{2}[a-z]?)*)$", req_field.strip())
    if not m:
        return []
    return sorted({int(re.match(r"\d+", p).group(0)) for p in m.group(1).split("/")})


def register_defects(text):
    t = find_table(text, "ID", "Title")
    return [dict(zip(t["header"], r)) for r in t["rows"]]


def per_req(rows, req_ids):
    data = OrderedDict((r, Counter()) for r in req_ids)
    for row in rows:
        for n in req_numbers(row["Requirement"]):
            key = f"REQ-{n:02d}"
            if key in data:
                data[key]["designed"] += 1
                data[key][row["Status"]] += 1
                if row["Status"] in RUN_STATUSES and row.get("Automated test", "-") != "-":
                    data[key]["auto"] += 1
    return data


def matrix_coverage(rows, matrix_table, defects):
    req_ids = [r[0] for r in matrix_table["rows"]]
    comp_col = next(h for h in matrix_table["header"] if h.startswith("Automated component tests"))
    comp = {r[0]: dict(zip(matrix_table["header"], r))[comp_col] for r in matrix_table["rows"]}
    data = per_req(rows, req_ids)
    table_rows = []
    for req, c in data.items():
        table_rows.append((req, c["designed"], c["Pass"], c["Fail"], c["Fail (expected)"],
                           c["Skipped (blocked)"], c["Not run"], c["auto"]))
    designed = [r for r, c in data.items() if c["designed"]]
    none_designed = [r for r, c in data.items() if not c["designed"]]
    executed = [r for r, c in data.items() if c["Pass"] + c["Fail"] + c["Fail (expected)"]]
    automated = [r for r, c in data.items() if c["auto"]]
    comp_reqs = [r for r, v in comp.items() if not v.lower().startswith("none")]
    status = Counter(r["Status"] for r in rows)
    ids = sum(id_count(r["ID"]) for r in rows)
    sev = Counter(d["Severity"] for d in defects)
    sev_text = ", ".join(f"{d['ID']} {d['Severity']}" for d in defects)
    measures = [
        ("Requirements", len(req_ids)),
        ("Requirements with at least one designed test case", f"{len(designed)}" + (
            "" if not none_designed else f" (none for {', '.join(none_designed)})")),
        ("Requirements without any designed test case", f"{len(none_designed)}" + (
            f" ({', '.join(none_designed)})" if none_designed else "")),
        ("Requirements with at least one executed case (manual or automated)", f"{len(executed)} of {len(req_ids)}"),
        ("Requirements with at least one automated system test run (CI runs and the local runs of 19 Dec 2026)",
         f"{len(automated)} of {len(req_ids)} ({', '.join(automated)})"),
        ("Requirements with component or integration tests (PHPUnit, on `main` since PR #17; not counted in the catalogue rows)", f"{len(comp_reqs)} ({', '.join(comp_reqs)})"),
        ("Catalogue rows", f"{len(rows)}: " + ", ".join(f"{status[s]} {s}" for s in STATUS_ORDER if status[s])),
        ("Catalogue IDs", ids),
        ("Defects in the register", f"{len(defects)} ({sev_text})"),
    ]
    body = (
        md_table(["Measure", "Value"], measures) + "\n\n"
        + md_table(["REQ", "Designed rows", "Pass", "Fail", "Fail (expected)", "Skipped (blocked)", "Not run",
                    "Executed by an automated test"], table_rows)
        + "\n\n_This section is generated by `scripts/md-to-xlsx.py` from the catalogue and the register; "
          "do not edit it by hand. A row can count for more than one requirement (for example "
          "TC-F3-BVA rows cover REQ-03, 05 and 06)._"
    )
    return body, measures, table_rows


def automap(rows):
    out = []
    for r in rows:
        a = r.get("Automated test", "-")
        if a != "-":
            out.append((r["ID"], r["Requirement"], a, r["Status"], r["Defect"]))
    body = (
        md_table(["TC ID", "Requirement", "Automated test file", "Result", "Defect"], out)
        + f"\n\n_{len(out)} cases. Results are from GitHub Actions run 50365841970 (18 Dec 2026), except TC-F2-EP-06 and TC-F7-BVA-15 to 22 (their tests arrived with PR #21 and PR #19, after that run; they pass in the latest `main` run 50604543642, 20 Dec 2026: `136 passed, 2 xfailed, 0 skipped`), TC-F4-DT-20 and the 17 cases of `test-results/manual-17/` (TC-F4-DT-15 to 19, TC-F5-EP-01 to 10, TC-F6-ST-22 and 23), which are local runs of 19 Dec 2026 on a private Docker stack (the 17 by Claude (AI assistant) for Zeyad (test lead)); the same tests also passed in GitHub Actions run 50518743510 (PR #34, 19 Dec 2026). "
          "Generated by `scripts/md-to-xlsx.py` from the catalogue column \"Automated test\"; do not edit by hand._"
    )
    return body, out


# --------------------------------------------------------------------------- xlsx
HEAD_FILL = PatternFill("solid", fgColor="1F3864")
HEAD_FONT = Font(bold=True, color="FFFFFF")
WRAP = Alignment(wrap_text=True, vertical="top")


def add_table_sheet(wb, title, header, rows, widths=None, status_col=None, freeze="B2"):
    ws = wb.create_sheet(title)
    ws.append(header)
    for r in rows:
        ws.append(list(r))
    for c in ws[1]:
        c.fill, c.font, c.alignment = HEAD_FILL, HEAD_FONT, Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    if status_col is not None:
        for row in ws.iter_rows(min_row=2):
            cell = row[status_col]
            if str(cell.value) in FILL:
                cell.fill = PatternFill("solid", fgColor=FILL[str(cell.value)])
    for i, w in enumerate(widths or [], start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = freeze
    ws.auto_filter.ref = ws.dimensions
    return ws


def add_readme(wb, title, version, source_md, regenerated):
    ws = wb.active
    ws.title = "Read me"
    lines = [
        (title, True),
        (f"Version: {version}", False),
        ("", False),
        (f"SOURCE OF TRUTH: {source_md} (Markdown). This workbook is generated from it.", True),
        ("Do not edit this workbook by hand: changes are lost the next time it is regenerated.", False),
        ("To change anything, edit the .md file and run, from the repository root:", False),
        ("    python scripts/md-to-xlsx.py", False),
        ("", False),
        ("Regenerated parts: " + regenerated, False),
        ("Sheets: the other tabs mirror the tables of the .md file; counts on the summary tabs are computed by the script.", False),
    ]
    for text, bold in lines:
        ws.append([text])
        ws.cell(row=ws.max_row, column=1).font = Font(bold=bold, size=13 if bold else 11)
    ws.column_dimensions["A"].width = 110
    return ws


def build_catalogue_xlsx(header, rows, summary_info, version):
    wb = Workbook()
    add_readme(wb, "Test Case Catalogue", version, "docs/test-design/test-case-catalogue.md",
               "the Summary tab and the summary block of the .md.")
    widths = [16, 9, 13, 16, 55, 60, 10, 18, 11, 38]
    add_table_sheet(wb, "Catalogue", header, [[r[h] for h in header] for r in rows], widths,
                    status_col=header.index("Status"))
    ws = wb.create_sheet("Summary")
    ws.append(["Test case catalogue - summary (computed from the Catalogue sheet's source)"])
    ws["A1"].font = Font(bold=True, size=13)
    for name, counter, order in (("Technique", summary_info["tech"], ["EP", "BVA", "Decision table", "State transition"]),
                                 ("Feature", summary_info["feat"], None),
                                 ("Status", summary_info["status"], STATUS_ORDER)):
        ws.append([])
        ws.append([name, "Rows"])
        for c in ws[ws.max_row]:
            c.fill, c.font = HEAD_FILL, HEAD_FONT
        keys = order or sorted(counter, key=lambda f: (f == "Catalog", f))
        keys = [k for k in keys if k in counter] + [k for k in counter if k not in keys]
        for k in keys:
            ws.append([k, counter[k]])
        ws.append(["Total", sum(counter.values())])
        ws.cell(row=ws.max_row, column=1).font = Font(bold=True)
    ws.append([])
    ws.append(["Total IDs", summary_info["ids"]])
    ws.append(["IDs still planned (not specified)", summary_info["planned"]])
    ws.append(["Rows executed (Pass, Fail, Fail (expected))", summary_info["ran"]])
    ws.append(["  of which by an automated test", summary_info["auto"]])
    ws.column_dimensions["A"].width = 50
    wb.save(CAT_XLSX)


def build_matrix_xlsx(mat_text, matrix_table, amap, measures, req_table, version):
    wb = Workbook()
    add_readme(wb, "Traceability Matrix", version, "docs/traceability/traceability-matrix.md",
               "the Coverage and Automated run map tabs and the matching blocks of the .md.")
    add_table_sheet(wb, "Matrix", matrix_table["header"], matrix_table["rows"],
                    [9, 11, 40, 48, 48, 34, 44, 22], freeze="C2")
    add_table_sheet(wb, "Automated run map", ["TC ID", "Requirement", "Automated test file", "Result", "Defect"],
                    amap, [18, 14, 44, 18, 11], status_col=3)
    ws = add_table_sheet(wb, "Coverage", ["Measure", "Value"], measures, [70, 60], freeze="A2")
    ws.append([])
    ws.append(["REQ", "Designed rows", "Pass", "Fail", "Fail (expected)", "Skipped (blocked)", "Not run",
               "Executed by an automated test"])
    for c in ws[ws.max_row]:
        c.fill, c.font = HEAD_FILL, HEAD_FONT
    for r in req_table:
        ws.append(list(r))
    for col, w in zip("CDEFGH", [10, 10, 16, 18, 10, 26]):
        ws.column_dimensions[col].width = w
    dt = find_table(mat_text, "Defect", "Requirement")
    add_table_sheet(wb, "Defects", dt["header"], dt["rows"], [34, 16, 36, 60], freeze="A2")
    wb.save(MAT_XLSX)


# --------------------------------------------------------------------------- main
def main(check=False):
    cat_text = CAT_MD.read_text(encoding="utf-8")
    mat_text = MAT_MD.read_text(encoding="utf-8")
    reg_text = REG_MD.read_text(encoding="utf-8")

    header, rows = catalogue_rows(cat_text)
    if "Automated test" not in header:
        raise SystemExit("catalogue has no 'Automated test' column")
    summary_md, summary_info = catalogue_summary(rows)
    new_cat = replace_block(cat_text, "summary", summary_md)

    matrix_table = find_table(mat_text, "REQ", "Feature")
    defects = register_defects(reg_text)
    cov_md, measures, req_table = matrix_coverage(rows, matrix_table, defects)
    map_md, amap = automap(rows)
    new_mat = replace_block(replace_block(mat_text, "coverage", cov_md), "automap", map_md)

    changed = []
    for path, old, new in ((CAT_MD, cat_text, new_cat), (MAT_MD, mat_text, new_mat)):
        if new != old:
            changed.append(path.name)
            if not check:
                path.write_text(new, encoding="utf-8", newline="\n")
    if check:
        if changed:
            print("would change:", ", ".join(changed))
            sys.exit(1)
        print("generated blocks are up to date")
        return
    build_catalogue_xlsx(header, rows, summary_info, version_of(new_cat))
    build_matrix_xlsx(new_mat, matrix_table, amap, measures, req_table, version_of(new_mat))
    print(f"catalogue rows: {len(rows)}, IDs: {summary_info['ids']}, statuses: {dict(summary_info['status'])}")
    print(f"automated run map: {len(amap)} cases; markdown blocks updated: {changed or 'none (already current)'}")
    print(f"wrote {CAT_XLSX.relative_to(ROOT)} and {MAT_XLSX.relative_to(ROOT)}")


if __name__ == "__main__":
    main(check="--check" in sys.argv[1:])
