import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

# Configuration
n_records = 52000
date_start = datetime(2023, 1, 1)
date_end = datetime(2024, 12, 31)

regions = {
    'North': {'weight': 0.28, 'multiplier': 1.1},
    'South': {'weight': 0.25, 'multiplier': 0.95},
    'East': {'weight': 0.22, 'multiplier': 1.0},
    'West': {'weight': 0.25, 'multiplier': 1.05},
}

categories = {
    'Electronics': {
        'products': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smartwatch', 'Monitor'],
        'price_range': (49.99, 1299.99), 'margin': 0.22
    },
    'Clothing': {
        'products': ['T-Shirt', 'Jeans', 'Jacket', 'Sneakers', 'Dress', 'Hoodie'],
        'price_range': (19.99, 149.99), 'margin': 0.45
    },
    'Home & Kitchen': {
        'products': ['Blender', 'Coffee Maker', 'Vacuum', 'Air Purifier', 'Cookware Set', 'Mattress'],
        'price_range': (29.99, 499.99), 'margin': 0.35
    },
    'Books & Media': {
        'products': ['Fiction Novel', 'Non-Fiction', 'Audiobook Sub', 'E-Reader', 'Board Game', 'Vinyl Record'],
        'price_range': (9.99, 149.99), 'margin': 0.50
    },
    'Sports & Outdoors': {
        'products': ['Yoga Mat', 'Dumbbell Set', 'Running Shoes', 'Camping Tent', 'Bicycle', 'Fitness Tracker'],
        'price_range': (14.99, 599.99), 'margin': 0.30
    },
}

channels = ['Online', 'In-Store', 'Marketplace']
channel_weights = [0.45, 0.30, 0.25]

customer_segments = ['Regular', 'Premium', 'Enterprise']
segment_weights = [0.55, 0.30, 0.15]
segment_discount = {'Regular': 0.0, 'Premium': 0.08, 'Enterprise': 0.15}

payment_methods = ['Credit Card', 'Debit Card', 'UPI', 'Net Banking', 'Cash']
payment_weights = [0.35, 0.20, 0.25, 0.10, 0.10]

# Generate dates with seasonal weighting (more sales in Q4, festivals)
days_range = (date_end - date_start).days
dates = []
for _ in range(n_records):
    day_offset = np.random.randint(0, days_range)
    d = date_start + timedelta(days=day_offset)
    month = d.month
    # Seasonal boost: Q4 holiday season + festival months
    if month in [10, 11, 12]:
        if np.random.random() < 0.35:
            dates.append(d)
        else:
            dates.append(d)
    else:
        dates.append(d)

dates = sorted(dates)

records = []
order_id = 100000

for i in range(n_records):
    d = dates[i]
    month = d.month

    # Pick region
    region = np.random.choice(list(regions.keys()), p=[r['weight'] for r in regions.values()])

    # Pick category and product
    cat = np.random.choice(list(categories.keys()))
    cat_info = categories[cat]
    product = np.random.choice(cat_info['products'])

    # Base price with some product-level variation
    base_price = round(np.random.uniform(*cat_info['price_range']), 2)

    # Quantity
    qty = np.random.choice([1, 1, 1, 2, 2, 3, 4, 5], p=[0.35, 0.15, 0.10, 0.15, 0.10, 0.08, 0.05, 0.02])

    # Channel, segment, payment
    channel = np.random.choice(channels, p=channel_weights)
    segment = np.random.choice(customer_segments, p=segment_weights)
    payment = np.random.choice(payment_methods, p=payment_weights)

    # Discount
    discount_pct = segment_discount[segment]
    if month in [11, 12]:  # Holiday discounts
        discount_pct += np.random.choice([0, 0.05, 0.10, 0.15], p=[0.4, 0.3, 0.2, 0.1])

    unit_price = round(base_price * regions[region]['multiplier'], 2)
    discount_amt = round(unit_price * qty * discount_pct, 2)
    revenue = round(unit_price * qty - discount_amt, 2)
    cost = round(revenue * (1 - cat_info['margin']), 2)
    profit = round(revenue - cost, 2)

    # Returns (~4% return rate)
    status = 'Returned' if np.random.random() < 0.04 else 'Completed'
    if status == 'Returned':
        profit = -abs(profit * 0.3)  # Return processing cost

    # Shipping days
    shipping_days = np.random.choice([1, 2, 3, 5, 7], p=[0.15, 0.30, 0.30, 0.15, 0.10])
    if channel == 'In-Store':
        shipping_days = 0

    order_id += 1
    records.append({
        'Order_ID': f'ORD-{order_id}',
        'Order_Date': d.strftime('%Y-%m-%d'),
        'Region': region,
        'Category': cat,
        'Product': product,
        'Unit_Price': unit_price,
        'Quantity': qty,
        'Discount_Pct': round(discount_pct * 100, 1),
        'Discount_Amount': discount_amt,
        'Revenue': revenue,
        'Cost': cost,
        'Profit': profit,
        'Channel': channel,
        'Customer_Segment': segment,
        'Payment_Method': payment,
        'Order_Status': status,
        'Shipping_Days': shipping_days,
    })

# Introduce some dirty data for cleaning exercise (~2%)
dirty_indices = np.random.choice(len(records), size=int(n_records * 0.02), replace=False)
for idx in dirty_indices:
    mess_type = np.random.choice(['missing_price', 'negative_qty', 'duplicate', 'whitespace'])
    if mess_type == 'missing_price':
        records[idx]['Unit_Price'] = np.nan
    elif mess_type == 'negative_qty':
        records[idx]['Quantity'] = -records[idx]['Quantity']
    elif mess_type == 'whitespace':
        records[idx]['Region'] = '  ' + records[idx]['Region'] + '  '

# Add some duplicates
for idx in np.random.choice(len(records), size=200, replace=False):
    records.append(records[idx].copy())

df = pd.DataFrame(records)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

df.to_csv('/home/claude/sales-dashboard-project/raw_sales_data.csv', index=False)
print(f"Generated {len(df)} records")
print(f"\nShape: {df.shape}")
print(f"\nDate range: {df['Order_Date'].min()} to {df['Order_Date'].max()}")
print(f"\nSample:\n{df.head()}")
print(f"\nNull counts:\n{df.isnull().sum()}")
print(f"\nNegative quantities: {(df['Quantity'] < 0).sum()}")
print(f"\nDuplicate Order_IDs: {df.duplicated(subset='Order_ID').sum()}")
