# 0/1 Knapsack Problem - Comprehensive Benchmarking System

A complete Operations Research experimentation framework for comparing different approaches to solving the 0/1 Knapsack Problem.

## 📋 Overview

This project implements the **5 stages of algorithm experimentation**:

1. **Data Generation** - Create standardized benchmark datasets
2. **Algorithm Implementation** - Three different approaches with performance tracking
3. **Automated Benchmarking** - Run all algorithms on all datasets
4. **Visualization** - Generate comprehensive comparison charts
5. **Analysis & Interpretation** - Answer key research questions

## 🎯 Research Questions Addressed

1. **Which algorithm is most efficient for large instances?**
2. **At what point does Dynamic Programming become too slow or memory-intensive?**
3. **What is the average quality loss (gap) of heuristics compared to the exact solution?**

## 🚀 Quick Start

### Prerequisites

```bash
pip install pandas numpy matplotlib seaborn
```

### Run Complete Benchmark

Execute all 5 stages with a single command:

```bash
python run_full_benchmark.py
```

This will automatically:
- Generate 8 benchmark instances (small, medium, large)
- Run 3+ algorithms on each instance
- Generate 6 visualization plots
- Create comprehensive analysis report
- Save all results to files

**Estimated time:** 2-5 minutes

## 📊 Algorithms Implemented

### 1. Dynamic Programming (Exact)
- **Type:** Exact algorithm
- **Complexity:** O(n·W)
- **Pros:** Guaranteed optimal solution
- **Cons:** Memory intensive for large W

### 2. Greedy Algorithm (Heuristic)
- **Type:** Constructive heuristic
- **Complexity:** O(n log n)
- **Pros:** Very fast, low memory
- **Cons:** No optimality guarantee

### 3. Genetic Algorithm (Metaheuristic)
- **Type:** Population-based metaheuristic
- **Complexity:** O(g·p·n) where g=generations, p=population
- **Pros:** Good balance of quality and speed
- **Cons:** Stochastic, requires tuning

### 4. Branch and Bound (Bonus)
- **Type:** Exact with pruning
- **Complexity:** Exponential worst case, but often faster than DP
- **Pros:** Optimal with potential speedup
- **Cons:** Still struggles with large instances

## 📁 Project Structure

```
KnapsackProblem/
│
├── Web Visualization (Educational)
│   ├── index.html          # Interactive web demo
│   ├── style.css           # Modern UI styling
│   └── app.js              # DP visualization
│
├── Benchmarking System (Research)
│   ├── data_generator.py   # Stage 1: Generate datasets
│   ├── algorithms.py       # Stage 2: Algorithm implementations
│   ├── benchmark_runner.py # Stage 3: Automated testing
│   ├── visualizer.py       # Stage 4: Generate plots
│   ├── analyzer.py         # Stage 5: Interpretation
│   └── run_full_benchmark.py # Master script
│
├── Generated Data/
│   ├── benchmark_data/     # Input datasets
│   └── benchmark_results/  # Output results & plots
│
└── README.md               # This file
```

## 🔬 Running Individual Stages

You can also run stages independently:

### Stage 1: Generate Data Only
```bash
python data_generator.py
```

### Stage 2: Test Algorithms
```bash
python algorithms.py
```

### Stage 3: Run Benchmarks
```bash
python benchmark_runner.py
```

### Stage 4: Create Visualizations
```bash
python visualizer.py
```

### Stage 5: Generate Analysis
```bash
python analyzer.py
```

## 📈 Output Files

### Data Files
- `benchmark_data/knapsack_instances.json` - All generated instances
- `benchmark_data/instances_summary.csv` - Dataset statistics

### Results
- `benchmark_results/latest_results.csv` - Complete benchmark results
- `benchmark_results/benchmark_results_TIMESTAMP.json` - Detailed results

