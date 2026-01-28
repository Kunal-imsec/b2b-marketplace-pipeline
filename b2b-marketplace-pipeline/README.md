# B2B Marketplace Data Collection & Analysis Pipeline

A complete, production-ready data collection and analysis pipeline for B2B marketplaces (IndiaMART/Alibaba). This project demonstrates industry best practices in web scraping, ETL processes, and exploratory data analysis.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Data Schema](#data-schema)
- [Sample Output](#sample-output)
- [Ethical Considerations](#ethical-considerations)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

This pipeline collects structured product data from B2B marketplaces and performs comprehensive analysis to extract business insights. The system is designed to be:

- **Modular**: Easy to extend with new marketplace scrapers
- **Robust**: Includes retry logic, rate limiting, and error handling
- **Ethical**: Respects robots.txt and implements request throttling
- **Insightful**: Generates actionable business intelligence from raw data

## ✨ Features

### Data Collection (Web Scraping)
- ✅ Modular, config-driven scraper architecture
- ✅ Anti-blocking mechanisms (rate limiting, user-agent rotation)
- ✅ Automatic retry with exponential backoff
- ✅ Comprehensive error handling and logging
- ✅ Extracts 14+ data fields per product
- ✅ Outputs to both CSV and JSON formats

### Data Analysis (EDA)
- ✅ Dataset overview and completeness analysis
- ✅ Category distribution analysis
- ✅ Price range and statistical analysis
- ✅ Supplier location insights
- ✅ Product keyword frequency analysis
- ✅ Missing values assessment
- ✅ Automated visualization generation
- ✅ Business insights and recommendations

## 🛠 Tech Stack

| Component | Technology |
|-----------|-----------|
| **Language** | Python 3.8+ |
| **HTTP Client** | Requests |
| **HTML Parsing** | BeautifulSoup4, lxml |
| **Data Processing** | Pandas, NumPy |
| **Visualization** | Matplotlib, Seaborn |
| **User-Agent Rotation** | fake-useragent |

## 📁 Project Structure

```
b2b-marketplace-pipeline/
├── crawler/
│   ├── __init__.py           # Package initialization
│   ├── base_scraper.py       # Abstract base scraper class
│   ├── indiamart_scraper.py  # IndiaMART-specific scraper
│   ├── config.py             # Configuration settings
│   └── utils.py              # Utility functions
├── data/
│   ├── raw/                  # Raw scraped data (CSV/JSON)
│   └── processed/            # Processed data and visualizations
├── eda/
│   └── analysis.py           # Exploratory data analysis
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── scraper.log              # Scraping logs (auto-generated)
```

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project

```bash
cd c:\Users\kunal\Downloads\slooze\b2b-marketplace-pipeline
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## 📖 Usage

### Running the Web Scraper

The scraper collects data from IndiaMART across 3 product categories:
- Industrial Machinery
- Electronics Components
- Textiles & Garments

```bash
# Run the scraper
python -m crawler.indiamart_scraper
```

**Output:**
- CSV file: `data/raw/indiamart_products_YYYYMMDD_HHMMSS.csv`
- JSON file: `data/raw/indiamart_products_YYYYMMDD_HHMMSS.json`
- Log file: `scraper.log`

**Configuration:**
Edit `crawler/config.py` to customize:
- Request delays (rate limiting)
- Maximum products per category
- Target categories
- Timeout settings

### Running the EDA Analysis

The analysis automatically finds the most recent scraped data and generates insights:

```bash
# Run the analysis
python eda/analysis.py
```

**Output:**
- Console output with detailed statistics
- Visualizations saved to `data/processed/`:
  - `missing_values.png` - Data completeness analysis
  - `category_distribution.png` - Product distribution by category
  - `price_analysis.png` - Price statistics and distributions
  - `location_analysis.png` - Supplier geographic distribution
  - `keyword_analysis.png` - Most frequent product keywords

## 📊 Data Schema

Each scraped product contains the following fields:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `product_name` | String | Product name/title | "CNC Milling Machine" |
| `category` | String | Product category | "Industrial Machinery" |
| `price` | Float | Product price | 150000.00 |
| `price_unit` | String | Price unit | "Piece" |
| `supplier_name` | String | Supplier/company name | "ABC Industries" |
| `supplier_location` | String | Full location string | "Mumbai, Maharashtra" |
| `city` | String | Supplier city | "Mumbai" |
| `state` | String | Supplier state | "Maharashtra" |
| `country` | String | Supplier country | "India" |
| `moq` | Integer | Minimum order quantity | 10 |
| `moq_unit` | String | MOQ unit | "Pieces" |
| `rating` | Float | Product/supplier rating | 4.5 |
| `review_count` | Integer | Number of reviews | 127 |
| `product_url` | String | Product page URL | "https://..." |
| `scraped_at` | DateTime | Timestamp of scraping | "2026-01-28T19:30:00" |

## 📸 Sample Output

### Scraper Console Output
```
================================================================================
IndiaMART B2B Marketplace Scraper
================================================================================

Starting to scrape 3 categories...

2026-01-28 19:30:15 - IndiaMARTScraper - INFO - Scraping category: Industrial Machinery
2026-01-28 19:30:18 - IndiaMARTScraper - INFO - Found 50 product elements
...

Scraping completed! Total products collected: 150

Saving data to CSV and JSON...
✓ CSV saved to: data/raw/indiamart_products_20260128_193045.csv
✓ JSON saved to: data/raw/indiamart_products_20260128_193045.json

Scraper closed.
================================================================================
```

### EDA Console Output
```
================================================================================
DATASET OVERVIEW
================================================================================

Total Records: 150
Total Columns: 15

Price Statistics:
  Count:   142
  Mean:    ₹45,230.50
  Median:  ₹25,000.00
  ...

Top 10 Supplier Cities:
Mumbai       25
Delhi        18
Bangalore    15
...

KEY INSIGHTS & BUSINESS RECOMMENDATIONS
================================================================================

1. Dataset contains 150 products across 3 categories
2. Most common category: Industrial Machinery (65 products)
3. Average product price: ₹45,230.50
4. Top supplier city: Mumbai (25 suppliers)
5. Most frequent keyword in product names: 'machine' (45 occurrences)
```

## ⚖️ Ethical Considerations

This scraper follows ethical web scraping practices:

- ✅ **Public Data Only**: Scrapes only publicly accessible pages
- ✅ **Rate Limiting**: Implements 2-5 second delays between requests
- ✅ **User-Agent Rotation**: Identifies as a legitimate browser
- ✅ **Retry Logic**: Avoids overwhelming servers with failed requests
- ✅ **No Authentication**: Does not bypass login or paywalls
- ✅ **Respectful**: Can be configured to respect robots.txt

**Important Notes:**
- This tool is for educational and research purposes
- Always check the target website's Terms of Service
- Use responsibly and respect server resources
- Consider using official APIs when available

## 🔧 Troubleshooting

### Issue: No products scraped

**Possible causes:**
- Website structure has changed
- Network connectivity issues
- Anti-bot measures blocking requests

**Solutions:**
1. Check `scraper.log` for detailed error messages
2. Verify you can access the target website in a browser
3. Increase delays in `crawler/config.py`
4. Update CSS selectors in `indiamart_scraper.py` if website changed

### Issue: Import errors

**Solution:**
```bash
# Ensure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Issue: Analysis script can't find data

**Solution:**
```bash
# Ensure scraper has been run first
python -m crawler.indiamart_scraper

# Check that CSV files exist in data/raw/
dir data\raw\*.csv  # Windows
ls data/raw/*.csv   # macOS/Linux
```

## 📝 Extending the Pipeline

### Adding a New Marketplace

1. Create a new scraper file (e.g., `crawler/alibaba_scraper.py`)
2. Inherit from `BaseScraper`
3. Implement `scrape_category()` and `parse_product()` methods
4. Add configuration to `crawler/config.py`
5. Run your new scraper

Example:
```python
from .base_scraper import BaseScraper

class AlibabaScraper(BaseScraper):
    def __init__(self):
        super().__init__(name='AlibabaScraper')
        # Your initialization
    
    def scrape_category(self, category_name, category_config):
        # Your implementation
        pass
    
    def parse_product(self, product_element, category):
        # Your implementation
        pass
```

## 📄 License

This project is provided as-is for educational purposes. Use responsibly and in accordance with applicable laws and website terms of service.

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional marketplace scrapers (Alibaba, TradeIndia, etc.)
- More sophisticated anti-blocking techniques
- Advanced NLP analysis on product descriptions
- Database integration (PostgreSQL, MongoDB)
- Automated scheduling (cron jobs, Airflow)

## 📧 Contact

For questions or issues, please check the troubleshooting section or review the code comments for detailed implementation notes.

---

**Built with ❤️ using Python**
