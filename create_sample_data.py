import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_sample_datasets():
    print("Creating sample datasets for project structure...")
    
    # Create data directory
    if not os.path.exists('data'):
        os.makedirs('data')
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Create sample customers dataset
    n_customers = 5000
    customer_ids = [f'customer_{i:05d}' for i in range(1, n_customers + 1)]
    states = ['SP', 'RJ', 'MG', 'RS', 'PR', 'BA', 'SC', 'GO', 'PE', 'CE']
    
    customers_df = pd.DataFrame({
        'customer_id': customer_ids,
        'customer_unique_id': [f'unique_{i:05d}' for i in range(1, n_customers + 1)],
        'customer_zip_code_prefix': np.random.randint(1000, 99999, n_customers),
        'customer_city': ['City_' + str(i) for i in np.random.randint(1, 100, n_customers)],
        'customer_state': np.random.choice(states, n_customers, p=[0.3, 0.15, 0.12, 0.1, 0.08, 0.07, 0.06, 0.05, 0.04, 0.03])
    })
    
    # Create sample orders dataset
    n_orders = 10000
    order_ids = [f'order_{i:05d}' for i in range(1, n_orders + 1)]
    
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2023, 12, 31)
    
    orders_df = pd.DataFrame({
        'order_id': order_ids,
        'customer_id': np.random.choice(customer_ids, n_orders),
        'order_status': np.random.choice(['delivered', 'shipped', 'canceled', 'processing'], n_orders, p=[0.85, 0.08, 0.04, 0.03]),
        'order_purchase_timestamp': [start_date + timedelta(days=np.random.randint(0, (end_date - start_date).days)) for _ in range(n_orders)],
        'order_approved_at': [start_date + timedelta(days=np.random.randint(0, (end_date - start_date).days)) for _ in range(n_orders)],
        'order_delivered_carrier_date': [start_date + timedelta(days=np.random.randint(0, (end_date - start_date).days)) for _ in range(n_orders)],
        'order_delivered_customer_date': [start_date + timedelta(days=np.random.randint(0, (end_date - start_date).days)) for _ in range(n_orders)],
        'order_estimated_delivery_date': [start_date + timedelta(days=np.random.randint(0, (end_date - start_date).days)) for _ in range(n_orders)]
    })
    
    # Ensure logical date ordering
    for idx, row in orders_df.iterrows():
        purchase_date = row['order_purchase_timestamp']
        orders_df.at[idx, 'order_approved_at'] = purchase_date + timedelta(hours=np.random.randint(1, 48))
        orders_df.at[idx, 'order_delivered_carrier_date'] = purchase_date + timedelta(days=np.random.randint(1, 5))
        orders_df.at[idx, 'order_delivered_customer_date'] = purchase_date + timedelta(days=np.random.randint(3, 15))
        orders_df.at[idx, 'order_estimated_delivery_date'] = purchase_date + timedelta(days=np.random.randint(10, 20))
    
    # Create sample products dataset
    n_products = 3000
    product_ids = [f'product_{i:05d}' for i in range(1, n_products + 1)]
    categories = ['electronics', 'home_appliances', 'furniture', 'books', 'clothing', 
                  'sports', 'health_beauty', 'toys', 'automotive', 'food_drink']
    
    products_df = pd.DataFrame({
        'product_id': product_ids,
        'product_category_name': np.random.choice(categories, n_products),
        'product_name_lenght': np.random.randint(10, 100, n_products),
        'product_description_lenght': np.random.randint(50, 500, n_products),
        'product_photos_qty': np.random.randint(1, 6, n_products),
        'product_weight_g': np.random.randint(50, 5000, n_products),
        'product_length_cm': np.random.randint(10, 100, n_products),
        'product_height_cm': np.random.randint(5, 50, n_products),
        'product_width_cm': np.random.randint(10, 60, n_products)
    })
    
    # Create sample order_items dataset
    n_order_items = 15000
    
    order_items_df = pd.DataFrame({
        'order_id': np.random.choice(order_ids, n_order_items),
        'order_item_id': np.random.randint(1, 5, n_order_items),
        'product_id': np.random.choice(product_ids, n_order_items),
        'seller_id': [f'seller_{i:05d}' for i in np.random.randint(1, 500, n_order_items)],
        'shipping_limit_date': [start_date + timedelta(days=np.random.randint(0, (end_date - start_date).days)) for _ in range(n_order_items)],
        'price': np.random.uniform(10, 500, n_order_items).round(2),
        'freight_value': np.random.uniform(5, 50, n_order_items).round(2)
    })
    
    # Create sample order_payments dataset
    n_payments = 12000
    payment_types = ['credit_card', 'boleto', 'voucher', 'debit_card']
    
    order_payments_df = pd.DataFrame({
        'order_id': np.random.choice(order_ids, n_payments),
        'payment_sequential': np.random.randint(1, 3, n_payments),
        'payment_type': np.random.choice(payment_types, n_payments, p=[0.7, 0.15, 0.1, 0.05]),
        'payment_installments': np.random.randint(1, 12, n_payments),
        'payment_value': np.random.uniform(15, 600, n_payments).round(2)
    })
    
    # Create sample order_reviews dataset
    n_reviews = 8000
    
    order_reviews_df = pd.DataFrame({
        'review_id': [f'review_{i:05d}' for i in range(1, n_reviews + 1)],
        'order_id': np.random.choice(order_ids, n_reviews),
        'review_score': np.random.randint(1, 6, n_reviews),
        'review_comment_title': [''] * n_reviews,
        'review_comment_message': [''] * n_reviews,
        'review_creation_date': [start_date + timedelta(days=np.random.randint(0, (end_date - start_date).days)) for _ in range(n_reviews)],
        'review_answer_timestamp': [start_date + timedelta(days=np.random.randint(0, (end_date - start_date).days)) for _ in range(n_reviews)]
    })
    
    # Create sample sellers dataset
    n_sellers = 500
    
    sellers_df = pd.DataFrame({
        'seller_id': [f'seller_{i:05d}' for i in range(1, n_sellers + 1)],
        'seller_zip_code_prefix': np.random.randint(1000, 99999, n_sellers),
        'seller_city': ['Seller_City_' + str(i) for i in np.random.randint(1, 50, n_sellers)],
        'seller_state': np.random.choice(states, n_sellers, p=[0.3, 0.15, 0.12, 0.1, 0.08, 0.07, 0.06, 0.05, 0.04, 0.03])
    })
    
    # Create product category translation
    category_translation = pd.DataFrame({
        'product_category_name': categories,
        'product_category_name_english': ['Electronics', 'Home Appliances', 'Furniture', 'Books', 'Clothing', 
                                         'Sports', 'Health & Beauty', 'Toys', 'Automotive', 'Food & Drink']
    })
    
    # Save all datasets
    datasets = {
        'customers': customers_df,
        'orders': orders_df,
        'order_items': order_items_df,
        'products': products_df,
        'sellers': sellers_df,
        'order_payments': order_payments_df,
        'order_reviews': order_reviews_df,
        'product_category_translation': category_translation
    }
    
    for name, df in datasets.items():
        df.to_csv(f'data/{name}.csv', index=False)
        print(f'Created sample {name}.csv with {len(df)} rows')
    
    print("\nAll sample datasets created successfully!")
    print("You can now run the analysis pipeline with these sample files.")
    print("When you get the actual data, replace the files in the 'data' folder.")

if __name__ == '__main__':
    create_sample_datasets()