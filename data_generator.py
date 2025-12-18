"""
Stage 1: Data Benchmark Generation
Generates knapsack problem instances of various sizes
"""

import random
import json
import csv
import os
from typing import Dict, List, Tuple


def generate_knapsack_instance(n_items: int, max_weight: int, seed: int = None) -> Dict:
    """
    Generate a random knapsack problem instance.
    
    Args:
        n_items: Number of items to generate
        max_weight: Maximum capacity of the knapsack
        seed: Random seed for reproducibility
    
    Returns:
        Dictionary containing items (weights, values) and capacity
    """
    if seed is not None:
        random.seed(seed)
    
    weights = [random.randint(1, 50) for _ in range(n_items)]
    values = [random.randint(10, 100) for _ in range(n_items)]
    
    instance = {
        'n_items': n_items,
        'capacity': max_weight,
        'weights': weights,
        'values': values,
        'items': [{'id': i, 'weight': w, 'value': v, 'ratio': v/w} 
                  for i, (w, v) in enumerate(zip(weights, values))]
    }
    
    return instance


def generate_all_datasets() -> Dict[str, List[Dict]]:
    """
    Generate comprehensive benchmark datasets for all scales.
    
    Returns:
        Dictionary with 'small', 'medium', and 'large' categories
    """
    datasets = {
        'small': [],
        'medium': [],
        'large': []
    }
    
    # Small scale instances
    small_sizes = [25]
    for n in small_sizes:
        capacity = n * 10  # Capacity proportional to number of items
        instance = generate_knapsack_instance(n, capacity, seed=42 + n)
        instance['scale'] = 'small'
        instance['instance_id'] = f'small_n{n}'
        datasets['small'].append(instance)
        print(f"✓ Generated small instance: n={n}, capacity={capacity}")
    
    # Medium scale instances
    medium_sizes = [100, 200]
    for n in medium_sizes:
        capacity = n * 10
        instance = generate_knapsack_instance(n, capacity, seed=100 + n)
        instance['scale'] = 'medium'
        instance['instance_id'] = f'medium_n{n}'
        datasets['medium'].append(instance)
        print(f"✓ Generated medium instance: n={n}, capacity={capacity}")
    
    # Large scale instances
    large_sizes = [500]
    for n in large_sizes:
        capacity = n * 10
        instance = generate_knapsack_instance(n, capacity, seed=1000 + n)
        instance['scale'] = 'large'
        instance['instance_id'] = f'large_n{n}'
        datasets['large'].append(instance)
        print(f"✓ Generated large instance: n={n}, capacity={capacity}")
    
    return datasets


def save_datasets(datasets: Dict[str, List[Dict]], output_dir: str = 'benchmark_data'):
    """
    Save generated datasets to JSON and CSV formats.
    
    Args:
        datasets: Dictionary containing all generated datasets
        output_dir: Directory to save the datasets
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Save as JSON (complete data)
    json_path = os.path.join(output_dir, 'knapsack_instances.json')
    with open(json_path, 'w') as f:
        json.dump(datasets, f, indent=2)
    print(f"\n✓ Saved complete datasets to {json_path}")
    
    # Save summary as CSV
    csv_path = os.path.join(output_dir, 'instances_summary.csv')
    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Instance ID', 'Scale', 'N Items', 'Capacity', 
                        'Total Weight', 'Total Value', 'Avg Value/Weight'])
        
        for scale in ['small', 'medium', 'large']:
            for instance in datasets[scale]:
                total_weight = sum(instance['weights'])
                total_value = sum(instance['values'])
                avg_ratio = sum(item['ratio'] for item in instance['items']) / len(instance['items'])
                
                writer.writerow([
                    instance['instance_id'],
                    scale,
                    instance['n_items'],
                    instance['capacity'],
                    total_weight,
                    total_value,
                    f"{avg_ratio:.2f}"
                ])
    
    print(f"✓ Saved summary to {csv_path}")
    
    # Save individual instances for easy loading
    for scale in datasets:
        for instance in datasets[scale]:
            instance_path = os.path.join(output_dir, f"{instance['instance_id']}.json")
            with open(instance_path, 'w') as f:
                json.dump(instance, f, indent=2)
    
    print(f"✓ Saved {sum(len(datasets[s]) for s in datasets)} individual instance files")


def load_datasets(data_dir: str = 'benchmark_data') -> Dict[str, List[Dict]]:
    """
    Load previously generated datasets from JSON file.
    
    Args:
        data_dir: Directory containing the datasets
    
    Returns:
        Dictionary with all datasets
    """
    json_path = os.path.join(data_dir, 'knapsack_instances.json')
    
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Dataset file not found: {json_path}")
    
    with open(json_path, 'r') as f:
        datasets = json.load(f)
    
    print(f"✓ Loaded datasets from {json_path}")
    return datasets


def print_dataset_statistics(datasets: Dict[str, List[Dict]]):
    """
    Print comprehensive statistics about generated datasets.
    
    Args:
        datasets: Dictionary containing all datasets
    """
    print("\n" + "="*80)
    print("DATASET STATISTICS")
    print("="*80)
    
    for scale in ['small', 'medium', 'large']:
        print(f"\n{scale.upper()} SCALE:")
        print("-" * 60)
        
        for instance in datasets[scale]:
            n = instance['n_items']
            cap = instance['capacity']
            total_val = sum(instance['values'])
            total_weight = sum(instance['weights'])
            avg_ratio = sum(item['ratio'] for item in instance['items']) / len(instance['items'])
            
            print(f"  Instance: {instance['instance_id']}")
            print(f"    Items: {n:,} | Capacity: {cap:,}")
            print(f"    Total Value: {total_val:,} | Total Weight: {total_weight:,}")
            print(f"    Avg Value/Weight Ratio: {avg_ratio:.3f}")
            print()


if __name__ == "__main__":
    print("="*80)
    print("STAGE 1: DATA BENCHMARK GENERATION")
    print("="*80)
    print("\nGenerating knapsack problem instances...")
    print("-" * 80)
    
    # Generate all datasets
    datasets = generate_all_datasets()
    
    # Save to files
    print("\n" + "-" * 80)
    save_datasets(datasets)
    
    # Print statistics
    print_dataset_statistics(datasets)
    
    print("\n" + "="*80)
    print("STAGE 1 COMPLETE!")
    print("="*80)
    print(f"\nTotal instances generated: {sum(len(datasets[s]) for s in datasets)}")
    print("  - Small scale: 3 instances (n=10, 25, 50)")
    print("  - Medium scale: 3 instances (n=100, 200, 500)")
    print("  - Large scale: 2 instances (n=1000, 2000)")
    print("\nDatasets saved to 'benchmark_data/' directory")
