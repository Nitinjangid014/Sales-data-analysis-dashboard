import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from pathlib import Path

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('husl')
CHARTS = Path('/home/claude/sales-dashboard-project/charts')
OUTPUT = Path('/home/claude/sales-dashboard-project/output')

# ── 1. LOAD RAW DATA ──────────────────────────────────────────
print("=" * 60)
print("STEP 1: Loading raw data")
print("=" * 60)
df_raw = pd.read_csv('/home/claude/sales-dashboard-project/raw_sales_data.csv')
print(f"Raw records: {len(df_raw):,}")
print(f"Columns: {list(df_raw.columns)}")
print(f"\nData quality issues found:")
print(f"  - Null values: {df_raw.isnull().sum().sum()}")
print(f"  - Negative quantities: {(df_raw['Quantity'] < 0).sum()}")
print(f"  - Duplicate orders: {df_raw.duplicated(subset='Order_ID').sum()}")
print(f"  - Whitespace in Region: {df_raw['Region'].str.contains(r'^\s+|\s+$', na=False).sum()}")

# ── 2. DATA CLEANING ──────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 2: Cleaning data")
print("=" * 60)

df = df_raw.copy()

# Strip whitespace from string columns
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].str.strip()

# Remove duplicates
before = len(df)
df = df.drop_duplicates(subset='Order_ID', keep='first')
print(f"  Removed {before - len(df)} duplicate orders")

# Fix negative quantities
neg_mask = df['Quantity'] < 0
df.loc[neg_mask, 'Quantity'] = df.loc[neg_mask, 'Quantity'].abs()
print(f"  Fixed {neg_mask.sum()} negative quantities")

# Handle missing prices - fill with category median
null_price = df['Unit_Price'].isnull()
for cat in df['Category'].unique():
    cat_mask = (df['Category'] == cat) & null_price
    median_price = df.loc[df['Category'] == cat, 'Unit_Price'].median()
    df.loc[cat_mask, 'Unit_Price'] = median_price
print(f"  Filled {null_price.sum()} missing prices with category medians")

# Recalculate Revenue/Cost/Profit for cleaned rows
recalc_mask = neg_mask | null_price
df.loc[recalc_mask, 'Revenue'] = (
    df.loc[recalc_mask, 'Unit_Price'] * df.loc[recalc_mask, 'Quantity']
    - df.loc[recalc_mask, 'Discount_Amount']
)

# Parse dates
df['Order_Date'] = pd.to_datetime(df['Order_Date'])
df['Year'] = df['Order_Date'].dt.year
df['Month'] = df['Order_Date'].dt.month
df['Month_Name'] = df['Order_Date'].dt.strftime('%b')
df['Quarter'] = 'Q' + df['Order_Date'].dt.quarter.astype(str)
df['Day_of_Week'] = df['Order_Date'].dt.day_name()
df['Year_Month'] = df['Order_Date'].dt.to_period('M')

print(f"\nCleaned dataset: {len(df):,} records")
print(f"Date range: {df['Order_Date'].min().date()} to {df['Order_Date'].max().date()}")

# ── 3. EXPLORATORY DATA ANALYSIS ──────────────────────────────
print("\n" + "=" * 60)
print("STEP 3: Exploratory Data Analysis")
print("=" * 60)

total_revenue = df['Revenue'].sum()
total_profit = df['Profit'].sum()
total_orders = df['Order_ID'].nunique()
avg_order_value = df['Revenue'].mean()
return_rate = (df['Order_Status'] == 'Returned').mean() * 100
profit_margin = (total_profit / total_revenue) * 100

print(f"\n── KEY METRICS ──")
print(f"  Total Revenue:       ${total_revenue:,.2f}")
print(f"  Total Profit:        ${total_profit:,.2f}")
print(f"  Profit Margin:       {profit_margin:.1f}%")
print(f"  Total Orders:        {total_orders:,}")
print(f"  Avg Order Value:     ${avg_order_value:,.2f}")
print(f"  Return Rate:         {return_rate:.1f}%")

