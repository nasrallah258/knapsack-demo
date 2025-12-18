"""
Stage 5: Interpretation and Analysis
Comprehensive analysis and interpretation of benchmark results.
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime
from typing import Dict, List, Tuple


class BenchmarkAnalyzer:
    """Analyze and interpret benchmark results."""
    
    def __init__(self, results_csv: str = 'benchmark_results/latest_results.csv'):
        self.df = pd.read_csv(results_csv)
        self.df_success = self.df[self.df['status'] == 'success'].copy()
        
        self.insights = {
            'efficiency': {},
            'scalability': {},
            'quality': {},
            'recommendations': []
        }
    
    def analyze_efficiency(self) -> Dict:
        """Analyze which algorithm is most efficient for different scales."""
        print("Analyzing algorithm efficiency...")
        
        efficiency_results = {}
        
        for scale in ['small', 'medium', 'large']:
            scale_data = self.df_success[self.df_success['scale'] == scale]
            
            if len(scale_data) == 0:
                continue
            
            # Calculate average metrics
            stats = scale_data.groupby('algorithm').agg({
                'execution_time': ['mean', 'std', 'min', 'max'],
                'memory_mb': ['mean', 'std'],
                'value': ['mean', 'std']
            }).round(6)
            
            # Find best performer
            avg_times = scale_data.groupby('algorithm')['execution_time'].mean()
            fastest = avg_times.idxmin()
            
            avg_memory = scale_data.groupby('algorithm')['memory_mb'].mean()
            most_efficient_memory = avg_memory.idxmin()
            
            efficiency_results[scale] = {
                'fastest_algorithm': fastest,
                'fastest_time': avg_times[fastest],
                'most_memory_efficient': most_efficient_memory,
                'lowest_memory': avg_memory[most_efficient_memory],
                'detailed_stats': stats
            }
        
        self.insights['efficiency'] = efficiency_results
        return efficiency_results
    
    def analyze_scalability(self) -> Dict:
        """Analyze at what point DP becomes too slow or memory-intensive."""
        print("Analyzing algorithm scalability...")
        
        scalability_results = {}
        
        for algorithm in self.df_success['algorithm'].unique():
            algo_data = self.df_success[self.df_success['algorithm'] == algorithm].sort_values('n_items')
            
            if len(algo_data) < 2:
                continue
            
            # Calculate growth rates
            sizes = algo_data['n_items'].values
            times = algo_data['execution_time'].values
            memories = algo_data['memory_mb'].values
            
            # Time complexity analysis
            time_growth = []
            for i in range(1, len(times)):
                if times[i-1] > 0:
                    growth = times[i] / times[i-1]
                    size_ratio = sizes[i] / sizes[i-1]
                    time_growth.append((size_ratio, growth))
            
            # Memory complexity analysis
            memory_growth = []
            for i in range(1, len(memories)):
                if memories[i-1] > 0:
                    growth = memories[i] / memories[i-1]
                    size_ratio = sizes[i] / sizes[i-1]
                    memory_growth.append((size_ratio, growth))
            
            # Find threshold where performance degrades significantly
            threshold_n = None
            threshold_time = 1.0  # 1 second threshold
            
            for _, row in algo_data.iterrows():
                if row['execution_time'] > threshold_time:
                    threshold_n = row['n_items']
                    break
            
            scalability_results[algorithm] = {
                'max_tested_size': int(sizes[-1]),
                'max_execution_time': float(times[-1]),
                'max_memory_mb': float(memories[-1]),
                'avg_time_growth_rate': np.mean([g for _, g in time_growth]) if time_growth else 0,
                'avg_memory_growth_rate': np.mean([g for _, g in memory_growth]) if memory_growth else 0,
                'threshold_1sec': threshold_n if threshold_n else 'Not reached',
                'is_practical_for_large': bool(sizes[-1] >= 1000 and times[-1] < 10.0)
            }
        
        self.insights['scalability'] = scalability_results
        return scalability_results
    
    def analyze_quality_gap(self) -> Dict:
        """Calculate average quality loss of heuristics vs exact solution."""
        print("Analyzing solution quality gaps...")
        
        quality_results = {
            'by_algorithm': {},
            'by_scale': {},
            'detailed_gaps': []
        }
        
        # Calculate gaps for each instance
        for instance_id in self.df_success['instance_id'].unique():
            instance_data = self.df_success[self.df_success['instance_id'] == instance_id]
            
            # Get optimal (DP) value
            dp_data = instance_data[instance_data['algorithm'].str.contains('Dynamic Programming')]
            
            if len(dp_data) == 0:
                continue
            
            optimal_value = dp_data['value'].values[0]
            n_items = dp_data['n_items'].values[0]
            scale = dp_data['scale'].values[0]
            
            for _, row in instance_data.iterrows():
                if 'Dynamic Programming' not in row['algorithm']:
                    gap = ((optimal_value - row['value']) / optimal_value * 100) if optimal_value > 0 else 0
                    
                    quality_results['detailed_gaps'].append({
                        'instance': instance_id,
                        'n_items': n_items,
                        'scale': scale,
                        'algorithm': row['algorithm'],
                        'optimal_value': optimal_value,
                        'found_value': row['value'],
                        'gap_percent': gap,
                        'execution_time': row['execution_time']
                    })
        
        # Aggregate by algorithm
        gap_df = pd.DataFrame(quality_results['detailed_gaps'])
        
        if len(gap_df) > 0:
            for algorithm in gap_df['algorithm'].unique():
                algo_gaps = gap_df[gap_df['algorithm'] == algorithm]
                
                quality_results['by_algorithm'][algorithm] = {
                    'avg_gap_percent': float(algo_gaps['gap_percent'].mean()),
                    'std_gap_percent': float(algo_gaps['gap_percent'].std()),
                    'min_gap_percent': float(algo_gaps['gap_percent'].min()),
                    'max_gap_percent': float(algo_gaps['gap_percent'].max()),
                    'avg_speedup_vs_dp': float(
                        self.df_success[self.df_success['algorithm'].str.contains('Dynamic Programming')]['execution_time'].mean() /
                        self.df_success[self.df_success['algorithm'] == algorithm]['execution_time'].mean()
                    ) if len(self.df_success[self.df_success['algorithm'] == algorithm]) > 0 else 0
                }
            
            # Aggregate by scale
            for scale in gap_df['scale'].unique():
                scale_gaps = gap_df[gap_df['scale'] == scale]
                
                quality_results['by_scale'][scale] = {
                    'avg_gap_percent': float(scale_gaps['gap_percent'].mean()),
                    'num_instances': len(scale_gaps['instance'].unique())
                }
        
        self.insights['quality'] = quality_results
        return quality_results
    
    def generate_recommendations(self):
        """Generate practical recommendations based on analysis."""
        print("Generating recommendations...")
        
        recommendations = []
        
        # Efficiency recommendations
        if 'large' in self.insights['efficiency']:
            fastest = self.insights['efficiency']['large']['fastest_algorithm']
            recommendations.append(
                f"🎯 For large instances (n≥1000): Use **{fastest}** "
                f"(avg time: {self.insights['efficiency']['large']['fastest_time']:.4f}s)"
            )
        
        if 'small' in self.insights['efficiency']:
            recommendations.append(
                "🎯 For small instances (n≤50): Use **Dynamic Programming** for guaranteed optimal solution"
            )
        
        # Scalability recommendations
        dp_scalability = self.insights['scalability'].get('Dynamic Programming (Exact)', {})
        if dp_scalability:
            threshold = dp_scalability.get('threshold_1sec', 'Not reached')
            if isinstance(threshold, int):
                recommendations.append(
                    f"⚠️ Dynamic Programming becomes slow (>1s) at n≥{threshold}"
                )
            
            max_memory = dp_scalability.get('max_memory_mb', 0)
            if max_memory > 100:
                recommendations.append(
                    f"⚠️ Dynamic Programming memory usage can exceed {max_memory:.1f} MB for large instances"
                )
        
        # Quality recommendations
        if self.insights['quality'].get('by_algorithm'):
            for algo, stats in self.insights['quality']['by_algorithm'].items():
                avg_gap = stats['avg_gap_percent']
                speedup = stats['avg_speedup_vs_dp']
                
                if avg_gap < 5:
                    recommendations.append(
                        f"✅ **{algo}** provides excellent quality (avg gap: {avg_gap:.2f}%) "
                        f"with {speedup:.1f}x speedup vs DP"
                    )
                elif avg_gap < 15:
                    recommendations.append(
                        f"⚡ **{algo}** offers good tradeoff (avg gap: {avg_gap:.2f}%) "
                        f"with {speedup:.1f}x speedup vs DP"
                    )
                else:
                    recommendations.append(
                        f"⚠️ **{algo}** has significant quality loss (avg gap: {avg_gap:.2f}%) "
                        f"despite {speedup:.1f}x speedup"
                    )
        
        # General recommendations
        recommendations.extend([
            "",
            "📋 **General Guidelines:**",
            "  • Use DP for n < 500 when optimal solution is required",
            "  • Use Greedy for n > 1000 when speed is critical and ~10% gap is acceptable",
            "  • Use Genetic Algorithm for n > 500 when better quality than Greedy is needed",
            "  • Consider problem-specific constraints (time limits, memory limits) in production"
        ])
        
        self.insights['recommendations'] = recommendations
        return recommendations
    
    def create_summary_table(self) -> pd.DataFrame:
        """Create comprehensive summary table."""
        print("Creating summary table...")
        
        summary_data = []
        
        for algorithm in self.df_success['algorithm'].unique():
            algo_data = self.df_success[self.df_success['algorithm'] == algorithm]
            
            row = {
                'Algorithm': algorithm,
                'Avg Time (s)': algo_data['execution_time'].mean(),
                'Std Time (s)': algo_data['execution_time'].std(),
                'Avg Memory (MB)': algo_data['memory_mb'].mean(),
                'Avg Value': algo_data['value'].mean(),
                'Min Size Tested': algo_data['n_items'].min(),
                'Max Size Tested': algo_data['n_items'].max(),
                'Num Instances': len(algo_data)
            }
            
            # Add quality gap if available
            if algorithm in self.insights['quality'].get('by_algorithm', {}):
                row['Avg Quality Gap (%)'] = self.insights['quality']['by_algorithm'][algorithm]['avg_gap_percent']
            
            summary_data.append(row)
        
        summary_df = pd.DataFrame(summary_data)
        summary_df = summary_df.round(4)
        
        return summary_df
    
    def generate_report(self, output_dir: str = 'benchmark_results'):
        """Generate comprehensive analysis report."""
        print("\n" + "="*80)
        print("STAGE 5: INTERPRETATION AND ANALYSIS")
        print("="*80 + "\n")
        
        # Run all analyses
        self.analyze_efficiency()
        self.analyze_scalability()
        self.analyze_quality_gap()
        self.generate_recommendations()
        
        # Create report content
        report_lines = []
        report_lines.append("="*80)
        report_lines.append("KNAPSACK ALGORITHM BENCHMARK - COMPREHENSIVE ANALYSIS REPORT")
        report_lines.append("="*80)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        # Summary Table
        report_lines.append("="*80)
        report_lines.append("1. SUMMARY TABLE")
        report_lines.append("="*80)
        summary_df = self.create_summary_table()
        report_lines.append(summary_df.to_string(index=False))
        report_lines.append("")
        
        # Efficiency Analysis
        report_lines.append("="*80)
        report_lines.append("2. EFFICIENCY ANALYSIS")
        report_lines.append("="*80)
        report_lines.append("\nQuestion: Which algorithm is most efficient for large instances?\n")
        
        for scale, results in self.insights['efficiency'].items():
            report_lines.append(f"{scale.upper()} Scale:")
            report_lines.append(f"  Fastest: {results['fastest_algorithm']}")
            report_lines.append(f"  Avg Time: {results['fastest_time']:.6f} seconds")
            report_lines.append(f"  Most Memory Efficient: {results['most_memory_efficient']}")
            report_lines.append(f"  Avg Memory: {results['lowest_memory']:.4f} MB")
            report_lines.append("")
        
        # Scalability Analysis
        report_lines.append("="*80)
        report_lines.append("3. SCALABILITY ANALYSIS")
        report_lines.append("="*80)
        report_lines.append("\nQuestion: At what point does DP become too slow/memory-intensive?\n")
        
        for algorithm, results in self.insights['scalability'].items():
            report_lines.append(f"{algorithm}:")
            report_lines.append(f"  Max Tested Size: {results['max_tested_size']} items")
            report_lines.append(f"  Max Execution Time: {results['max_execution_time']:.4f} seconds")
            report_lines.append(f"  Max Memory Usage: {results['max_memory_mb']:.2f} MB")
            report_lines.append(f"  Avg Time Growth Rate: {results['avg_time_growth_rate']:.2f}x per size increase")
            report_lines.append(f"  Avg Memory Growth Rate: {results['avg_memory_growth_rate']:.2f}x per size increase")
            report_lines.append(f"  Threshold (1 sec): n={results['threshold_1sec']}")
            report_lines.append(f"  Practical for Large Scale: {results['is_practical_for_large']}")
            report_lines.append("")
        
        # Quality Gap Analysis
        report_lines.append("="*80)
        report_lines.append("4. SOLUTION QUALITY ANALYSIS")
        report_lines.append("="*80)
        report_lines.append("\nQuestion: What is the average quality loss of heuristics vs optimal?\n")
        
        if self.insights['quality'].get('by_algorithm'):
            for algorithm, stats in self.insights['quality']['by_algorithm'].items():
                report_lines.append(f"{algorithm}:")
                report_lines.append(f"  Average Gap: {stats['avg_gap_percent']:.2f}%")
                report_lines.append(f"  Std Dev Gap: {stats['std_gap_percent']:.2f}%")
                report_lines.append(f"  Min Gap: {stats['min_gap_percent']:.2f}%")
                report_lines.append(f"  Max Gap: {stats['max_gap_percent']:.2f}%")
                report_lines.append(f"  Speedup vs DP: {stats['avg_speedup_vs_dp']:.1f}x faster")
                report_lines.append("")
            
            report_lines.append("\nGap by Scale:")
            for scale, stats in self.insights['quality']['by_scale'].items():
                report_lines.append(f"  {scale.upper()}: {stats['avg_gap_percent']:.2f}% average gap")
        else:
            report_lines.append("  No quality gap data available (DP not run on all instances)")
        
        report_lines.append("")
        
        # Recommendations
        report_lines.append("="*80)
        report_lines.append("5. RECOMMENDATIONS")
        report_lines.append("="*80)
        report_lines.append("")
        for rec in self.insights['recommendations']:
            report_lines.append(rec)
        
        report_lines.append("")
        report_lines.append("="*80)
        report_lines.append("END OF REPORT")
        report_lines.append("="*80)
        
        # Save report
        report_text = "\n".join(report_lines)
        
        # Print to console
        print(report_text)
        
        # Save to file
        report_path = os.path.join(output_dir, 'analysis_report.txt')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_text)
        print(f"\n✓ Report saved to {report_path}")
        
        # Save summary table as CSV
        summary_path = os.path.join(output_dir, 'summary_table.csv')
        summary_df.to_csv(summary_path, index=False)
        print(f"✓ Summary table saved to {summary_path}")
        
        print("\n" + "="*80)
        print("STAGE 5 COMPLETE!")
        print("="*80)


def main():
    """Main execution function."""
    analyzer = BenchmarkAnalyzer()
    analyzer.generate_report()


if __name__ == "__main__":
    main()
