import pandas as pd
import os

def check_data_files():
    """Check if data files exist and provide instructions"""
    required_files = [
        'customers.csv', 'orders.csv', 'order_items.csv', 'products.csv',
        'sellers.csv', 'order_payments.csv', 'order_reviews.csv', 
        'product_category_translation.csv'
    ]
    
    missing_files = []
    
    print("Checking for data files...")
    for file in required_files:
        if os.path.exists(f'data/{file}'):
            print(f"✓ Found: data/{file}")
        else:
            print(f"✗ Missing: data/{file}")
            missing_files.append(file)
    
    if missing_files:
        print("\n" + "="*60)
        print("DATA FILES MISSING - PLEASE READ CAREFULLY")
        print("="*60)
        print("\nTo proceed, you have two options:")
        print("\nOPTION 1: Use sample data (recommended for testing)")
        print("Run: python 00_create_sample_data.py")
        print("\nOPTION 2: Use actual data")
        print("1. Download the datasets from Kaggle:")
        print("   https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce")
        print("2. Place the CSV files in the 'data' folder")
        print("3. Ensure files are named exactly as shown above")
        print("\nRequired files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    else:
        print("\nAll data files found! You can proceed with the analysis.")
        return True

if __name__ == '__main__':
    check_data_files()