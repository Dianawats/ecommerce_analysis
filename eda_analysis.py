# Exploratory Data Analysis

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import os

# Set up plotting style
plt.style.use('default')
sns.set_palette("husl")

def check_required_files():
    """Check if required files exist"""
    # Check both possible locations
    if os.path.exists('cleaned_data/cleaned_master_data.csv'):
        print("Found cleaned data in: cleaned_data/cleaned_master_data.csv")
        return 'cleaned_data/cleaned_master_data.csv'
    elif os.path.exists('data/cleaned_master_data.csv'):
        print("Found cleaned data in: data/cleaned_master_data.csv")
        return 'data/cleaned_master_data.csv'
    else:
        print("ERROR: cleaned_master_data.csv not found in either location!")
        print("Please check:")
        print("1. cleaned_data/cleaned_master_data.csv")
        print("2. data/cleaned_master_data.csv")
        print("Run the data cleaning script (02_data_cleaning.py) first if needed.")
        return None

def create_plots_directory():
    """Create plots directory if it doesn't exist"""
    if not os.path.exists('plots'):
        os.makedirs('plots')
        print("Created plots directory")

def load_cleaned_data(file_path):
    """Load the cleaned master data with error handling"""
    print("Step 1: Loading cleaned data...")
    try:
        # Try to load with date parsing
        df = pd.read_csv(file_path, parse_dates=[
            'order_purchase_timestamp', 'order_approved_at', 
            'order_delivered_carrier_date', 'order_delivered_customer_date',
            'order_estimated_delivery_date'
        ])
        print(f"✓ Successfully loaded data with {len(df)} rows")
        return df
    except Exception as e:
        print(f"✗ Error loading with date parsing: {e}")
        print("Trying without date parsing...")
        try:
            # Try without date parsing
            df = pd.read_csv(file_path)
            print(f"✓ Loaded data without date parsing: {len(df)} rows")
            return df
        except Exception as e2:
            print(f"✗ Failed to load data: {e2}")
            return None

def basic_data_overview(df):
    """Display basic information about the dataset"""
    print("\nStep 2: Basic Data Overview")
    print("=" * 50)
    
    print(f"Dataset shape: {df.shape}")
    print(f"Number of rows: {len(df):,}")
    print(f"Number of columns: {len(df.columns)}")
    
    print("\nColumn names:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i:2d}. {col}")
    
    print("\nData types:")
    print(df.dtypes)
    
    print("\nMissing values:")
    missing_values = df.isnull().sum()
    for col, missing in missing_values.items():
        if missing > 0:
            print(f"  {col}: {missing} missing values ({missing/len(df)*100:.1f}%)")

