"""
Exploratory Data Analysis (EDA) for B2B marketplace scraped data.
Analyzes product data and generates insights with visualizations.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re
from datetime import datetime

# Set style for better-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


class MarketplaceAnalyzer:
    """
    Analyzer for B2B marketplace data.
    Performs comprehensive EDA and generates visualizations.
    """
    
    def __init__(self, data_path):
        """
        Initialize the analyzer.
        
        Args:
            data_path (str): Path to CSV or JSON data file
        """
        self.data_path = data_path
        self.df = None
        self.insights = []
        
        # Create output directory for visualizations
        self.output_dir = os.path.join(
            os.path.dirname(os.path.dirname(data_path)),
            'processed'
        )
        os.makedirs(self.output_dir, exist_ok=True)
    
    def load_data(self):
        """Load data from CSV or JSON file."""
        print("Loading data...")
        
        if self.data_path.endswith('.csv'):
            self.df = pd.read_csv(self.data_path)
        elif self.data_path.endswith('.json'):
            self.df = pd.read_json(self.data_path)
        else:
            raise ValueError("Unsupported file format. Use CSV or JSON.")
        
        print(f"✓ Loaded {len(self.df)} records")
        print()
    
    def dataset_overview(self):
        """Generate dataset overview and completeness analysis."""
        print("=" * 80)
        print("DATASET OVERVIEW")
        print("=" * 80)
        print()
        
        # Basic info
        print(f"Total Records: {len(self.df)}")
        print(f"Total Columns: {len(self.df.columns)}")
        print()
        
        # Column info
        print("Column Information:")
        print("-" * 80)
        for col in self.df.columns:
            non_null = self.df[col].notna().sum()
            null_count = self.df[col].isna().sum()
            completeness = (non_null / len(self.df)) * 100
            dtype = str(self.df[col].dtype)
            print(f"  {col:25s} | {dtype:10s} | {non_null:5d} non-null | {completeness:5.1f}% complete")
        
        print()
        
        # Data types
        print("Data Types Distribution:")
        print(self.df.dtypes.value_counts())
        print()
        
        self.insights.append(f"Dataset contains {len(self.df)} products across {self.df['category'].nunique()} categories")
    
    def missing_values_analysis(self):
        """Analyze missing values and data quality."""
        print("=" * 80)
        print("MISSING VALUES ANALYSIS")
        print("=" * 80)
        print()
        
        missing = self.df.isna().sum()
        missing_pct = (missing / len(self.df)) * 100
        
        missing_df = pd.DataFrame({
            'Missing Count': missing,
            'Percentage': missing_pct
        }).sort_values('Missing Count', ascending=False)
        
        print(missing_df[missing_df['Missing Count'] > 0])
        print()
        
        # Visualize missing values
        fig, ax = plt.subplots(figsize=(10, 6))
        missing_data = missing_df[missing_df['Missing Count'] > 0]
        
        if not missing_data.empty:
            missing_data['Percentage'].plot(kind='barh', ax=ax, color='coral')
            ax.set_xlabel('Percentage Missing (%)')
            ax.set_title('Missing Values by Column')
            ax.set_ylabel('Column')
            plt.tight_layout()
            
            output_path = os.path.join(self.output_dir, 'missing_values.png')
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f"✓ Saved visualization: {output_path}")
            plt.close()
        
        # Data quality insights
        critical_fields = ['product_name', 'category', 'supplier_name']
        critical_missing = missing_df.loc[critical_fields]
        
        if critical_missing['Missing Count'].sum() > 0:
            self.insights.append("⚠ Some critical fields have missing values")
        else:
            self.insights.append("✓ All critical fields (product_name, category, supplier_name) are complete")
        
        print()
    
    def category_distribution(self):
        """Analyze and visualize category distribution."""
        print("=" * 80)
        print("CATEGORY DISTRIBUTION")
        print("=" * 80)
        print()
        
        category_counts = self.df['category'].value_counts()
        print(category_counts)
        print()
        
        # Visualize
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        # Bar chart
        category_counts.plot(kind='bar', ax=ax1, color='steelblue')
        ax1.set_xlabel('Category')
        ax1.set_ylabel('Number of Products')
        ax1.set_title('Products by Category')
        ax1.tick_params(axis='x', rotation=45)
        
        # Pie chart
        ax2.pie(category_counts.values, labels=category_counts.index, autopct='%1.1f%%', startangle=90)
        ax2.set_title('Category Distribution')
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'category_distribution.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved visualization: {output_path}")
        plt.close()
        
        # Insights
        most_common = category_counts.index[0]
        self.insights.append(f"Most common category: {most_common} ({category_counts.iloc[0]} products)")
        
        print()
    
    def price_analysis(self):
        """Analyze price ranges and distributions."""
        print("=" * 80)
        print("PRICE RANGE ANALYSIS")
        print("=" * 80)
        print()
        
        # Filter valid prices
        price_data = self.df[self.df['price'].notna()]['price']
        
        if len(price_data) == 0:
            print("⚠ No price data available")
            print()
            return
        
        # Statistics
        print("Price Statistics:")
        print(f"  Count:   {len(price_data)}")
        print(f"  Mean:    ₹{price_data.mean():,.2f}")
        print(f"  Median:  ₹{price_data.median():,.2f}")
        print(f"  Std Dev: ₹{price_data.std():,.2f}")
        print(f"  Min:     ₹{price_data.min():,.2f}")
        print(f"  Max:     ₹{price_data.max():,.2f}")
        print()
        
        # Price by category
        print("Average Price by Category:")
        category_prices = self.df.groupby('category')['price'].agg(['mean', 'median', 'count'])
        print(category_prices)
        print()
        
        # Visualizations
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Histogram
        axes[0, 0].hist(price_data, bins=30, color='skyblue', edgecolor='black')
        axes[0, 0].set_xlabel('Price (₹)')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Price Distribution')
        
        # Box plot
        axes[0, 1].boxplot(price_data, vert=True)
        axes[0, 1].set_ylabel('Price (₹)')
        axes[0, 1].set_title('Price Box Plot')
        
        # Price by category (bar)
        category_prices['mean'].plot(kind='bar', ax=axes[1, 0], color='lightcoral')
        axes[1, 0].set_xlabel('Category')
        axes[1, 0].set_ylabel('Average Price (₹)')
        axes[1, 0].set_title('Average Price by Category')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Price by category (box)
        price_by_cat = [self.df[self.df['category'] == cat]['price'].dropna() 
                        for cat in self.df['category'].unique()]
        axes[1, 1].boxplot(price_by_cat, labels=self.df['category'].unique())
        axes[1, 1].set_xlabel('Category')
        axes[1, 1].set_ylabel('Price (₹)')
        axes[1, 1].set_title('Price Distribution by Category')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'price_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved visualization: {output_path}")
        plt.close()
        
        # Insights
        self.insights.append(f"Average product price: ₹{price_data.mean():,.2f}")
        self.insights.append(f"Price range: ₹{price_data.min():,.2f} - ₹{price_data.max():,.2f}")
        
        print()
    
    def location_analysis(self):
        """Analyze supplier locations."""
        print("=" * 80)
        print("SUPPLIER LOCATION ANALYSIS")
        print("=" * 80)
        print()
        
        # City distribution
        city_data = self.df[self.df['city'].notna()]['city']
        
        if len(city_data) == 0:
            print("⚠ No location data available")
            print()
            return
        
        city_counts = city_data.value_counts().head(10)
        print("Top 10 Supplier Cities:")
        print(city_counts)
        print()
        
        # State distribution
        state_data = self.df[self.df['state'].notna()]['state']
        if len(state_data) > 0:
            state_counts = state_data.value_counts().head(10)
            print("Top 10 Supplier States:")
            print(state_counts)
            print()
        
        # Visualize
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        # Top cities
        city_counts.plot(kind='barh', ax=ax1, color='mediumseagreen')
        ax1.set_xlabel('Number of Suppliers')
        ax1.set_ylabel('City')
        ax1.set_title('Top 10 Supplier Cities')
        
        # Top states
        if len(state_data) > 0:
            state_counts.plot(kind='barh', ax=ax2, color='mediumpurple')
            ax2.set_xlabel('Number of Suppliers')
            ax2.set_ylabel('State')
            ax2.set_title('Top 10 Supplier States')
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'location_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved visualization: {output_path}")
        plt.close()
        
        # Insights
        top_city = city_counts.index[0]
        self.insights.append(f"Top supplier city: {top_city} ({city_counts.iloc[0]} suppliers)")
        
        print()
    
    def keyword_analysis(self):
        """Analyze keywords in product names."""
        print("=" * 80)
        print("PRODUCT NAME KEYWORD ANALYSIS")
        print("=" * 80)
        print()
        
        # Extract all words from product names
        all_words = []
        for name in self.df['product_name'].dropna():
            # Clean and split
            words = re.findall(r'\b[a-zA-Z]{3,}\b', str(name).lower())
            all_words.extend(words)
        
        # Common stopwords to exclude
        stopwords = {'the', 'and', 'for', 'with', 'from', 'are', 'this', 'that', 'have', 'has'}
        filtered_words = [w for w in all_words if w not in stopwords]
        
        # Count frequencies
        word_freq = Counter(filtered_words).most_common(20)
        
        print("Top 20 Keywords in Product Names:")
        for word, count in word_freq:
            print(f"  {word:20s}: {count:4d}")
        print()
        
        # Visualize
        words, counts = zip(*word_freq)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.barh(words, counts, color='teal')
        ax.set_xlabel('Frequency')
        ax.set_ylabel('Keyword')
        ax.set_title('Top 20 Keywords in Product Names')
        ax.invert_yaxis()
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'keyword_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved visualization: {output_path}")
        plt.close()
        
        # Insights
        top_keyword = word_freq[0][0]
        self.insights.append(f"Most frequent keyword in product names: '{top_keyword}' ({word_freq[0][1]} occurrences)")
        
        print()
    
    def generate_summary(self):
        """Generate and display summary insights."""
        print("=" * 80)
        print("KEY INSIGHTS & BUSINESS RECOMMENDATIONS")
        print("=" * 80)
        print()
        
        for i, insight in enumerate(self.insights, 1):
            print(f"{i}. {insight}")
        
        print()
        print("Data Quality Assessment:")
        
        # Calculate overall completeness
        completeness = (self.df.notna().sum().sum() / (len(self.df) * len(self.df.columns))) * 100
        print(f"  Overall data completeness: {completeness:.1f}%")
        
        # Check critical fields
        critical_complete = self.df[['product_name', 'category', 'supplier_name']].notna().all(axis=1).sum()
        critical_pct = (critical_complete / len(self.df)) * 100
        print(f"  Records with all critical fields: {critical_pct:.1f}%")
        
        print()
        print("Recommendations:")
        print("  • Focus on categories with higher product availability")
        print("  • Consider supplier concentration in top cities for logistics")
        print("  • Monitor price variations across categories for competitive pricing")
        print("  • Use keyword insights for SEO and product categorization")
        
        print()
    
    def run_full_analysis(self):
        """Run complete EDA pipeline."""
        print("\n")
        print("╔" + "═" * 78 + "╗")
        print("║" + " " * 20 + "B2B MARKETPLACE DATA ANALYSIS" + " " * 29 + "║")
        print("╚" + "═" * 78 + "╝")
        print()
        
        self.load_data()
        self.dataset_overview()
        self.missing_values_analysis()
        self.category_distribution()
        self.price_analysis()
        self.location_analysis()
        self.keyword_analysis()
        self.generate_summary()
        
        print("=" * 80)
        print("ANALYSIS COMPLETE")
        print("=" * 80)
        print(f"\nAll visualizations saved to: {self.output_dir}")
        print()


def main():
    """Main function to run EDA."""
    import sys
    import glob
    
    # Find the most recent CSV file in data/raw
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')
    csv_files = glob.glob(os.path.join(data_dir, '*.csv'))
    
    if not csv_files:
        print("Error: No CSV files found in data/raw directory")
        print("Please run the scraper first: python -m crawler.indiamart_scraper")
        sys.exit(1)
    
    # Use the most recent file
    latest_file = max(csv_files, key=os.path.getctime)
    print(f"Analyzing data from: {latest_file}\n")
    
    # Run analysis
    analyzer = MarketplaceAnalyzer(latest_file)
    analyzer.run_full_analysis()


if __name__ == '__main__':
    main()
