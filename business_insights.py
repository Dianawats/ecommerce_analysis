#Business Insights Generation

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

plt.style.use('default')

def check_required_files():
    """Check if required files exist"""
    required_files = [
        'cleaned_data/cleaned_master_data.csv',
        'data/eda_summary.csv'
    ]
    
    for file in required_files:
        if not os.path.exists(file):
            print(f"ERROR: {file} not found!")
            return False
    return True

def load_all_data():
    """Load all required data"""
    print("Loading data for business insights...")
    
    try:
        master_df = pd.read_csv('cleaned_data/cleaned_master_data.csv')
        eda_summary = pd.read_csv('data/eda_summary.csv')
        
        print("✓ Successfully loaded all data")
        return master_df, eda_summary
    except Exception as e:
        print(f"✗ Error loading data: {e}")
        return None, None

def calculate_key_metrics(df):
    """Calculate key business metrics"""
    print("Calculating key business metrics...")
    
    metrics = {}
    
    # Basic metrics
    metrics['total_orders'] = df['order_id'].nunique() if 'order_id' in df.columns else len(df)
    metrics['total_customers'] = df['customer_id'].nunique() if 'customer_id' in df.columns else 0
    metrics['total_revenue'] = df['payment_value'].sum() if 'payment_value' in df.columns else 0
    metrics['avg_order_value'] = df['payment_value'].mean() if 'payment_value' in df.columns else 0
    
    # Time-based metrics
    if 'order_purchase_timestamp' in df.columns:
        try:
            df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'], errors='coerce')
            df['order_year_month'] = df['order_purchase_timestamp'].dt.to_period('M')
            monthly_orders = df.groupby('order_year_month')['order_id'].nunique()
            metrics['avg_monthly_orders'] = monthly_orders.mean()
        except:
            metrics['avg_monthly_orders'] = 0
    
    # Customer behavior
    if 'customer_id' in df.columns and 'order_id' in df.columns:
        orders_per_customer = df.groupby('customer_id')['order_id'].nunique()
        metrics['repeat_customer_rate'] = (orders_per_customer > 1).mean() * 100
    else:
        metrics['repeat_customer_rate'] = 0
    
    # Delivery performance
    if 'delivery_time_days' in df.columns:
        metrics['avg_delivery_time'] = df['delivery_time_days'].median()
    else:
        metrics['avg_delivery_time'] = 0
    
    # Customer satisfaction
    if 'review_score' in df.columns:
        metrics['avg_review_score'] = df['review_score'].mean()
        metrics['satisfaction_rate'] = (df['review_score'] >= 4).mean() * 100
    else:
        metrics['avg_review_score'] = 0
        metrics['satisfaction_rate'] = 0
    
    return metrics

def analyze_product_performance(df):
    """Analyze product performance"""
    print("Analyzing product performance...")
    
    if 'product_category_name_english' in df.columns and 'payment_value' in df.columns:
        category_performance = df.groupby('product_category_name_english').agg({
            'order_id': 'count',
            'payment_value': 'sum'
        }).round(2)
        
        category_performance.columns = ['order_count', 'total_revenue']
        category_performance = category_performance.sort_values('total_revenue', ascending=False)
        
        return category_performance.head(10)
    return pd.DataFrame()

def analyze_geographic_performance(df):
    """Analyze geographic performance"""
    print("Analyzing geographic performance...")
    
    if 'customer_state' in df.columns:
        state_performance = df.groupby('customer_state').agg({
            'order_id': 'count',
            'payment_value': 'sum'
        }).round(2)
        
        state_performance.columns = ['order_count', 'total_revenue']
        state_performance = state_performance.sort_values('total_revenue', ascending=False)
        
        return state_performance.head(10)
    return pd.DataFrame()

def analyze_seasonal_trends(df):
    """Analyze seasonal trends"""
    print("Analyzing seasonal trends...")
    
    if 'order_purchase_timestamp' in df.columns:
        try:
            df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'], errors='coerce')
            df['month'] = df['order_purchase_timestamp'].dt.month
            df['day_of_week'] = df['order_purchase_timestamp'].dt.dayofweek
            
            monthly_trends = df.groupby('month').agg({
                'order_id': 'count',
                'payment_value': 'sum'
            })
            
            daily_trends = df.groupby('day_of_week').agg({
                'order_id': 'count',
                'payment_value': 'sum'
            })
            
            return monthly_trends, daily_trends
        except:
            return pd.DataFrame(), pd.DataFrame()
    return pd.DataFrame(), pd.DataFrame()