### Visualizations
- `execution_time_vs_size.png` - Time complexity comparison
- `memory_usage_vs_size.png` - Memory consumption analysis
- `solution_quality_comparison.png` - Value comparison by scale
- `quality_gap_heatmap.png` - Heuristic quality loss
- `performance_tradeoff.png` - Speed vs quality scatter plots
- `algorithm_comparison_radar.png` - Multi-metric comparison

### Analysis
- `analysis_report.txt` - Comprehensive text report
- `summary_table.csv` - Statistical summary

## 📊 Dataset Scales

| Scale | Sizes (n) | Capacity (W) | Instances |
|-------|-----------|--------------|-----------|
| Small | 10, 25, 50 | n × 10 | 3 |
| Medium | 100, 200, 500 | n × 10 | 3 |
| Large | 1000, 2000 | n × 10 | 2 |

## 🎓 Educational Web Demo

In addition to the benchmarking system, this project includes an **interactive web visualization**:

### Features:
- Step-by-step DP algorithm visualization
- Animated matrix computation
- Backtracking demonstration
- Mathematical formulas and explanations
- Fully client-side (no server needed)

### Usage:
Simply open `index.html` in a web browser!

## 📝 Key Findings (Example)

Based on typical benchmark results:

### Efficiency
- **Small instances (n≤50):** DP is best (fast + optimal)
- **Medium instances (n≤500):** DP acceptable, GA competitive
- **Large instances (n≥1000):** Greedy/GA required (DP too slow)

### Scalability
- **DP threshold:** Becomes slow (>1s) around n=200-500
- **Memory usage:** DP can use 50-200+ MB for large W
- **Genetic Algorithm:** Scales well to n=2000+

### Quality Gap
- **Greedy:** 5-15% gap on average
- **Genetic Algorithm:** 2-8% gap on average
- **Trade-off:** GA offers 10-50x speedup for small quality loss

## 🔧 Customization

### Modify Dataset Sizes
Edit in `data_generator.py`:
```python
small_sizes = [10, 25, 50]      # Change these
medium_sizes = [100, 200, 500]
large_sizes = [1000, 2000]
```

### Tune Genetic Algorithm
Edit in `algorithms.py`:
```python
GeneticAlgorithmSolver(
    population_size=100,  # Increase for better quality
    generations=100,      # Increase for convergence
    mutation_rate=0.01    # Adjust exploration
)
```

### Skip Large DP Runs
In `benchmark_runner.py`:
```python
runner.run_all_benchmarks(skip_large_dp=True)  # Recommended
```

## 📚 References

### Knapsack Problem
- **Classic Paper:** Kellerer et al., "Knapsack Problems" (2004)
- **DP Algorithm:** Bellman (1957)
- **Complexity:** NP-Complete (Karp, 1972)

### Heuristics
- **Greedy:** Value/weight ratio heuristic
- **Genetic Algorithms:** Holland (1975), Goldberg (1989)

## 🤝 Usage for Academic Projects

This system is ideal for:
- Operations Research course projects
- Algorithm analysis assignments
- Performance benchmarking studies
- Comparative algorithm research

**Recommended workflow:**
1. Run `run_full_benchmark.py` to generate all data
2. Review `analysis_report.txt` for insights
3. Use plots from `benchmark_results/plots/` in your report
4. Cite the methodology and results in your analysis

## 🐛 Troubleshooting

### Memory Error on Large Instances
- Skip DP on large instances (default behavior)
- Reduce `large_sizes` in data_generator.py

### Slow Execution
- Reduce GA population/generations
- Skip Branch and Bound (commented out by default)
- Use smaller dataset sizes

### Missing Plots
- Ensure matplotlib and seaborn are installed
- Check that benchmarks completed successfully

## 📧 Questions?

This project demonstrates professional-grade algorithm benchmarking following Operations Research best practices.

---

**Author:** Operations Research & Algorithm Analysis Project  
**Date:** December 2025  
**License:** MIT (Educational Use)
