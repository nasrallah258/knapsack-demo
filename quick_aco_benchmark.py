"""
Quick benchmark runner for ACO testing
Runs benchmarks with optimized parameters
"""

import sys
from datetime import datetime
from algorithms import (
    DynamicProgrammingSolver,
    AntColonyOptimizationSolver,
    GeneticAlgorithmSolver
)
from data_generator import load_datasets
from benchmark_runner import BenchmarkRunner


def quick_aco_benchmark():
    """Run quick benchmark with ACO"""
    print("="*80)
    print("QUICK ACO BENCHMARK")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Load datasets
    print("Loading datasets...")
    datasets = load_datasets('benchmark_data')
    print(f"✓ Loaded {sum(len(datasets[s]) for s in datasets)} instances\n")
    
    # Initialize algorithms with optimized parameters
    algorithms = [
        DynamicProgrammingSolver(),
        AntColonyOptimizationSolver(n_ants=20, n_iterations=30),
        GeneticAlgorithmSolver(population_size=50, generations=50)
    ]
    
    results = []
    
    # Run on all scales
    for scale in ['small', 'medium', 'large']:
        print(f"\n{scale.upper()} SCALE:")
        print("-" * 80)
        
        for instance in datasets[scale]:
            instance_id = instance['instance_id']
            n = instance['n_items']
            print(f"Instance: {instance_id} (n={n})")
            
            for algo in algorithms:
                # Skip DP on large instances
                if algo.name == "Dynamic Programming (Exact)" and n >= 1000:
                    print(f"  Skipping {algo.name} (too large)")
                    continue
                
                # Skip GA on large instances (often gives 0)
                if algo.name == "Genetic Algorithm (Metaheuristic)" and n >= 500:
                    print(f"  Skipping {algo.name} (unreliable for large n)")
                    continue
                
                print(f"  Running {algo.name}...", end=' ')
                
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
                    print("⚠️ Interrupted by user")
                    sys.exit(1)
                except Exception as e:
                    print(f"✗ ERROR: {str(e)}")
    
    # Save results
    print("\n" + "="*80)
    print(f"Completed {len(results)} benchmarks")
    
    # Save to CSV
    import pandas as pd
    df = pd.DataFrame(results)
    output_file = 'benchmark_results/aco_benchmark.csv'
    df.to_csv(output_file, index=False)
    print(f"✓ Results saved to {output_file}")
    
    # Print summary
    print("\n" + "="*80)
    print("SUMMARY BY ALGORITHM:")
    print("="*80)
    for algo_name in df['algorithm'].unique():
        algo_df = df[df['algorithm'] == algo_name]
        print(f"\n{algo_name}:")
        print(f"  Runs: {len(algo_df)}")
        print(f"  Avg Time: {algo_df['execution_time'].mean():.4f}s")
        print(f"  Avg Value: {algo_df['value'].mean():.0f}")
        print(f"  Avg Memory: {algo_df['memory_mb'].mean():.4f} MB")


if __name__ == "__main__":
    quick_aco_benchmark()
