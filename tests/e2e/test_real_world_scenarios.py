"""
Real-World Scenario Tests.

This module tests practical use cases and scenarios that real users would encounter,
including academic research, development workflows, and educational applications.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from tools.huggingface_tools import huggingface_dataset_tool
from tools.dataset_analyzer import dataset_analyzer
from web_app.main import app
from main import handle_message, dataset_command, dataset_info_command


@pytest.mark.e2e
@pytest.mark.asyncio
class TestAcademicResearcherScenarios:
    """Test scenarios for academic researchers."""
    
    async def test_researcher_finding_datasets_for_paper(self, mock_telegram_update, mock_telegram_context):
        """Test researcher finding datasets for academic paper."""
        # Mock AI agent response for academic search
        mock_result = Mock()
        mock_result.output = """I found several high-quality datasets suitable for academic research on sentiment analysis:

**1. imdb**
👤 Author: maas | 📊 Size: Small | 💾 Downloads: 300,000 | ❤️ Likes: 1,800
🎯 Tasks: Text Classification | 📄 License: MIT
📅 Updated: 2023-03-20
`/dataset_info imdb`

**2. sentiment140**
👤 Author: stanford | 📊 Size: Medium | 💾 Downloads: 150,000 | ❤️ Likes: 900
🎯 Tasks: Sentiment Analysis | 📄 License: Apache-2.0
📅 Updated: 2023-01-15
`/dataset_info sentiment140`

**3. glue**
👤 Author: nyu-mll | 📊 Size: Large | 💾 Downloads: 800,000 | ❤️ Likes: 3,200
🎯 Tasks: Text Classification, NLI | 📄 License: MIT
📅 Updated: 2023-06-01
`/dataset_info glue`

These datasets are commonly cited in academic literature and have proper licensing for research use."""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "I'm writing a paper on sentiment analysis, need academic datasets"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify academic-focused response
            assert "academic research" in response.lower()
            assert "paper" in response.lower()
            assert "cited in academic literature" in response.lower()
            assert "licensing for research" in response.lower()
            assert "imdb" in response
            assert "sentiment140" in response
            assert "glue" in response
    
    async def test_researcher_comparing_benchmark_datasets(self, mock_telegram_update, mock_telegram_context):
        """Test researcher comparing benchmark datasets."""
        # Mock AI agent response for comparison
        mock_result = Mock()
        mock_result.output = """📊 **Academic Benchmark Comparison: squad vs squad_v2**

| Dataset | Size | Quality | Citations | Overall |
|---------|------|---------|-----------|--------|
| squad | 75 | 90 | 2,500+ | 86.7 |
| squad_v2 | 80 | 85 | 1,800+ | 84.3 |

**🏆 Academic Recommendations:**
• 📚 **Most Cited:** squad (original benchmark)
• 🆕 **Current Standard:** squad_v2 (includes unanswerable questions)
• 🔬 **Research Value:** squad_v2 (more challenging for new methods)
• 📖 **Reproducibility:** squad (well-established baseline)

**💡 Academic Usage:**
- Use squad for comparison with historical papers
- Use squad_v2 for state-of-the-art evaluation
- Consider both for comprehensive evaluation

**📄 Relevant Papers:**
- Rajpurkar et al. (2016) "SQuAD: 100,000+ Questions..."
- Rajpurkar et al. (2018) "Know What You Don't Know...""""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "Compare squad and squad_v2 for academic benchmarking"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify academic comparison features
            assert "benchmark" in response.lower()
            assert "citations" in response.lower()
            assert "papers" in response.lower()
            assert "reproducibility" in response.lower()
            assert "squad" in response
            assert "squad_v2" in response
    
    async def test_researcher_quality_assessment_for_publication(self, mock_telegram_update, mock_telegram_context):
        """Test researcher assessing dataset quality for publication."""
        # Mock AI agent response with quality analysis
        mock_result = Mock()
        mock_result.output = """📊 **Academic Quality Assessment: squad**

**🏆 Overall Academic Rating: A (Excellent)**

**📚 Academic Quality Factors:**
• 📖 **Citations:** 2,500+ academic papers (Excellent)
• 📊 **Reproducibility:** Well-documented (Excellent)
• 📄 **License:** MIT (Research-friendly)
• 🔄 **Maintenance:** Active updates (Good)
• 🎯 **Task Relevance:** Standard benchmark (Excellent)
• 📏 **Dataset Size:** Adequate for research (Good)

