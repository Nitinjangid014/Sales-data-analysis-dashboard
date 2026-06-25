import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd

wb = openpyxl.Workbook()

# Styles
header_font = Font(bold=True, color='FFFFFF', size=11, name='Arial')
header_fill = PatternFill('solid', fgColor='2E86AB')
title_font = Font(bold=True, size=14, name='Arial', color='1a1a2e')
subtitle_font = Font(bold=True, size=11, name='Arial', color='555555')
data_font = Font(size=10, name='Arial')
money_fmt = '#,##0.00'
pct_fmt = '0.0%'
num_fmt = '#,##0'
thin_border = Border(
    bottom=Side(style='thin', color='DDDDDD')
)

def style_header(ws, row, cols):
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')

def auto_width(ws, min_width=12):
    for col in ws.columns:
        max_len = max(len(str(c.value or '')) for c in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = max(max_len + 3, min_width)

# ── Sheet 1: Dashboard KPIs ──
ws = wb.active
ws.title = 'Dashboard'
ws.sheet_properties.tabColor = '2E86AB'

ws.merge_cells('A1:D1')
ws['A1'] = 'Sales Performance Dashboard'
ws['A1'].font = Font(bold=True, size=18, name='Arial', color='2E86AB')
ws['A2'] = 'Period: Jan 2023 - Dec 2024 | 52,000 Transactions'
ws['A2'].font = subtitle_font

kpis = [
    ('Total Revenue', 23482577.82, money_fmt),
    ('Total Profit', 6511887.13, money_fmt),
    ('Profit Margin', 0.277, pct_fmt),
    ('Total Orders', 52000, num_fmt),
    ('Avg Order Value', 451.59, money_fmt),
    ('Return Rate', 0.039, pct_fmt),
    ('YoY Growth', -0.033, pct_fmt),
]

ws['A4'] = 'Key Performance Indicators'
ws['A4'].font = Font(bold=True, size=12, name='Arial')
headers = ['Metric', 'Value']
for i, h in enumerate(headers, 1):
    ws.cell(row=5, column=i, value=h)
style_header(ws, 5, 2)

for r, (metric, val, fmt) in enumerate(kpis, 6):
    ws.cell(row=r, column=1, value=metric).font = data_font
    c = ws.cell(row=r, column=2, value=val)
    c.font = Font(bold=True, size=11, name='Arial')
    c.number_format = fmt
    c.alignment = Alignment(horizontal='right')

# Highlight negative YoY
ws.cell(row=12, column=2).font = Font(bold=True, size=11, name='Arial', color='C73E1D')

auto_width(ws)
ws.column_dimensions['A'].width = 22
ws.column_dimensions['B'].width = 18

# ── Sheet 2: Category Analysis ──
ws2 = wb.create_sheet('By Category')
ws2.sheet_properties.tabColor = 'A23B72'

cat_data = [
    ['Electronics', 11209265.07, 2339844.47, 10506, 689.14, 0.477, 0.209],
    ['Sports & Outdoors', 5118496.95, 1466057.04, 10264, 319.24, 0.218, 0.286],
    ['Home & Kitchen', 4400225.22, 1463010.94, 10366, 273.70, 0.187, 0.332],
    ['Clothing', 1400846.83, 600220.23, 10296, 87.87, 0.060, 0.428],
    ['Books & Media', 1353743.75, 642754.45, 10568, 82.52, 0.058, 0.475],
]

headers = ['Category', 'Revenue', 'Profit', 'Orders', 'Avg Price', 'Revenue Share', 'Profit Margin']
for i, h in enumerate(headers, 1):
    ws2.cell(row=1, column=i, value=h)
style_header(ws2, 1, 7)

for r, row in enumerate(cat_data, 2):
    for c, val in enumerate(row, 1):
        cell = ws2.cell(row=r, column=c, value=val)
        cell.font = data_font
        if c in [2, 3, 5]:
            cell.number_format = money_fmt
        elif c in [6, 7]:
            cell.number_format = pct_fmt
        elif c == 4:
            cell.number_format = num_fmt

# Totals row
ws2.cell(row=7, column=1, value='TOTAL').font = Font(bold=True, name='Arial')
ws2.cell(row=7, column=2, value='=SUM(B2:B6)').font = Font(bold=True, name='Arial')
ws2.cell(row=7, column=2).number_format = money_fmt
ws2.cell(row=7, column=3, value='=SUM(C2:C6)').font = Font(bold=True, name='Arial')
ws2.cell(row=7, column=3).number_format = money_fmt
ws2.cell(row=7, column=4, value='=SUM(D2:D6)').font = Font(bold=True, name='Arial')
ws2.cell(row=7, column=4).number_format = num_fmt

auto_width(ws2)

# ── Sheet 3: Regional Analysis ──
ws3 = wb.create_sheet('By Region')
ws3.sheet_properties.tabColor = 'F18F01'

reg_data = [
    ['North', 6929469.66, 1920309.38, 14392, 0.295],
    ['West', 6051614.85, 1683907.35, 13119, 0.258],
    ['South', 5442372.09, 1507801.09, 13007, 0.232],
    ['East', 5059121.23, 1399869.31, 11482, 0.215],
]

headers = ['Region', 'Revenue', 'Profit', 'Orders', 'Revenue Share']
for i, h in enumerate(headers, 1):
    ws3.cell(row=1, column=i, value=h)
style_header(ws3, 1, 5)

for r, row in enumerate(reg_data, 2):
    for c, val in enumerate(row, 1):
        cell = ws3.cell(row=r, column=c, value=val)
        cell.font = data_font
        if c in [2, 3]:
            cell.number_format = money_fmt
        elif c == 4:
            cell.number_format = num_fmt
        elif c == 5:
            cell.number_format = pct_fmt

ws3.cell(row=6, column=1, value='TOTAL').font = Font(bold=True, name='Arial')
ws3.cell(row=6, column=2, value='=SUM(B2:B5)').number_format = money_fmt
ws3.cell(row=6, column=3, value='=SUM(C2:C5)').number_format = money_fmt
ws3.cell(row=6, column=4, value='=SUM(D2:D5)').number_format = num_fmt
for c in [2, 3, 4]:
    ws3.cell(row=6, column=c).font = Font(bold=True, name='Arial')

auto_width(ws3)

# ── Sheet 4: Channel Performance ──
ws4 = wb.create_sheet('By Channel')
ws4.sheet_properties.tabColor = 'C73E1D'

ch_data = [
    ['Online', 10618034.64, 2937810.91, 23561, 450.66, 0.277],
    ['In-Store', 7005239.37, 1943428.76, 15542, 450.73, 0.277],
    ['Marketplace', 5859303.81, 1630647.46, 12897, 454.32, 0.278],
]

headers = ['Channel', 'Revenue', 'Profit', 'Orders', 'Avg Order Value', 'Margin']
for i, h in enumerate(headers, 1):
    ws4.cell(row=1, column=i, value=h)
style_header(ws4, 1, 6)

for r, row in enumerate(ch_data, 2):
    for c, val in enumerate(row, 1):
        cell = ws4.cell(row=r, column=c, value=val)
        cell.font = data_font
        if c in [2, 3, 5]:
            cell.number_format = money_fmt
        elif c == 4:
            cell.number_format = num_fmt
        elif c == 6:
            cell.number_format = pct_fmt

auto_width(ws4)

output_path = '/home/claude/sales-dashboard-project/output/Sales_Dashboard_Report.xlsx'
wb.save(output_path)
print(f"Saved: {output_path}")
