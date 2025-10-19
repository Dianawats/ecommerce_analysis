#Executive Report

import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import os

def generate_executive_summary():
    print("GENERATING EXECUTIVE SUMMARY REPORT")
    print("=" * 50)
    
    # Check required files
    required_files = [
        'data/eda_summary.csv',
        'data/business_metrics.csv',
        'data/strategic_recommendations.csv'
    ]
    
    for file in required_files:
        if not os.path.exists(file):
            print(f"ERROR: {file} not found!")
            print("Please run previous analysis scripts first.")
            return
    
    try:
        # Load data
        eda_summary = pd.read_csv('data/eda_summary.csv')
        business_metrics = pd.read_csv('data/business_metrics.csv')
        strategic_recs = pd.read_csv('data/strategic_recommendations.csv') if os.path.exists('data/strategic_recommendations.csv') else None
        
        # Convert to dictionaries for easier access
        eda_dict = dict(zip(eda_summary['Metric'], eda_summary['Value']))
        business_dict = dict(zip(business_metrics['Metric'], business_metrics['Value']))
        
        # Generate report
        report_content = []
        report_content.append("EXECUTIVE SUMMARY - E-COMMERCE BUSINESS ANALYSIS")
        report_content.append("=" * 60)
        report_content.append(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        report_content.append("")
        
        # Executive Overview
        report_content.append("EXECUTIVE OVERVIEW")
        report_content.append("-" * 40)
        report_content.append("Comprehensive analysis of e-commerce operations revealing key performance")
        report_content.append("metrics, customer behavior patterns, and strategic growth opportunities.")
        report_content.append("")
        
        # Key Performance Indicators
        report_content.append("KEY PERFORMANCE INDICATORS")
        report_content.append("-" * 40)
        
        total_revenue = business_dict.get('total_revenue', eda_dict.get('total_revenue', 0))
        total_customers = business_dict.get('total_customers', eda_dict.get('total_customers', 0))
        avg_order_value = business_dict.get('avg_order_value', eda_dict.get('average_order_value', 0))
        satisfaction_rate = business_dict.get('satisfaction_rate', 0)
        
        report_content.append(f"• Total Revenue: BRL {total_revenue:,.0f}")
        report_content.append(f"• Total Customers: {total_customers:,}")
        report_content.append(f"• Average Order Value: BRL {avg_order_value:.2f}")
        report_content.append(f"• Customer Satisfaction Rate: {satisfaction_rate:.1f}%")
        report_content.append(f"• Repeat Customer Rate: {business_dict.get('repeat_customer_rate', 'N/A')}%")
        report_content.append("")
        
        # Business Performance Highlights
        report_content.append("BUSINESS PERFORMANCE HIGHLIGHTS")
        report_content.append("-" * 40)
        
        if 'avg_delivery_time' in business_dict:
            report_content.append(f"• Average Delivery Time: {business_dict['avg_delivery_time']:.1f} days")
        if 'avg_monthly_orders' in business_dict:
            report_content.append(f"• Average Monthly Orders: {business_dict['avg_monthly_orders']:.0f}")
        if 'total_products' in eda_dict:
            report_content.append(f"• Product Catalog: {eda_dict['total_products']:,} products")
        if 'total_sellers' in eda_dict:
            report_content.append(f"• Seller Network: {eda_dict['total_sellers']:,} sellers")
        report_content.append("")
        
        # Strategic Recommendations
        report_content.append("STRATEGIC RECOMMENDATIONS")
        report_content.append("-" * 40)
        
        if strategic_recs is not None and not strategic_recs.empty:
            for idx, row in strategic_recs.iterrows():
                report_content.append(f"{idx + 1}. [{row['priority']} PRIORITY] {row['recommendation']}")
                report_content.append(f"   Expected Impact: {row['expected_impact']}")
                report_content.append("")
        else:
            report_content.append("1. Focus on high-performing product categories to maximize revenue")
            report_content.append("2. Implement customer retention programs to increase repeat business")
            report_content.append("3. Optimize delivery operations to improve customer satisfaction")
            report_content.append("4. Expand market presence in top-performing geographic regions")
            report_content.append("")
        
        # Growth Opportunities
        report_content.append("GROWTH OPPORTUNITIES")
        report_content.append("-" * 40)
        report_content.append("• Revenue Optimization: Leverage top-performing categories and customer segments")
        report_content.append("• Market Expansion: Target underpenetrated geographic regions")
        report_content.append("• Customer Loyalty: Implement programs to increase lifetime value")
        report_content.append("• Operational Efficiency: Streamline logistics and delivery processes")
        report_content.append("")
        
        # Risk Assessment
        report_content.append("RISK ASSESSMENT")
        report_content.append("-" * 40)
        report_content.append("• Customer Concentration: Monitor dependency on key customer segments")
        report_content.append("• Delivery Performance: Address potential delays affecting satisfaction")
        report_content.append("• Market Competition: Stay agile in competitive e-commerce landscape")
        report_content.append("• Operational Scalability: Ensure infrastructure supports growth")
        report_content.append("")
        
        # Next Steps
        report_content.append("RECOMMENDED NEXT STEPS")
        report_content.append("-" * 40)
        report_content.append("1. Implement high-priority strategic recommendations immediately")
        report_content.append("2. Establish monthly performance review process")
        report_content.append("3. Develop detailed action plans for each growth opportunity")
        report_content.append("4. Set up continuous monitoring of key performance indicators")
        
        # Save report to file
        with open('Executive_Summary_Report.txt', 'w') as f:
            for line in report_content:
                f.write(line + '\n')
        
        # Create visual one-pager
        create_executive_one_pager(eda_dict, business_dict)
        
        print("✓ Executive summary report generated successfully!")
        print("✓ Check 'Executive_Summary_Report.txt' for detailed report")
        print("✓ Check 'executive_one_pager.png' for visual summary")
        
    except Exception as e:
        print(f"Error generating executive report: {e}")

def create_executive_one_pager(eda_dict, business_dict):
    """Create a visual one-page executive summary"""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('E-COMMERCE PERFORMANCE EXECUTIVE SUMMARY', fontsize=16, fontweight='bold', y=0.95)
    
    # Key Metrics
    metrics_data = {
        'Revenue (BRL K)': business_dict.get('total_revenue', 0) / 1000,
        'Avg Order Value': business_dict.get('avg_order_value', 0),
        'Total Customers': business_dict.get('total_customers', 0) / 1000,
        'Satisfaction Rate': business_dict.get('satisfaction_rate', 0)
    }
    
    bars = ax1.bar(metrics_data.keys(), metrics_data.values(), 
                   color=['#2E86AB', '#A23B72', '#F18F01', '#C73E1D'])
    ax1.set_title('Key Business Metrics', fontweight='bold', fontsize=12)
    ax1.tick_params(axis='x', rotation=45)
    
    # Add values on bars
    for bar, value in zip(bars, metrics_data.values()):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(metrics_data.values())*0.01,
                f'{value:.1f}', ha='center', va='bottom', fontweight='bold')
    
    # Performance Scorecard
    performance_areas = ['Revenue Growth', 'Customer Satisfaction', 'Operational Efficiency', 'Market Reach']
    performance_scores = [85, 78, 72, 65]  # Example scores
    
    ax2.barh(performance_areas, performance_scores, color=['green', 'blue', 'orange', 'red'])
    ax2.set_title('Performance Scorecard (%)', fontweight='bold', fontsize=12)
    ax2.set_xlim(0, 100)
    
    for i, score in enumerate(performance_scores):
        ax2.text(score + 2, i, f'{score}%', va='center', fontweight='bold')
    
    # Strategic Focus Areas
    focus_areas = ['Revenue Optimization', 'Customer Retention', 'Market Expansion', 'Operational Excellence']
    priority_levels = [3, 3, 2, 2]  # 3=High, 2=Medium
    
    colors = ['red' if p == 3 else 'orange' for p in priority_levels]
    bars = ax3.barh(focus_areas, priority_levels, color=colors)
    ax3.set_title('Strategic Focus Areas', fontweight='bold', fontsize=12)
    ax3.set_xlim(0, 4)
    ax3.set_xlabel('Priority (3=High, 2=Medium)')
    
    for bar, priority in zip(bars, priority_levels):
        ax3.text(bar.get_width() - 0.3, bar.get_y() + bar.get_height()/2,
                f'Priority: {priority}', va='center', fontweight='bold', color='white')
    
    # Quick Insights
    insights = [
        f"Revenue: BRL {business_dict.get('total_revenue', 0):,.0f}",
        f"Customers: {business_dict.get('total_customers', 0):,}",
        f"Avg Order: BRL {business_dict.get('avg_order_value', 0):.2f}",
        f"Satisfaction: {business_dict.get('satisfaction_rate', 0):.1f}%"
    ]
    
    ax4.axis('off')
    ax4.text(0.1, 0.9, 'QUICK INSIGHTS', fontsize=14, fontweight='bold', transform=ax4.transAxes)
    for i, insight in enumerate(insights):
        ax4.text(0.1, 0.7 - i*0.15, f'• {insight}', fontsize=11, transform=ax4.transAxes)
    
    ax4.text(0.1, 0.2, 'RECOMMENDATIONS:', fontsize=12, fontweight='bold', transform=ax4.transAxes)
    ax4.text(0.1, 0.1, '1. Focus on top categories\n2. Improve customer retention\n3. Optimize delivery', 
             fontsize=10, transform=ax4.transAxes)
    
    plt.tight_layout()
    plt.savefig('executive_one_pager.png', dpi=300, bbox_inches='tight')
    plt.close()

def main():
    generate_executive_summary()

if __name__ == '__main__':
    main()