def sales_trend_analysis(df):
    """Analyze sales trends over time"""
    print("\nStep 3: Sales Trend Analysis")
    print("=" * 50)
    
    # Check if we have the required date column
    if 'order_purchase_timestamp' not in df.columns:
        print("✗ Missing 'order_purchase_timestamp' column")
        return None
    
    try:
        # Convert to datetime if not already
        if not pd.api.types.is_datetime64_any_dtype(df['order_purchase_timestamp']):
            df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'], errors='coerce')
        
        # Monthly sales trend
        df['order_month'] = df['order_purchase_timestamp'].dt.to_period('M')
        monthly_sales = df.groupby('order_month').agg({
            'order_id': 'count',
            'payment_value': 'sum'
        }).reset_index()
        
        monthly_sales['order_month'] = monthly_sales['order_month'].dt.to_timestamp()
        
        # Create the plot
        plt.figure(figsize=(12, 6))
        plt.plot(monthly_sales['order_month'], monthly_sales['order_id'], marker='o', linewidth=2, markersize=4)
        plt.title('Monthly Order Volume Trend', fontsize=14, fontweight='bold')
        plt.xlabel('Month')
        plt.ylabel('Number of Orders')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('plots/monthly_sales_trend.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Created monthly sales trend chart")
        print(f"  Time period: {monthly_sales['order_month'].min().strftime('%Y-%m')} to {monthly_sales['order_month'].max().strftime('%Y-%m')}")
        print(f"  Peak month: {monthly_sales.loc[monthly_sales['order_id'].idxmax(), 'order_month'].strftime('%B %Y')}")
        print(f"  Peak orders: {monthly_sales['order_id'].max():,}")
        
        return monthly_sales
        
    except Exception as e:
        print(f"✗ Error in sales trend analysis: {e}")
        return None

def revenue_analysis(df):
    """Analyze revenue patterns"""
    print("\nStep 4: Revenue Analysis")
    print("=" * 50)
    
    # Check if we have the required columns
    if 'payment_value' not in df.columns:
        print("✗ Missing 'payment_value' column")
        return None
    
    try:
        # Total revenue by product category (top 10)
        if 'product_category_name_english' in df.columns:
            category_revenue = df.groupby('product_category_name_english')['payment_value'].sum().sort_values(ascending=False).head(10)
            
            plt.figure(figsize=(12, 8))
            category_revenue.plot(kind='barh')
            plt.title('Top 10 Product Categories by Revenue', fontsize=14, fontweight='bold')
            plt.xlabel('Total Revenue (BRL)')
            plt.gca().invert_yaxis()
            plt.tight_layout()
            plt.savefig('plots/top_categories_revenue.png', dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"✓ Created top categories revenue chart")
            print(f"  Top category: {category_revenue.index[0]} (BRL {category_revenue.iloc[0]:,.0f})")
            print(f"  Total revenue from top 10 categories: BRL {category_revenue.sum():,.0f}")
            
            return category_revenue
        else:
            print("✗ Missing 'product_category_name_english' column")
            return None
            
    except Exception as e:
        print(f"✗ Error in revenue analysis: {e}")
        return None

def customer_analysis(df):
    """Analyze customer behavior and demographics"""
    print("\nStep 5: Customer Analysis")
    print("=" * 50)
    
    try:
        # Customers by state
        if 'customer_state' in df.columns:
            customers_by_state = df['customer_state'].value_counts().head(10)
            
            plt.figure(figsize=(10, 6))
            customers_by_state.plot(kind='bar', color='skyblue')
            plt.title('Top 10 States by Number of Customers', fontsize=14, fontweight='bold')
            plt.xlabel('State')
            plt.ylabel('Number of Customers')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig('plots/customers_by_state.png', dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"✓ Created customers by state chart")
            print(f"  Top state: {customers_by_state.index[0]} ({customers_by_state.iloc[0]:,} customers)")
        
        # Average order value by state
        if 'customer_state' in df.columns and 'payment_value' in df.columns:
            avg_order_value_state = df.groupby('customer_state')['payment_value'].mean().sort_values(ascending=False).head(10)
            
            plt.figure(figsize=(10, 6))
            avg_order_value_state.plot(kind='bar', color='lightgreen')
            plt.title('Top 10 States by Average Order Value', fontsize=14, fontweight='bold')
            plt.xlabel('State')
            plt.ylabel('Average Order Value (BRL)')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig('plots/avg_order_value_state.png', dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"✓ Created average order value by state chart")
            print(f"  Highest AOV state: {avg_order_value_state.index[0]} (BRL {avg_order_value_state.iloc[0]:.2f})")
            
    except Exception as e:
        print(f"✗ Error in customer analysis: {e}")

def delivery_performance_analysis(df):
    """Analyze delivery performance"""
    print("\nStep 6: Delivery Performance Analysis")
    print("=" * 50)
    
    try:
        # Check if we have delivery time data
        if 'delivery_time_days' in df.columns:
            # Remove outliers for better visualization
            delivery_data = df['delivery_time_days'].dropna()
            delivery_data = delivery_data[delivery_data < delivery_data.quantile(0.95)]
            
            plt.figure(figsize=(10, 6))
            plt.hist(delivery_data, bins=30, alpha=0.7, edgecolor='black', color='orange')
            plt.title('Distribution of Delivery Times', fontsize=14, fontweight='bold')
            plt.xlabel('Delivery Time (Days)')
            plt.ylabel('Number of Orders')
            plt.axvline(delivery_data.median(), color='red', linestyle='--', 
                       label=f'Median: {delivery_data.median():.1f} days')
            plt.legend()
            plt.tight_layout()
            plt.savefig('plots/delivery_time_distribution.png', dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"✓ Created delivery time distribution chart")
            print(f"  Median delivery time: {delivery_data.median():.1f} days")
            print(f"  Average delivery time: {delivery_data.mean():.1f} days")
        
        # Delivery delay analysis
        if 'delivery_delay_days' in df.columns:
            df['is_delayed'] = df['delivery_delay_days'] > 0
            delay_rate = df['is_delayed'].mean() * 100
            print(f"  Delivery delay rate: {delay_rate:.1f}%")
            
            return delay_rate
            
    except Exception as e:
        print(f"✗ Error in delivery performance analysis: {e}")
        return None

def review_analysis(df):
    """Analyze customer reviews"""
    print("\nStep 7: Review Analysis")
    print("=" * 50)
    
    try:
        # Review score distribution
        if 'review_score' in df.columns:
            review_dist = df['review_score'].value_counts().sort_index()
            
            plt.figure(figsize=(10, 6))
            review_dist.plot(kind='bar', color='purple', alpha=0.7)
            plt.title('Distribution of Customer Review Scores', fontsize=14, fontweight='bold')
            plt.xlabel('Review Score')
            plt.ylabel('Number of Reviews')
            plt.xticks(rotation=0)
            plt.tight_layout()
            plt.savefig('plots/review_score_distribution.png', dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"✓ Created review score distribution chart")
            print(f"  Average review score: {df['review_score'].mean():.2f}/5.0")
            print(f"  Most common score: {review_dist.idxmax()} ({review_dist.max():,} reviews)")
        
        # Average review score by product category
        if 'review_score' in df.columns and 'product_category_name_english' in df.columns:
            avg_review_category = df.groupby('product_category_name_english')['review_score'].mean().sort_values(ascending=False).head(10)
            
            plt.figure(figsize=(12, 6))
            avg_review_category.plot(kind='bar', color='green', alpha=0.7)
            plt.title('Top 10 Product Categories by Average Review Score', fontsize=14, fontweight='bold')
            plt.xlabel('Product Category')
            plt.ylabel('Average Review Score')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig('plots/avg_review_by_category.png', dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"✓ Created average review by category chart")
            print(f"  Highest rated category: {avg_review_category.index[0]} ({avg_review_category.iloc[0]:.2f}/5.0)")
            
    except Exception as e:
        print(f"✗ Error in review analysis: {e}")

def generate_eda_summary(df):
    """Generate comprehensive EDA summary"""
    print("\nStep 8: Generating EDA Summary")
    print("=" * 50)
    
    summary = {}
    
    try:
        # Basic metrics
        summary['total_orders'] = df['order_id'].nunique() if 'order_id' in df.columns else len(df)
        summary['total_customers'] = df['customer_id'].nunique() if 'customer_id' in df.columns else 'N/A'
        summary['total_revenue'] = df['payment_value'].sum() if 'payment_value' in df.columns else 'N/A'
        summary['average_order_value'] = df['payment_value'].mean() if 'payment_value' in df.columns else 'N/A'
        summary['average_delivery_time'] = df['delivery_time_days'].median() if 'delivery_time_days' in df.columns else 'N/A'
        summary['average_review_score'] = df['review_score'].mean() if 'review_score' in df.columns else 'N/A'
        summary['total_products'] = df['product_id'].nunique() if 'product_id' in df.columns else 'N/A'
        summary['total_sellers'] = df['seller_id'].nunique() if 'seller_id' in df.columns else 'N/A'
        
        # Create summary DataFrame
        summary_df = pd.DataFrame(list(summary.items()), columns=['Metric', 'Value'])
        
        # Save summary to CSV
        summary_df.to_csv('data/eda_summary.csv', index=False)
        
        print("EDA Summary:")
        print("-" * 30)
        for metric, value in summary.items():
            if isinstance(value, (int, float)) and metric != 'average_review_score':
                print(f"{metric.replace('_', ' ').title()}: {value:,.2f}")
            else:
                print(f"{metric.replace('_', ' ').title()}: {value}")
        
        return summary
        
    except Exception as e:
        print(f"✗ Error generating EDA summary: {e}")
        return {}

def main():
    """Main function to run all EDA steps"""
    print("E-COMMERCE EXPLORATORY DATA ANALYSIS")
    print("=" * 60)
    
    # Step 1: Check requirements
    file_path = check_required_files()
    if file_path is None:
        return
    
    # Step 2: Create plots directory
    create_plots_directory()
    
    # Step 3: Load data
    df = load_cleaned_data(file_path)
    if df is None:
        print("✗ Failed to load data. Cannot proceed with EDA.")
        return
    
    # Step 4: Run all analysis steps
    basic_data_overview(df)
    monthly_sales = sales_trend_analysis(df)
    category_revenue = revenue_analysis(df)
    customer_analysis(df)
    delay_rate = delivery_performance_analysis(df)
    review_analysis(df)
    summary = generate_eda_summary(df)
    
    # Final summary
    print("\n" + "=" * 60)
    print("EDA ANALYSIS COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\nGenerated Files:")
    print("✓ plots/monthly_sales_trend.png")
    print("✓ plots/top_categories_revenue.png") 
    print("✓ plots/customers_by_state.png")
    print("✓ plots/avg_order_value_state.png")
    print("✓ plots/delivery_time_distribution.png")
    print("✓ plots/review_score_distribution.png")
    print("✓ plots/avg_review_by_category.png")
    print("✓ data/eda_summary.csv")
    
    print("\nKey Insights:")
    if monthly_sales is not None:
        print(f"• Sales trend analyzed: {len(monthly_sales)} months of data")
    if category_revenue is not None:
        print(f"• Revenue analysis: {len(category_revenue)} top categories")
    if delay_rate is not None:
        print(f"• Delivery performance: {delay_rate:.1f}% delayed orders")
    if summary:
        print(f"• Summary statistics: {len(summary)} key metrics calculated")

if __name__ == '__main__':
    main()