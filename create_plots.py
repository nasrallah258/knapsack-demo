import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv('benchmark_results/latest_results.csv')

# Execution time plot - Improved styling
plt.figure(figsize=(12, 7))
colors = ['#667eea', '#f59e0b', '#10b981']
markers = ['o', 's', '^']

for idx, algo in enumerate(df['algorithm'].unique()):
    data = df[df['algorithm'] == algo].sort_values('n_items')
    plt.plot(data['n_items'], data['execution_time'], 
             marker=markers[idx], label=algo, linewidth=3, 
             markersize=10, color=colors[idx], alpha=0.8)

plt.xlabel('Number of Items (n)', fontsize=14, fontweight='bold')
plt.ylabel('Execution Time (seconds)', fontsize=14, fontweight='bold')
plt.title('Execution Time vs Data Size', fontsize=16, fontweight='bold')
plt.legend(fontsize=11, loc='upper left', framealpha=0.9)
plt.grid(True, alpha=0.3, linestyle='--')
plt.yscale('log')  # Log scale for better visibility
plt.tight_layout()
plt.savefig('benchmark_results/plots/execution_time_vs_size.png', dpi=200, bbox_inches='tight')
print('✓ Execution time plot saved')

# Memory plot - Improved with line chart and better styling
plt.figure(figsize=(12, 7))
colors = ['#667eea', '#f59e0b', '#10b981']
markers = ['o', 's', '^']

for idx, algo in enumerate(df['algorithm'].unique()):
    data = df[df['algorithm'] == algo].sort_values('n_items')
    plt.plot(data['n_items'], data['memory_mb'], 
             marker=markers[idx], label=algo, linewidth=3, 
             markersize=10, color=colors[idx], alpha=0.8)

plt.xlabel('Number of Items (n)', fontsize=14, fontweight='bold')
plt.ylabel('Memory Usage (MB)', fontsize=14, fontweight='bold')
plt.title('Memory Usage vs Data Size', fontsize=16, fontweight='bold')
plt.legend(fontsize=11, loc='upper left', framealpha=0.9)
plt.grid(True, alpha=0.3, linestyle='--')
plt.yscale('log')  # Log scale for better visibility
plt.tight_layout()
plt.savefig('benchmark_results/plots/memory_usage_vs_size.png', dpi=200, bbox_inches='tight')
print('✓ Memory plot saved')

# Quality plot - Improved with grouped bar chart
plt.figure(figsize=(12, 7))
pivot = df.pivot(index='n_items', columns='algorithm', values='value')
ax = pivot.plot(kind='bar', figsize=(12, 7), width=0.8, 
                color=['#667eea', '#f59e0b', '#10b981'], alpha=0.85)

plt.xlabel('Number of Items (n)', fontsize=14, fontweight='bold')
plt.ylabel('Solution Value', fontsize=14, fontweight='bold')
plt.title('Solution Quality Comparison', fontsize=16, fontweight='bold')
plt.legend(title='Algorithm', fontsize=11, title_fontsize=12, framealpha=0.9)
plt.grid(True, alpha=0.3, axis='y', linestyle='--')
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig('benchmark_results/plots/solution_quality_comparison.png', dpi=200, bbox_inches='tight')
print('✓ Quality plot saved')

print('\nAll plots generated! Refresh results_viewer.html to see them.')
