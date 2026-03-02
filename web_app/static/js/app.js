// Dataset Browser JavaScript Application

class DatasetBrowser {
    constructor() {
        this.initElements();
        this.bindEvents();
        this.initTelegramWebApp();
    }

    initElements() {
        // Search elements
        this.searchInput = document.getElementById('searchInput');
        this.searchBtn = document.getElementById('searchBtn');
        this.taskFilter = document.getElementById('taskFilter');
        this.sizeFilter = document.getElementById('sizeFilter');
        this.languageFilter = document.getElementById('languageFilter');

        // Action buttons
        this.trendingBtn = document.getElementById('trendingBtn');
        this.recommendBtn = document.getElementById('recommendBtn');
        this.compareBtn = document.getElementById('compareBtn');

        // Results containers
        this.loadingSpinner = document.getElementById('loadingSpinner');
        this.resultsContainer = document.getElementById('resultsContainer');
        this.noResults = document.getElementById('noResults');

        // Modals
        this.datasetModal = document.getElementById('datasetModal');
        this.compareModal = document.getElementById('compareModal');
        this.modalTitle = document.getElementById('modalTitle');
        this.modalBody = document.getElementById('modalBody');
        this.closeModal = document.getElementById('closeModal');
        this.closeCompareModal = document.getElementById('closeCompareModal');

        // Compare modal elements
        this.compare1 = document.getElementById('compare1');
        this.compare2 = document.getElementById('compare2');
        this.doCompare = document.getElementById('doCompare');
        this.compareResults = document.getElementById('compareResults');
    }

