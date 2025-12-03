// Global State
let items = [];
let capacity = 10;
let dpTable = [];
let steps = [];
let currentStepIndex = 0;
let isPlaying = false;
let animationSpeed = 800;
let animationTimeout = null;

// DOM Elements
const capacityInput = document.getElementById('capacity');
const itemNameInput = document.getElementById('itemName');
const itemValueInput = document.getElementById('itemValue');
const itemWeightInput = document.getElementById('itemWeight');
const addItemBtn = document.getElementById('addItemBtn');
const itemsTableBody = document.getElementById('itemsTableBody');
const solveBtn = document.getElementById('solveBtn');
const resetBtn = document.getElementById('resetBtn');
const loadExampleBtn = document.getElementById('loadExampleBtn');

const visualizationSection = document.getElementById('visualizationSection');
const resultsSection = document.getElementById('resultsSection');
const dpGrid = document.getElementById('dpGrid');
const currentStepDiv = document.getElementById('currentStep');

const playBtn = document.getElementById('playBtn');
const pauseBtn = document.getElementById('pauseBtn');
const stepBtn = document.getElementById('stepBtn');
const resetVizBtn = document.getElementById('resetVizBtn');
const speedSlider = document.getElementById('speedSlider');
const speedLabel = document.getElementById('speedLabel');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadExampleData();
    setupEventListeners();
    updateItemsTable();
});

function setupEventListeners() {
    addItemBtn.addEventListener('click', addItem);
    solveBtn.addEventListener('click', solveKnapsack);
    resetBtn.addEventListener('click', reset);
    loadExampleBtn.addEventListener('click', loadExampleData);
    
    capacityInput.addEventListener('change', (e) => {
        capacity = parseInt(e.target.value);
    });
    
    playBtn.addEventListener('click', playAnimation);
    pauseBtn.addEventListener('click', pauseAnimation);
    stepBtn.addEventListener('click', stepAnimation);
    resetVizBtn.addEventListener('click', resetVisualization);
    
    speedSlider.addEventListener('input', (e) => {
        animationSpeed = parseInt(e.target.value);
        speedLabel.textContent = `${animationSpeed}ms`;
    });
    
    // Allow Enter key to add items
    [itemNameInput, itemValueInput, itemWeightInput].forEach(input => {
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') addItem();
        });
    });
}

function addItem() {
    const name = itemNameInput.value.trim() || `Item ${items.length + 1}`;
    const value = parseInt(itemValueInput.value);
    const weight = parseInt(itemWeightInput.value);
    
    if (!value || !weight || value <= 0 || weight <= 0) {
        alert('Please enter valid positive numbers for value and weight!');
        return;
    }
    
    items.push({ name, value, weight });
    updateItemsTable();
    
    // Reset inputs
    itemNameInput.value = 'Item';
    itemValueInput.value = '10';
    itemWeightInput.value = '2';
    itemNameInput.focus();
}

function deleteItem(index) {
    items.splice(index, 1);
    updateItemsTable();
}

function updateItemsTable() {
    if (items.length === 0) {
        itemsTableBody.innerHTML = `
            <tr>
                <td colspan="5" class="empty-state">
                    <div class="empty-state-icon">📦</div>
                    <div class="empty-state-text">No items added yet. Add your first item above!</div>
                </td>
            </tr>
        `;
        return;
    }
    
    itemsTableBody.innerHTML = items.map((item, index) => `
        <tr>
            <td><strong>${item.name}</strong></td>
            <td class="highlight-value">${item.value}</td>
            <td class="highlight-weight">${item.weight}</td>
            <td>${(item.value / item.weight).toFixed(2)}</td>
            <td>
                <button class="btn-delete" onclick="deleteItem(${index})">🗑️ Delete</button>
            </td>
        </tr>
    `).join('');
}

function loadExampleData() {
    items = [
        { name: 'Gold Watch', value: 60, weight: 5 },
        { name: 'Diamond Ring', value: 100, weight: 7 },
        { name: 'Silver Necklace', value: 40, weight: 3 },
        { name: 'Ruby Bracelet', value: 120, weight: 8 }
    ];
    capacity = 10;
    capacityInput.value = capacity;
    updateItemsTable();
}

function reset() {
    items = [];
    capacity = 10;
    capacityInput.value = capacity;
    updateItemsTable();
    visualizationSection.style.display = 'none';
    resultsSection.style.display = 'none';
}

