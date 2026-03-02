// Dataset Browser JavaScript Application

class DatasetBrowser {
    constructor() {
        // Quiz state
        this.currentQuiz = null;
        this.currentSession = null;
        this.currentQuestionIndex = 0;
        this.score = 0;
        this.answers = [];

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

        // Quiz elements
        this.quizBtn = document.getElementById('quizBtn');
        this.quizSection = document.getElementById('quizSection');
        this.closeQuizBtn = document.getElementById('closeQuizBtn');
        this.quizGeneration = document.getElementById('quizGeneration');
        this.quizInterface = document.getElementById('quizInterface');
        this.quizResults = document.getElementById('quizResults');
        this.quizHistory = document.getElementById('quizHistory');

        // Quiz form elements
        this.quizKeyword = document.getElementById('quizKeyword');
        this.numQuestions = document.getElementById('numQuestions');
        this.generateQuizBtn = document.getElementById('generateQuizBtn');

        // Quiz interface elements
        this.questionProgress = document.getElementById('questionProgress');
        this.quizScore = document.getElementById('quizScore');
        this.progressFill = document.getElementById('progressFill');
        this.questionNumber = document.getElementById('questionNumber');
        this.questionText = document.getElementById('questionText');
        this.optionsContainer = document.getElementById('optionsContainer');
        this.feedbackContainer = document.getElementById('feedbackContainer');
        this.feedbackContent = document.getElementById('feedbackContent');
        this.nextQuestionBtn = document.getElementById('nextQuestionBtn');

        // Quiz results elements
        this.finalScore = document.getElementById('finalScore');
        this.scoreMessage = document.getElementById('scoreMessage');
        this.scoreDetails = document.getElementById('scoreDetails');
        this.resultsBreakdown = document.getElementById('resultsBreakdown');
        this.newQuizBtn = document.getElementById('newQuizBtn');
        this.viewHistoryBtn = document.getElementById('viewHistoryBtn');

        // Quiz history elements
        this.historyList = document.getElementById('historyList');
        this.backToQuizBtn = document.getElementById('backToQuizBtn');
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

        // Quiz events
        this.quizBtn.addEventListener('click', () => this.showQuizSection());
        this.closeQuizBtn.addEventListener('click', () => this.closeQuiz());
        this.generateQuizBtn.addEventListener('click', () => this.generateQuiz());
        this.nextQuestionBtn.addEventListener('click', () => this.nextQuestion());
        this.newQuizBtn.addEventListener('click', () => this.resetQuiz());
        this.viewHistoryBtn.addEventListener('click', () => this.showQuizHistory());
        this.backToQuizBtn.addEventListener('click', () => this.showQuizGeneration());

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
            
            // Check version before using advanced features
            const version = webApp.version || '6.0';
            console.log('Telegram WebApp version:', version);
            
            // Parse version string (e.g., "6.0", "6.1", "7.0")
            const versionParts = version.split('.').map(Number);
            const majorVersion = versionParts[0] || 6;
            const minorVersion = versionParts[1] || 0;
            
            // Skip all advanced features for version 6.0
            if (majorVersion === 6 && minorVersion === 0) {
                console.log('Running on Telegram WebApp 6.0 - advanced features disabled');
                return; // Exit early for version 6.0
            }
            
            // Only set colors if supported (version 6.1+)
            if (majorVersion > 6 || (majorVersion === 6 && minorVersion >= 1)) {
                try {
                    webApp.setHeaderColor('#6366f1');
                    webApp.setBackgroundColor('#f9fafb');
                    console.log('Theme colors set successfully');
                } catch (e) {
                    console.log('Color settings not supported:', e.message);
                }
            } else {
                console.log('Color settings not supported in version', version);
            }
            
            // Only enable back button if supported (version 6.1+)
            if ((majorVersion > 6 || (majorVersion === 6 && minorVersion >= 1)) && webApp.BackButton) {
                try {
                    webApp.BackButton.show();
                    webApp.BackButton.onClick(() => {
                        webApp.close();
                    });
                    console.log('BackButton enabled successfully');
                } catch (e) {
                    console.log('BackButton not supported:', e.message);
                }
            } else {
                console.log('BackButton not supported in version', version);
            }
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

    // ==================== QUIZ FUNCTIONS ====================

    showQuizSection() {
        // Hide main content
        document.querySelector('.search-section').classList.add('hidden');
        document.querySelector('.quick-actions').classList.add('hidden');
        document.querySelector('.results-section').classList.add('hidden');

        // Show quiz section
        this.quizSection.classList.remove('hidden');
        this.showQuizGeneration();
    }

    closeQuiz() {
        // Reset quiz state
        this.currentQuiz = null;
        this.currentSession = null;
        this.currentQuestionIndex = 0;
        this.score = 0;
        this.answers = [];

        // Show main content
        document.querySelector('.search-section').classList.remove('hidden');
        document.querySelector('.quick-actions').classList.remove('hidden');
        document.querySelector('.results-section').classList.remove('hidden');

        // Hide quiz section
        this.quizSection.classList.add('hidden');
    }

    showQuizGeneration() {
        this.quizGeneration.classList.remove('hidden');
        this.quizInterface.classList.add('hidden');
        this.quizResults.classList.add('hidden');
        this.quizHistory.classList.add('hidden');

        // Reset form
        this.quizKeyword.value = '';
    }

    async generateQuiz() {
        const keyword = this.quizKeyword.value.trim();
        const numQuestions = parseInt(this.numQuestions.value);

        if (!keyword) {
            this.showError('Please enter a topic keyword');
            return;
        }

        this.generateQuizBtn.disabled = true;
        this.generateQuizBtn.textContent = '⏳ Generating...';

        try {
            const response = await fetch('/api/quiz/generate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    keyword: keyword,
                    num_questions: numQuestions
                })
            });

