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
import zipfile
import yaml

from .models import ProductState
from .quality_gate import _is_chapter_file


@dataclass
class BuildResult:
    core_md: Path
    typst_source: Path
    asset_zip: Path
    pdf_path: Path | None = None
    epub_path: Path | None = None
    update_digest: Path | None = None
    notes: list[str] = field(default_factory=list)


def _escape_typst(text: str) -> str:
    """Lightweight Markdown-to-Typst body converter for clean single-source compilation."""
    lines: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("### "):
            lines.append(f"=== {line[4:].strip()}")
        elif line.startswith("## "):
            lines.append(f"== {line[3:].strip()}")
        elif line.startswith("# "):
            lines.append(f"= {line[2:].strip()}")
        elif line.startswith("> "):
            quote = line[2:].strip().replace('"', '\\"')
            lines.append(f'#callout("{quote}")')
        else:
            # Escape standalone Typst special characters outside simple formatting
            safe = line.replace("$", "\\$").replace("#", "\\#").replace("@", "\\@")
            safe = re.sub(r"\*\*(.+?)\*\*", r"*\1*", safe)
            lines.append(safe)
    return "\n".join(lines)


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
    if theme_src.exists():
        shutil.copy2(theme_src, theme_dst)
    else:
        theme_dst.write_text(
            '#let kpf-doc(title: "", subtitle: "", version: "1.0.0", body) = {\n'
            '  set page(margin: 1in)\n'
            '  text(size: 20pt, weight: "bold", title)\n'
            '  v(0.5em)\n'
            '  body\n'
            '}\n'
            '#let callout(msg) = block(inset: 8pt, stroke: (left: 2pt + luma(80)), msg)\n',
            encoding="utf-8",
        )

    typst_body_chunks = [
        _escape_typst(ch.read_text(encoding="utf-8")) for ch in chapters
    ]
    safe_title = state.title.replace('"', '\\"')
    safe_promise = state.core_promise.replace('"', '\\"')
    typst_main = typst_dir / "main.typ"
    typst_main.write_text(
        '#import "theme.typ": kpf-doc, callout\n\n'
        f'#show: kpf-doc.with(title: "{safe_title}", subtitle: "{safe_promise}", version: "{state.version}")\n\n'
        + "\n\n#pagebreak(weak: true)\n\n".join(typst_body_chunks)
        + "\n",
        encoding="utf-8",
    )

    notes: list[str] = []
    pdf_path: Path | None = None
    epub_path: Path | None = None

    # 3. Compile PDF via Typst if installed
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
    else:
        notes.append("typst binary not installed; generated dist/typst/main.typ ready for compilation.")

    # 4. Compile EPUB via Pandoc if installed
    if shutil.which("pandoc"):
        candidate_epub = dist_dir / f"{state.slug}_Core_Guide.epub"
        proc = subprocess.run(
            [
                "pandoc",
                str(core_md_path),
                "-o",
                str(candidate_epub),
                "--metadata",
                f"title={state.title}",
            ],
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
    quick_start = product_dir / "quick_start.md"
    with zipfile.ZipFile(asset_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if quick_start.exists():
            zf.write(quick_start, arcname="QUICK_START.md")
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
        epub_path=epub_path,
        update_digest=update_digest,
        notes=notes,
    )