**📝 Publication Readiness:**
✅ **Suitable for academic publication**
✅ **Meets peer review standards**
✅ **Proven track record in literature**
✅ **Proper licensing for research**

**💡 Publication Recommendations:**
- Strong candidate for methodology section
- Include citation of original dataset paper
- Document preprocessing steps for reproducibility
- Consider limitations and bias analysis

**📄 Required Citations:**
- Rajpurkar, P., et al. (2016). "SQuAD: 100,000+ Questions for Machine Comprehension of Text." EMNLP."""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "Is squad dataset good enough for academic publication?"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify academic quality assessment
            assert "academic quality" in response.lower()
            assert "publication" in response.lower()
            assert "peer review" in response.lower()
            assert "reproducibility" in response.lower()
            assert "citations" in response.lower()
            assert "A (Excellent)" in response


@pytest.mark.e2e
@pytest.mark.asyncio
class TestDeveloperScenarios:
    """Test scenarios for software developers."""
    
    async def test_developer_finding_code_generation_datasets(self, mock_telegram_update, mock_telegram_context):
        """Test developer finding datasets for code generation projects."""
        # Mock AI agent response for developer needs
        mock_result = Mock()
        mock_result.output = """Found excellent datasets for code generation development:

**1. code_search_net**
👤 Author: github | 📊 Size: Large | 💾 Downloads: 200,000 | ❤️ Likes: 1,200
🎯 Tasks: Code Generation, Code Search | 💻 Languages: Python, Java, Go
`/dataset_info code_search_net`

**2. conala**
👤 Author: xu | 📊 Size: Medium | 💾 Downloads: 50,000 | ❤️ Likes: 400
🎯 Tasks: Code Generation | 💻 Languages: Python
`/dataset_info conala`

**3. mbpp**
👤 Author: austin | 📊 Size: Medium | 💾 Downloads: 80,000 | ❤️ Likes: 600
🎯 Tasks: Code Generation | 💻 Languages: Python
`/dataset_info mbpp`

**🔧 Developer Benefits:**
• Multiple programming languages supported
• Well-structured input/output pairs
• Suitable for fine-tuning code models
• Active community and updates

**💻 Integration Examples:**
```python
from datasets import load_dataset
dataset = load_dataset('code_search_net')
```"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "Need datasets for code generation AI model"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify developer-focused response
            assert "code generation" in response.lower()
            assert "developer" in response.lower() or "development" in response.lower()
            assert "programming languages" in response.lower()
            assert "integration" in response.lower()
            assert "code_search_net" in response
            assert "conala" in response
            assert "mbpp" in response
            assert "load_dataset" in response
    
    async def test_developer_api_integration_workflow(self, mock_telegram_update, mock_telegram_context):
        """Test developer getting API integration guidance."""
        # Mock AI agent response with API integration info
        mock_result = Mock()
        mock_result.output = """🔧 **API Integration Guide: imdb Dataset**

**📦 Installation:**
```bash
pip install datasets
```

**🐍 Python Integration:**
```python
from datasets import load_dataset

# Load dataset
dataset = load_dataset('imdb')

# Access data
train_data = dataset['train']
test_data = dataset['test']

# Sample usage
for example in train_data:
    text = example['text']
    label = example['label']
    print(f"Text: {text[:100]}...")
    print(f"Sentiment: {'Positive' if label == 1 else 'Negative'}")
```

**📊 Dataset Structure:**
- Features: text, label
- Splits: train (25,000), test (25,000)
- Labels: 0 (Negative), 1 (Positive)

**⚡ Performance Tips:**
• Use streaming for large datasets: `streaming=True`
• Cache locally: `cache_dir='./data'`
• Batch processing: `dataset.map(..., batched=True)`

**🔗 API Reference:**
- Hugging Face Datasets: https://huggingface.co/docs/datasets/
- Dataset Card: https://huggingface.co/datasets/imdb"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "How do I integrate imdb dataset in my Python code?"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify API integration guidance
            assert "integration" in response.lower()
            assert "python" in response.lower()
            assert "load_dataset" in response
            assert "```python" in response  # Code blocks
            assert "installation" in response.lower()
            assert "performance" in response.lower()
    
    async def test_developer_production_dataset_selection(self, mock_telegram_update, mock_telegram_context):
        """Test developer selecting datasets for production use."""
        # Mock AI agent response for production considerations
        mock_result = Mock()
        mock_result.output = """🏭 **Production-Ready Dataset Analysis**

