"""
Stage 4: Visualization and Analysis
Generate comprehensive charts comparing algorithm performance.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from typing import List, Dict
import numpy as np


class BenchmarkVisualizer:
    """Create visualizations for benchmark results."""
    
    def __init__(self, results_csv: str = 'benchmark_results/latest_results.csv',
                 output_dir: str = 'benchmark_results/plots'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Load results
        self.df = pd.read_csv(results_csv)
        self.df_success = self.df[self.df['status'] == 'success'].copy()
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 8)
        plt.rcParams['font.size'] = 11
        
        # Color palette
        self.colors = {
            'Dynamic Programming (Exact)': '#667eea',
            'Greedy (Heuristic)': '#f59e0b',
            'Genetic Algorithm (Metaheuristic)': '#10b981',
            'Branch and Bound': '#ef4444'
        }
    
    def plot_execution_time_vs_size(self):
        """Plot execution time vs data size (line plot)."""
        print("Creating execution time vs data size plot...")
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Group by algorithm and n_items
        for algorithm in self.df_success['algorithm'].unique():
            data = self.df_success[self.df_success['algorithm'] == algorithm]
            
            # Group by n_items and calculate mean
            grouped = data.groupby('n_items')['execution_time'].mean().reset_index()
            
            ax.plot(grouped['n_items'], grouped['execution_time'], 
                   marker='o', linewidth=2.5, markersize=8,
                   label=algorithm, 
                   color=self.colors.get(algorithm, None))
        
        ax.set_xlabel('Number of Items (n)', fontsize=14, fontweight='bold')
        ax.set_ylabel('Execution Time (seconds)', fontsize=14, fontweight='bold')
        ax.set_title('Execution Time vs Data Size\nComparison of Knapsack Algorithms', 
                    fontsize=16, fontweight='bold', pad=20)
        ax.legend(fontsize=11, loc='best', framealpha=0.9)
        ax.grid(True, alpha=0.3)
        ax.set_yscale('log')  # Log scale for better visibility
        
        # Annotate points
        for algorithm in self.df_success['algorithm'].unique():
            data = self.df_success[self.df_success['algorithm'] == algorithm]
            grouped = data.groupby('n_items')['execution_time'].mean().reset_index()
            
            for _, row in grouped.iterrows():
                if row['execution_time'] > 0.001:  # Only annotate significant times
                    ax.annotate(f"{row['execution_time']:.3f}s", 
                              xy=(row['n_items'], row['execution_time']),
                              xytext=(5, 5), textcoords='offset points',
                              fontsize=8, alpha=0.7)
        
        plt.tight_layout()
        path = os.path.join(self.output_dir, 'execution_time_vs_size.png')
        plt.savefig(path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved to {path}")
        plt.close()
    
    def plot_memory_usage_vs_size(self):
        """Plot memory consumption vs data size."""
        print("Creating memory usage vs data size plot...")
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Prepare data
        plot_data = self.df_success.groupby(['algorithm', 'n_items'])['memory_mb'].mean().reset_index()
        
        # Bar plot
        algorithms = plot_data['algorithm'].unique()
        n_items_unique = sorted(plot_data['n_items'].unique())
        x = np.arange(len(n_items_unique))
        width = 0.25
        
        for i, algorithm in enumerate(algorithms):
            data = plot_data[plot_data['algorithm'] == algorithm]
            memory_values = [data[data['n_items'] == n]['memory_mb'].values[0] 
                           if len(data[data['n_items'] == n]) > 0 else 0 
                           for n in n_items_unique]
            
            ax.bar(x + i * width, memory_values, width, 
                  label=algorithm, 
                  color=self.colors.get(algorithm, None),
                  alpha=0.8)
        
        ax.set_xlabel('Number of Items (n)', fontsize=14, fontweight='bold')
        ax.set_ylabel('Memory Usage (MB)', fontsize=14, fontweight='bold')
        ax.set_title('Memory Consumption vs Data Size\nComparison of Knapsack Algorithms', 
                    fontsize=16, fontweight='bold', pad=20)
        ax.set_xticks(x + width)
        ax.set_xticklabels(n_items_unique)
        ax.legend(fontsize=11, loc='best', framealpha=0.9)
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        path = os.path.join(self.output_dir, 'memory_usage_vs_size.png')
        plt.savefig(path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved to {path}")
        plt.close()
    
    def plot_solution_quality_comparison(self):
        """Plot solution quality (value) vs data size."""
        print("Creating solution quality comparison plot...")
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        scales = ['small', 'medium', 'large']
        
        for idx, scale in enumerate(scales):
            ax = axes[idx]
            data = self.df_success[self.df_success['scale'] == scale]
            
            if len(data) == 0:
                continue
            
            # Group by instance and algorithm
            instances = sorted(data['instance_id'].unique())
            algorithms = data['algorithm'].unique()
            
            x = np.arange(len(instances))
            width = 0.25
            
            for i, algorithm in enumerate(algorithms):
                values = []
                for instance in instances:
                    inst_data = data[(data['instance_id'] == instance) & 
                                   (data['algorithm'] == algorithm)]
                    value = inst_data['value'].values[0] if len(inst_data) > 0 else 0
                    values.append(value)
                
                ax.bar(x + i * width, values, width, 
                      label=algorithm, 
                      color=self.colors.get(algorithm, None),
                      alpha=0.8)
            
            ax.set_xlabel('Instance', fontsize=12, fontweight='bold')
            ax.set_ylabel('Solution Value', fontsize=12, fontweight='bold')
            ax.set_title(f'{scale.upper()} Scale', fontsize=14, fontweight='bold')
            ax.set_xticks(x + width)
            ax.set_xticklabels([inst.replace(f'{scale}_', '') for inst in instances], 
                              rotation=45, ha='right')
            if idx == 2:  # Only show legend on last plot
                ax.legend(fontsize=9, loc='best', framealpha=0.9)
            ax.grid(True, alpha=0.3, axis='y')
        
        plt.suptitle('Solution Quality Comparison by Scale', 
                    fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        path = os.path.join(self.output_dir, 'solution_quality_comparison.png')
        plt.savefig(path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved to {path}")
        plt.close()
    
    def plot_quality_gap_heatmap(self):
        """Plot quality gap percentage for heuristics vs optimal."""
        print("Creating quality gap heatmap...")
        
        # Calculate gaps
        gaps = []
        
        for instance_id in self.df_success['instance_id'].unique():
            instance_data = self.df_success[self.df_success['instance_id'] == instance_id]
            
            # Get optimal (DP) value
            dp_data = instance_data[instance_data['algorithm'].str.contains('Dynamic Programming')]
            
            if len(dp_data) == 0:
                continue
            
            optimal_value = dp_data['value'].values[0]
            n_items = dp_data['n_items'].values[0]
            
            for _, row in instance_data.iterrows():
                if 'Dynamic Programming' not in row['algorithm']:
                    gap = ((optimal_value - row['value']) / optimal_value * 100) if optimal_value > 0 else 0
                    gaps.append({
                        'instance': instance_id,
                        'n_items': n_items,
                        'algorithm': row['algorithm'],
                        'gap_percent': gap
                    })
        
        if len(gaps) == 0:
            print("⚠ No gap data available (no DP solutions to compare)")
            return
        
        gap_df = pd.DataFrame(gaps)
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Create pivot table
        pivot = gap_df.pivot_table(values='gap_percent', 
                                   index='algorithm', 
                                   columns='n_items', 
                                   aggfunc='mean')
        
        # Create heatmap
        sns.heatmap(pivot, annot=True, fmt='.2f', cmap='RdYlGn_r', 
                   cbar_kws={'label': 'Quality Gap (%)'}, ax=ax,
                   linewidths=0.5, linecolor='gray')
        
        ax.set_title('Solution Quality Gap vs Optimal (Dynamic Programming)\nLower is Better', 
                    fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Number of Items (n)', fontsize=14, fontweight='bold')
        ax.set_ylabel('Algorithm', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        path = os.path.join(self.output_dir, 'quality_gap_heatmap.png')
        plt.savefig(path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved to {path}")
        plt.close()
    
    def plot_performance_tradeoff(self):
        """Plot performance tradeoff: execution time vs solution quality."""
        print("Creating performance tradeoff plot...")
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        scales = ['small', 'medium', 'large']
        
        for idx, scale in enumerate(scales):
            ax = axes[idx]
            data = self.df_success[self.df_success['scale'] == scale]
            
            if len(data) == 0:
                continue
            
            for algorithm in data['algorithm'].unique():
                algo_data = data[data['algorithm'] == algorithm]
                
                ax.scatter(algo_data['execution_time'], algo_data['value'],
                          s=150, alpha=0.7, 
                          color=self.colors.get(algorithm, None),
                          label=algorithm, 
                          edgecolors='black', linewidths=1)
            
            ax.set_xlabel('Execution Time (s)', fontsize=12, fontweight='bold')
            ax.set_ylabel('Solution Value', fontsize=12, fontweight='bold')
            ax.set_title(f'{scale.upper()} Scale', fontsize=14, fontweight='bold')
            ax.set_xscale('log')
            if idx == 2:
                ax.legend(fontsize=9, loc='best', framealpha=0.9)
            ax.grid(True, alpha=0.3)
        
        plt.suptitle('Performance Tradeoff: Speed vs Quality\n(Top-right is ideal: fast and high quality)', 
                    fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        path = os.path.join(self.output_dir, 'performance_tradeoff.png')
        plt.savefig(path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved to {path}")
        plt.close()
    
    def plot_algorithm_comparison_radar(self):
        """Create radar chart comparing algorithms on multiple metrics."""
        print("Creating algorithm comparison radar chart...")
        
        from math import pi
        
        # Calculate normalized metrics for each algorithm
        metrics = {}
        
        for algorithm in self.df_success['algorithm'].unique():
            data = self.df_success[self.df_success['algorithm'] == algorithm]
            
            # Calculate metrics (normalized to 0-1 scale, higher is better)
            avg_time = data['execution_time'].mean()
            avg_memory = data['memory_mb'].mean()
            avg_value = data['value'].mean()
            
            # Normalize (invert time and memory so higher is better)
            max_time = self.df_success['execution_time'].max()
            max_memory = self.df_success['memory_mb'].max()
            max_value = self.df_success['value'].max()
            
            metrics[algorithm] = {
                'Speed': 1 - (avg_time / max_time) if max_time > 0 else 0,
                'Memory Efficiency': 1 - (avg_memory / max_memory) if max_memory > 0 else 0,
                'Solution Quality': avg_value / max_value if max_value > 0 else 0,
                'Consistency': 1 - (data['value'].std() / data['value'].mean()) if data['value'].mean() > 0 else 0
            }
        
        # Create radar chart
        categories = list(list(metrics.values())[0].keys())
        N = len(categories)
        
        angles = [n / float(N) * 2 * pi for n in range(N)]
        angles += angles[:1]
        
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
        
        for algorithm, values in metrics.items():
            values_list = list(values.values())
            values_list += values_list[:1]
            
            ax.plot(angles, values_list, 'o-', linewidth=2.5, 
                   label=algorithm, color=self.colors.get(algorithm, None))
            ax.fill(angles, values_list, alpha=0.15, 
                   color=self.colors.get(algorithm, None))
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, fontsize=12)
        ax.set_ylim(0, 1)
        ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=10)
        ax.grid(True)
        
        plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=11)
        plt.title('Algorithm Comparison\nRadar Chart (Higher is Better)', 
                 fontsize=16, fontweight='bold', pad=30)
        
        plt.tight_layout()
        path = os.path.join(self.output_dir, 'algorithm_comparison_radar.png')
        plt.savefig(path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved to {path}")
        plt.close()
    
    def generate_all_plots(self):
        """Generate all visualization plots."""
        print("\n" + "="*80)
        print("STAGE 4: GENERATING VISUALIZATIONS")
        print("="*80 + "\n")
        
        if len(self.df_success) == 0:
            print("⚠ No successful benchmark results to visualize!")
            return
        
        self.plot_execution_time_vs_size()
        self.plot_memory_usage_vs_size()
        self.plot_solution_quality_comparison()
        self.plot_quality_gap_heatmap()
        self.plot_performance_tradeoff()
        self.plot_algorithm_comparison_radar()
        
        print("\n" + "="*80)
        print("STAGE 4 COMPLETE!")
        print("="*80)
        print(f"\nAll plots saved to: {self.output_dir}/")


def main():
    """Main execution function."""
    visualizer = BenchmarkVisualizer()
    visualizer.generate_all_plots()


if __name__ == "__main__":
    main()
