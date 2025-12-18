"""
Quick benchmark - small instances only for fast results
"""
import pandas as pd
from algorithms import DynamicProgrammingSolver, GreedySolver, GeneticAlgorithmSolver
from data_generator import load_datasets
import os

# Create output directory
os.makedirs('benchmark_results', exist_ok=True)
os.makedirs('benchmark_results/plots', exist_ok=True)

# Load data
datasets = load_datasets()

# Run only small instances
results = []
algorithms = [
    DynamicProgrammingSolver(),
    GreedySolver(),
    GeneticAlgorithmSolver(population_size=50, generations=50),
]

print("Running quick benchmark on small instances...")
for instance in datasets['small']:
    print(f"\n{instance['instance_id']}:")
    for algo in algorithms:
        print(f"  {algo.name}...", end=' ')
        result = algo.solve(instance['weights'], instance['values'], instance['capacity'])
        result['instance_id'] = instance['instance_id']
        result['scale'] = 'small'
        result['n_items'] = instance['n_items']
        result['capacity'] = instance['capacity']
        result['status'] = 'success'
        results.append(result)
        print(f"✓ {result['value']}")

# Save results
df = pd.DataFrame(results)
df.to_csv('benchmark_results/latest_results.csv', index=False)
print(f"\n✓ Saved {len(results)} results to benchmark_results/latest_results.csv")

# Create simple analysis report
report = f"""
================================================================================
KNAPSACK ALGORITHM QUICK BENCHMARK REPORT
================================================================================

Summary Statistics:
{df.groupby('algorithm')[['execution_time', 'memory_mb', 'value']].mean().to_string()}

Best Algorithm by Metric:
- Fastest: {df.loc[df['execution_time'].idxmin(), 'algorithm']}
- Lowest Memory: {df.loc[df['memory_mb'].idxmin(), 'algorithm']}
- Best Quality: {df.loc[df['value'].idxmax(), 'algorithm']}

Note: This is a quick benchmark on small instances only (n=10,25,50)
For complete analysis, run: python run_full_benchmark.py
================================================================================
"""

with open('benchmark_results/analysis_report.txt', 'w') as f:
    f.write(report)

print("\n✓ Analysis report saved!")
print("\nOpen results_viewer.html in your browser to see results!")
