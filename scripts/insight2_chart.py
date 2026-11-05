import os
import matplotlib.pyplot as plt
import numpy as np

# Create directory for figures if it doesn't exist
os.makedirs('figures', exist_ok=True)

# Data from KfW-Gründungsmonitor
years = ['2024', '2025']
side_business = [382, 483]  # Thousands
full_time = [203, 206]  # Thousands

# Plot stacked bars
fig, ax = plt.subplots(figsize=(6, 4))

b1 = ax.bar(
    years, side_business, label='Side Business (Nebenerwerb)', color='#1f77b4'
)
b2 = ax.bar(
    years,
    full_time,
    bottom=side_business,
    label='Full-time (Haupterwerb)',
    color='#a6cee3',
)

# Simple bar labels (No for-loop required!)
ax.bar_label(b1, labels=['65.3%', '70.0%'], label_type='center', color='white')
ax.bar_label(b2, labels=['Total: 585k', 'Total: 690k'], padding=3)

# Axis labels and title
ax.set_ylabel('Founders (in thousands)')
ax.set_title(
    'KfW Founders in Germany (2024–2025)\nDominance of Side Businesses'
)
ax.legend(loc='upper left')
ax.set_ylim(0, 800)

# Save chart
plt.tight_layout()
plt.savefig('figures/fig2_kfw_side_businesses.png', dpi=300)
print('Chart saved successfully!')