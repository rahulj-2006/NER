document.addEventListener('DOMContentLoaded', () => {
    const extractBtn = document.getElementById('extractBtn');
    const sampleBtn = document.getElementById('sampleBtn');
    const fileInput = document.getElementById('fileInput');
    const newsContent = document.getElementById('newsContent');
    const resultsSection = document.getElementById('results');
    const loader = document.getElementById('loader');
    const highlightedContent = document.getElementById('highlightedContent');
    const entityTableBody = document.getElementById('entityTableBody');
    
    let entityChart = null;

    // Handle extraction
    const processExtraction = async (data, isFile = false) => {
        loader.style.display = 'block';
        resultsSection.style.display = 'none';
        
        try {
            let response;
            if (isFile) {
                const formData = new FormData();
                formData.append('file', data);
                response = await fetch('/extract', {
                    method: 'POST',
                    body: formData
                });
            } else {
                response = await fetch('/extract', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: data })
                });
            }

            const result = await response.json();
            if (result.error) {
                alert(result.error);
                return;
            }

            displayResults(result);
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred while processing the text.');
        } finally {
            loader.style.display = 'none';
        }
    };

    const displayResults = (data) => {
        resultsSection.style.display = 'grid';
        highlightedContent.innerHTML = data.highlighted_html;
        
        // Populate Table
        entityTableBody.innerHTML = '';
        data.entity_freq.slice(0, 10).forEach(item => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${item.text}</td>
                <td><span class="entity-highlight" style="background: ${getColor(item.label)}33; color: ${getColor(item.label)}">${item.label}</span></td>
                <td>${item.count}</td>
            `;
            entityTableBody.appendChild(row);
        });

        // Initialize Chart
        updateChart(data.counts);
        
        // Smooth scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    };

    const getColor = (label) => {
        const colors = {
            'PERSON': '#3b82f6',
            'GPE': '#10b981',
            'LOC': '#10b981',
            'ORG': '#f59e0b'
        };
        return colors[label] || '#94a3b8';
    };

    const updateChart = (counts) => {
        const ctx = document.getElementById('entityChart').getContext('2d');
        
        if (entityChart) {
            entityChart.destroy();
        }

        const labels = Object.keys(counts);
        const values = Object.values(counts);
        const colors = labels.map(label => getColor(label));

        entityChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: colors,
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: '#f8fafc', padding: 20 }
                    }
                },
                cutout: '70%'
            }
        });
    };

    // Event Listeners
    extractBtn.addEventListener('click', () => {
        const text = newsContent.value.trim();
        if (text) {
            processExtraction(text);
        } else {
            alert('Please enter some text first!');
        }
    });

    sampleBtn.addEventListener('click', async () => {
        try {
            const response = await fetch('/sample');
            const data = await response.json();
            newsContent.value = data.text;
        } catch (error) {
            console.error('Error fetching sample:', error);
        }
    });

    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            processExtraction(file, true);
        }
    });
});
