# Hugging Face Dataset Integration Setup Guide

This guide will help you set up and use the new Hugging Face dataset discovery features in your Telegram bot.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
- Set your Telegram bot token
- Configure your LLM provider API keys
- (Optional) Add your Hugging Face token for private datasets

### 3. Start the Bot

```bash
python main.py
```

## 📊 Dataset Commands

### Basic Commands

- `/dataset <keyword>` - Search datasets by keyword
  ```
  /dataset sentiment analysis
  /dataset image classification
  /dataset python code
  ```

- `/dataset_info <dataset_id>` - Get detailed dataset information
  ```
  /dataset_info squad
  /dataset_info imdb
  ```

- `/dataset_trending` - Show trending datasets
  ```
  /dataset_trending
  ```

- `/dataset_compare <id1> <id2>` - Compare two datasets
  ```
  /dataset_compare squad squad_v2
  /dataset_compare imdb ag_news
  ```

### Natural Language Queries

You can also use natural language:
- "Find datasets for text classification"
- "Search for sentiment analysis datasets"
- "Show me trending datasets"
- "Compare squad and squad_v2"
- "Recommend datasets for machine translation"

## 🌐 Telegram Mini-App

### Web Interface

The bot includes a web-based mini-app for enhanced dataset browsing:

1. **Start the web app** (optional, for standalone use):
   ```bash
   cd web_app
   python main.py
   ```

2. **Features**:
   - Rich dataset cards with statistics
   - Advanced filtering (task, language, size)
   - Interactive dataset comparison
   - Quality analysis visualizations
   - Responsive design for mobile/desktop

### Integration with Telegram Bot

The mini-app can be integrated with Telegram using WebApp buttons:
- Users get a rich browsing experience
- Seamless bot-to-web transitions
- Enhanced dataset discovery

## 🔧 Advanced Configuration

### Hugging Face Token

For private datasets or higher rate limits:
```env
HF_TOKEN=hf_your_token_here
```

Get your token from: https://huggingface.co/settings/tokens

### Caching

Dataset results are cached to improve performance:
```env
DATASET_CACHE_DIR=./cache/datasets
ENABLE_DATASET_CACHE=true
```

- Search results: 1 hour cache
- Dataset info: 1 hour cache
- Quality analysis: 6 hours cache

### Web App Port

Change the web app port if needed:
```env
WEB_APP_PORT=8000
WEB_APP_HOST=0.0.0.0
```

## 📈 Dataset Features

### Search Capabilities

- **Keyword Search**: Natural language dataset discovery
- **Filters**: Task type, language, size category
- **Sorting**: Downloads, likes, recent updates
- **Metadata**: Author, license, tags, features

### Quality Analysis

- **Overall Score**: 0-100 quality rating
- **Factors**: Downloads, likes, documentation, tags, updates
- **Grade**: A+ to F rating system
- **Recommendations**: Usage suggestions

### Comparison Tools

- **Side-by-side**: Compare multiple datasets
- **Metrics**: Size, quality, popularity scores
- **Best For**: Recommendations by use case
- **Visual**: Tabular comparison format

### Statistics

- **Dataset Overview**: Total examples, features, splits
- **Quality Metrics**: Missing values, duplicates
- **Class Distribution**: Label balance analysis
- **Usage Tips**: Practical recommendations

## 🧪 Testing

Run the test suite:
```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run unit tests
python -m pytest tests/test_huggingface_tools.py -v

# Run integration tests
python -m pytest tests/test_dataset_integration.py -v

# Run all tests
python -m pytest tests/ -v
```

## 📝 Examples

### Example 1: Finding Text Classification Datasets

```
User: /dataset text classification

Bot: 🔍 **Found 10 datasets for:** `text classification`

**1. imdb**
👤 Author: maas | 📊 Size: Small | 💾 Downloads: 300,000 | ❤️ Likes: 1,800
📅 Updated: 2023-03-20 | Tasks: Text Classification
`/dataset_info imdb`

**2. ag_news**
👤 Author: kashif | 📊 Size: Medium | 💾 Downloads: 150,000 | ❤️ Likes: 900
📅 Updated: 2023-01-15 | Tasks: Text Classification
`/dataset_info ag_news`
```

### Example 2: Dataset Quality Analysis

```
User: /dataset_info squad

Bot: 📊 **Dataset: squad**

📝 **Description:**
The Stanford Question Answering Dataset (SQuAD) is a set of reading comprehension datasets...

👤 **Author:** rajpurkar
📄 **License:** MIT
💾 **Downloads:** 500,000
❤️ **Likes:** 2,500
🎯 **Tasks:** Question Answering
🌐 **Languages:** English
📏 **Size Category:** Medium

💡 **Usage:** `from datasets import load_dataset; dataset = load_dataset('squad')`
```

### Example 3: Dataset Comparison

```
User: /dataset_compare squad squad_v2

Bot: 📊 **Dataset Comparison**

| Dataset | Size | Quality | Popularity | Overall |
|---------|------|---------|------------|--------|
| squad | 75 | 90 | 95 | 86.7 |
| squad_v2 | 80 | 85 | 88 | 84.3 |

**🏆 Best For:**
• 📏 Largest Dataset: squad_v2
• ⭐ Highest Quality: squad
• 🔥 Most Popular: squad
• 👶 Best for Beginners: squad

💡 **Recommendation:** Based on the comparison, squad appears to be the better choice overall.
```

## 🛠️ Troubleshooting

### Common Issues

1. **"Hugging Face datasets library not installed"**
   ```bash
   pip install datasets huggingface_hub
   ```

2. **"API rate limit exceeded"**
   - Add your HF token to `.env`
   - Wait for rate limit to reset

3. **"Cache errors"**
   - Clear cache: `rm -rf cache/datasets/*`
   - Check permissions on cache directory

4. **"Web app not loading"**
   - Check port conflicts
   - Verify dependencies: `pip install fastapi uvicorn jinja2`

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📚 API Reference

### Dataset Search API

```python
# Search datasets
await huggingface_dataset_tool.search_datasets(
    keyword="sentiment analysis",
    limit=10,
    filters={"task": "text-classification", "language": "en"}
)
```

### Quality Analysis API

```python
# Analyze dataset quality
await dataset_analyzer.analyze_dataset_quality("squad")
```

### Comparison API

```python
# Compare datasets
await dataset_analyzer.compare_datasets(["squad", "squad_v2"])
```

## 🤝 Contributing

To extend the dataset functionality:

1. **Add new filters**: Modify `_apply_filters()` in `huggingface_tools.py`
2. **Improve scoring**: Update quality weights in `dataset_analyzer.py`
3. **Enhance UI**: Modify templates and CSS in `web_app/`
4. **Add tests**: Create new test cases in `tests/`

## 📄 License

This dataset integration follows the same MIT license as the main project.

---

**Happy dataset hunting! 🚀**
