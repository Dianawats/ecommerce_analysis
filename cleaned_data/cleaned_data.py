import pandas as pd
import numpy as np
from datetime import datetime
import os

def load_datasets():
    """Load all datasets with error handling"""
    datasets = {}
    data_files = {
        'customers': 'customers.csv',
        'orders': 'orders.csv', 
        'order_items': 'order_items.csv',
        'products': 'products.csv',
        'sellers': 'sellers.csv',
        'order_payments': 'order_payments.csv',
        'order_reviews': 'order_reviews.csv',
        'product_category_translation': 'product_category_translation.csv'
    }
    
    print("Loading datasets...")
    for name, filename in data_files.items():
        try:
            filepath = f'data/{filename}'
            if os.path.exists(filepath):
                datasets[name] = pd.read_csv(filepath)
                print(f"✓ Loaded {filename} - {len(datasets[name])} rows")
            else:
                print(f"✗ Missing {filename}")
                return None
        except Exception as e:
            print(f"✗ Error loading {filename}: {e}")
            return None
    
    return datasets

def clean_orders_data(orders_df):
    print('Cleaning orders data...')
    
    # Convert date columns to datetime
    date_columns = ['order_purchase_timestamp', 'order_approved_at', 
                   'order_delivered_carrier_date', 'order_delivered_customer_date',
                   'order_estimated_delivery_date']
    
    for col in date_columns:
        if col in orders_df.columns:
            orders_df[col] = pd.to_datetime(orders_df[col], errors='coerce')
        else:
            print(f"Warning: Column {col} not found in orders data")
    
    # Handle missing values for approved_at
    if 'order_approved_at' in orders_df.columns:
        orders_df['order_approved_at'] = orders_df['order_approved_at'].fillna(orders_df['order_purchase_timestamp'])
    
    # Calculate delivery time (if we have the required dates)
    if all(col in orders_df.columns for col in ['order_delivered_customer_date', 'order_purchase_timestamp']):
        orders_df['delivery_time_days'] = (
            orders_df['order_delivered_customer_date'] - orders_df['order_purchase_timestamp']
        ).dt.total_seconds() / (24 * 3600)
    
    # Calculate delivery delay
    if all(col in orders_df.columns for col in ['order_delivered_customer_date', 'order_estimated_delivery_date']):
        orders_df['delivery_delay_days'] = (
            orders_df['order_delivered_customer_date'] - orders_df['order_estimated_delivery_date']
        ).dt.total_seconds() / (24 * 3600)
    
    return orders_df

def clean_products_data(products_df, category_translation_df):
    print('Cleaning products data...')
    
    # Merge with category translation if available
    if category_translation_df is not None and 'product_category_name' in products_df.columns:
        products_clean = products_df.merge(
            category_translation_df, 
            on='product_category_name', 
            how='left'
        )
        
        # Fill missing English category names
        if 'product_category_name_english' in products_clean.columns:
            products_clean['product_category_name_english'] = products_clean['product_category_name_english'].fillna('Unknown')
    else:
        products_clean = products_df.copy()
        products_clean['product_category_name_english'] = products_clean.get('product_category_name', 'Unknown')
    
    # Handle missing values in product dimensions
    numeric_columns = ['product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm']
    for col in numeric_columns:
        if col in products_clean.columns:
            products_clean[col] = products_clean[col].fillna(products_clean[col].median())
    
    return products_clean

def clean_order_payments(payments_df):
    print('Cleaning payments data...')
    
    # Remove negative payment values
    if 'payment_value' in payments_df.columns:
        payments_clean = payments_df[payments_df['payment_value'] > 0]
    else:
        payments_clean = payments_df
    
    return payments_clean

def create_master_dataset(datasets):
    print('Creating master dataset...')
    
    # Start with orders
    master_df = datasets['orders'].copy()
    
    # Merge with customers
    if 'customers' in datasets:
        master_df = master_df.merge(
            datasets['customers'], 
            on='customer_id', 
            how='left'
        )
    
    # Merge with order items
    if 'order_items' in datasets:
        master_df = master_df.merge(
            datasets['order_items'],
            on='order_id',
            how='left'
        )
    
    # Merge with products
    if 'products' in datasets:
        master_df = master_df.merge(
            datasets['products'],
            on='product_id',
            how='left'
        )
    
    # Merge with payments (aggregate by order)
    if 'order_payments' in datasets:
        payment_totals = datasets['order_payments'].groupby('order_id')['payment_value'].sum().reset_index()
        master_df = master_df.merge(
            payment_totals,
            on='order_id',
            how='left'
        )
    
    # Merge with sellers
    if 'sellers' in datasets:
        master_df = master_df.merge(
            datasets['sellers'],
            on='seller_id',
            how='left'
        )
    
    # Merge with reviews
    if 'order_reviews' in datasets and 'order_id' in datasets['order_reviews'].columns:
        reviews_agg = datasets['order_reviews'].groupby('order_id')['review_score'].mean().reset_index()
        master_df = master_df.merge(
            reviews_agg,
            on='order_id',
            how='left'
        )
        
        # Fill missing review scores with average
        if 'review_score' in master_df.columns:
            master_df['review_score'] = master_df['review_score'].fillna(master_df['review_score'].mean())
    
    print(f'Master dataset created with {len(master_df)} rows')
    return master_df

def main():
    # Check if data directory exists
    if not os.path.exists('data'):
        print("Error: 'data' directory not found.")
        print("Please run 00_create_sample_data.py first to create sample data.")
        return
    
    datasets = load_datasets()
    if datasets is None:
        print("\nCannot proceed without data files.")
        print("Please ensure all CSV files are in the 'data' folder.")
        return
    
    # Clean individual datasets
    print("\nCleaning datasets...")
    datasets['orders'] = clean_orders_data(datasets['orders'])
    datasets['products'] = clean_products_data(datasets['products'], 
                                             datasets.get('product_category_translation'))
    datasets['order_payments'] = clean_order_payments(datasets['order_payments'])
    
    # Create master dataset
    master_df = create_master_dataset(datasets)
    
    # Save cleaned data to data folder (not cleaned_data)
    master_df.to_csv('data/cleaned_master_data.csv', index=False)
    
    print('\nData cleaning completed successfully!')
    print(f'Final master dataset shape: {master_df.shape}')
    print('Cleaned data saved to data/cleaned_master_data.csv')
    
    # Display basic info about the cleaned data
    print('\nCleaned Data Overview:')
    print(f"Columns: {list(master_df.columns)}")
    print(f"Total records: {len(master_df):,}")
    print(f"Date range: {master_df['order_purchase_timestamp'].min()} to {master_df['order_purchase_timestamp'].max()}")

if __name__ == '__main__':
    main()