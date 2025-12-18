"""
Stage 2: Algorithm Implementations
Three approaches to solve the 0/1 Knapsack Problem:
1. Dynamic Programming (Exact)
2. Ant Colony Optimization (Metaheuristic)
3. Genetic Algorithm (Metaheuristic)
"""

import time
import tracemalloc
import random
from typing import List, Tuple, Dict
import copy


class KnapsackSolver:
    """Base class for knapsack solvers with performance tracking."""
    
    def __init__(self, name: str):
        self.name = name
        self.execution_time = 0.0
        self.memory_used = 0.0
        self.solution_value = 0
        self.selected_items = []
    
    def solve(self, weights: List[int], values: List[int], capacity: int) -> Dict:
        """
        Solve the knapsack problem and track performance metrics.
        
        Returns:
            Dictionary with solution details and performance metrics
        """
        # Start tracking
        tracemalloc.start()
        start_time = time.time()
        
        # Run the algorithm
        self.solution_value, self.selected_items = self._solve_impl(weights, values, capacity)
        
        # Stop tracking
        self.execution_time = time.time() - start_time
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        self.memory_used = peak / (1024 * 1024)  # Convert to MB
        
        return {
            'algorithm': self.name,
            'value': self.solution_value,
            'selected_items': self.selected_items,
            'execution_time': self.execution_time,
            'memory_mb': self.memory_used,
            'n_items_selected': len(self.selected_items)
        }
    
    def _solve_impl(self, weights: List[int], values: List[int], capacity: int) -> Tuple[int, List[int]]:
        """Implementation of the specific algorithm. To be overridden."""
        raise NotImplementedError


class DynamicProgrammingSolver(KnapsackSolver):
    """
    Exact Algorithm: Dynamic Programming O(n·W)
    Guaranteed to find the optimal solution.
    """
    
    def __init__(self):
        super().__init__("Dynamic Programming (Exact)")
    
    def _solve_impl(self, weights: List[int], values: List[int], capacity: int) -> Tuple[int, List[int]]:
        n = len(weights)
        
        # Create DP table
        dp = [[0 for _ in range(capacity + 1)] for _ in range(n + 1)]
        
        # Fill DP table
        for i in range(1, n + 1):
            for w in range(capacity + 1):
                # Don't take item i-1
                dp[i][w] = dp[i-1][w]
                
                # Take item i-1 if possible
                if weights[i-1] <= w:
                    dp[i][w] = max(dp[i][w], dp[i-1][w - weights[i-1]] + values[i-1])
        
        # Backtrack to find selected items
        selected = []
        w = capacity
        for i in range(n, 0, -1):
            if dp[i][w] != dp[i-1][w]:
                selected.append(i-1)
                w -= weights[i-1]
        
        selected.reverse()
        optimal_value = dp[n][capacity]
        
        return optimal_value, selected


class AntColonyOptimizationSolver(KnapsackSolver):
    """
    Metaheuristic: Ant Colony Optimization (ACO)
    Bio-inspired algorithm based on ant foraging behavior.
    Uses pheromone trails to guide search for optimal solutions.
    """
    
    def __init__(self, n_ants=30, n_iterations=50, alpha=1.0, beta=2.0, evaporation_rate=0.5, q=100):
        super().__init__("Ant Colony Optimization")
        self.n_ants = n_ants
        self.n_iterations = n_iterations
        self.alpha = alpha  # Pheromone importance
        self.beta = beta    # Heuristic importance (value/weight ratio)
        self.evaporation_rate = evaporation_rate
        self.q = q  # Pheromone deposit factor
    
    def _solve_impl(self, weights: List[int], values: List[int], capacity: int) -> Tuple[int, List[int]]:
        n = len(weights)
        
        # Adjust parameters based on problem size
        if n > 500:
            # Use faster parameters for large instances
            n_iterations = min(self.n_iterations, 20)
            n_ants = min(self.n_ants, 15)
        else:
            n_iterations = self.n_iterations
            n_ants = self.n_ants
        
        # Initialize pheromone matrix
        pheromones = [1.0] * n
        
        # Calculate heuristic information (value/weight ratio)
        heuristics = [values[i] / weights[i] if weights[i] > 0 else 0 for i in range(n)]
        
        best_solution = []
        best_value = 0
        no_improvement = 0
        
        for iteration in range(n_iterations):
            # Each ant constructs a solution
            solutions = []
            for ant in range(n_ants):
                solution = self._construct_solution(n, weights, values, capacity, pheromones, heuristics)
                solutions.append(solution)
                
                # Update best solution
                if solution['value'] > best_value:
                    best_value = solution['value']
                    best_solution = solution['items'].copy()
                    no_improvement = 0
                else:
                    no_improvement += 1
            
            # Early stopping if no improvement
            if no_improvement > n_ants * 3:
                break
            
            # Update pheromones
            pheromones = self._update_pheromones(pheromones, solutions, n)
        
        return best_value, best_solution
    
    def _construct_solution(self, n: int, weights: List[int], values: List[int], 
                          capacity: int, pheromones: List[float], 
                          heuristics: List[float]) -> Dict:
        """Construct a solution using probabilistic selection."""
        selected = []
        total_weight = 0
        total_value = 0
        available_items = list(range(n))
        
        while available_items:
            # Calculate probabilities for each available item
            probabilities = []
            for item in available_items:
                if total_weight + weights[item] <= capacity:
                    # Probability based on pheromone and heuristic
                    prob = (pheromones[item] ** self.alpha) * (heuristics[item] ** self.beta)
                    probabilities.append((item, prob))
            
            if not probabilities:
                break
            
            # Normalize probabilities
            total_prob = sum(p[1] for p in probabilities)
            if total_prob == 0:
                break
            
            probabilities = [(item, prob / total_prob) for item, prob in probabilities]
            
            # Select item based on probabilities
            rand = random.random()
            cumulative = 0
            selected_item = probabilities[0][0]
            
            for item, prob in probabilities:
                cumulative += prob
                if rand <= cumulative:
                    selected_item = item
                    break
            
            # Add selected item
            selected.append(selected_item)
            total_weight += weights[selected_item]
            total_value += values[selected_item]
            available_items.remove(selected_item)
        
        selected.sort()
        return {'items': selected, 'value': total_value, 'weight': total_weight}
    
    def _update_pheromones(self, pheromones: List[float], solutions: List[Dict], n: int) -> List[float]:
        """Update pheromone trails based on solutions quality."""
        # Evaporation
        pheromones = [p * (1 - self.evaporation_rate) for p in pheromones]
        
        # Deposit pheromones
        for solution in solutions:
            if solution['value'] > 0:
                deposit = self.q / solution['weight'] if solution['weight'] > 0 else 0
                for item in solution['items']:
                    pheromones[item] += deposit * solution['value']
        
        return pheromones