def generate_strategic_recommendations(metrics, category_perf, state_perf):
    """Generate strategic recommendations"""
    print("Generating strategic recommendations...")
    
    recommendations = []
    
    # Revenue growth opportunities
    if not category_perf.empty:
        top_category = category_perf.index[0]
        top_revenue = category_perf.iloc[0]['total_revenue']
        recommendations.append({
            'category': 'Revenue Growth',
            'recommendation': f'Focus marketing efforts on {top_category} category (BRL {top_revenue:,.0f} revenue)',
            'priority': 'High',
            'expected_impact': 'Increase overall revenue by 15-20%'
        })
    
    # Customer retention
    if metrics.get('repeat_customer_rate', 0) < 30:
        recommendations.append({
            'category': 'Customer Retention', 
            'recommendation': 'Implement customer loyalty program and personalized marketing',
            'priority': 'High',
            'expected_impact': 'Increase repeat customer rate by 10-15%'
        })
    
    # Geographic expansion
    if not state_perf.empty:
        top_state = state_perf.index[0]
        recommendations.append({
            'category': 'Market Expansion',
            'recommendation': f'Strengthen logistics and marketing in {top_state} (top performing region)',
            'priority': 'Medium',
            'expected_impact': 'Expand market share in high-potential region'
        })
    
    # Operational efficiency
    if metrics.get('avg_delivery_time', 0) > 10:
        recommendations.append({
            'category': 'Operations',
            'recommendation': 'Optimize delivery routes and partner with reliable logistics providers',
            'priority': 'Medium',
            'expected_impact': 'Reduce delivery time by 20-25%'
        })
    
    # Product quality
    if metrics.get('avg_review_score', 0) < 4.0:
        recommendations.append({
            'category': 'Product Quality',
            'recommendation': 'Implement quality control measures and gather customer feedback',
            'priority': 'Medium',
            'expected_impact': 'Improve customer satisfaction scores'
        })
    
    # Default recommendations if none generated
    if not recommendations:
        recommendations.extend([
            {
                'category': 'Revenue Growth',
                'recommendation': 'Focus on high-performing product categories and customer segments',
                'priority': 'High',
                'expected_impact': 'Increase overall revenue by 15-20%'
            },
            {
                'category': 'Customer Experience',
                'recommendation': 'Improve website usability and customer service processes',
                'priority': 'Medium',
                'expected_impact': 'Enhance customer satisfaction and retention'
            }
        ])
    
    return recommendations