# Revenue by Category
print(f"\n── REVENUE BY CATEGORY ──")
cat_rev = df.groupby('Category').agg(
    Revenue=('Revenue', 'sum'),
    Profit=('Profit', 'sum'),
    Orders=('Order_ID', 'count'),
    Avg_Price=('Unit_Price', 'mean')
).sort_values('Revenue', ascending=False)
cat_rev['Revenue_Pct'] = (cat_rev['Revenue'] / total_revenue * 100).round(1)
cat_rev['Margin'] = (cat_rev['Profit'] / cat_rev['Revenue'] * 100).round(1)
print(cat_rev.to_string())

# Revenue by Region
print(f"\n── REVENUE BY REGION ──")
reg_rev = df.groupby('Region').agg(
    Revenue=('Revenue', 'sum'),
    Profit=('Profit', 'sum'),
    Orders=('Order_ID', 'count')
).sort_values('Revenue', ascending=False)
reg_rev['Revenue_Pct'] = (reg_rev['Revenue'] / total_revenue * 100).round(1)
print(reg_rev.to_string())

# Monthly Trends
print(f"\n── MONTHLY REVENUE TREND ──")
monthly = df.groupby('Year_Month').agg(
    Revenue=('Revenue', 'sum'),
    Orders=('Order_ID', 'count')
).reset_index()
monthly['Year_Month'] = monthly['Year_Month'].astype(str)
print(monthly.tail(12).to_string(index=False))

# Top Products
print(f"\n── TOP 10 PRODUCTS BY REVENUE ──")
top_products = df.groupby(['Category', 'Product']).agg(
    Revenue=('Revenue', 'sum'),
    Units_Sold=('Quantity', 'sum')
).sort_values('Revenue', ascending=False).head(10)
print(top_products.to_string())

# Channel Performance
print(f"\n── CHANNEL PERFORMANCE ──")
channel_perf = df.groupby('Channel').agg(
    Revenue=('Revenue', 'sum'),
    Profit=('Profit', 'sum'),
    Avg_Order=('Revenue', 'mean'),
    Orders=('Order_ID', 'count')
).sort_values('Revenue', ascending=False)
channel_perf['Margin'] = (channel_perf['Profit'] / channel_perf['Revenue'] * 100).round(1)
print(channel_perf.to_string())

# YoY Growth
print(f"\n── YEAR-OVER-YEAR COMPARISON ──")
yoy = df.groupby('Year').agg(Revenue=('Revenue', 'sum'), Orders=('Order_ID', 'count'))
if len(yoy) > 1:
    growth = ((yoy.loc[2024, 'Revenue'] - yoy.loc[2023, 'Revenue']) / yoy.loc[2023, 'Revenue'] * 100)
    print(f"  2023 Revenue: ${yoy.loc[2023, 'Revenue']:,.2f}")
    print(f"  2024 Revenue: ${yoy.loc[2024, 'Revenue']:,.2f}")
    print(f"  YoY Growth:   {growth:.1f}%")

# ── 4. VISUALIZATIONS ─────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 4: Creating visualizations")
print("=" * 60)

fig_size = (12, 6)
title_size = 14
colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#3B1F2B']

# Chart 1: Monthly Revenue Trend
fig, ax = plt.subplots(figsize=fig_size)
monthly_plot = df.groupby(df['Order_Date'].dt.to_period('M'))['Revenue'].sum().reset_index()
monthly_plot['Order_Date'] = monthly_plot['Order_Date'].astype(str)
ax.fill_between(range(len(monthly_plot)), monthly_plot['Revenue'], alpha=0.3, color=colors[0])
ax.plot(range(len(monthly_plot)), monthly_plot['Revenue'], color=colors[0], linewidth=2.5, marker='o', markersize=4)
ax.set_xticks(range(0, len(monthly_plot), 3))
ax.set_xticklabels(monthly_plot['Order_Date'].iloc[::3], rotation=45, ha='right')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1e6:.1f}M'))
ax.set_title('Monthly Revenue Trend (2023-2024)', fontsize=title_size, fontweight='bold')
ax.set_xlabel('Month')
ax.set_ylabel('Revenue')
plt.tight_layout()
plt.savefig(CHARTS / '01_monthly_revenue_trend.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 01_monthly_revenue_trend.png")

# Chart 2: Revenue by Category (horizontal bar)
fig, ax = plt.subplots(figsize=(10, 6))
cat_data = df.groupby('Category')['Revenue'].sum().sort_values()
bars = ax.barh(cat_data.index, cat_data.values, color=colors[:len(cat_data)], height=0.6)
for bar, val in zip(bars, cat_data.values):
    ax.text(val + total_revenue * 0.005, bar.get_y() + bar.get_height()/2,
            f'${val/1e6:.1f}M ({val/total_revenue*100:.1f}%)', va='center', fontsize=10)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1e6:.0f}M'))
