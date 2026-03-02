# End-to-End Test Suite

This directory contains comprehensive end-to-end tests for the Hugging Face dataset integration system.

## Test Structure

### Test Files

1. **`conftest.py`** - Test configuration and shared fixtures
2. **`test_telegram_bot_workflows.py`** - Complete Telegram bot command workflows
3. **`test_web_app_user_journeys.py`** - Web app user interface and API testing
4. **`test_cross_component_integration.py`** - Integration between system components
5. **`test_performance_load.py`** - Performance and load testing
6. **`test_real_world_scenarios.py`** - Practical use case scenarios
7. **`test_security_reliability.py`** - Security and reliability testing

### Test Categories

#### 🔧 Unit Tests (`@pytest.mark.unit`)
- Individual component testing
- Mocked external dependencies
- Fast execution

#### 🔗 Integration Tests (`@pytest.mark.integration`)
- Component interaction testing
- Real dependency integration
- Medium execution time

#### 🔄 End-to-End Tests (`@pytest.mark.e2e`)
- Complete workflow testing
- User journey validation
- Longer execution time

#### ⚡ Performance Tests (`@pytest.mark.performance`)
- Response time validation
- Load testing
- Resource usage monitoring

#### 🔒 Security Tests (`@pytest.mark.security`)
- Input validation
- Data protection
- Abuse prevention

#### 🛡️ Reliability Tests (`@pytest.mark.reliability`)
- Error handling
- System recovery
- Graceful degradation

## Running Tests

### All Tests
```bash
python -m pytest tests/e2e/ -v
```

### Specific Categories
```bash
# Unit tests only
python -m pytest tests/e2e/ -m unit -v

# Integration tests only
python -m pytest tests/e2e/ -m integration -v

# End-to-end tests only
python -m pytest tests/e2e/ -m e2e -v

# Performance tests only
python -m pytest tests/e2e/ -m performance -v

# Security tests only
python -m pytest tests/e2e/ -m security -v

# Reliability tests only
python -m pytest tests/e2e/ -m reliability -v
```

### Specific Test Files
```bash
# Telegram bot tests
python -m pytest tests/e2e/test_telegram_bot_workflows.py -v

# Web app tests
python -m pytest tests/e2e/test_web_app_user_journeys.py -v

# Performance tests
python -m pytest tests/e2e/test_performance_load.py -v
```

### With Coverage
```bash
python -m pytest tests/e2e/ --cov=tools --cov=web_app --cov-report=html
```

## Test Coverage Areas

### 🤖 Telegram Bot Testing
- **Command Workflows**: `/dataset`, `/dataset_info`, `/dataset_trending`, `/dataset_compare`
- **Natural Language Queries**: Conversational dataset discovery
- **Error Handling**: Invalid inputs, API failures, rate limits
- **Memory Integration**: Context-aware responses
- **Performance**: Response times, concurrent users

### 🌐 Web App Testing
- **User Interface**: Page loading, responsive design
- **API Endpoints**: All `/api/*` endpoints
- **User Journeys**: Search → Details → Analysis → Comparison
- **Error Handling**: Invalid parameters, service failures
- **Performance**: Load times, concurrent requests
- **Telegram Integration**: WebApp API compatibility

### 🔗 Integration Testing
- **Bot ↔ Web App**: Shared tools and data consistency
- **Caching**: Cross-component cache behavior
- **Memory System**: Dataset preference storage and retrieval
- **Tool Registration**: AI agent integration
- **Error Propagation**: Consistent error handling

### ⚡ Performance Testing
- **Response Times**: Search, info, analysis operations
- **Concurrent Users**: 50+ simultaneous users
- **Memory Usage**: Resource consumption monitoring
- **Cache Performance**: Hit rates and optimization
- **Scalability**: Performance under increasing load