**✅ Recommended for Production:**
**1. glue**
👤 nyu-mll | 📊 Large | 💾 800,000 downloads | ❤️ 3,200 likes
📄 License: MIT | 🔄 Active maintenance | 📊 Proven stability
`/dataset_info glue`

**🏭 Production Advantages:**
• ✅ MIT License (commercial-friendly)
• ✅ Large scale (reduces overfitting)
• ✅ Active maintenance and updates
• ✅ Extensive documentation
• ✅ Community support and bug fixes

**⚠️ Considerations for Production:**
• 📊 Monitor for data drift
• 🔒 Implement proper data governance
• 📈 Set up monitoring and alerting
• 🔄 Plan for regular updates

**🚀 Deployment Checklist:**
- [ ] License compliance verified
- [ ] Data quality monitoring setup
- [ ] Version control for dataset
- [ ] Backup and recovery plan
- [ ] Performance benchmarking

**💡 Production Tips:**
- Use dataset versioning: `load_dataset('glue', revision='main')`
- Implement data validation: `dataset.filter(...)`
- Monitor data distribution shifts
- Set up automated retraining pipeline"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "Which datasets are safe for production deployment?"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify production-focused response
            assert "production" in response.lower()
            assert "deployment" in response.lower()
            assert "license" in response.lower()
            assert "maintenance" in response.lower()
            assert "monitoring" in response.lower()
            assert "glue" in response


@pytest.mark.e2e
@pytest.mark.asyncio
class TestEducationalScenarios:
    """Test scenarios for educational applications and students."""
    
    async def test_student_finding_beginner_datasets(self, mock_telegram_update, mock_telegram_context):
        """Test student finding beginner-friendly datasets."""
        # Mock AI agent response for educational needs
        mock_result = Mock()
        mock_result.output = """🎓 **Beginner-Friendly ML Datasets**

**1. imdb** ⭐ Best for Beginners
👤 Author: maas | 📊 Size: Small | 💾 300,000 downloads
🎯 Tasks: Text Classification | 📚 Difficulty: Easy
`/dataset_info imdb`

**2. ag_news** 📰 News Classification
👤 Author: kashif | 📊 Size: Medium | 💾 150,000 downloads  
🎯 Tasks: Text Classification | 📚 Difficulty: Easy
`/dataset_info ag_news`

**3. emotion** 😊 Emotion Recognition
👤 Author: dair | 📊 Size: Small | 💾 80,000 downloads
🎯 Tasks: Text Classification | 📚 Difficulty: Easy
`/dataset_info emotion`

**🎓 Why These Are Great for Learning:**
• ✅ Clean, well-labeled data
• ✅ Simple text classification tasks
• ✅ Plenty of tutorials available
• ✅ Fast training on consumer hardware
• ✅ Clear evaluation metrics

**📚 Learning Path:**
1. Start with imdb (binary classification)
2. Try ag_news (multi-class classification)
3. Progress to emotion (fine-grained classification)

**💡 Student Tips:**
• Start with small subsets for faster iteration
• Use sklearn for baseline models
• Focus on data preprocessing techniques
• Experiment with different feature extraction methods"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "I'm a student, need easy datasets for ML class project"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify educational focus
            assert "beginner" in response.lower() or "easy" in response.lower()
            assert "student" in response.lower()
            assert "learning" in response.lower()
            assert "class project" in response.lower()
            assert "imdb" in response
            assert "ag_news" in response
            assert "emotion" in response
            assert "⭐ Best for Beginners" in response
    
    async def test_teacher_finding_teaching_datasets(self, mock_telegram_update, mock_telegram_context):
        """Test teacher finding datasets for classroom use."""
        # Mock AI agent response for educational use
        mock_result = Mock()
        mock_result.output = """👨‍🏫 **Classroom-Ready Datasets**

**1. sentiment140** 📱 Social Media Sentiment
👤 Stanford | 📊 Size: Medium | 📄 License: Apache-2.0
🎯 Tasks: Sentiment Analysis | 👥 Class Size: 20-30 students
`/dataset_info sentiment140`

**2. tweet_eval** 🐦 Twitter Evaluation
👤 cardiffnlp | 📊 Size: Medium | 📄 License: MIT
🎯 Tasks: Multiple Tasks | 👥 Class Size: 15-25 students
`/dataset_info tweet_eval`

**3. scitail** 🔬 Science Questions
👤 allenai | 📊 Size: Small | 📄 License: Apache-2.0
🎯 Tasks: Question Answering | 👥 Class Size: 10-20 students
`/dataset_info scitail`