    bindEvents() {
        // Search events
        this.searchBtn.addEventListener('click', () => this.handleSearch());
        this.searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleSearch();
        });

        // Filter events
        this.taskFilter.addEventListener('change', () => this.handleSearch());
        this.sizeFilter.addEventListener('change', () => this.handleSearch());
        this.languageFilter.addEventListener('change', () => this.handleSearch());

        // Action button events
        this.trendingBtn.addEventListener('click', () => this.loadTrending());
        this.recommendBtn.addEventListener('click', () => this.showRecommendations());
        this.compareBtn.addEventListener('click', () => this.showCompareModal());

        // Modal events
        this.closeModal.addEventListener('click', () => this.closeDatasetModal());
        this.closeCompareModal.addEventListener('click', () => this.closeCompareModal());
        this.doCompare.addEventListener('click', () => this.handleCompare());

        // Close modals on background click
        this.datasetModal.addEventListener('click', (e) => {
            if (e.target === this.datasetModal) this.closeDatasetModal();
        });
        this.compareModal.addEventListener('click', (e) => {
            if (e.target === this.compareModal) this.closeCompareModal();
        });
    }

    initTelegramWebApp() {
        // Initialize Telegram WebApp if available
        if (window.Telegram && window.Telegram.WebApp) {
            const webApp = window.Telegram.WebApp;
            webApp.ready();
            webApp.expand();
            
            // Set theme colors
            webApp.setHeaderColor('#6366f1');
            webApp.setBackgroundColor('#f9fafb');
            
            // Enable back button
            webApp.BackButton.show();
            webApp.BackButton.onClick(() => {
                webApp.close();
            });
        }
    }

    async handleSearch() {
        const query = this.searchInput.value.trim();
        if (!query) {
            this.showError('Please enter a search query');
            return;
        }

        const filters = {
            task: this.taskFilter.value,
            size: this.sizeFilter.value,
            language: this.languageFilter.value
        };

        await this.searchDatasets(query, filters);
    }

    async searchDatasets(query, filters = {}) {
        this.showLoading(true);

        try {
            const params = new URLSearchParams({
                q: query,
                limit: 20,
                ...filters
            });

            const response = await fetch(`/api/search?${params}`);
            const data = await response.json();

            if (data.success) {
                this.displayResults(data.datasets);
            } else {
                this.showError(data.error || 'Search failed');
            }
        } catch (error) {
            this.showError('Network error. Please try again.');
            console.error('Search error:', error);
        } finally {
            this.showLoading(false);
        }
    }

    async loadTrending() {
        this.showLoading(true);

        try {
            const response = await fetch('/api/trending?limit=10');
            const data = await response.json();

            if (data.success) {
                this.displayResults(data.trending, 'Trending Datasets');
            } else {
                this.showError(data.error || 'Failed to load trending datasets');
            }
        } catch (error) {
            this.showError('Network error. Please try again.');
            console.error('Trending error:', error);
        } finally {
            this.showLoading(false);
        }
    }

    async showRecommendations() {
        const query = this.searchInput.value.trim();
        if (!query) {
            this.showError('Please enter a search query first');
            return;
        }

        this.showLoading(true);

        try {
            const response = await fetch(`/api/recommend?q=${encodeURIComponent(query)}&limit=5`);
            const data = await response.json();

            if (data.success) {
                this.displayResults(data.recommendations, 'Recommended Datasets');
            } else {
                this.showError(data.error || 'Failed to get recommendations');
            }
        } catch (error) {
            this.showError('Network error. Please try again.');
            console.error('Recommendation error:', error);
        } finally {
            this.showLoading(false);
        }
    }

    async loadDatasetDetails(datasetId) {
        try {
            const response = await fetch(`/api/dataset/${encodeURIComponent(datasetId)}`);
            const data = await response.json();

            if (data.success) {
                this.showDatasetModal(data.dataset);
            } else {
                this.showError(data.error || 'Failed to load dataset details');
            }
        } catch (error) {
            this.showError('Network error. Please try again.');
            console.error('Dataset details error:', error);
        }
    }

    async analyzeDataset(datasetId) {
        try {
            const response = await fetch(`/api/analyze/${encodeURIComponent(datasetId)}`);
            const data = await response.json();

            if (data.success) {
                this.showDatasetAnalysis(data.analysis);
            } else {
                this.showError(data.error || 'Failed to analyze dataset');
            }
        } catch (error) {
            this.showError('Network error. Please try again.');
            console.error('Analysis error:', error);
        }
    }

    async handleCompare() {
        const dataset1 = this.compare1.value.trim();
        const dataset2 = this.compare2.value.trim();

        if (!dataset1 || !dataset2) {
            this.showError('Please enter both dataset IDs');
            return;
        }

        this.showLoading(true);

        try {
            const response = await fetch(`/api/compare?dataset_ids=${encodeURIComponent(dataset1)},${encodeURIComponent(dataset2)}`);
            const data = await response.json();

            if (data.success) {
                this.displayComparison(data.comparison);
            } else {
                this.showError(data.error || 'Failed to compare datasets');
            }
        } catch (error) {
            this.showError('Network error. Please try again.');
            console.error('Compare error:', error);
        } finally {
            this.showLoading(false);
        }
    }

    displayResults(datasets, title = 'Search Results') {
        this.resultsContainer.innerHTML = '';
        this.noResults.classList.add('hidden');

        if (!datasets || datasets.length === 0) {
            this.noResults.classList.remove('hidden');
            return;
        }

        // Add title if provided
        if (title) {
            const titleElement = document.createElement('div');
            titleElement.className = 'results-title';
            titleElement.innerHTML = `<h2>${title}</h2>`;
            this.resultsContainer.appendChild(titleElement);
        }

        datasets.forEach(dataset => {
            const card = this.createDatasetCard(dataset);
            this.resultsContainer.appendChild(card);
        });
    }

    createDatasetCard(dataset) {
        const card = document.createElement('div');
        card.className = 'dataset-card';
        
        const tasks = dataset.tasks ? dataset.tasks.map(task => 
            `<span class="task-tag">${this.formatTaskName(task)}</span>`
        ).join('') : '';

        card.innerHTML = `
            <div class="dataset-header">
                <div class="dataset-title">${dataset.id}</div>
                <div class="dataset-author">by ${dataset.author}</div>
            </div>
            <div class="dataset-stats">
                <span class="stat">💾 ${this.formatNumber(dataset.downloads || 0)}</span>
                <span class="stat">❤️ ${this.formatNumber(dataset.likes || 0)}</span>
                <span class="stat">📏 ${dataset.size_category || 'Unknown'}</span>
            </div>
            <div class="dataset-tasks">
                ${tasks}
            </div>
            <div class="dataset-actions">
                <button class="action-link primary" onclick="browser.loadDatasetDetails('${dataset.id}')">
                    View Details
                </button>
                <button class="action-link secondary" onclick="browser.analyzeDataset('${dataset.id}')">
                    Analyze
                </button>
            </div>
        `;

        return card;
    }

    showDatasetModal(dataset) {
        this.modalTitle.textContent = dataset.id;
        
        const features = dataset.features ? dataset.features.join(', ') : 'Unknown';
        const splits = dataset.splits ? 
            Object.entries(dataset.splits).map(([name, count]) => 
                `${name}: ${this.formatNumber(count)}`
            ).join(', ') : 'Unknown';
        const tags = dataset.tags ? dataset.tags.join(', ') : 'None';

        this.modalBody.innerHTML = `
            <div class="dataset-details">
                <div class="detail-section">
                    <h3>Description</h3>
                    <p>${dataset.description || 'No description available'}</p>
                </div>
                
                <div class="detail-section">
                    <h3>Information</h3>
                    <div class="info-grid">
                        <div class="info-item">
                            <strong>Author:</strong> ${dataset.author}
                        </div>
                        <div class="info-item">
                            <strong>License:</strong> ${dataset.license || 'Unknown'}
                        </div>
                        <div class="info-item">
                            <strong>Downloads:</strong> ${this.formatNumber(dataset.downloads || 0)}
                        </div>
                        <div class="info-item">
                            <strong>Likes:</strong> ${this.formatNumber(dataset.likes || 0)}
                        </div>
                        <div class="info-item">
                            <strong>Size:</strong> ${dataset.size_category || 'Unknown'}
                        </div>
                        <div class="info-item">
                            <strong>Features:</strong> ${features}
                        </div>
                    </div>
                </div>
                
                <div class="detail-section">
                    <h3>Data Splits</h3>
                    <p>${splits}</p>
                </div>
                
                <div class="detail-section">
                    <h3>Tasks</h3>
                    <div class="tags">
                        ${(dataset.tasks || []).map(task => 
                            `<span class="task-tag">${this.formatTaskName(task)}</span>`
                        ).join('')}
                    </div>
                </div>
                
                <div class="detail-section">
                    <h3>Tags</h3>
                    <p>${tags}</p>
                </div>
                
                <div class="detail-section">
                    <h3>Links</h3>
                    ${dataset.webpage ? `<a href="${dataset.webpage}" target="_blank">📄 Webpage</a><br>` : ''}
                    ${dataset.repository ? `<a href="${dataset.repository}" target="_blank">🔗 Repository</a>` : ''}
                </div>
                
                <div class="detail-section">
                    <h3>Usage</h3>
                    <code>from datasets import load_dataset<br>dataset = load_dataset("${dataset.id}")</code>
                </div>
            </div>
        `;

        this.datasetModal.classList.remove('hidden');
    }

    showDatasetAnalysis(analysis) {
        const factors = analysis.factors || {};
        const factorsHtml = Object.entries(factors).map(([name, score]) => `
            <div class="factor-item">
                <div class="factor-name">${this.formatFactorName(name)}</div>
                <div class="factor-bar">
                    <div class="factor-fill" style="width: ${score}%"></div>
                </div>
                <div class="factor-score">${score}%</div>
            </div>
        `).join('');

        this.modalTitle.textContent = 'Dataset Quality Analysis';
        this.modalBody.innerHTML = `
            <div class="analysis-results">
                <div class="analysis-overview">
                    <div class="overall-score">
                        <div class="score-circle">${analysis.overall_score || 0}</div>
                        <div class="score-grade">${analysis.grade || 'Unknown'}</div>
                    </div>
                </div>
                
                <div class="analysis-factors">
                    <h3>Quality Factors</h3>
                    ${factorsHtml}
                </div>
                
                <div class="analysis-recommendations">
                    <h3>Recommendations</h3>
                    <p>${analysis.recommendations || 'No recommendations available'}</p>
                </div>
            </div>
        `;

        this.datasetModal.classList.remove('hidden');
    }

    displayComparison(comparison) {
        const datasets = comparison.datasets || [];
        const bestFor = comparison.best_for || {};

        const tableRows = datasets.map(dataset => `
            <tr>
                <td><strong>${dataset.id}</strong></td>
                <td>${dataset.metrics?.size_score || 0}</td>
                <td>${dataset.metrics?.quality_score || 0}</td>
                <td>${dataset.metrics?.popularity_score || 0}</td>
                <td><strong>${dataset.metrics?.overall_score || 0}</strong></td>
            </tr>
        `).join('');

        const bestForHtml = Object.entries(bestFor).map(([category, dataset]) => `
            <div class="best-for-item">
                <strong>${this.formatCategoryName(category)}:</strong> ${dataset}
            </div>
        `).join('');

        this.compareResults.innerHTML = `
            <div class="comparison-results">
                <h3>Dataset Comparison</h3>
                
                <table class="comparison-table">
                    <thead>
                        <tr>
                            <th>Dataset</th>
                            <th>Size</th>
                            <th>Quality</th>
                            <th>Popularity</th>
                            <th>Overall</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${tableRows}
                    </tbody>
                </table>
                
                <div class="best-for-section">
                    <h4>Best For</h4>
                    ${bestForHtml}
                </div>
                
                <div class="recommendation">
                    <h4>Recommendation</h4>
                    <p>Based on the comparison, consider the dataset with the highest overall score for your use case.</p>
                </div>
            </div>
        `;
    }

    showCompareModal() {
        this.compareModal.classList.remove('hidden');
        this.compare1.value = '';
        this.compare2.value = '';
        this.compareResults.innerHTML = '';
    }

    closeDatasetModal() {
        this.datasetModal.classList.add('hidden');
    }

    closeCompareModal() {
        this.compareModal.classList.add('hidden');
    }

    showLoading(show) {
        if (show) {
            this.loadingSpinner.classList.remove('hidden');
            this.resultsContainer.innerHTML = '';
            this.noResults.classList.add('hidden');
        } else {
            this.loadingSpinner.classList.add('hidden');
        }
    }

    showError(message) {
        this.resultsContainer.innerHTML = `
            <div class="error-message">
                <p>❌ ${message}</p>
            </div>
        `;
        this.noResults.classList.add('hidden');
    }

    // Utility functions
    formatNumber(num) {
        if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
        if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
        return num.toString();
    }

    formatTaskName(task) {
        return task.split('-').map(word => 
            word.charAt(0).toUpperCase() + word.slice(1)
        ).join(' ');
    }

    formatFactorName(factor) {
        const names = {
            'downloads': 'Downloads',
            'likes': 'Likes',
            'description_length': 'Description Quality',
            'has_documentation': 'Documentation',
            'has_tags': 'Tags & Metadata',
            'recent_updates': 'Recent Updates'
        };
        return names[factor] || factor.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    }

    formatCategoryName(category) {
        const names = {
            'size': '📏 Largest Dataset',
            'quality': '⭐ Highest Quality',
            'popularity': '🔥 Most Popular',
            'beginners': '👶 Best for Beginners'
        };
        return names[category] || category.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    }
}

// Initialize the browser when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.browser = new DatasetBrowser();
});
