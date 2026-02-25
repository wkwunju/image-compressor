#!/usr/bin/env python3
"""
Image compression script for the image-compressor Claude skill.
Handles batch compression with tool detection, auto-install, and reporting.
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Format to extensions mapping
FORMAT_EXTENSIONS = {
    "png": [".png"],
    "jpeg": [".jpg", ".jpeg"],
    "webp": [".webp"],
    "gif": [".gif"],
    "svg": [".svg"],
}

EXT_TO_FORMAT = {}
for fmt, exts in FORMAT_EXTENSIONS.items():
    for ext in exts:
        EXT_TO_FORMAT[ext] = fmt

# Tools per format, in preference order
FORMAT_TOOLS = {
    "png": ["pngquant", "oxipng", "sips"],
    "jpeg": ["jpegoptim", "sips"],
    "webp": ["cwebp", "ffmpeg"],
    "gif": ["gifsicle", "ffmpeg"],
    "svg": ["svgo"],
}

# Quality preset mappings per tool
QUALITY_MAP = {
    "pngquant": {"high": "80-95", "medium": "65-80", "low": "30-50"},
    "oxipng": {"high": "2", "medium": "4", "low": "6"},  # optimization level
    "jpegoptim": {"high": "90", "medium": "80", "low": "60"},
    "cwebp": {"high": "90", "medium": "80", "low": "60"},
    "gifsicle": {"high": "30", "medium": "80", "low": "200"},  # lossy value
    "ffmpeg_webp": {"high": "90", "medium": "80", "low": "60"},
    "ffmpeg_gif": {"high": "128", "medium": "64", "low": "32"},  # colors
    "sips_jpeg": {"high": "90", "medium": "80", "low": "60"},
}


def find_tool(name: str) -> Optional[str]:
    """Check if a CLI tool is available."""
    return shutil.which(name)


def detect_tools() -> Dict[str, Optional[str]]:
    """Detect which compression tools are installed."""
    all_tools = set()
    for tools in FORMAT_TOOLS.values():
        all_tools.update(tools)
    return {tool: find_tool(tool) for tool in sorted(all_tools)}


def install_tools(tools: List[str], auto: bool = False) -> bool:
    """Offer to install missing tools via brew."""
    if not tools:
        return True

    if not find_tool("brew"):
        print("Error: Homebrew not found. Install from https://brew.sh")
        print(f"Missing tools: {', '.join(tools)}")
        return False

    if not auto:
        print(f"Missing tools: {', '.join(tools)}")
        response = input("Install via brew? [y/N] ").strip().lower()
        if response not in ("y", "yes"):
            print("Skipping install. Some formats may not be compressible.")
            return False

    cmd = ["brew", "install"] + tools
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    return result.returncode == 0


def get_best_tool(fmt: str, available: Dict[str, Optional[str]]) -> Optional[str]:
    """Get the best available tool for a format."""
    for tool in FORMAT_TOOLS.get(fmt, []):
        if available.get(tool):
            return tool
    return None


def compress_file(
    input_path: Path, output_path: Path, fmt: str, tool: str, quality: str
) -> bool:
    """Compress a single file using the specified tool and quality preset."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        if tool == "pngquant":
            q = QUALITY_MAP["pngquant"][quality]
            subprocess.run(
                ["pngquant", f"--quality={q}", "--force", "--output", str(output_path), str(input_path)],
                check=True, capture_output=True,
            )
        elif tool == "oxipng":
            level = QUALITY_MAP["oxipng"][quality]
            shutil.copy2(input_path, output_path)
            subprocess.run(
                ["oxipng", f"-o{level}", str(output_path)],
                check=True, capture_output=True,
            )
        elif tool == "jpegoptim":
            max_q = QUALITY_MAP["jpegoptim"][quality]
            shutil.copy2(input_path, output_path)
            subprocess.run(
                ["jpegoptim", f"--max={max_q}", str(output_path)],
                check=True, capture_output=True,
            )
        elif tool == "cwebp":
            q = QUALITY_MAP["cwebp"][quality]
            subprocess.run(
                ["cwebp", "-q", q, str(input_path), "-o", str(output_path)],
                check=True, capture_output=True,
            )
        elif tool == "gifsicle":
            lossy = QUALITY_MAP["gifsicle"][quality]
            subprocess.run(
                ["gifsicle", "-O3", f"--lossy={lossy}", str(input_path), "-o", str(output_path)],
                check=True, capture_output=True,
            )
        elif tool == "svgo":
            subprocess.run(
                ["svgo", str(input_path), "-o", str(output_path)],
                check=True, capture_output=True,
            )
        elif tool == "ffmpeg":
            if fmt == "webp":
                q = QUALITY_MAP["ffmpeg_webp"][quality]
                subprocess.run(
                    ["ffmpeg", "-y", "-i", str(input_path), "-quality", q, str(output_path)],
                    check=True, capture_output=True,
                )
            elif fmt == "gif":
                colors = QUALITY_MAP["ffmpeg_gif"][quality]
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-i", str(input_path),
                        "-vf", f"split[s0][s1];[s0]palettegen=max_colors={colors}[p];[s1][p]paletteuse",
                        str(output_path),
                    ],
                    check=True, capture_output=True,
                )
        elif tool == "sips":
            if fmt == "jpeg":
                q = QUALITY_MAP["sips_jpeg"][quality]
                shutil.copy2(input_path, output_path)
                subprocess.run(
                    ["sips", "-s", "formatOptions", q, str(output_path)],
                    check=True, capture_output=True,
                )
            elif fmt == "png":
                # sips can do basic PNG rewriting (lossless)
                subprocess.run(
                    ["sips", "-s", "format", "png", str(input_path), "--out", str(output_path)],
                    check=True, capture_output=True,
                )
        else:
            print(f"  Unknown tool: {tool}")
            return False

        return output_path.exists()

    except subprocess.CalledProcessError as e:
        stderr = e.stderr.decode() if e.stderr else ""
        print(f"  Error compressing {input_path.name}: {stderr.strip()}")
        return False