**📚 Educational Features:**
• ✅ Appropriate difficulty levels
• ✅ Clear learning objectives
• ✅ Well-documented tasks
• ✅ Multiple evaluation approaches
• ✅ Real-world relevance

**🎓 Teaching Benefits:**
• 📊 Demonstrates different ML concepts
• 🔬 Hands-on data science experience
• 📈 Measurable learning outcomes
• 💬 Discussion-provoking results
• 🔄 Iterative improvement cycles

**📋 Lesson Plan Ideas:**
1. **Data Exploration**: Students analyze dataset characteristics
2. **Preprocessing**: Clean and prepare data for ML
3. **Model Training**: Build and evaluate classifiers
4. **Results Analysis**: Interpret and discuss findings
5. **Improvement**: Iterate and enhance performance"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "Need datasets for teaching ML to undergraduate students"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify educational teaching focus
            assert "teaching" in response.lower()
            assert "classroom" in response.lower()
            assert "students" in response.lower()
            assert "lesson plan" in response.lower()
            assert "learning objectives" in response.lower()
            assert "sentiment140" in response
            assert "tweet_eval" in response
            assert "scitail" in response
    
    async def test_research_assistant_dataset_literature_review(self, mock_telegram_update, mock_telegram_context):
        """Test research assistant performing dataset literature review."""
        # Mock AI agent response for literature review
        mock_result = Mock()
        mock_result.output = """📚 **Dataset Literature Review: Question Answering**

**🔍 Most Influential QA Datasets:**

**1. SQuAD** 🏆 Most Cited (2,500+ papers)
📅 2016 | 👤 Rajpurkar et al. | 🎯 Reading Comprehension
📊 Impact: Established QA evaluation standard
`/dataset_info squad`

**2. SQuAD2.0** 🆕 Current Standard (1,800+ papers)
📅 2018 | 👤 Rajpurkar et al. | 🎯 Unanswerable Questions
📊 Impact: More realistic evaluation
`/dataset_info squad_v2`

**3. Natural Questions** 🌐 Real-world (800+ papers)
📅 2019 | 👤 Google et al. | 🎯 User Questions
📊 Impact: Real user query patterns
`/dataset_info natural_questions`

**📊 Citation Trends:**
• 2016-2018: SQuAD dominance
• 2018-2020: SQuAD2.0 adoption
• 2020-2022: Real-world datasets rise
• 2022-2024: Multi-modal QA datasets

**🔬 Research Evolution:**
1. **Extractive QA** → SQuAD (2016)
2. **Unanswerable QA** → SQuAD2.0 (2018)
3. **Real-world QA** → NaturalQuestions (2019)
4. **Multi-hop QA** → HotpotQA (2020)
5. **Conversational QA** → CoQA (2020)

**📄 Key Papers to Read:**
- Rajpurkar et al. (2016) "SQuAD: 100,000+ Questions..."
- Rajpurkar et al. (2018) "Know What You Don't Know..."
- Kwiatkowski et al. (2019) "Natural Questions..."
- Yang et al. (2018) "HotpotQA: A Dataset for Multi-hop..."
- Reddy et al. (2019) "CoQA: Conversational QA...""""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "What are the most cited question answering datasets in literature?"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify literature review focus
            assert "literature review" in response.lower()
            assert "cited" in response.lower()
            assert "papers" in response.lower()
            assert "research" in response.lower()
            assert "evolution" in response.lower()
            assert "squad" in response
            assert "natural_questions" in response