            const data = await response.json();

            if (data.success) {
                this.currentQuiz = data.quiz;
                this.currentQuestionIndex = 0;
                this.score = 0;
                this.answers = [];

                // Start quiz session
                await this.startQuizSession(data.quiz.id);
            } else {
                this.showError(data.error || 'Failed to generate quiz');
                this.generateQuizBtn.disabled = false;
                this.generateQuizBtn.textContent = '🚀 Generate Quiz';
            }
        } catch (error) {
            console.error('Generate quiz error:', error);
            this.showError('Network error. Please try again.');
            this.generateQuizBtn.disabled = false;
            this.generateQuizBtn.textContent = '🚀 Generate Quiz';
        }
    }

    async startQuizSession(quizId) {
        try {
            const response = await fetch('/api/quiz/session/start', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    quiz_id: quizId
                })
            });

            const data = await response.json();

            if (data.success) {
                this.currentSession = data.session;
                this.showQuizInterface();
                this.displayQuestion(0);
            } else {
                this.showError(data.error || 'Failed to start quiz session');
                this.generateQuizBtn.disabled = false;
                this.generateQuizBtn.textContent = '🚀 Generate Quiz';
            }
        } catch (error) {
            console.error('Start session error:', error);
            this.showError('Network error. Please try again.');
            this.generateQuizBtn.disabled = false;
            this.generateQuizBtn.textContent = '🚀 Generate Quiz';
        }
    }

    showQuizInterface() {
        this.quizGeneration.classList.add('hidden');
        this.quizInterface.classList.remove('hidden');
        this.quizResults.classList.add('hidden');
        this.quizHistory.classList.add('hidden');

        // Reset button state
        this.generateQuizBtn.disabled = false;
        this.generateQuizBtn.textContent = '🚀 Generate Quiz';
    }

    displayQuestion(index) {
        if (!this.currentQuiz || !this.currentQuiz.questions) {
            return;
        }

        const question = this.currentQuiz.questions[index];
        const totalQuestions = this.currentQuiz.questions.length;

        // Update progress
        this.questionProgress.textContent = `Question ${index + 1} of ${totalQuestions}`;
        this.quizScore.textContent = `Score: ${this.score}`;
        this.progressFill.style.width = `${((index + 1) / totalQuestions) * 100}%`;

        // Update question
        this.questionNumber.textContent = `Q${index + 1}`;
        this.questionText.textContent = question.question;

        // Clear previous options
        this.optionsContainer.innerHTML = '';
        this.feedbackContainer.classList.add('hidden');

        // Create option buttons
        question.options.forEach((option, optionIndex) => {
            const optionBtn = document.createElement('button');
            optionBtn.className = 'option-btn';
            optionBtn.textContent = option;
            optionBtn.dataset.index = optionIndex;
            optionBtn.addEventListener('click', () => this.handleAnswerSelect(optionIndex));
            this.optionsContainer.appendChild(optionBtn);
        });
    }

    async handleAnswerSelect(selectedIndex) {
        // Disable all option buttons
        const optionBtns = this.optionsContainer.querySelectorAll('.option-btn');
        optionBtns.forEach(btn => {
            btn.disabled = true;
            btn.classList.remove('selected');
        });

        // Mark selected option
        optionBtns[selectedIndex].classList.add('selected');

        const question = this.currentQuiz.questions[this.currentQuestionIndex];
        const isCorrect = selectedIndex === question.correct_answer;

        // Update score
        if (isCorrect) {
            this.score++;
        }

        // Store answer
        this.answers.push({
            question: question.question,
            selectedAnswer: selectedIndex,
            correctAnswer: question.correct_answer,
            isCorrect: isCorrect,
            explanation: question.explanation
        });

        // Visual feedback
        optionBtns.forEach((btn, index) => {
            if (index === question.correct_answer) {
                btn.classList.add('correct');
            } else if (index === selectedIndex && !isCorrect) {
                btn.classList.add('incorrect');
            }
        });

        // Show feedback
        this.showFeedback(isCorrect, question.explanation, question.correct_answer);

        // Update score display
        this.quizScore.textContent = `Score: ${this.score}`;
    }

    showFeedback(isCorrect, explanation, correctAnswer) {
        const feedbackClass = isCorrect ? 'correct-feedback' : 'incorrect-feedback';
        const feedbackIcon = isCorrect ? '✅' : '❌';
        const feedbackTitle = isCorrect ? 'Correct!' : 'Incorrect';

        this.feedbackContent.innerHTML = `
            <div class="${feedbackClass}">
                <div class="feedback-header">
                    <span class="feedback-icon">${feedbackIcon}</span>
                    <span class="feedback-title">${feedbackTitle}</span>
                </div>
                <p class="explanation">${explanation || 'No explanation available.'}</p>
            </div>
        `;

        this.feedbackContainer.classList.remove('hidden');

        // Update next button text for last question
        const isLastQuestion = this.currentQuestionIndex === this.currentQuiz.questions.length - 1;
        this.nextQuestionBtn.textContent = isLastQuestion ? 'See Results →' : 'Next Question →';
    }

    async nextQuestion() {
        this.currentQuestionIndex++;

        if (this.currentQuestionIndex >= this.currentQuiz.questions.length) {
            // Quiz completed - get results
            await this.getQuizResults();
        } else {
            this.displayQuestion(this.currentQuestionIndex);
        }
    }

    async getQuizResults() {
        try {
            const response = await fetch(`/api/quiz/result/${this.currentSession.id}`);
            const data = await response.json();

            if (data.success) {
                this.displayResults(data.result);
            } else {
                this.displayResults({
                    score: this.score,
                    total: this.currentQuiz.questions.length,
                    answers: this.answers
                });
            }
        } catch (error) {
            console.error('Get results error:', error);
            // Display results anyway with local data
            this.displayResults({
                score: this.score,
                total: this.currentQuiz.questions.length,
                answers: this.answers
            });
        }
    }

    displayResults(result) {
        const score = result.score || 0;
        const total = result.total || this.currentQuiz.questions.length;
        const percentage = Math.round((score / total) * 100);
        const answers = result.answers || this.answers;

        this.quizInterface.classList.add('hidden');
        this.quizResults.classList.remove('hidden');

        // Update score display
        this.finalScore.textContent = `${percentage}%`;

        // Set message based on score
        let message, details;
        if (percentage >= 90) {
            message = '🏆 Excellent!';
            details = `You got ${score} out of ${total} questions correct! Outstanding performance!`;
        } else if (percentage >= 70) {
            message = '🎉 Great Job!';
            details = `You got ${score} out of ${total} questions correct. Well done!`;
        } else if (percentage >= 50) {
            message = '👍 Good Effort!';
            details = `You got ${score} out of ${total} questions correct. Keep practicing!`;
        } else {
            message = '📚 Keep Learning!';
            details = `You got ${score} out of ${total} questions correct. Don't give up!`;
        }

        this.scoreMessage.textContent = message;
        this.scoreDetails.textContent = details;

        // Generate breakdown
        this.resultsBreakdown.innerHTML = answers.map((answer, index) => `
            <div class="result-item ${answer.isCorrect ? 'correct' : 'incorrect'}">
                <div class="result-header">
                    <span class="result-number">Q${index + 1}</span>
                    <span class="result-icon">${answer.isCorrect ? '✅' : '❌'}</span>
                </div>
                <p class="result-question">${answer.question}</p>
                <p class="result-answer">
                    <strong>Your answer:</strong> 
                    <span class="${answer.isCorrect ? 'correct-text' : 'incorrect-text'}">
                        ${this.currentQuiz.questions[index].options[answer.selectedAnswer]}
                    </span>
                </p>
                ${!answer.isCorrect ? `
                    <p class="result-correct">
                        <strong>Correct answer:</strong> 
                        <span class="correct-text">${this.currentQuiz.questions[index].options[answer.correctAnswer]}</span>
                    </p>
                ` : ''}
                <p class="result-explanation">${answer.explanation || ''}</p>
            </div>
        `).join('');
    }

    resetQuiz() {
        this.currentQuiz = null;
        this.currentSession = null;
        this.currentQuestionIndex = 0;
        this.score = 0;
        this.answers = [];

        this.quizResults.classList.add('hidden');
        this.quizGeneration.classList.remove('hidden');
    }

    async showQuizHistory() {
        this.quizGeneration.classList.add('hidden');
        this.quizInterface.classList.add('hidden');
        this.quizResults.classList.add('hidden');
        this.quizHistory.classList.remove('hidden');

        try {
            const response = await fetch('/api/quiz/history');
            const data = await response.json();

            if (data.success) {
                this.displayHistory(data.history);
            } else {
                this.historyList.innerHTML = '<p class="no-history">No quiz history available</p>';
            }
        } catch (error) {
            console.error('History error:', error);
            this.historyList.innerHTML = '<p class="no-history">Failed to load history</p>';
        }
    }

    displayHistory(history) {
        if (!history || history.length === 0) {
            this.historyList.innerHTML = '<p class="no-history">No quiz history yet. Take a quiz to see your history!</p>';
            return;
        }

        this.historyList.innerHTML = history.map(item => {
            const percentage = Math.round((item.score / item.total) * 100);
            return `
                <div class="history-item">
                    <div class="history-info">
                        <h4>${item.topic || 'Quiz'}</h4>
                        <p>${item.date ? new Date(item.date).toLocaleDateString() : 'Recently'}</p>
                    </div>
                    <div class="history-score">
                        <span class="score-value">${percentage}%</span>
                        <span class="score-detail">${item.score}/${item.total}</span>
                    </div>
                </div>
            `;
        }).join('');
    }
}

// Initialize the browser when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.browser = new DatasetBrowser();
});
