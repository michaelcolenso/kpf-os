"""Single-source product compiler (Canonical Markdown -> Typst/PDF + EPUB + Asset Pack ZIP).

Eliminates MD <-> layout split-brain by compiling every deliverable directly from
`manuscript/ch*.md`, `quick_start.md`, `assets/`, and `updates/patches/`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile
import yaml

from .models import ProductState
from .quality_gate import _is_chapter_file

TABLE_DIVIDER_RE = re.compile(
    r"^\s*\|?(?:\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?\s*$"
)
HRULE_RE = re.compile(r"^\s*(?:-{3,}|\*{3,})\s*$")
BLANK_LINE_RE = re.compile(r"_{4,}")
INLINE_CODE_RE = re.compile(r"`([^`]+)`")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
ITALIC_RE = re.compile(
    r"(^|(?<=[\s(\[\"'—-]))\*([^\s*](?:[^*]*[^\s*])?)\*(?=$|[\s.,;:!?)\]}\"'—-])"
)


@dataclass
class BuildResult:
    core_md: Path
    typst_source: Path
    asset_zip: Path
    pdf_path: Path | None = None
    quick_start_pdf: Path | None = None
    epub_path: Path | None = None
    update_digest: Path | None = None
    notes: list[str] = field(default_factory=list)


def _escape_typst_literal(text: str) -> str:
    """Escape raw Typst markup characters in prose outside tokens."""
    out = text.replace("\\", "\\\\")
    for ch in ("$", "#", "@", "<", ">", "_", "[", "]", "*"):
        out = out.replace(ch, f"\\{ch}")
    return out


def _format_inline_typst(text: str) -> str:
    """Convert inline Markdown spans into safe Typst markup without escaping hazards."""
    tokens: list[tuple[str, str]] = []

    def _stash(value: str) -> str:
        key = f"\x00TOK{len(tokens)}\x00"
        tokens.append((key, value))
        return key

    # 1. Preserve inline code spans verbatim
    def _repl_code(match: re.Match[str]) -> str:
        return _stash(f"`{match.group(1)}`")

    work = INLINE_CODE_RE.sub(_repl_code, text)

    # 2. Convert [label](url) links cleanly
    def _repl_link(match: re.Match[str]) -> str:
        url = match.group(2).replace('"', '\\"')
        label = _escape_typst_literal(match.group(1))
        return _stash(f'#link("{url}")[{label}]')

    work = MD_LINK_RE.sub(_repl_link, work)

    # 3. Replace fill-in blank underscores (____)
    work = BLANK_LINE_RE.sub(lambda _m: _stash("#blank-line()"), work)

    # 4. Mark **bold** and *italic* spans before escaping stray */_
    work = BOLD_RE.sub(
        lambda m: f"\x01BOPEN\x01{m.group(1)}\x01BCLOSE\x01",
        work,
    )
    work = ITALIC_RE.sub(
        lambda m: f"{m.group(1)}\x01IOPEN\x01{m.group(2)}\x01ICLOSE\x01",
        work,
    )

    # 5. Escape all remaining raw Typst control characters (including snake_case underscores)
    work = _escape_typst_literal(work)

    # 6. Restore formatting delimiters and stashed Typst expressions
    work = (
        work.replace("\x01BOPEN\x01", "*")
        .replace("\x01BCLOSE\x01", "*")
        .replace("\x01IOPEN\x01", "_")
        .replace("\x01ICLOSE\x01", "_")
    )
    for key, value in tokens:
        work = work.replace(key, value)
    return work


def _split_pipe_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def markdown_to_typst(text: str) -> str:
    """Block-aware Markdown -> Typst body converter (tables, code, callouts, rules, blanks)."""
    raw_lines = text.splitlines()

    # Strip trailing blank lines and standalone trailing horizontal rule per chapter
    while raw_lines and not raw_lines[-1].strip():
        raw_lines.pop()
    while raw_lines and HRULE_RE.match(raw_lines[-1]):
        raw_lines.pop()
        while raw_lines and not raw_lines[-1].strip():
            raw_lines.pop()

    out: list[str] = []
    i = 0
    n = len(raw_lines)

    while i < n:
        raw_line = raw_lines[i]
        has_hard_break = raw_line.endswith("  ") and raw_line.strip() != ""
        line = raw_line.rstrip()

        # 1. Fenced code block
        if line.lstrip().startswith("```"):
            fence_lines = [line]
            i += 1
            while i < n:
                fence_lines.append(raw_lines[i].rstrip())
                if raw_lines[i].strip().startswith("```"):
                    i += 1
                    break
                i += 1
            out.append("\n".join(fence_lines))
            continue

        # 2. Markdown pipe table
        if "|" in line and i + 1 < n and TABLE_DIVIDER_RE.match(raw_lines[i + 1]):
            headers = _split_pipe_row(line)
            ncols = len(headers)
            rows: list[list[str]] = []
            i += 2
            while i < n and "|" in raw_lines[i] and raw_lines[i].strip():
                row_cells = _split_pipe_row(raw_lines[i])
                if len(row_cells) < ncols:
                    row_cells.extend([""] * (ncols - len(row_cells)))
                rows.append(row_cells[:ncols])
                i += 1

            table_lines = [f"#kpf-table(\n  {ncols},"]
            header_rendered = ", ".join(
                f"[*{_format_inline_typst(h)}*]" if h else "[]" for h in headers
            )
            table_lines.append(f"  {header_rendered},")
            for row in rows:
                row_rendered = ", ".join(
                    f"[{_format_inline_typst(c)}]" for c in row
                )
                table_lines.append(f"  {row_rendered},")
            table_lines.append(")")
            out.append("\n".join(table_lines))
            continue

        # 3. Horizontal rule
        if HRULE_RE.match(line):
            out.append("#kpf-rule()")
            i += 1
            continue

        # 4. Headings (check longest prefix first)
        if line.startswith("#### "):
            out.append(f"==== {_format_inline_typst(line[5:].strip())}")
            i += 1
            continue
        if line.startswith("### "):
            out.append(f"=== {_format_inline_typst(line[4:].strip())}")
            i += 1
            continue
        if line.startswith("## "):
            out.append(f"== {_format_inline_typst(line[3:].strip())}")
            i += 1
            continue
        if line.startswith("# "):
            out.append(f"= {_format_inline_typst(line[2:].strip())}")
            i += 1
            continue

        # 5. Blockquotes (group consecutive `> ` lines into one #callout("..."))
        if line.lstrip().startswith(">"):
            quote_parts: list[str] = []
            while i < n and raw_lines[i].lstrip().startswith(">"):
                q_line = re.sub(r"^\s*>\s?", "", raw_lines[i]).rstrip()
                if q_line:
                    quote_parts.append(q_line)
                i += 1
            joined = " ".join(quote_parts)
            joined = re.sub(r"\*\*(.+?)\*\*", r"\1", joined).replace("`", "")
            joined = joined.replace("\\", "\\\\").replace('"', '\\"')
            out.append(f'#callout("{joined}")')
            continue

        # 6. Bullet / task lists
        bullet_match = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        if bullet_match:
            indent, item_body = bullet_match.groups()
            out.append(f"{indent}- {_format_inline_typst(item_body)}")
            i += 1
            continue

        # 7. Numbered lists
        num_match = re.match(r"^(\s*)(\d+\.)\s+(.*)$", line)
        if num_match:
            indent, num_prefix, item_body = num_match.groups()
            out.append(f"{indent}{num_prefix} {_format_inline_typst(item_body)}")
            i += 1
            continue

        # 8. Regular paragraph or blank line
        if not line.strip():
            out.append("")
        else:
            rendered = _format_inline_typst(line)
            if has_hard_break:
                rendered += " \\"
            out.append(rendered)
        i += 1

    return "\n".join(out)


def _ensure_theme(dest_theme: Path, theme_src: Path | None) -> None:
    if theme_src and theme_src.exists():
        shutil.copy2(theme_src, dest_theme)
        return
    dest_theme.write_text(
        '#let ink = rgb("#1B2430")\n'
        '#let slate = rgb("#526072")\n'
        '#let accent = rgb("#B45309")\n'
        '#let tint = rgb("#F8F9FA")\n'
        '#let rule-color = rgb("#D6DCE5")\n'
        '#let callout(msg) = block(width: 100%, inset: 8pt, fill: tint, stroke: (left: 2pt + accent), msg)\n'
        '#let kpf-rule() = { v(0.4em); line(length: 100%, stroke: 0.5pt + rule-color); v(0.4em) }\n'
        '#let blank-line() = box(width: 1fr, line(length: 100%, stroke: 0.5pt + rule-color))\n'
        '#let kpf-table(cols, ..cells) = table(columns: cols, inset: 7pt, stroke: 0.5pt + rule-color, ..cells)\n'
        '#let kpf-doc(title: "", subtitle: "", version: "1.0.0", body) = {\n'
        '  set page(margin: 0.9in)\n'
        '  text(size: 20pt, weight: "bold", title)\n'
        '  v(0.5em)\n'
        '  body\n'
        '}\n',
        encoding="utf-8",
    )


def compile_markdown_pdf(
    md_path: Path,
    pdf_path: Path,
    *,
    title: str,
    subtitle: str = "",
    version: str = "1.0.0",
    theme_src: Path | None = None,
) -> Path | None:
    """Compile a standalone Markdown file to PDF via Typst inside a temp staging dir."""
    if not shutil.which("typst"):
        return None
    body_typst = markdown_to_typst(md_path.read_text(encoding="utf-8"))
    safe_title = title.replace("\\", "\\\\").replace('"', '\\"')
    safe_sub = subtitle.replace("\\", "\\\\").replace('"', '\\"')

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        _ensure_theme(stage / "theme.typ", theme_src)
        main_typ = stage / "main.typ"
        main_typ.write_text(
            '#import "theme.typ": kpf-doc, callout, kpf-rule, blank-line, kpf-table\n\n'
            f'#show: kpf-doc.with(title: "{safe_title}", subtitle: "{safe_sub}", version: "{version}")\n\n'
            + body_typst
            + "\n",
            encoding="utf-8",
        )
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(
            ["typst", "compile", str(main_typ), str(pdf_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0 and pdf_path.exists():
            return pdf_path
        raise RuntimeError(f"typst compile failed for {md_path.name}: {proc.stderr.strip()}")


def build_product(product_dir: Path, repo_root: Path | None = None) -> BuildResult:
    """Compile canonical Markdown + assets into dist/ deliverables."""
    state_file = product_dir / "state.yaml"
    if not state_file.exists():
        raise FileNotFoundError(f"Missing state.yaml in {product_dir}")

    state = ProductState.model_validate(
        yaml.safe_load(state_file.read_text(encoding="utf-8")) or {}
    )
    manuscript_dir = product_dir / "manuscript"
    chapters = sorted(p for p in manuscript_dir.glob("*.md") if _is_chapter_file(p))
    if not chapters:
        raise ValueError(f"No canonical chapter files found in {manuscript_dir}")

    dist_dir = product_dir / "dist"
    typst_dir = dist_dir / "typst"
    dist_dir.mkdir(parents=True, exist_ok=True)
    typst_dir.mkdir(parents=True, exist_ok=True)

    # 1. Assemble canonical single-file Markdown Core Guide
    header = (
        f"# {state.title}\n\n"
        f"> {state.core_promise}\n\n"
        f"*Version {state.version}*\n\n---\n\n"
    )
    assembled_parts = [header] + [
        ch.read_text(encoding="utf-8").strip() for ch in chapters
    ]
    core_md_path = dist_dir / f"{state.slug}_Core_Guide.md"
    core_md_path.write_text("\n\n---\n\n".join(assembled_parts) + "\n", encoding="utf-8")

    # 2. Generate self-contained Typst source (copying canonical theme beside main.typ)
    root = repo_root or product_dir.parent.parent
    theme_src = root / "templates" / "typst" / "theme.typ"
    theme_dst = typst_dir / "theme.typ"
    _ensure_theme(theme_dst, theme_src)

    typst_body_chunks = [
        markdown_to_typst(ch.read_text(encoding="utf-8")) for ch in chapters
    ]
    safe_title = state.title.replace("\\", "\\\\").replace('"', '\\"')
    safe_promise = state.core_promise.replace("\\", "\\\\").replace('"', '\\"')
    typst_main = typst_dir / "main.typ"
    typst_main.write_text(
        '#import "theme.typ": kpf-doc, callout, kpf-rule, blank-line, kpf-table\n\n'
        f'#show: kpf-doc.with(title: "{safe_title}", subtitle: "{safe_promise}", version: "{state.version}")\n\n'
        + "\n\n#pagebreak(weak: true)\n\n".join(typst_body_chunks)
        + "\n",
        encoding="utf-8",
    )

    notes: list[str] = []
    pdf_path: Path | None = None
    quick_start_pdf: Path | None = None
    epub_path: Path | None = None
    quick_start = product_dir / "quick_start.md"

    # 3. Compile Core Guide PDF & Quick Start PDF via Typst if installed
    if shutil.which("typst"):
        candidate_pdf = dist_dir / f"{state.slug}_Core_Guide.pdf"
        proc = subprocess.run(
            ["typst", "compile", str(typst_main), str(candidate_pdf)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0 and candidate_pdf.exists():
            pdf_path = candidate_pdf
        else:
            notes.append(f"typst compile failed: {proc.stderr.strip()}")

        if quick_start.exists():
            qs_pdf_target = dist_dir / f"{state.slug}_Quick_Start.pdf"
            try:
                quick_start_pdf = compile_markdown_pdf(
                    quick_start,
                    qs_pdf_target,
                    title=f"{state.title} — Quick Start",
                    subtitle="30-Minute Activation Guide",
                    version=state.version,
                    theme_src=theme_src,
                )
            except RuntimeError as exc:
                notes.append(str(exc))
    else:
        notes.append("typst binary not installed; generated dist/typst/main.typ ready for compilation.")

    # 4. Compile EPUB via Pandoc if installed (embedding launch/cover.png if present)
    if shutil.which("pandoc"):
        candidate_epub = dist_dir / f"{state.slug}_Core_Guide.epub"
        pandoc_cmd = [
            "pandoc",
            str(core_md_path),
            "-o",
            str(candidate_epub),
            "--metadata",
            f"title={state.title}",
        ]
        cover_png = product_dir / "launch" / "cover.png"
        if cover_png.exists():
            pandoc_cmd.extend(["--epub-cover-image", str(cover_png)])
        proc = subprocess.run(
            pandoc_cmd,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0 and candidate_epub.exists():
            epub_path = candidate_epub
        else:
            notes.append(f"pandoc epub compile failed: {proc.stderr.strip()}")
    else:
        notes.append("pandoc binary not installed; skipped EPUB compilation.")

    # 5. Bundle Asset Pack ZIP (pure Python stdlib)
    asset_zip = dist_dir / f"{state.slug}_Asset_Pack.zip"
    assets_dir = product_dir / "assets"
    with zipfile.ZipFile(asset_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if quick_start.exists():
            zf.write(quick_start, arcname="QUICK_START.md")
        if quick_start_pdf and quick_start_pdf.exists():
            zf.write(quick_start_pdf, arcname="QUICK_START.pdf")
        if assets_dir.exists():
            for item in sorted(assets_dir.rglob("*")):
                if item.is_file() and not item.name.startswith("."):
                    zf.write(item, arcname=f"assets/{item.relative_to(assets_dir)}")

    # 6. Build Living Update Digest if patches exist
    update_digest: Path | None = None
    patches_dir = product_dir / "updates" / "patches"
    if patches_dir.exists():
        patches = sorted(p for p in patches_dir.glob("*.md") if p.is_file())
        if patches:
            digest_path = dist_dir / f"{state.slug}_Update_Digest.md"
            digest_body = [f"# {state.title} — Update Digest\n"]
            for patch in patches:
                digest_body.append(f"## {patch.stem}\n\n{patch.read_text(encoding='utf-8').strip()}")
            digest_path.write_text("\n\n---\n\n".join(digest_body) + "\n", encoding="utf-8")
            update_digest = digest_path

    return BuildResult(
        core_md=core_md_path,
        typst_source=typst_main,
        asset_zip=asset_zip,
        pdf_path=pdf_path,
        quick_start_pdf=quick_start_pdf,
        epub_path=epub_path,
        update_digest=update_digest,
        notes=notes,
    )