class GeneticAlgorithmSolver(KnapsackSolver):
    """
    Metaheuristic: Genetic Algorithm
    Population-based stochastic optimization.
    """
    
    def __init__(self, population_size=100, generations=100, mutation_rate=0.01):
        super().__init__("Genetic Algorithm (Metaheuristic)")
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
    
    def _solve_impl(self, weights: List[int], values: List[int], capacity: int) -> Tuple[int, List[int]]:
        n = len(weights)
        
        # Initialize population
        population = self._initialize_population(n)
        
        best_fitness = 0
        best_solution = []
        
        for generation in range(self.generations):
            # Evaluate fitness
            fitness_scores = [self._fitness(ind, weights, values, capacity) 
                            for ind in population]
            
            # Track best solution
            max_fitness = max(fitness_scores)
            if max_fitness > best_fitness:
                best_fitness = max_fitness
                best_idx = fitness_scores.index(max_fitness)
                best_solution = [i for i, gene in enumerate(population[best_idx]) if gene == 1]
            
            # Selection
            parents = self._selection(population, fitness_scores)
            
            # Crossover
            offspring = self._crossover(parents)
            
            # Mutation
            offspring = self._mutation(offspring)
            
            # Replace population
            population = offspring
        
        return best_fitness, best_solution
    
    def _initialize_population(self, n: int) -> List[List[int]]:
        """Create initial random population."""
        return [[random.randint(0, 1) for _ in range(n)] 
                for _ in range(self.population_size)]
    
    def _fitness(self, individual: List[int], weights: List[int], 
                 values: List[int], capacity: int) -> int:
        """Calculate fitness (total value if valid, 0 if over capacity)."""
        total_weight = sum(w * gene for w, gene in zip(weights, individual))
        total_value = sum(v * gene for v, gene in zip(values, individual))
        
        # Penalty for exceeding capacity
        if total_weight > capacity:
            return 0
        
        return total_value
    
    def _selection(self, population: List[List[int]], 
                   fitness_scores: List[int]) -> List[List[int]]:
        """Tournament selection."""
        parents = []
        for _ in range(self.population_size):
            # Tournament of size 3
            tournament = random.sample(list(zip(population, fitness_scores)), 3)
            winner = max(tournament, key=lambda x: x[1])
            parents.append(copy.deepcopy(winner[0]))
        return parents
    
    def _crossover(self, parents: List[List[int]]) -> List[List[int]]:
        """Single-point crossover."""
        offspring = []
        for i in range(0, len(parents), 2):
            parent1 = parents[i]
            parent2 = parents[i + 1] if i + 1 < len(parents) else parents[0]
            
            # Crossover point
            point = random.randint(1, len(parent1) - 1)
            
            child1 = parent1[:point] + parent2[point:]
            child2 = parent2[:point] + parent1[point:]
            
            offspring.extend([child1, child2])
        
        return offspring[:self.population_size]
    
    def _mutation(self, offspring: List[List[int]]) -> List[List[int]]:
        """Bit-flip mutation."""
        for individual in offspring:
            for i in range(len(individual)):
                if random.random() < self.mutation_rate:
                    individual[i] = 1 - individual[i]
        return offspring





def test_algorithms():
    """Test all algorithms on a small example."""
    print("="*80)
    print("TESTING ALGORITHMS")
    print("="*80)
    
    # Small test case
    weights = [2, 3, 4, 5]
    values = [3, 4, 5, 6]
    capacity = 8
    
    print(f"\nTest Case:")
    print(f"  Weights: {weights}")
    print(f"  Values: {values}")
    print(f"  Capacity: {capacity}")
    print("\n" + "-"*80)
    
    algorithms = [
        DynamicProgrammingSolver(),
        AntColonyOptimizationSolver(n_ants=20, n_iterations=30),
        GeneticAlgorithmSolver(population_size=50, generations=50)
    ]
    
    for solver in algorithms:
        result = solver.solve(weights, values, capacity)
        print(f"\n{result['algorithm']}:")
        print(f"  Optimal Value: {result['value']}")
        print(f"  Selected Items: {result['selected_items']}")
        print(f"  Execution Time: {result['execution_time']:.6f} seconds")
        print(f"  Memory Used: {result['memory_mb']:.4f} MB")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    test_algorithms()
