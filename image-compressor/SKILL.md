---
name: image-compressor
description: Compresses and optimizes images to reduce file size while preserving quality. Use when asked to compress, optimize, shrink, or reduce the size of PNG, JPEG, WebP, GIF, or SVG images.
---

# Image Compressor

Compresses and optimizes images to reduce file size while preserving visual quality. Supports PNG, JPEG, WebP, GIF, and SVG formats with configurable quality presets.

## When to Use This Skill

- User asks to compress, optimize, or shrink images
- Reducing image file sizes for web deployment
- Batch compressing a directory of images
- Preparing images for email or upload size limits
- Optimizing assets for faster page loads

## Required Tools

Install compression tools via Homebrew. The skill will prompt to install any missing tools automatically.

| Format | Primary Tool | Fallback |
|--------|-------------|----------|
| PNG | `pngquant` | `oxipng`, `sips` |
| JPEG | `jpegoptim` | `sips` |
| WebP | `cwebp` | `ffmpeg` |
| GIF | `gifsicle` | `ffmpeg` |
| SVG | `svgo` | - |

Install all at once:
```bash
brew install pngquant oxipng jpegoptim cwebp gifsicle svgo
```

## Quality Presets

| Preset | Description | Typical Savings |
|--------|-------------|----------------|
| `high` | Minimal quality loss, conservative compression | 20-40% |
| `medium` | Balanced quality and file size (default) | 40-60% |
| `low` | Aggressive compression, noticeable quality loss | 60-80% |

## How to Use

### Single Image

```
Compress screenshot.png
```

```
Optimize hero-image.jpg at high quality
```

### Batch Processing

```
Compress all images in ./assets/ at medium quality
```

```
Optimize all PNGs in this folder
```

### Using the Script Directly

The bundled Python script handles batch processing with reporting:

```bash
python scripts/compress.py <input> [--quality medium] [--output-dir compressed/]
```

Arguments:
- `<input>`: A file or directory to compress
- `--quality`: `high`, `medium` (default), or `low`
- `--output-dir`: Output directory (default: `<input>-compressed/` for dirs, `compressed/` suffix for files)
- `--format`: Force output format (`png`, `jpeg`, `webp`, `gif`, `svg`)
- `--install`: Auto-install missing tools via brew without prompting

## Compression Commands Reference

When compressing manually (without the script), use these commands:

### PNG
```bash
# pngquant (lossy, best ratio)
pngquant --quality=65-80 --force --output output.png input.png

# oxipng (lossless)
oxipng -o 4 --out output.png input.png
```

### JPEG
```bash
# jpegoptim (in-place by default, use --dest for output dir)
jpegoptim --max=80 --dest=output_dir/ input.jpg
```

### WebP
```bash
# cwebp
cwebp -q 80 input.png -o output.webp
```

### GIF
```bash
# gifsicle
gifsicle -O3 --lossy=80 input.gif -o output.gif
```

### SVG
```bash
# svgo
svgo input.svg -o output.svg
```

## Important Notes

- **Never overwrite originals**: Always output to a separate directory or use a `-compressed` suffix
- **Report savings**: After compression, show a before/after table with file sizes and savings percentage
- **Verify quality**: For important images, suggest the user review compressed output before replacing originals
