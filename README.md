# Fonetic

> 🎯 Phonetic brand name comparison tool for detecting similar-sounding names

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

## 🔍 Overview

Fonetic is a phonetic comparison system designed to identify similar-sounding brand names. It converts text to phonetic representations using IPA (International Phonetic Alphabet) and applies multiple string similarity algorithms to detect potential brand name conflicts.

### ✨ Key Features

- **🔊 Phonetic Analysis**: Converts brand names to IPA using eSpeak
- **📊 Multiple Algorithms**: Levenshtein, Jaro-Winkler, Damerau-Levenshtein, SequenceMatcher
- **🎛️ Configurable Thresholds**: Test multiple similarity thresholds
- **⚡ Caching**: JSON-based cache for phonetic conversions
- **🏗️ Clean Architecture**: Domain-driven design with dependency injection

## 🛠️ Installation

```bash
# Clone the repository
git clone https://github.com/germankuber/fonetic.git
cd fonetic

# Install with Poetry
poetry install

# Install development dependencies
poetry install --with dev
```

### Prerequisites

- Python 3.12+
- eSpeak (for phonetic conversion)

```bash
# macOS
brew install espeak

# Ubuntu/Debian
sudo apt-get install espeak

# Windows
# Download from http://espeak.sourceforge.net/
```

## 🚀 Usage

### CLI Commands

```bash
# Compare two brand names
fonetic compare pair "Coco Estudio" "Coto" -a combined -t 0.5

# List available algorithms
fonetic compare algorithms

# Run batch comparison
fonetic batch pipeline --format json

# Show configuration
fonetic config show
```

### Programmatic Usage

```python
from fonetic.infrastructure.algorithms import AlgorithmRegistry
from fonetic.infrastructure.phonetics import EspeakPhoneticConverter, TextProcessor
from fonetic.infrastructure.cache import JsonPhoneticCache

# Initialize components
cache = JsonPhoneticCache()
cache.load()

processor = TextProcessor(language="es_ES")
converter = EspeakPhoneticConverter(cache, processor, voice="es")

# Convert text to phonetic representation
result1 = converter.convert("Coco Estudio")
result2 = converter.convert("Coto")

# Compare using an algorithm
registry = AlgorithmRegistry()
algorithm = registry.get("combined")

similarity = algorithm.calculate(result1.phonetic, result2.phonetic)
print(f"Similarity: {similarity.value:.2%}")
```

## 📐 Architecture

```
src/fonetic/
├── domain/           # Core business logic
│   ├── entities/     # PhoneticText, Comparison, ComparisonResult
│   ├── value_objects/# SimilarityScore, Threshold
│   ├── protocols/    # Interfaces (SimilarityAlgorithm, PhoneticCache)
│   └── services/     # ComparisonService, ThresholdAnalyzer
│
├── application/      # Use cases
│   ├── use_cases/    # CompareBrands, BatchCompare
│   └── dto/          # Data Transfer Objects
│
├── infrastructure/   # External implementations
│   ├── algorithms/   # Strategy pattern implementations
│   ├── phonetics/    # eSpeak converter, TextProcessor
│   ├── cache/        # JSON cache
│   └── config/       # Pydantic Settings
│
└── presentation/     # CLI interface
    └── cli/          # Typer commands
```

## 📊 Algorithms

| Algorithm | Description | Best For |
|-----------|-------------|----------|
| `sequence_matcher` | Longest contiguous matching subsequence | General phonetic comparison |
| `levenshtein` | Minimum edit distance | Similar-length strings |
| `jaro_winkler` | Character matching with prefix boost | Short strings, names |
| `damerau_levenshtein` | Edit distance with transpositions | Typo detection |
| `combined` | Maximum of SequenceMatcher and Jaro-Winkler | Conservative matching |

## ⚙️ Configuration

Configuration via environment variables or `.env` file:

```bash
# Algorithm settings
FONETIC_ALGORITHM_DEFAULT_ALGORITHM=combined

# Threshold settings
FONETIC_THRESHOLD_DEFAULT_THRESHOLD=0.5

# Cache settings
FONETIC_CACHE_ENABLED=true
FONETIC_CACHE_PATH=phonetic_cache.json

# Phonetic settings
FONETIC_PHONETIC_LANGUAGE=es
FONETIC_PHONETIC_SYLLABLE_LANGUAGE=es_ES
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/fonetic --cov-report=html

# Run specific test file
pytest tests/unit/infrastructure/test_algorithms.py
```

## 📦 Project Structure

```
fonetic/
├── src/fonetic/       # Source code
├── tests/             # Test suite
│   ├── unit/          # Unit tests
│   ├── integration/   # Integration tests
│   └── fixtures/      # Test data
├── pyproject.toml     # Project configuration
└── README.md
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Germán Küber**

- GitHub: [@germankuber](https://github.com/germankuber)
