"""
Stage 3: Automated Benchmarking
Run all algorithms on all datasets and collect performance metrics.
"""

import pandas as pd
import json
import os
from datetime import datetime
from typing import Dict, List
import sys

from algorithms import (
    DynamicProgrammingSolver, 
    AntColonyOptimizationSolver, 
    GeneticAlgorithmSolver
)
from data_generator import load_datasets


class BenchmarkRunner:
    """Automated benchmark runner for knapsack algorithms."""
    
    def __init__(self, output_dir: str = 'benchmark_results'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Initialize algorithms
        self.algorithms = [
            DynamicProgrammingSolver(),
            AntColonyOptimizationSolver(n_ants=30, n_iterations=50),
            GeneticAlgorithmSolver(population_size=100, generations=100, mutation_rate=0.01),
        ]
        
        self.results = []
        self.datasets = None
    
    def load_data(self, data_dir: str = 'benchmark_data'):
        """Load benchmark datasets."""
        print("Loading datasets...")
        self.datasets = load_datasets(data_dir)
        print(f"✓ Loaded {sum(len(self.datasets[s]) for s in self.datasets)} instances")
    
    def run_single_benchmark(self, algorithm, instance: Dict, scale: str) -> Dict:
        """
        Run a single algorithm on a single instance.
        
        Returns:
            Dictionary with benchmark results
        """
        print(f"  Running {algorithm.name} on {instance['instance_id']}...", end=' ')
        
        try:
            result = algorithm.solve(
                instance['weights'], 
                instance['values'], 
                instance['capacity']
            )
            
            # Add metadata
            result.update({
                'instance_id': instance['instance_id'],
                'scale': scale,
                'n_items': instance['n_items'],
                'capacity': instance['capacity'],
                'status': 'success'
            })
            
            print(f"✓ Value: {result['value']}, Time: {result['execution_time']:.4f}s")
            
        except Exception as e:
            print(f"✗ ERROR: {str(e)}")
            result = {
                'algorithm': algorithm.name,
                'instance_id': instance['instance_id'],
                'scale': scale,
                'n_items': instance['n_items'],
                'capacity': instance['capacity'],
                'value': 0,
                'execution_time': 0,
                'memory_mb': 0,
                'status': f'error: {str(e)}'
            }
        
        return result
    
    def run_all_benchmarks(self, skip_large_dp: bool = True):
        """
        Run all algorithms on all datasets.
        
        Args:
            skip_large_dp: If True, skip DP on large instances (too slow/memory intensive)
        """
        print("\n" + "="*80)
        print("RUNNING COMPREHENSIVE BENCHMARKS")
        print("="*80)
        
        total_runs = 0
        completed_runs = 0
        
        for scale in ['small', 'medium', 'large']:
            print(f"\n{scale.upper()} SCALE INSTANCES:")
            print("-" * 80)
            
            for instance in self.datasets[scale]:
                print(f"\nInstance: {instance['instance_id']} (n={instance['n_items']}, W={instance['capacity']})")
                
                for algorithm in self.algorithms:
                    # Skip DP on large instances if requested
                    if (skip_large_dp and 
                        scale == 'large' and 
                        isinstance(algorithm, DynamicProgrammingSolver)):
                        print(f"  Skipping {algorithm.name} on {instance['instance_id']} (too large)")
                        result = {
                            'algorithm': algorithm.name,
                            'instance_id': instance['instance_id'],
                            'scale': scale,
                            'n_items': instance['n_items'],
                            'capacity': instance['capacity'],
                            'value': None,
                            'execution_time': None,
                            'memory_mb': None,
                            'status': 'skipped (too large)'
                        }
                    else:
                        result = self.run_single_benchmark(algorithm, instance, scale)
                        completed_runs += 1
                    
                    self.results.append(result)
                    total_runs += 1
        
        print("\n" + "="*80)
        print(f"BENCHMARKS COMPLETE: {completed_runs}/{total_runs} runs successful")
        print("="*80)
    
    def save_results(self):
        """Save benchmark results to CSV and JSON."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create DataFrame
        df = pd.DataFrame(self.results)
        
        # Save as CSV
        csv_path = os.path.join(self.output_dir, f'benchmark_results_{timestamp}.csv')
        df.to_csv(csv_path, index=False)
        print(f"\n✓ Saved results to {csv_path}")
        
        # Save as JSON (more detailed)
        json_path = os.path.join(self.output_dir, f'benchmark_results_{timestamp}.json')
        with open(json_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"✓ Saved detailed results to {json_path}")
        
        # Save latest results (for easy access)
        latest_csv = os.path.join(self.output_dir, 'latest_results.csv')
        df.to_csv(latest_csv, index=False)
        print(f"✓ Saved latest results to {latest_csv}")
        
        return df
    
    def print_summary(self):
        """Print a summary of benchmark results."""
        df = pd.DataFrame(self.results)
        
        print("\n" + "="*80)
        print("BENCHMARK SUMMARY")
        print("="*80)
        
        # Filter successful runs
        df_success = df[df['status'] == 'success'].copy()
        
        if len(df_success) == 0:
            print("No successful runs to summarize.")
            return
        
        print("\nAverage Execution Time by Algorithm and Scale:")
        print("-" * 80)
        pivot_time = df_success.pivot_table(
            values='execution_time',
            index='algorithm',
            columns='scale',
            aggfunc='mean'
        )
        print(pivot_time.to_string())
        
        print("\n\nAverage Memory Usage (MB) by Algorithm and Scale:")
        print("-" * 80)
        pivot_memory = df_success.pivot_table(
            values='memory_mb',
            index='algorithm',
            columns='scale',
            aggfunc='mean'
        )
        print(pivot_memory.to_string())
        
        print("\n\nAverage Solution Value by Algorithm and Scale:")
        print("-" * 80)
        pivot_value = df_success.pivot_table(
            values='value',
            index='algorithm',
            columns='scale',
            aggfunc='mean'
        )
        print(pivot_value.to_string())
        
        # Calculate solution quality gap
        print("\n\nSolution Quality Analysis:")
        print("-" * 80)
        
        for scale in ['small', 'medium', 'large']:
            scale_data = df_success[df_success['scale'] == scale]
            
            if len(scale_data) == 0:
                continue
            
            print(f"\n{scale.upper()} Scale:")
            
            for instance_id in scale_data['instance_id'].unique():
                instance_data = scale_data[scale_data['instance_id'] == instance_id]
                
                # Get DP (optimal) value if available
                dp_data = instance_data[instance_data['algorithm'].str.contains('Dynamic Programming')]
                
                if len(dp_data) > 0:
                    optimal_value = dp_data['value'].values[0]
                    print(f"  {instance_id}:")
                    print(f"    Optimal (DP): {optimal_value}")
                    
                    for _, row in instance_data.iterrows():
                        if 'Dynamic Programming' not in row['algorithm']:
                            gap = ((optimal_value - row['value']) / optimal_value * 100) if optimal_value > 0 else 0
                            print(f"    {row['algorithm']}: {row['value']} (gap: {gap:.2f}%)")
                else:
                    print(f"  {instance_id}: No optimal solution available")
        
        print("\n" + "="*80)


def main():
    """Main execution function."""
    print("="*80)
    print("STAGE 3: AUTOMATED BENCHMARKING")
    print("="*80)
    
    # Initialize benchmark runner
    runner = BenchmarkRunner()
    
    # Load datasets
    try:
        runner.load_data()
    except FileNotFoundError:
        print("\n⚠ Datasets not found. Generating them first...")
        from data_generator import generate_all_datasets, save_datasets
        datasets = generate_all_datasets()
        save_datasets(datasets)
        runner.load_data()
    
    # Run benchmarks
    print("\nStarting benchmark runs...")
    print("Note: Skipping Dynamic Programming on large instances (n≥1000) to avoid memory issues")
    runner.run_all_benchmarks(skip_large_dp=True)
    
    # Save results
    df = runner.save_results()
    
    # Print summary
    runner.print_summary()
    
    print("\n" + "="*80)
    print("STAGE 3 COMPLETE!")
    print("="*80)
    print(f"\nTotal benchmark runs: {len(runner.results)}")
    print(f"Results saved to: {runner.output_dir}/")


if __name__ == "__main__":
    main()