// Main Knapsack Algorithm
function solveKnapsack() {
    if (items.length === 0) {
        alert('Please add at least one item!');
        return;
    }
    
    capacity = parseInt(capacityInput.value);
    
    if (capacity <= 0) {
        alert('Please enter a valid capacity!');
        return;
    }
    
    // Initialize DP table
    const n = items.length;
    dpTable = Array(n + 1).fill(null).map(() => Array(capacity + 1).fill(0));
    steps = [];
    
    // Generate steps for visualization
    generateDPSteps();
    
    // Show visualization section
    visualizationSection.style.display = 'block';
    visualizationSection.scrollIntoView({ behavior: 'smooth' });
    
    // Initialize grid
    initializeDPGrid();
    
    // Reset animation state
    currentStepIndex = 0;
    updateControls();
}

function generateDPSteps() {
    const n = items.length;
    
    // Initial step
    steps.push({
        type: 'init',
        message: 'Initializing DP table with base case: DP[0][w] = 0 for all w (0 items = 0 value)',
        i: 0,
        w: 0
    });
    
    // Fill DP table and record steps
    for (let i = 1; i <= n; i++) {
        const item = items[i - 1];
        
        for (let w = 0; w <= capacity; w++) {
            if (w === 0) {
                steps.push({
                    type: 'compute',
                    message: `Row ${i} (${item.name}): DP[${i}][${w}] = 0 (no capacity)`,
                    i: i,
                    w: w,
                    value: 0,
                    choice: 'skip'
                });
                dpTable[i][w] = 0;
            } else if (item.weight <= w) {
                const skip = dpTable[i - 1][w];
                const take = dpTable[i - 1][w - item.weight] + item.value;
                
                if (take > skip) {
                    dpTable[i][w] = take;
                    steps.push({
                        type: 'compute',
                        message: `DP[${i}][${w}]: Take ${item.name} (w=${item.weight}, v=${item.value})<br>
                                  Skip: ${skip}, Take: DP[${i-1}][${w-item.weight}] + ${item.value} = ${take}<br>
                                  <strong>Choose Take → ${take}</strong>`,
                        i: i,
                        w: w,
                        value: take,
                        choice: 'take',
                        itemName: item.name
                    });
                } else {
                    dpTable[i][w] = skip;
                    steps.push({
                        type: 'compute',
                        message: `DP[${i}][${w}]: Consider ${item.name} (w=${item.weight}, v=${item.value})<br>
                                  Skip: ${skip}, Take: ${item.weight > w ? 'too heavy' : dpTable[i - 1][w - item.weight] + ' + ' + item.value + ' = ' + take}<br>
                                  <strong>Choose Skip → ${skip}</strong>`,
                        i: i,
                        w: w,
                        value: skip,
                        choice: 'skip'
                    });
                }
            } else {
                dpTable[i][w] = dpTable[i - 1][w];
                steps.push({
                    type: 'compute',
                    message: `DP[${i}][${w}]: ${item.name} too heavy (${item.weight} > ${w})<br>
                              <strong>Choose Skip → ${dpTable[i][w]}</strong>`,
                    i: i,
                    w: w,
                    value: dpTable[i][w],
                    choice: 'skip'
                });
            }
        }
    }
    
    // Backtrack to find selected items
    const selectedItems = [];
    let i = n;
    let w = capacity;
    
    steps.push({
        type: 'backtrack-start',
        message: `Starting backtracking from DP[${n}][${capacity}] = ${dpTable[n][capacity]} to find selected items`,
        i: i,
        w: w
    });
    
    while (i > 0 && w > 0) {
        if (dpTable[i][w] !== dpTable[i - 1][w]) {
            selectedItems.push(i - 1);
            steps.push({
                type: 'backtrack',
                message: `DP[${i}][${w}] ≠ DP[${i-1}][${w}] → <strong>${items[i-1].name} is selected!</strong>`,
                i: i,
                w: w,
                selectedItem: i - 1
            });
            w -= items[i - 1].weight;
        } else {
            steps.push({
                type: 'backtrack',
                message: `DP[${i}][${w}] = DP[${i-1}][${w}] → ${items[i-1].name} not selected`,
                i: i,
                w: w
            });
        }
        i--;
    }
    
    steps.push({
        type: 'complete',
        message: '✅ Algorithm complete! Showing results...',
        selectedItems: selectedItems.reverse()
    });
}

function initializeDPGrid() {
    const n = items.length;
    let html = '';
    
    // Header row
    html += '<div class="dp-row">';
    html += '<div class="dp-cell header">Items / Weight</div>';
    for (let w = 0; w <= capacity; w++) {
        html += `<div class="dp-cell header">${w}</div>`;
    }
    html += '</div>';
    
    // Item rows
    for (let i = 0; i <= n; i++) {
        html += '<div class="dp-row">';
        const label = i === 0 ? '∅' : items[i - 1].name;
        html += `<div class="dp-cell header">${label}</div>`;
        
        for (let w = 0; w <= capacity; w++) {
            html += `<div class="dp-cell" id="cell-${i}-${w}">
                        <div class="dp-cell-value">-</div>
                     </div>`;
        }
        html += '</div>';
    }
    
    dpGrid.innerHTML = html;
}

