# Installation

## Requirements

PyConflict requires:

- **Python**: 3.8 or higher
- **pip**: 20.0 or higher (recommended)

## Install from PyPI

The easiest way to install PyConflict is from PyPI:

```bash
pip install pyconflict
```

For faster `check-add` resolves, install [`uv`](https://docs.astral.sh/uv/) on your
`PATH`. PyConflict uses `uv pip install --dry-run` when available and falls back to
`pip install --dry-run --report` otherwise.

## Install from Source

For development or to get the latest features:

```bash
# Clone the repository
git clone https://github.com/alimoradi296/PyConflict.git
cd pyconflict

# Install in development mode
pip install -e ".[dev]"
```

## Verify Installation

Check that PyConflict is installed correctly:

```bash
pyconflict --help
```

You should see the help message with available commands.

## Upgrading

To upgrade to the latest version:

```bash
pip install --upgrade pyconflict
```

## Uninstalling

To remove PyConflict:

```bash
pip uninstall pyconflict
```

## Virtual Environments

We recommend using PyConflict inside a virtual environment:

### Using venv

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install PyConflict
pip install pyconflict
```

### Using conda

```bash
# Create conda environment
conda create -n myproject python=3.11

# Activate
conda activate myproject

# Install PyConflict
pip install pyconflict
```

## Development Installation

For contributing to PyConflict:

```bash
# Clone repository
git clone https://github.com/alimoradi296/PyConflict.git
cd pyconflict

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install with development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run linters
black src tests
ruff check src tests
mypy src
```

## Troubleshooting

### Command not found

If `pyconflict` command is not found after installation:

1. Make sure you're in the correct virtual environment
2. Check that pip's bin directory is in your PATH
3. Try running with `python -m pyconflict` instead

### Permission denied

If you get permission errors on Linux/macOS:

```bash
# Don't use sudo! Use --user flag instead
pip install --user pyconflict
```

### Slow installation

If installation is slow:

```bash
# Use a faster mirror (example: Alibaba Cloud)
pip install -i https://mirrors.aliyun.com/pypi/simple/ pyconflict
```

## Next Steps

- [Quick Start](quickstart.md) - Learn how to use PyConflict
- [CLI Reference](cli-reference.md) - Complete command reference
- [Examples](examples.md) - Real-world usage examples