### 🎯 Real-World Scenarios
- **Academic Researchers**: Paper datasets, benchmarking, quality assessment
- **Developers**: API integration, production datasets, code generation
- **Students**: Beginner datasets, educational content
- **Business Users**: Commercial datasets, ROI considerations
- **Healthcare**: Medical datasets, compliance requirements

### 🔒 Security Testing
- **Input Validation**: SQL injection, XSS, path traversal
- **Rate Limiting**: Abuse prevention
- **Data Privacy**: Sensitive data protection
- **Cache Security**: File permissions and access control
- **User Isolation**: Data separation between users

### 🛡️ Reliability Testing
- **Error Recovery**: API failures, network timeouts
- **System Stability**: Memory leaks, concurrent errors
- **Graceful Degradation**: Partial service failures
- **Data Consistency**: Cross-component data integrity

## Test Data and Mocking

### Mock Hugging Face API
The test suite uses comprehensive mocking to simulate:
- Dataset search results
- Dataset information
- API errors and failures
- Rate limiting scenarios

### Sample Datasets
Mock datasets include:
- **squad**: Question answering benchmark
- **imdb**: Movie review sentiment analysis
- **glue**: Multi-task benchmark
- **sentiment140**: Twitter sentiment analysis

### Error Scenarios
Tested error conditions:
- API unavailability
- Network timeouts
- Rate limiting
- Invalid dataset IDs
- Malformed requests

## Performance Benchmarks

### Response Time Thresholds
- **Dataset Search**: < 2.0 seconds
- **Dataset Info**: < 1.5 seconds
- **Quality Analysis**: < 3.0 seconds
- **Web Page Load**: < 3.0 seconds

### Load Testing
- **Concurrent Users**: 50+ simultaneous users
- **Cache Hit Rate**: > 70% for repeated queries
- **Memory Usage**: < 100MB increase during testing

## Security Validation

### Input Sanitization
- SQL injection prevention
- XSS protection
- Path traversal blocking
- Parameter validation

### Data Protection
- User data isolation
- Cache file permissions
- Sensitive data filtering
- API key protection

## Continuous Integration

### GitHub Actions
```yaml
name: E2E Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run E2E tests
        run: python -m pytest tests/e2e/ -v
```

### Test Reports
- HTML coverage reports
- Performance metrics
- Security scan results
- Error analysis

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
2. **Mock Failures**: Check mock configuration in conftest.py
3. **Async Test Failures**: Verify pytest-asyncio is installed
4. **Performance Test Flakiness**: Run on dedicated hardware
5. **Cache Conflicts**: Clean test cache between runs

### Debug Mode
```bash
# Run with verbose output
python -m pytest tests/e2e/ -v -s

# Run specific test with debugging
python -m pytest tests/e2e/test_telegram_bot_workflows.py::TestTelegramBotWorkflows::test_dataset_search_command_workflow -v -s
```

### Test Environment
- Python 3.8+
- pytest 6.0+
- pytest-asyncio
- pytest-mock
- All project dependencies

## Contributing

### Adding New Tests
1. Choose appropriate test file or create new one
2. Use existing fixtures from conftest.py
3. Add appropriate pytest markers
4. Include both positive and negative test cases
5. Document test purpose and expected behavior

### Test Standards
- Use descriptive test names
- Include setup and teardown where needed
- Mock external dependencies
- Test both success and failure scenarios
- Verify performance characteristics where applicable

## Coverage Goals

### Target Coverage
- **Overall Code Coverage**: > 90%
- **Dataset Tools**: > 95%
- **Web App APIs**: > 90%
- **Bot Commands**: > 95%
- **Error Handling**: > 85%

### Coverage Reports
```bash
# Generate HTML coverage report
python -m pytest tests/e2e/ --cov=tools --cov=web_app --cov-report=html

# Check coverage thresholds
python -m pytest tests/e2e/ --cov=tools --cov=web_app --cov-fail-under=90
```

This comprehensive test suite ensures the Hugging Face dataset integration is reliable, secure, and performs well under real-world conditions.
