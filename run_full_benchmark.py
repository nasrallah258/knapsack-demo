"""
MASTER SCRIPT: Complete 0/1 Knapsack Problem Benchmarking
Runs all 5 stages of experimentation automatically.

Usage:
    python run_full_benchmark.py

This will execute:
    Stage 1: Generate benchmark datasets
    Stage 2: Implement algorithms (already coded)
    Stage 3: Run automated benchmarks
    Stage 4: Generate visualizations
    Stage 5: Analyze and interpret results
"""

import sys
import os
from datetime import datetime

def print_stage_header(stage_num: int, stage_name: str):
    """Print a formatted stage header."""
    print("\n\n")
    print("█" * 80)
    print(f"█  STAGE {stage_num}: {stage_name.upper()}")
    print("█" * 80)
    print()


def main():
    """Execute complete benchmark workflow."""
    start_time = datetime.now()
    
    print("="*80)
    print("  0/1 KNAPSACK PROBLEM - COMPLETE BENCHMARKING SYSTEM")
    print("  Operations Research & Algorithm Analysis")
    print("="*80)
    print(f"\nStarted at: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("\nThis will execute all 5 stages of experimentation:")
    print("  1. Data Generation")
    print("  2. Algorithm Implementation (pre-coded)")
    print("  3. Automated Benchmarking")
    print("  4. Visualization")
    print("  5. Analysis & Interpretation")
    print("\nEstimated time: 2-5 minutes (depending on system)")
    
    input("\nPress Enter to begin...")
    
    try:
        # Stage 1: Generate Data
        print_stage_header(1, "Data Generation")
        from data_generator import generate_all_datasets, save_datasets, print_dataset_statistics
        
        datasets = generate_all_datasets()
        save_datasets(datasets)
        print_dataset_statistics(datasets)
        
        # Stage 2: Algorithm Code (already implemented)
        print_stage_header(2, "Algorithm Implementation")
        print("✓ Algorithms already implemented:")
        print("  - Dynamic Programming (Exact, O(n·W))")
        print("  - Ant Colony Optimization (Metaheuristic)")
        print("  - Genetic Algorithm (Metaheuristic)")
        
        # Test algorithms
        print("\nTesting algorithms on small example...")
        from algorithms import test_algorithms
        test_algorithms()
        
        # Stage 3: Run Benchmarks
        print_stage_header(3, "Automated Benchmarking")
        from benchmark_runner import BenchmarkRunner
        
        runner = BenchmarkRunner()
        runner.load_data()
        runner.run_all_benchmarks(skip_large_dp=True)
        df = runner.save_results()
        runner.print_summary()
        
        # Stage 4: Generate Visualizations
        print_stage_header(4, "Visualization")
        from visualizer import BenchmarkVisualizer
        
        visualizer = BenchmarkVisualizer()
        visualizer.generate_all_plots()
        
        # Stage 5: Analysis & Interpretation
        print_stage_header(5, "Analysis & Interpretation")
        from analyzer import BenchmarkAnalyzer
        
        analyzer = BenchmarkAnalyzer()
        analyzer.generate_report()
        
        # Final Summary
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print("\n\n")
        print("█"*80)
        print("█  ALL STAGES COMPLETED SUCCESSFULLY!")
        print("█"*80)
        print(f"\nTotal execution time: {duration:.2f} seconds ({duration/60:.2f} minutes)")
        print(f"Finished at: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n" + "="*80)
        print("GENERATED FILES:")
        print("="*80)
        print("\n📁 Data:")
        print("  - benchmark_data/knapsack_instances.json")
        print("  - benchmark_data/instances_summary.csv")
        print("  - benchmark_data/*.json (individual instances)")
        
        print("\n📊 Results:")
        print("  - benchmark_results/latest_results.csv")
        print("  - benchmark_results/benchmark_results_*.json")
        
        print("\n📈 Visualizations:")
        print("  - benchmark_results/plots/execution_time_vs_size.png")
        print("  - benchmark_results/plots/memory_usage_vs_size.png")
        print("  - benchmark_results/plots/solution_quality_comparison.png")
        print("  - benchmark_results/plots/quality_gap_heatmap.png")
        print("  - benchmark_results/plots/performance_tradeoff.png")
        print("  - benchmark_results/plots/algorithm_comparison_radar.png")
        
        print("\n📄 Analysis:")
        print("  - benchmark_results/analysis_report.txt")
        print("  - benchmark_results/summary_table.csv")
        
        print("\n" + "="*80)
        print("NEXT STEPS:")
        print("="*80)
        print("  1. Review the analysis report: benchmark_results/analysis_report.txt")
        print("  2. Examine visualizations in: benchmark_results/plots/")
        print("  3. Analyze raw data in: benchmark_results/latest_results.csv")
        print("  4. Use insights for your Operations Research report/presentation")
        print("\n" + "="*80)
        
    except Exception as e:
        print("\n\n❌ ERROR OCCURRED:")
        print(f"  {str(e)}")
        print("\nStack trace:")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
