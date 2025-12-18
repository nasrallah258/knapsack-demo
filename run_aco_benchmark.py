"""
Run benchmark with ACO (optimized for faster completion)
"""

import sys
from datetime import datetime
from algorithms import (
    DynamicProgrammingSolver,
    AntColonyOptimizationSolver,
    GeneticAlgorithmSolver
)
from data_generator import load_datasets
import pandas as pd
import os


def run_aco_benchmark():
    """Run optimized benchmark with ACO"""
    print("="*80)
    print("ACO BENCHMARK - OPTIMIZED VERSION")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Load datasets
    print("Loading datasets...")
    datasets = load_datasets('benchmark_data')
    print(f"✓ Loaded {sum(len(datasets[s]) for s in datasets)} instances\n")
    
    results = []
    
    # Run on all scales
    for scale in ['small', 'medium', 'large']:
        print(f"\n{scale.upper()} SCALE:")
        print("-" * 80)
        
        for instance in datasets[scale]:
            instance_id = instance['instance_id']
            n = instance['n_items']
            print(f"Instance: {instance_id} (n={n})")
            
            # Initialize algorithms with size-adaptive parameters
            if n <= 50:
                algorithms = [
                    DynamicProgrammingSolver(),
                    AntColonyOptimizationSolver(n_ants=20, n_iterations=30),
                    GeneticAlgorithmSolver(population_size=50, generations=50)
                ]
            elif n <= 200:
                algorithms = [
                    DynamicProgrammingSolver(),
                    AntColonyOptimizationSolver(n_ants=15, n_iterations=25),
                    GeneticAlgorithmSolver(population_size=50, generations=50)
                ]
            elif n <= 500:
                algorithms = [
                    DynamicProgrammingSolver(),
                    AntColonyOptimizationSolver(n_ants=10, n_iterations=15),
                    GeneticAlgorithmSolver(population_size=30, generations=30)
                ]
            else:  # n >= 1000
                algorithms = [
                    AntColonyOptimizationSolver(n_ants=10, n_iterations=10),
                    GeneticAlgorithmSolver(population_size=20, generations=20)
                ]
            
            for algo in algorithms:
                print(f"  Running {algo.name}...", end=' ', flush=True)
                
                try:
                    result = algo.solve(
                        instance['weights'],
                        instance['values'],
                        instance['capacity']
                    )
                    
                    result.update({
                        'instance_id': instance_id,
                        'scale': scale,
                        'n_items': n,
                        'capacity': instance['capacity']
                    })
                    
                    results.append(result)
                    print(f"✓ Value={result['value']}, Time={result['execution_time']:.4f}s")
                    
                except KeyboardInterrupt:
                    print("\n⚠️ Interrupted by user")
                    if results:
                        print(f"\nSaving {len(results)} completed results...")
                        save_results(results)
                    sys.exit(1)
                except Exception as e:
                    print(f"✗ ERROR: {str(e)}")
    
    # Save results
    print("\n" + "="*80)
    print(f"Completed {len(results)} benchmarks")
    save_results(results)
    
    # Generate visualizations and analysis
    print("\nGenerating visualizations and analysis...")
    try:
        from visualizer import create_all_plots
        from analyzer import generate_analysis_report
        
        df = pd.read_csv('benchmark_results/latest_results.csv')
        create_all_plots(df, 'benchmark_results/plots')
        generate_analysis_report(df, 'benchmark_results/analysis_report.txt')
        print("✓ Visualizations and analysis complete")
    except Exception as e:
        print(f"⚠️ Could not generate visualizations: {e}")


def save_results(results):
    """Save results to CSV files"""
    os.makedirs('benchmark_results', exist_ok=True)
    
    df = pd.DataFrame(results)
    
    # Save as latest_results.csv
    output_file = 'benchmark_results/latest_results.csv'
    df.to_csv(output_file, index=False)
    print(f"✓ Results saved to {output_file}")
    
    # Also save with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    timestamped_file = f'benchmark_results/benchmark_results_{timestamp}.csv'
    df.to_csv(timestamped_file, index=False)
    print(f"✓ Backup saved to {timestamped_file}")


if __name__ == "__main__":
    run_aco_benchmark()