@pytest.mark.e2e
@pytest.mark.asyncio
class TestIndustryScenarios:
    """Test scenarios for industry and business applications."""
    
    async def test_business_sentiment_analysis_datasets(self, mock_telegram_update, mock_telegram_context):
        """Test business user finding sentiment analysis datasets."""
        # Mock AI agent response for business needs
        mock_result = Mock()
        mock_result.output = """💼 **Business-Ready Sentiment Analysis Datasets**

**1. financial_phrasebank** 💰 Financial Sentiment
👤 pk | 📊 Size: Medium | 💾 50,000 downloads
🎯 Financial News Analysis | 📈 Business Value: High
`/dataset_info financial_phrasebank`

**2. amazon_reviews_multi** 🛒 E-commerce Reviews
👤 amazon | 📊 Size: Large | 💾 200,000 downloads
🎯 Product Review Analysis | 📈 Business Value: High
`/dataset_info amazon_reviews_multi`

**3. yelp_review_full** ⭐ Service Reviews
👤 yelp | 📊 Size: Large | 💾 300,000 downloads
🎯 Service Quality Analysis | 📈 Business Value: High
`/dataset_info yelp_review_full`

**💼 Business Applications:**
• 📊 Market research and trend analysis
• 🛍️ Customer feedback monitoring
• 💰 Financial sentiment for trading
• ⭐ Service quality improvement
• 📱 Brand reputation management

**📈 ROI Considerations:**
• ✅ Direct business impact measurement
• ✅ Real-world data relevance
• ✅ Scalable to production volumes
• ✅ Integration with business systems

**🔧 Integration Examples:**
```python
# Customer sentiment analysis
from datasets import load_dataset
reviews = load_dataset('amazon_reviews_multi')
# Analyze sentiment trends for product decisions
```"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "Need sentiment analysis datasets for business intelligence"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify business focus
            assert "business" in response.lower()
            assert "sentiment analysis" in response.lower()
            assert "financial" in response.lower()
            assert "customer" in response.lower()
            assert "roi" in response.lower()
            assert "financial_phrasebank" in response
            assert "amazon_reviews_multi" in response
            assert "yelp_review_full" in response
    
    async def test_healthcare_medical_datasets(self, mock_telegram_update, mock_telegram_context):
        """Test healthcare professional finding medical datasets."""
        # Mock AI agent response for healthcare needs
        mock_result = Mock()
        mock_result.output = """🏥 **Healthcare & Medical Datasets**

**⚠️ Important: Always verify HIPAA compliance and ethical usage**

**1. medical_questions_pairs** ❓ Medical Q&A
👤 pubmed | 📊 Size: Medium | 📄 License: Custom
🎯 Medical Question Answering | 🏥 Clinical Relevance
`/dataset_info medical_questions_pairs`

**2. bioasq** 🔬 Biomedical QA
👤 nih | 📊 Size: Large | 📄 License: Custom
🎯 Biomedical Research | 🏥 Research Use Only
`/dataset_info bioasq`

**3. medqa** 💊 Medical QA
👤 pubmed | 📊 Size: Medium | 📄 License: Academic
🎯 Medical Knowledge | 🏥 Educational Use
`/dataset_info medqa`

**🏥 Healthcare Applications:**
• 📚 Medical education and training
• 🔬 Clinical decision support
• 💊 Drug information systems
• 📋 Medical literature analysis
• 🩺 Patient education tools

**⚖️ Compliance & Ethics:**
• 🔒 Verify HIPAA compliance
• 📋 Check institutional review board requirements
• 🔐 Ensure patient data privacy
• 📄 Review licensing terms carefully
• ⚖️ Consult legal and ethics teams

**🔬 Research Considerations:**
• 📊 Validate with medical professionals
• 🏥 Test in clinical environments
• 📈 Measure real-world impact
• 🔄 Continuous monitoring needed"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "Looking for medical datasets for healthcare AI project"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify healthcare focus
            assert "healthcare" in response.lower() or "medical" in response.lower()
            assert "hipaa" in response.lower()
            assert "compliance" in response.lower()
            assert "ethics" in response.lower()
            assert "clinical" in response.lower()
            assert "medical_questions_pairs" in response
            assert "bioasq" in response
            assert "medqa" in response


@pytest.mark.e2e
@pytest.mark.asyncio
class TestMultiModalScenarios:
    """Test scenarios involving multi-modal datasets."""
    
    async def test_vision_text_datasets(self, mock_telegram_update, mock_telegram_context):
        """Test finding vision-language datasets."""
        # Mock AI agent response for multi-modal needs
        mock_result = Mock()
        mock_result.output = """🖼️ **Vision-Language Datasets**

**1. coco** 📸 Image Captioning
👤 cocodataset | 📊 Size: Large | 💾 600,000 downloads
🎯 Image Captioning, Object Detection | 🖼️ Images + Text
`/dataset_info coco`

**2. flickr30k** 📷 Photo Description
👤 ilab | 📊 Size: Medium | 💾 150,000 downloads
🎯 Image Captioning | 🖼️ Images + Text
`/dataset_info flickr30k`

**3. visual_question_answering** ❓ VQA
👤 vqa | 📊 Size: Large | 💾 400,000 downloads
🎯 Visual QA | 🖼️ Images + Questions
`/dataset_info visual_question_answering`

**🔬 Multi-Modal Applications:**
• 📸 Image captioning and description
• ❓ Visual question answering
• 🔍 Image-text retrieval
• 🎨 Image generation from text
• 📊 Multi-modal understanding

**💻 Integration Example:**
```python
from datasets import load_dataset

# Load COCO for image captioning
coco = load_dataset('coco')
images = coco['train']['image']
captions = coco['train']['caption']

# Process multi-modal data
for img, caption in zip(images[:10], captions[:10]):
    print(f"Image: {img.shape}")
    print(f"Caption: {caption}")
```"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "Need datasets with images and text together"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify multi-modal focus
            assert "vision" in response.lower() or "multi-modal" in response.lower()
            assert "image" in response.lower()
            assert "text" in response.lower()
            assert "coco" in response
            assert "flickr30k" in response
            assert "visual_question_answering" in response


@pytest.mark.e2e
class TestWebAppRealWorldScenarios:
    """Test real-world scenarios using the web app interface."""
    
    def test_researcher_web_app_workflow(self):
        """Test researcher using web app for dataset discovery."""
        client = TestClient(app)
        
        # Mock search API
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = """🔍 **Found 5 datasets for:** `academic research`