ax.set_title('Revenue by Product Category', fontsize=title_size, fontweight='bold')
plt.tight_layout()
plt.savefig(CHARTS / '02_revenue_by_category.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 02_revenue_by_category.png")

# Chart 3: Revenue by Region (pie)
fig, ax = plt.subplots(figsize=(8, 8))
reg_data = df.groupby('Region')['Revenue'].sum()
wedges, texts, autotexts = ax.pie(
    reg_data, labels=reg_data.index, autopct='%1.1f%%',
    colors=colors[:len(reg_data)], startangle=90,
    textprops={'fontsize': 12}, pctdistance=0.8
)
for t in autotexts:
    t.set_fontweight('bold')
ax.set_title('Revenue Distribution by Region', fontsize=title_size, fontweight='bold')
plt.tight_layout()
plt.savefig(CHARTS / '03_revenue_by_region.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 03_revenue_by_region.png")

# Chart 4: Category x Region Heatmap
fig, ax = plt.subplots(figsize=(10, 6))
pivot = df.pivot_table(values='Revenue', index='Category', columns='Region', aggfunc='sum')
sns.heatmap(pivot / 1e6, annot=True, fmt='.1f', cmap='YlOrRd', ax=ax,
            cbar_kws={'label': 'Revenue ($M)'}, linewidths=0.5)
ax.set_title('Revenue Heatmap: Category x Region ($M)', fontsize=title_size, fontweight='bold')
plt.tight_layout()
plt.savefig(CHARTS / '04_category_region_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 04_category_region_heatmap.png")

# Chart 5: Quarterly Revenue Comparison (grouped bar)
fig, ax = plt.subplots(figsize=(10, 6))
q_data = df.groupby(['Year', 'Quarter'])['Revenue'].sum().reset_index()
q_pivot = q_data.pivot(index='Quarter', columns='Year', values='Revenue')
q_pivot.plot(kind='bar', ax=ax, color=[colors[0], colors[1]], width=0.7)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1e6:.1f}M'))
ax.set_title('Quarterly Revenue: 2023 vs 2024', fontsize=title_size, fontweight='bold')
ax.set_xlabel('Quarter')
ax.set_ylabel('Revenue')
ax.legend(title='Year')
ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
plt.tight_layout()
plt.savefig(CHARTS / '05_quarterly_comparison.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 05_quarterly_comparison.png")

# Chart 6: Channel Performance
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
ch_data = df.groupby('Channel').agg(Revenue=('Revenue', 'sum'), Profit=('Profit', 'sum'))

axes[0].bar(ch_data.index, ch_data['Revenue'] / 1e6, color=colors[:3])
axes[0].set_title('Revenue by Channel', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Revenue ($M)')

axes[1].bar(ch_data.index, ch_data['Profit'] / 1e6, color=colors[:3])
axes[1].set_title('Profit by Channel', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Profit ($M)')

fig.suptitle('Sales Channel Performance', fontsize=title_size, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(CHARTS / '06_channel_performance.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 06_channel_performance.png")

# Chart 7: Day of Week Distribution
fig, ax = plt.subplots(figsize=(10, 5))
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
day_rev = df.groupby('Day_of_Week')['Revenue'].sum().reindex(day_order)
bars = ax.bar(day_rev.index, day_rev.values / 1e6, color=colors[0], width=0.6)
ax.set_title('Revenue by Day of Week', fontsize=title_size, fontweight='bold')
ax.set_ylabel('Revenue ($M)')
ax.set_xticklabels([d[:3] for d in day_order])
plt.tight_layout()
plt.savefig(CHARTS / '07_day_of_week.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 07_day_of_week.png")

# Chart 8: Top 10 Products
fig, ax = plt.subplots(figsize=(12, 6))
top10 = df.groupby('Product')['Revenue'].sum().sort_values(ascending=True).tail(10)
ax.barh(top10.index, top10.values / 1e6, color=colors[0], height=0.6)
for i, (val, name) in enumerate(zip(top10.values, top10.index)):
    ax.text(val/1e6 + 0.02, i, f'${val/1e6:.2f}M', va='center', fontsize=9)
ax.set_title('Top 10 Products by Revenue', fontsize=title_size, fontweight='bold')
ax.set_xlabel('Revenue ($M)')
plt.tight_layout()
plt.savefig(CHARTS / '08_top_products.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 08_top_products.png")

# Chart 9: Customer Segment Analysis
fig, ax = plt.subplots(figsize=(10, 6))
seg_data = df.groupby('Customer_Segment').agg(
    Revenue=('Revenue', 'sum'),
    AOV=('Revenue', 'mean'),
    Orders=('Order_ID', 'count')
)
x = range(len(seg_data))
width = 0.35
ax.bar([i - width/2 for i in x], seg_data['Revenue'] / 1e6, width, label='Revenue ($M)', color=colors[0])
ax2 = ax.twinx()
ax2.plot(list(x), seg_data['AOV'], color=colors[1], marker='D', linewidth=2, markersize=8, label='Avg Order Value')
ax.set_xticks(list(x))
ax.set_xticklabels(seg_data.index)
ax.set_ylabel('Revenue ($M)')
ax2.set_ylabel('Avg Order Value ($)')
ax.legend(loc='upper left')
ax2.legend(loc='upper right')
ax.set_title('Customer Segment: Revenue vs Avg Order Value', fontsize=title_size, fontweight='bold')
plt.tight_layout()
plt.savefig(CHARTS / '09_customer_segments.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 09_customer_segments.png")

# Chart 10: Payment Method Distribution
fig, ax = plt.subplots(figsize=(8, 8))
pay_data = df.groupby('Payment_Method')['Revenue'].sum()
ax.pie(pay_data, labels=pay_data.index, autopct='%1.1f%%',
       colors=sns.color_palette('husl', len(pay_data)), startangle=90)
ax.set_title('Revenue by Payment Method', fontsize=title_size, fontweight='bold')
plt.tight_layout()
plt.savefig(CHARTS / '10_payment_methods.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: 10_payment_methods.png")

# ── 5. SAVE CLEANED DATA ──────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 5: Exporting cleaned data")
print("=" * 60)

# CSV for Power BI
df.to_csv(OUTPUT / 'cleaned_sales_data.csv', index=False)
print(f"  Saved: cleaned_sales_data.csv ({len(df):,} records)")

# Summary tables for Excel
summary_data = {
    'KPIs': pd.DataFrame({
        'Metric': ['Total Revenue', 'Total Profit', 'Profit Margin', 'Total Orders',
                    'Avg Order Value', 'Return Rate', 'YoY Revenue Growth'],
        'Value': [f'${total_revenue:,.2f}', f'${total_profit:,.2f}', f'{profit_margin:.1f}%',
                  f'{total_orders:,}', f'${avg_order_value:,.2f}', f'{return_rate:.1f}%',
                  f'{growth:.1f}%' if len(yoy) > 1 else 'N/A']
    }),
    'By_Category': cat_rev.reset_index(),
    'By_Region': reg_rev.reset_index(),
    'Monthly_Trend': monthly,
    'Top_Products': top_products.reset_index(),
    'Channel_Performance': channel_perf.reset_index(),
}

with pd.ExcelWriter(OUTPUT / 'sales_analysis_summary.xlsx', engine='openpyxl') as writer:
    for sheet_name, data in summary_data.items():
        data.to_excel(writer, sheet_name=sheet_name, index=False)

print("  Saved: sales_analysis_summary.xlsx (6 sheets)")

print("\n" + "=" * 60)
print("ANALYSIS COMPLETE")
print("=" * 60)
print(f"\nFiles created:")
print(f"  /output/cleaned_sales_data.csv     - Cleaned data for Power BI")
print(f"  /output/sales_analysis_summary.xlsx - Summary tables & KPIs")
print(f"  /charts/01-10                       - 10 visualization charts")