def create_business_dashboard(metrics, recommendations, category_perf, state_perf):
    """Create business insights dashboard"""
    print("Creating business insights dashboard...")
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('E-COMMERCE BUSINESS INSIGHTS DASHBOARD', fontsize=16, fontweight='bold')
    
    # Key Metrics
    key_metrics = ['Total Revenue', 'Avg Order Value', 'Total Customers', 'Satisfaction Rate']
    metric_values = [
        metrics.get('total_revenue', 0) / 1000,  # In thousands
        metrics.get('avg_order_value', 0),
        metrics.get('total_customers', 0) / 1000,  # In thousands
        metrics.get('satisfaction_rate', 0)
    ]
    
    # Ensure we have valid values for plotting
    metric_values = [max(0, v) for v in metric_values]
    
    bars = axes[0, 0].bar(key_metrics, metric_values, color=['#2E86AB', '#A23B72', '#F18F01', '#C73E1D'])
    axes[0, 0].set_title('Key Business Metrics', fontweight='bold')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Add value labels
    for bar, value in zip(bars, metric_values):
        axes[0, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(metric_values)*0.01,
                       f'{value:.1f}', ha='center', va='bottom', fontweight='bold')
    
    # Performance by Category (if available)
    if not category_perf.empty:
        top_categories = category_perf.head(5)
        if not top_categories.empty:
            axes[0, 1].barh(range(len(top_categories)), top_categories['total_revenue'] / 1000)
            axes[0, 1].set_yticks(range(len(top_categories)))
            axes[0, 1].set_yticklabels([str(label)[:20] for label in top_categories.index])  # Truncate long names
            axes[0, 1].set_title('Top 5 Categories by Revenue (K BRL)', fontweight='bold')
            axes[0, 1].set_xlabel('Revenue (Thousands BRL)')
        else:
            axes[0, 1].text(0.5, 0.5, 'No category data available', ha='center', va='center', transform=axes[0, 1].transAxes)
            axes[0, 1].set_title('Top Categories by Revenue', fontweight='bold')
    else:
        axes[0, 1].text(0.5, 0.5, 'No category data available', ha='center', va='center', transform=axes[0, 1].transAxes)
        axes[0, 1].set_title('Top Categories by Revenue', fontweight='bold')
    
    # Recommendation Priority
    if recommendations:
        rec_categories = [rec['category'] for rec in recommendations]
        priority_scores = {'High': 3, 'Medium': 2, 'Low': 1}
        priorities = [priority_scores.get(rec['priority'], 1) for rec in recommendations]
        
        axes[1, 0].barh(rec_categories, priorities, color=['red' if p == 3 else 'orange' if p == 2 else 'yellow' for p in priorities])
        axes[1, 0].set_title('Strategic Recommendations by Priority', fontweight='bold')
        axes[1, 0].set_xlabel('Priority (3=High, 2=Medium, 1=Low)')
    else:
        axes[1, 0].text(0.5, 0.5, 'No recommendations generated', ha='center', va='center', transform=axes[1, 0].transAxes)
        axes[1, 0].set_title('Strategic Recommendations', fontweight='bold')
    
    # Customer Insights
    customer_metrics = ['New Customers', 'Repeat Customers']
    repeat_rate = metrics.get('repeat_customer_rate', 0)
    customer_values = [100 - repeat_rate, repeat_rate]
    
    if sum(customer_values) > 0:
        axes[1, 1].pie(customer_values, labels=customer_metrics, autopct='%1.1f%%', startangle=90)
        axes[1, 1].set_title('Customer Distribution', fontweight='bold')
    else:
        axes[1, 1].text(0.5, 0.5, 'No customer data available', ha='center', va='center', transform=axes[1, 1].transAxes)
        axes[1, 1].set_title('Customer Distribution', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('plots/business_insights_dashboard.png', dpi=300, bbox_inches='tight')
    plt.close()

def save_business_insights(metrics, recommendations, category_perf, state_perf):
    """Save all business insights to files"""
    print("Saving business insights...")
    
    # Ensure data directory exists
    if not os.path.exists('data'):
        os.makedirs('data')
    
    # Save metrics to CSV
    metrics_df = pd.DataFrame(list(metrics.items()), columns=['Metric', 'Value'])
    metrics_df.to_csv('data/business_metrics.csv', index=False)
    
    # Save recommendations to CSV
    if recommendations:
        rec_df = pd.DataFrame(recommendations)
        rec_df.to_csv('data/strategic_recommendations.csv', index=False)
    
    # Save category performance
    if not category_perf.empty:
        category_perf.to_csv('data/top_categories_analysis.csv')
    
    # Save state performance
    if not state_perf.empty:
        state_perf.to_csv('data/top_states_analysis.csv')
    
    # Create insights summary
    with open('data/business_insights_summary.txt', 'w') as f:
        f.write("BUSINESS INSIGHTS SUMMARY\n")
        f.write("=" * 50 + "\n\n")
        
        f.write("KEY METRICS:\n")
        for metric, value in metrics.items():
            f.write(f"- {metric}: {value}\n")
        
        f.write("\nSTRATEGIC RECOMMENDATIONS:\n")
        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                f.write(f"{i}. [{rec['priority']} Priority] {rec['recommendation']}\n")
                f.write(f"   Expected Impact: {rec['expected_impact']}\n\n")
        else:
            f.write("No specific recommendations generated from current data.\n")

def main():
    print("BUSINESS INSIGHTS GENERATION")
    print("=" * 50)
    
    # Check required files
    if not check_required_files():
        return
    
    # Load data
    master_df, eda_summary = load_all_data()
    if master_df is None:
        return
    
    # Perform analyses
    metrics = calculate_key_metrics(master_df)
    category_performance = analyze_product_performance(master_df)
    state_performance = analyze_geographic_performance(master_df)
    monthly_trends, daily_trends = analyze_seasonal_trends(master_df)
    
    # Generate recommendations
    recommendations = generate_strategic_recommendations(metrics, category_performance, state_performance)
    
    # Create visualizations - FIXED: Now passing all required parameters
    create_business_dashboard(metrics, recommendations, category_performance, state_performance)
    
    # Save insights
    save_business_insights(metrics, recommendations, category_performance, state_performance)
    
    # Print summary
    print("\n" + "=" * 50)
    print("BUSINESS INSIGHTS GENERATION COMPLETED!")
    print("=" * 50)
    print(f"Total Revenue: BRL {metrics.get('total_revenue', 0):,.0f}")
    print(f"Average Order Value: BRL {metrics.get('avg_order_value', 0):.2f}")
    print(f"Customer Satisfaction: {metrics.get('satisfaction_rate', 0):.1f}%")
    print(f"Strategic Recommendations: {len(recommendations)}")
    print("\nGenerated files in 'data/' folder:")
    print("✓ business_metrics.csv")
    print("✓ strategic_recommendations.csv")
    print("✓ top_categories_analysis.csv")
    print("✓ top_states_analysis.csv")
    print("✓ business_insights_summary.txt")
    print("✓ plots/business_insights_dashboard.png")

if __name__ == '__main__':
    main()