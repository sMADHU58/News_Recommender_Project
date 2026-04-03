document.addEventListener('DOMContentLoaded', () => {
    const rulesBody = document.getElementById('rules-body');

    // --- Part 1: Fetch and display the Live Rules Table ---
    async function fetchMinedRules() {
        try {
            rulesBody.innerHTML = '<tr><td colspan="4" style="text-align:center;">Mining rules...</td></tr>';
            
            const response = await fetch('http://127.0.0.1:5000/api/rules');
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            
            const liveRules = await response.json();
            rulesBody.innerHTML = '';
            
            populateTable(liveRules);
            
            // NEW: Draw the Chart.js graph using the live data!
            if(document.getElementById('ruleChart')) {
                drawChart(liveRules);
            }
            
        } catch (error) {
            console.error("Failed to fetch rules:", error);
            rulesBody.innerHTML = '<tr><td colspan="4" style="text-align:center; color: #ef4444;">Error: Ensure Python backend is running on port 5000.</td></tr>';
        }
    }

    function populateTable(rules) {
        rules.forEach((rule, index) => {
            setTimeout(() => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${rule.antecedent}</td>
                    <td>${rule.consequent}</td>
                    <td>${rule.confidence}</td>
                    <td style="color: #4ade80;">${rule.lift}</td>
                `;
                rulesBody.appendChild(row);
            }, index * 400);
        });
    }

    fetchMinedRules();

    // --- Part 2: Recommendation Simulator Logic ---
    const articleButtons = document.querySelectorAll('.article-btn');
    const recResultBox = document.getElementById('rec-result');
    const recTitle = document.getElementById('rec-title');
    const recConfidence = document.getElementById('rec-confidence');

    articleButtons.forEach(button => {
        button.addEventListener('click', async (e) => {
            const articleName = e.target.getAttribute('data-article');
            
            // Show loading state
            recResultBox.style.display = 'flex';
            recTitle.innerText = "Analyzing patterns...";
            recTitle.style.color = "#94a3b8";
            recConfidence.innerText = "";

            try {
                const response = await fetch(`http://127.0.0.1:5000/api/recommend?article=${encodeURIComponent(articleName)}`);
                const data = await response.json();

                // Update the UI with the AI recommendation
                recTitle.innerText = data.recommended;
                recTitle.style.color = "#60a5fa"; 
                recConfidence.innerText = `Prediction Confidence: ${data.confidence}`;
                
            } catch (error) {
                recTitle.innerText = "Error connecting to AI";
                recTitle.style.color = "#ef4444";
            }
        });
    });

    // --- Part 3: Chart.js Graph Logic ---
    let myChart = null;

    function drawChart(rules) {
        const ctx = document.getElementById('ruleChart').getContext('2d');

        // Extract labels (e.g., "Movies ➡️ Celebrity") and data (e.g., 100)
        const labels = rules.map(rule => `${rule.antecedent} ➡️ ${rule.consequent}`);
        const dataValues = rules.map(rule => parseInt(rule.confidence.replace('%', '')));

        // Destroy previous chart if it exists to prevent overlap glitches
        if (myChart) {
            myChart.destroy();
        }

        // Configure and draw the Chart
        myChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Prediction Confidence (%)',
                    data: dataValues,
                    backgroundColor: 'rgba(37, 99, 235, 0.6)', // Theme Blue
                    borderColor: 'rgba(96, 165, 250, 1)',      // Lighter border
                    borderWidth: 1,
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                color: '#94a3b8',
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        grid: { color: '#1e293b' },
                        ticks: { color: '#94a3b8' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#f8fafc' } 
                    }
                },
                plugins: {
                    legend: { labels: { color: '#f8fafc' } }
                }
            }
        });
    }
});