**1. squad**
👤 Author: rajpurkar | 📊 Size: Medium | 💾 Downloads: 500,000
🎯 Tasks: Question Answering | 📄 License: MIT
`/dataset_info squad`

**2. glue**
👤 Author: nyu-mll | 📊 Size: Large | 💾 Downloads: 800,000
🎯 Tasks: Multiple NLP Tasks | 📄 License: MIT
`/dataset_info glue`"""
            
            # Step 1: Researcher searches for academic datasets
            search_response = client.get("/api/search?q=academic%20research&task=question-answering")
            assert search_response.status_code == 200
            search_data = search_response.json()
            assert search_data["success"] is True
            assert "academic research" in search_data["query"]
            
            # Step 2: Get detailed information about a dataset
            with patch('web_app.main.huggingface_dataset_tool.get_dataset_info') as mock_info:
                mock_info.return_value = """📊 **Dataset: squad**

📝 **Description:** The Stanford Question Answering Dataset...
👤 **Author:** rajpurkar
📄 **License:** MIT
💾 **Downloads:** 500,000
🎯 **Tasks:** Question Answering"""
                
                info_response = client.get("/api/dataset/squad")
                assert info_response.status_code == 200
                info_data = info_response.json()
                assert info_data["success"] is True
                assert "dataset" in info_data
            
            # Step 3: Analyze dataset quality
            with patch('web_app.main.dataset_analyzer.analyze_dataset_quality') as mock_analyze:
                mock_analyze.return_value = """📊 **Quality Analysis: squad**

**Overall Score:** 85.5/100 (A - Very Good)
**Factors:**
• Downloads: 90%
• Likes: 85%
• Documentation: 80%"""
                
                analysis_response = client.get("/api/analyze/squad")
                assert analysis_response.status_code == 200
                analysis_data = analysis_response.json()
                assert analysis_data["success"] is True
                assert "analysis" in analysis_data
    
    def test_developer_web_app_comparison_workflow(self):
        """Test developer using web app for dataset comparison."""
        client = TestClient(app)
        
        # Mock comparison API
        with patch('web_app.main.dataset_analyzer.compare_datasets') as mock_compare:
            mock_compare.return_value = """📊 **Dataset Comparison**

| Dataset | Size | Quality | Popularity | Overall |
|---------|------|---------|------------|--------|
| squad | 75 | 90 | 95 | 86.7 |
| squad_v2 | 80 | 85 | 88 | 84.3 |

**Best For:**
• Size: squad_v2
• Quality: squad
• Popularity: squad"""
            
            # Developer compares datasets
            response = client.get("/api/compare?dataset_ids=squad,squad_v2")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "comparison" in data
    
    def test_student_web_app_recommendation_workflow(self):
        """Test student using web app for dataset recommendations."""
        client = TestClient(app)
        
        # Mock recommendation API
        with patch('web_app.main.dataset_analyzer.recommend_datasets') as mock_recommend:
            mock_recommend.return_value = """🎯 **Recommended Datasets**

**1. imdb**
👤 Author: maas | 📊 Size: Small | 💾 Downloads: 300,000
🎯 Tasks: Text Classification
**Reason:** Perfect for beginners
**Features:** Clean data, well-documented"""
            
            # Student gets recommendations
            response = client.get("/api/recommend?q=binary%20classification&limit=5")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "recommendations" in data
            assert data["query"] == "binary classification"
