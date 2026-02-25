# Image Compressor - Claude Skill

A Claude skill that compresses and optimizes images to reduce file size while preserving quality. Supports PNG, JPEG, WebP, GIF, and SVG formats with configurable quality presets.

## Features

- **Multi-format support**: PNG, JPEG, WebP, GIF, SVG
- **Quality presets**: High, Medium, Low - balance quality vs file size
- **Batch processing**: Compress entire directories at once
- **Smart tool selection**: Automatically picks the best available tool for each format
- **Auto-install**: Offers to install missing tools via Homebrew
- **Safe by default**: Never overwrites originals
- **Detailed reporting**: Before/after file sizes with savings percentage

## Supported Tools

| Format | Primary Tool | Fallback |
|--------|-------------|----------|
| PNG | pngquant | oxipng, sips |
| JPEG | jpegoptim | sips |
| WebP | cwebp | ffmpeg |
| GIF | gifsicle | ffmpeg |
| SVG | svgo | - |

## Installation

1. Clone this repository:

```bash
git clone https://github.com/YOUR_USERNAME/image-compressor.git ~/ai-project/image-compressor
```

2. Symlink into Claude's skills directory:

```bash
ln -s ~/ai-project/image-compressor/image-compressor ~/.claude/skills/image-compressor
```

3. Install compression tools (optional - the skill will prompt when needed):

```bash
brew install pngquant oxipng jpegoptim cwebp gifsicle svgo
```

## Usage

Once installed, use natural language with Claude:

```
Compress all images in ./assets/
```

```
Optimize hero.png at high quality
```

```
Shrink all JPEGs in this folder to reduce upload size
```

### Script Usage

You can also run the compression script directly:

```bash
python ~/.claude/skills/image-compressor/scripts/compress.py ./images/ --quality medium
```

Options:
- `--quality high|medium|low` - Compression quality preset (default: medium)
- `--output-dir PATH` - Custom output directory
- `--format png|jpeg|webp|gif|svg` - Force output format
- `--install` - Auto-install missing tools without prompting

## Quality Presets

| Preset | Description | Typical Savings |
|--------|-------------|----------------|
| High | Minimal quality loss | 20-40% |
| Medium | Balanced (default) | 40-60% |
| Low | Aggressive compression | 60-80% |

## License

MIT
