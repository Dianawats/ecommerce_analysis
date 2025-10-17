#Business Insights Generation

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

plt.style.use('default')

def load_all_data():
    master_df = pd.read_csv('data/cleaned_master_data.csv', parse_dates=[
        'order_purchase_timestamp', 'order_approved_at', 
        'order_delivered_carrier_date', 'order_delivered_customer_date',
        'order_estimated_delivery_date'
    ])
    
    rfm_segments = pd.read_csv('data/customer_segments_rfm.csv')
    cluster_profile = pd.read_csv('data/cluster_profiles.csv')
    
    return master_df, rfm_segments, cluster_profile

def calculate_key_metrics(df):
    print('Calculating key business metrics...')
    
    metrics = {}
    
    # Revenue metrics
    metrics['total_revenue'] = df['payment_value'].sum()
    metrics['avg_order_value'] = df['payment_value'].mean()
    metrics['total_orders'] = df['order_id'].nunique()
    metrics['total_customers'] = df['customer_id'].nunique()
    
    # Time-based metrics
    df['order_year_month'] = df['order_purchase_timestamp'].dt.to_period('M')
    monthly_orders = df.groupby('order_year_month')['order_id'].nunique()
    metrics['avg_monthly_orders'] = monthly_orders.mean()
    metrics['peak_month'] = monthly_orders.idxmax().strftime('%B %Y')
    
    # Customer behavior metrics
    orders_per_customer = df.groupby('customer_id')['order_id'].nunique()
    metrics['avg_orders_per_customer'] = orders_per_customer.mean()
    metrics['repeat_customer_rate'] = (orders_per_customer > 1).mean() * 100
    
    # Delivery performance
    metrics['avg_delivery_time'] = df['delivery_time_days'].median()
    metrics['on_time_delivery_rate'] = (df['delivery_delay_days'] <= 0).mean() * 100
    
    # Customer satisfaction
    metrics['avg_review_score'] = df['review_score'].mean()
    metrics['low_review_rate'] = (df['review_score'] <= 2).mean() * 100
    
    return metrics

def analyze_product_performance(df):
    print('Analyzing product performance...')
    
    # Top performing categories
    category_performance = df.groupby('product_category_name_english').agg({
        'order_id': 'count',
        'payment_value': 'sum',
        'review_score': 'mean',
        'delivery_time_days': 'median'
    }).round(2)
    
    category_performance.columns = ['order_count', 'total_revenue', 'avg_review', 'avg_delivery_time']
    category_performance = category_performance.sort_values('total_revenue', ascending=False)
    
    # Underperforming categories (high revenue but low reviews)
    high_revenue_categories = category_performance.head(15)
    underperforming = high_revenue_categories[high_revenue_categories['avg_review'] < 3.5]
    
    return category_performance, underperforming

def analyze_geographic_performance(df):
    print('Analyzing geographic performance...')
    
    state_performance = df.groupby('customer_state').agg({
        'order_id': 'count',
        'payment_value': 'sum',
        'review_score': 'mean'
    }).round(2)
    
    state_performance.columns = ['order_count', 'total_revenue', 'avg_review']
    state_performance = state_performance.sort_values('total_revenue', ascending=False)
    
    return state_performance

def analyze_operational_efficiency(df):
    print('Analyzing operational efficiency...')
    
    # Seller performance
    seller_performance = df.groupby('seller_id').agg({
        'order_id': 'count',
        'payment_value': 'sum',
        'review_score': 'mean',
        'delivery_time_days': 'median'
    }).round(2)
    
    seller_performance.columns = ['order_count', 'total_revenue', 'avg_review', 'avg_delivery_time']
    
    # Identify top and problematic sellers
    top_sellers = seller_performance.nlargest(10, 'total_revenue')
    problematic_sellers = seller_performance[
        (seller_performance['avg_review'] < 2.5) & 
        (seller_performance['order_count'] > 10)
    ]
    
    return seller_performance, top_sellers, problematic_sellers

def generate_strategic_recommendations(metrics, category_perf, state_perf, seller_analysis):
    print('Generating strategic recommendations...')
    
    recommendations = []
    
    # Revenue growth recommendations
    top_category = category_perf.index[0]
    recommendations.append({
        'category': 'Revenue Growth',
        'recommendation': f'Focus on expanding {top_category} category which generates highest revenue',
        'impact': 'High',
        'effort': 'Medium'
    })
    
    # Customer retention recommendations
    if metrics['repeat_customer_rate'] < 20:
        recommendations.append({
            'category': 'Customer Retention',
            'recommendation': 'Implement loyalty program to increase repeat customer rate',
            'impact': 'High',
            'effort': 'High'
        })
    
    # Operational efficiency recommendations
    if metrics['on_time_delivery_rate'] < 80:
        recommendations.append({
            'category': 'Operations',
            'recommendation': 'Improve logistics and delivery partnerships to increase on-time delivery',
            'impact': 'Medium',
            'effort': 'High'
        })
    
    # Product quality recommendations
    low_review_categories = category_perf[category_perf['avg_review'] < 3.0]
    if len(low_review_categories) > 0:
        problem_category = low_review_categories.index[0]
        recommendations.append({
            'category': 'Product Quality',
            'recommendation': f'Address quality issues in {problem_category} category with low reviews',
            'impact': 'Medium',
            'effort': 'Medium'
        })
    
    # Geographic expansion recommendations
    top_state = state_perf.index[0]
    recommendations.append({
        'category': 'Market Expansion',
        'recommendation': f'Strengthen market presence in {top_state} which shows highest revenue potential',
        'impact': 'High',
        'effort': 'Low'
    })
    
    return recommendations

