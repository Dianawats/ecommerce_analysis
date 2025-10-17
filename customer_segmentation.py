import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import warnings
import os

warnings.filterwarnings('ignore')
plt.style.use('default')

def create_plots_directory():
    if not os.path.exists('plots'):
        os.makedirs('plots')

def check_required_files():
    if os.path.exists('cleaned_data/cleaned_master_data.csv'):
        return 'cleaned_data/cleaned_master_data.csv'
    elif os.path.exists('data/cleaned_master_data.csv'):
        return 'data/cleaned_master_data.csv'
    else:
        print("ERROR: cleaned_master_data.csv not found!")
        return None

def load_data_for_segmentation(file_path):
    print("Loading data...")
    try:
        df = pd.read_csv(file_path)
        print(f"Loaded data with {len(df)} rows")
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def create_rfm_features(df):
    print('Creating RFM features...')
    
    if 'order_purchase_timestamp' in df.columns:
        df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
        current_date = df['order_purchase_timestamp'].max()
        recency_days = df.groupby('customer_id')['order_purchase_timestamp'].max().apply(lambda x: (current_date - x).days)
    else:
        recency_days = df.groupby('customer_id').size().apply(lambda x: 100)
    
    frequency = df.groupby('customer_id')['order_id'].nunique()
    monetary = df.groupby('customer_id')['payment_value'].sum()
    
    rfm = pd.DataFrame({
        'recency': recency_days,
        'frequency': frequency,
        'monetary': monetary
    }).reset_index()
    
    print(f"Created RFM for {len(rfm)} customers")
    return rfm

def perform_rfm_analysis(rfm):
    print('Performing RFM analysis...')
    
    rfm['r_score'] = pd.qcut(rfm['recency'], 4, labels=[4, 3, 2, 1], duplicates='drop')
    rfm['f_score'] = pd.qcut(rfm['frequency'], 4, labels=[1, 2, 3, 4], duplicates='drop')
    rfm['m_score'] = pd.qcut(rfm['monetary'], 4, labels=[1, 2, 3, 4], duplicates='drop')
    
    rfm['r_score'] = rfm['r_score'].astype(int)
    rfm['f_score'] = rfm['f_score'].astype(int)
    rfm['m_score'] = rfm['m_score'].astype(int)
    
    rfm['rfm_score'] = rfm['r_score'] + rfm['f_score'] + rfm['m_score']
    
    def segment_customer(row):
        if row['rfm_score'] >= 10: return 'Champions'
        elif row['rfm_score'] >= 8: return 'Loyal Customers'
        elif row['rfm_score'] >= 6: return 'Potential Loyalists'
        elif row['rfm_score'] >= 4: return 'At Risk'
        else: return 'Need Attention'
    
    rfm['segment'] = rfm.apply(segment_customer, axis=1)
    return rfm

def main():
    print("CUSTOMER SEGMENTATION ANALYSIS")
    print("=" * 50)
    
    create_plots_directory()
    
    file_path = check_required_files()
    if file_path is None:
        return
    
    df = load_data_for_segmentation(file_path)
    if df is None:
        return
    
    rfm = create_rfm_features(df)
    rfm_segmented = perform_rfm_analysis(rfm)
    
    rfm_segmented.to_csv('data/customer_segments_rfm.csv', index=False)
    
    print("Customer segmentation completed!")
    print(f"Segments created: {rfm_segmented['segment'].value_counts().to_dict()}")

if __name__ == '__main__':
    main()