def format_size(size_bytes: int) -> str:
    """Format bytes into human-readable size."""
    for unit in ("B", "KB", "MB", "GB"):
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def collect_images(input_path: Path) -> List[Path]:
    """Collect all supported image files from a path."""
    if input_path.is_file():
        if input_path.suffix.lower() in EXT_TO_FORMAT:
            return [input_path]
        return []

    images = []
    for f in sorted(input_path.rglob("*")):
        if f.is_file() and f.suffix.lower() in EXT_TO_FORMAT:
            images.append(f)
    return images


def main():
    parser = argparse.ArgumentParser(description="Compress and optimize images")
    parser.add_argument("input", type=Path, help="Image file or directory to compress")
    parser.add_argument(
        "--quality", choices=["high", "medium", "low"], default="medium",
        help="Quality preset (default: medium)",
    )
    parser.add_argument("--output-dir", type=Path, default=None, help="Output directory")
    parser.add_argument("--format", choices=["png", "jpeg", "webp", "gif", "svg"], default=None,
                        help="Force output format")
    parser.add_argument("--install", action="store_true", help="Auto-install missing tools via brew")
    args = parser.parse_args()

    input_path = args.input.resolve()
    if not input_path.exists():
        print(f"Error: {input_path} does not exist")
        sys.exit(1)

    # Determine output directory
    if args.output_dir:
        output_dir = args.output_dir.resolve()
    elif input_path.is_dir():
        output_dir = input_path.parent / f"{input_path.name}-compressed"
    else:
        output_dir = input_path.parent / "compressed"

    # Detect tools
    available = detect_tools()
    installed = [t for t, p in available.items() if p]
    missing = [t for t, p in available.items() if not p]

    print(f"Installed tools: {', '.join(installed) or 'none'}")
    if missing:
        install_tools(missing, auto=args.install)
        # Re-detect after install attempt
        available = detect_tools()

    # Collect images
    images = collect_images(input_path)
    if not images:
        print("No supported images found.")
        sys.exit(0)

    print(f"\nFound {len(images)} image(s) to compress")
    print(f"Quality preset: {args.quality}")
    print(f"Output directory: {output_dir}\n")

    # Process each image
    results = []
    for img in images:
        fmt = args.format or EXT_TO_FORMAT.get(img.suffix.lower())
        if not fmt:
            print(f"  Skipping {img.name}: unsupported format")
            continue

        tool = get_best_tool(fmt, available)
        if not tool:
            print(f"  Skipping {img.name}: no tool available for {fmt}")
            continue

        # Build output path preserving relative structure
        if input_path.is_dir():
            rel = img.relative_to(input_path)
        else:
            rel = Path(img.name)

        # If format changed, update extension
        if args.format and args.format != EXT_TO_FORMAT.get(img.suffix.lower()):
            rel = rel.with_suffix("." + args.format)

        out_path = output_dir / rel
        original_size = img.stat().st_size

        print(f"  Compressing {img.name} ({format_size(original_size)}) with {tool}...", end=" ")

        success = compress_file(img, out_path, fmt, tool, args.quality)

        if success and out_path.exists():
            compressed_size = out_path.stat().st_size
            if compressed_size >= original_size:
                # Compression didn't help; copy original
                shutil.copy2(img, out_path)
                compressed_size = original_size
                print("(no savings, kept original)")
            else:
                savings = (1 - compressed_size / original_size) * 100
                print(f"{format_size(compressed_size)} ({savings:.1f}% smaller)")
            results.append((img.name, original_size, compressed_size))
        else:
            print("failed")

    # Print report
    if results:
        print("\n" + "=" * 60)
        print("COMPRESSION REPORT")
        print("=" * 60)
        print(f"{'File':<30} {'Before':>10} {'After':>10} {'Saved':>8}")
        print("-" * 60)

        total_before = 0
        total_after = 0
        for name, before, after in results:
            saved_pct = (1 - after / before) * 100 if before > 0 else 0
            display_name = name[:28] + ".." if len(name) > 30 else name
            print(f"{display_name:<30} {format_size(before):>10} {format_size(after):>10} {saved_pct:>6.1f}%")
            total_before += before
            total_after += after

        print("-" * 60)
        total_saved = (1 - total_after / total_before) * 100 if total_before > 0 else 0
        print(f"{'TOTAL':<30} {format_size(total_before):>10} {format_size(total_after):>10} {total_saved:>6.1f}%")
        print(f"\nFiles compressed: {len(results)}/{len(images)}")
        print(f"Output: {output_dir}")
    else:
        print("\nNo files were compressed.")


if __name__ == "__main__":
    main()
