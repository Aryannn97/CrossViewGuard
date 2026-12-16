#!/usr/bin/env python3
"""Embed report-figure fonts without rasterizing the LaTeX PDF.

Requires Ghostscript (gs on Unix, gswin64c on Windows). No model/data processing.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_pdf", type=Path)
    parser.add_argument("output_pdf", type=Path)
    args = parser.parse_args()
    source, target = args.input_pdf.resolve(), args.output_pdf.resolve()
    if not source.is_file():
        parser.error("input PDF does not exist")
    if source == target:
        parser.error("input and output must be different files")
    executable = shutil.which("gs") or shutil.which("gswin64c")
    if executable is None:
        parser.error("Ghostscript is required for the final font-embedding step")
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        executable, "-q", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.5", "-dEmbedAllFonts=true", "-dSubsetFonts=true",
        "-dDownsampleColorImages=false", "-dDownsampleGrayImages=false",
        "-dDownsampleMonoImages=false", "-dAutoRotatePages=/None",
        "-dPreserveAnnots=true", f"-sOutputFile={target}",
        "-c", "<</NeverEmbed []>> setdistillerparams", "-f", str(source),
    ], check=True)
    print(f"Wrote font-embedded report: {target}")


if __name__ == "__main__":
    main()
