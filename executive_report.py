#Executive Report

import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

def generate_executive_summary():
    print('Generating Executive Summary Report...')
    
    # Load key data
    try:
        metrics_data = pd.read_csv('data/eda_summary.csv')
        category_performance = pd.read_csv('data/business_category_analysis.csv')
        state_performance = pd.read_csv('data/business_geographic_analysis.csv')
        customer_segments = pd.read_csv('data/customer_segments_rfm.csv')
    except Exception as e:
        print(f'Error loading data: {e}')
        return
    
    # Create executive summary
    report_content = []
    report_content.append("EXECUTIVE SUMMARY - BRAZILIAN E-COMMERCE ANALYSIS")
    report_content.append("=" * 60)
    report_content.append(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    report_content.append("")
    
    # Key Performance Indicators
    report_content.append("KEY PERFORMANCE INDICATORS")
    report_content.append("-" * 40)
    
    total_revenue = metrics_data[metrics_data['Metric'] == 'total_revenue']['Value'].values[0]
    total_customers = metrics_data[metrics_data['Metric'] == 'total_customers']['Value'].values[0]
    avg_order_value = metrics_data[metrics_data['Metric'] == 'average_order_value']['Value'].values[0]
    avg_review_score = metrics_data[metrics_data['Metric'] == 'average_review_score']['Value'].values[0]
    
    report_content.append(f"• Total Revenue: BRL {total_revenue:,.0f}")
    report_content.append(f"• Total Customers: {total_customers:,}")
    report_content.append(f"• Average Order Value: BRL {avg_order_value:.2f}")
    report_content.append(f"• Customer Satisfaction: {avg_review_score:.1f}/5.0")
    report_content.append("")
    
    # Top Performing Categories
    report_content.append("TOP PERFORMING PRODUCT CATEGORIES")
    report_content.append("-" * 40)
    
    top_categories = category_performance.head(5)
    for idx, row in top_categories.iterrows():
        report_content.append(f"• {row['product_category_name_english']}: BRL {row['total_revenue']:,.0f}")
    report_content.append("")
    
    # Customer Segmentation Overview
    report_content.append("CUSTOMER SEGMENTATION OVERVIEW")
    report_content.append("-" * 40)
    
    segment_counts = customer_segments['segment'].value_counts()
    for segment, count in segment_counts.items():
        percentage = (count / len(customer_segments)) * 100
        report_content.append(f"• {segment}: {count} customers ({percentage:.1f}%)")
    report_content.append("")
    
    # Geographic Performance
    report_content.append("TOP PERFORMING STATES")
    report_content.append("-" * 40)
    
    top_states = state_performance.head(5)
    for idx, row in top_states.iterrows():
        report_content.append(f"• {row['customer_state']}: BRL {row['total_revenue']:,.0f}")
    report_content.append("")
    
    # Strategic Recommendations
    report_content.append("KEY STRATEGIC RECOMMENDATIONS")
    report_content.append("-" * 40)
    
    recommendations = [
        "1. FOCUS ON HIGH-VALUE CATEGORIES: Invest in marketing and inventory for top-performing product categories",
        "2. IMPROVE CUSTOMER RETENTION: Implement loyalty programs targeting 'At Risk' customer segments", 
        "3. ENHANCE DELIVERY PERFORMANCE: Optimize logistics in high-revenue geographic regions",
        "4. PRODUCT QUALITY INITIATIVE: Address quality issues in categories with low customer reviews",
        "5. DATA-DRIVEN EXPANSION: Use geographic performance data to guide market expansion decisions"
    ]
    
    for rec in recommendations:
        report_content.append(rec)
    report_content.append("")
    
    # Opportunities & Risks
    report_content.append("KEY OPPORTUNITIES & RISKS")
    report_content.append("-" * 40)
    
    opportunities_risks = [
        "OPPORTUNITIES:",
        "• High growth potential in top-performing states",
        "• Significant revenue concentration in champion customer segment",
        "• Strong performance in specific product categories",
        "",
        "RISKS:",
        "• Dependency on limited number of top product categories",
        "• Geographic concentration of revenue",
        "• Customer retention challenges in certain segments"
    ]
    
    for item in opportunities_risks:
        report_content.append(item)
    
    # Save report to file
    with open('Executive_Summary_Report.txt', 'w') as f:
        for line in report_content:
            f.write(line + '\n')
    
    # Create one-pager visual
    create_executive_one_pager(metrics_data, top_categories, segment_counts)
    
    print("Executive summary report generated successfully!")
    print("Check 'Executive_Summary_Report.txt' for the detailed report")
    print("Check 'executive_one_pager.png' for the visual summary")

def create_executive_one_pager(metrics_data, top_categories, segment_counts):
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('E-COMMERCE BUSINESS INTELLIGENCE DASHBOARD\nExecutive Summary', 
                 fontsize=16, fontweight='bold', y=0.95)
    
    # Extract metrics
    metrics_dict = dict(zip(metrics_data['Metric'], metrics_data['Value']))
    
    # Plot 1: Key Metrics
    key_metrics = {
        'Total Revenue (BRL M)': metrics_dict['total_revenue'] / 1e6,
        'Avg Order Value': metrics_dict['average_order_value'],
        'Total Customers': metrics_dict['total_customers'] / 1000,
        'Avg Review Score': metrics_dict['average_review_score']
    }
    
    bars = ax1.bar(key_metrics.keys(), key_metrics.values(), color=['#2E86AB', '#A23B72', '#F18F01', '#C73E1D'])
    ax1.set_title('Key Business Metrics', fontweight='bold')
    ax1.tick_params(axis='x', rotation=45)
    
    # Add values on bars
    for bar, value in zip(bars, key_metrics.values()):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{value:.1f}', ha='center', va='bottom', fontweight='bold')
    
    # Plot 2: Top Categories
    categories = top_categories['product_category_name_english'].head(5)
    revenue = top_categories['total_revenue'].head(5) / 1000
    
    bars = ax2.barh(categories, revenue, color='#2E86AB')
    ax2.set_title('Top 5 Categories by Revenue (BRL K)', fontweight='bold')
    ax2.invert_yaxis()
    
    # Add values on bars
    for bar, value in zip(bars, revenue):
        width = bar.get_width()
        ax2.text(width + max(revenue)*0.01, bar.get_y() + bar.get_height()/2.,
                f'{value:.0f}K', ha='left', va='center', fontweight='bold')
    
    # Plot 3: Customer Segments
    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#3E92CC']
    wedges, texts, autotexts = ax3.pie(segment_counts.values, labels=segment_counts.index, 
                                      autopct='%1.1f%%', startangle=90, colors=colors)
    ax3.set_title('Customer Segmentation Distribution', fontweight='bold')
    
    # Plot 4: Strategic Focus Areas
    focus_areas = ['Revenue Growth', 'Customer Retention', 'Operational Excellence', 'Market Expansion']
    priority = [9, 8, 7, 6]  # Priority scores
    
    bars = ax4.barh(focus_areas, priority, color='#2E86AB')
    ax4.set_title('Strategic Priority Areas', fontweight='bold')
    ax4.set_xlim(0, 10)
    ax4.invert_yaxis()
    
    for bar, value in zip(bars, priority):
        width = bar.get_width()
        ax4.text(width - 0.5, bar.get_y() + bar.get_height()/2.,
                f'Priority: {value}/10', ha='left', va='center', 
                color='white', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('executive_one_pager.png', dpi=300, bbox_inches='tight')
    plt.close()

def main():
    generate_executive_summary()

if __name__ == '__main__':
    main()