function updateControls() {
    playBtn.disabled = isPlaying || currentStepIndex >= steps.length;
    pauseBtn.disabled = !isPlaying;
    stepBtn.disabled = isPlaying || currentStepIndex >= steps.length;
    resetVizBtn.disabled = isPlaying;
}

function playAnimation() {
    isPlaying = true;
    updateControls();
    runNextStep();
}

function pauseAnimation() {
    isPlaying = false;
    if (animationTimeout) {
        clearTimeout(animationTimeout);
        animationTimeout = null;
    }
    updateControls();
}

function stepAnimation() {
    if (currentStepIndex < steps.length) {
        executeStep(steps[currentStepIndex]);
        currentStepIndex++;
        updateControls();
    }
}

function runNextStep() {
    if (!isPlaying || currentStepIndex >= steps.length) {
        isPlaying = false;
        updateControls();
        return;
    }
    
    executeStep(steps[currentStepIndex]);
    currentStepIndex++;
    
    if (currentStepIndex < steps.length) {
        animationTimeout = setTimeout(runNextStep, animationSpeed);
    } else {
        isPlaying = false;
        updateControls();
    }
}

function executeStep(step) {
    currentStepDiv.innerHTML = step.message;
    currentStepDiv.classList.add('fade-in');
    
    setTimeout(() => currentStepDiv.classList.remove('fade-in'), 300);
    
    if (step.type === 'init') {
        // Fill first row with zeros
        for (let w = 0; w <= capacity; w++) {
            const cell = document.getElementById(`cell-0-${w}`);
            if (cell) {
                cell.querySelector('.dp-cell-value').textContent = '0';
                cell.classList.add('computed');
            }
        }
    } else if (step.type === 'compute') {
        const cell = document.getElementById(`cell-${step.i}-${step.w}`);
        if (cell) {
            cell.classList.add('computing');
            
            setTimeout(() => {
                cell.querySelector('.dp-cell-value').textContent = step.value;
                cell.classList.remove('computing');
                cell.classList.add('computed');
            }, 200);
        }
    } else if (step.type === 'backtrack') {
        const cell = document.getElementById(`cell-${step.i}-${step.w}`);
        if (cell) {
            cell.classList.add('selected-path');
        }
        
        if (step.selectedItem !== undefined) {
            // Highlight selected item in table
            const rows = itemsTableBody.querySelectorAll('tr');
            if (rows[step.selectedItem]) {
                rows[step.selectedItem].classList.add('selected');
            }
        }
    } else if (step.type === 'complete') {
        showResults(step.selectedItems);
    }
}

function showResults(selectedIndices) {
    const selectedItems = selectedIndices.map(i => items[i]);
    const totalValue = selectedItems.reduce((sum, item) => sum + item.value, 0);
    const totalWeight = selectedItems.reduce((sum, item) => sum + item.weight, 0);
    
    // Update results section
    document.getElementById('optimalValue').textContent = totalValue;
    document.getElementById('totalWeight').textContent = `${totalWeight} / ${capacity}`;
    
    const selectedItemsDiv = document.getElementById('selectedItems');
    if (selectedItems.length === 0) {
        selectedItemsDiv.innerHTML = '<div class="empty-state-text">No items selected</div>';
    } else {
        selectedItemsDiv.innerHTML = selectedItems.map(item => 
            `<div class="selected-item">${item.name} (v=${item.value}, w=${item.weight})</div>`
        ).join('');
    }
    
    // Update decision variables
    const decisionVarsDiv = document.getElementById('decisionVariables');
    decisionVarsDiv.innerHTML = items.map((item, index) => {
        const isSelected = selectedIndices.includes(index);
        return `<div class="decision-item ${isSelected ? 'selected' : 'not-selected'}">
                    x<sub>${index + 1}</sub> (${item.name}) = ${isSelected ? '1' : '0'}
                </div>`;
    }).join('');
    
    // Show results section
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function resetVisualization() {
    currentStepIndex = 0;
    isPlaying = false;
    if (animationTimeout) {
        clearTimeout(animationTimeout);
        animationTimeout = null;
    }
    
    // Clear table selections
    itemsTableBody.querySelectorAll('tr').forEach(row => {
        row.classList.remove('selected');
    });
    
    // Reset grid
    initializeDPGrid();
    
    // Reset step display
    currentStepDiv.textContent = 'Ready to start...';
    
    // Hide results
    resultsSection.style.display = 'none';
    
    updateControls();
}