def create_executive_dashboard(metrics, recommendations):
    print('Creating executive dashboard visuals...')
    
    # Create summary visualization
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Key metrics summary
    key_metrics_data = {
        'Metric': ['Total Revenue (BRL)', 'Avg Order Value (BRL)', 'Repeat Customer Rate (%)', 'On-Time Delivery Rate (%)'],
        'Value': [
            metrics['total_revenue'] / 1e6,  # In millions
            metrics['avg_order_value'],
            metrics['repeat_customer_rate'],
            metrics['on_time_delivery_rate']
        ]
    }
    
    bars = axes[0, 0].bar(key_metrics_data['Metric'], key_metrics_data['Value'], color=['blue', 'green', 'orange', 'red'])
    axes[0, 0].set_title('Key Business Metrics', fontweight='bold')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Add value labels on bars
    for bar, value in zip(bars, key_metrics_data['Value']):
        axes[0, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
                       f'{value:.1f}', ha='center', va='bottom')
    
    # Customer segmentation (placeholder)
    segments = ['Champions', 'Loyal', 'Potential', 'At Risk', 'Need Attention']
    segment_sizes = [25, 20, 30, 15, 10]  # Example data
    axes[0, 1].pie(segment_sizes, labels=segments, autopct='%1.1f%%', startangle=90)
    axes[0, 1].set_title('Customer Segmentation Distribution', fontweight='bold')
    
    # Revenue trend (simplified)
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    revenue_trend = [100, 120, 115, 130, 140, 150]  # Example data
    axes[1, 0].plot(months, revenue_trend, marker='o', linewidth=2)
    axes[1, 0].set_title('Monthly Revenue Trend (Example)', fontweight='bold')
    axes[1, 0].set_ylabel('Revenue (BRL thousands)')
    axes[1, 0].grid(True, alpha=0.3)
    
    # Recommendation impact vs effort
    categories = [rec['category'] for rec in recommendations]
    impact_scores = {'High': 3, 'Medium': 2, 'Low': 1}
    effort_scores = {'High': 3, 'Medium': 2, 'Low': 1}
    
    impacts = [impact_scores[rec['impact']] for rec in recommendations]
    efforts = [effort_scores[rec['effort']] for rec in recommendations]
    
    scatter = axes[1, 1].scatter(efforts, impacts, s=100, alpha=0.6)
    axes[1, 1].set_xlabel('Implementation Effort')
    axes[1, 1].set_ylabel('Business Impact')
    axes[1, 1].set_title('Recommendations: Impact vs Effort', fontweight='bold')
    axes[1, 1].set_xticks([1, 2, 3])
    axes[1, 1].set_yticks([1, 2, 3])
    axes[1, 1].grid(True, alpha=0.3)
    
    # Add labels for each point
    for i, category in enumerate(categories):
        axes[1, 1].annotate(category, (efforts[i], impacts[i]), 
                           xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    plt.tight_layout()
    plt.savefig('plots/executive_dashboard.png', dpi=300, bbox_inches='tight')
    plt.close()

def main():
    print('Generating Business Insights...')
    
    # Load data
    master_df, rfm_segments, cluster_profile = load_all_data()
    
    # Calculate key metrics
    metrics = calculate_key_metrics(master_df)
    
    # Analyze different aspects of business
    category_performance, underperforming_categories = analyze_product_performance(master_df)
    state_performance = analyze_geographic_performance(master_df)
    seller_performance, top_sellers, problematic_sellers = analyze_operational_efficiency(master_df)
    
    # Generate recommendations
    recommendations = generate_strategic_recommendations(
        metrics, category_performance, state_performance, seller_performance
    )
    
    # Create executive dashboard
    create_executive_dashboard(metrics, recommendations)
    
    # Save insights to files
    insights_data = {
        'key_metrics': metrics,
        'recommendations': recommendations,
        'top_categories': category_performance.head(10).to_dict(),
        'top_states': state_performance.head(10).to_dict()
    }
    
    # Save detailed analysis
    category_performance.to_csv('data/business_category_analysis.csv')
    state_performance.to_csv('data/business_geographic_analysis.csv')
    top_sellers.to_csv('data/top_sellers_analysis.csv')
    
    # Print summary
    print('\n=== BUSINESS INSIGHTS SUMMARY ===')
    print(f'Total Revenue: BRL {metrics["total_revenue"]:,.0f}')
    print(f'Average Order Value: BRL {metrics["avg_order_value"]:.2f}')
    print(f'Repeat Customer Rate: {metrics["repeat_customer_rate"]:.1f}%')
    print(f'On-time Delivery Rate: {metrics["on_time_delivery_rate"]:.1f}%')
    print(f'Average Review Score: {metrics["avg_review_score"]:.1f}/5.0')
    
    print('\n=== STRATEGIC RECOMMENDATIONS ===')
    for i, rec in enumerate(recommendations, 1):
        print(f'{i}. [{rec["category"]}] {rec["recommend"]} (Impact: {rec["impact"]}, Effort: {rec["effort"]})')
    
    print('\nBusiness insights generation completed!')

if __name__ == '__main__':
    main()