# Postman Testing Guide for Financial RAG System

This guide provides comprehensive instructions for testing the Financial RAG System using Postman.

## 📋 **Setup Instructions**

### 1. **Import Collection and Environment**

1. **Import Collection**:
   - Open Postman
   - Click "Import" button
   - Select `Financial_RAG_System.postman_collection.json`
   - Click "Import"

2. **Import Environment**:
   - Click "Import" button
   - Select `Financial_RAG_System.postman_environment.json`
   - Click "Import"
   - Select the "Financial RAG System Environment" from the environment dropdown

### 2. **Start the Server**

Before testing, ensure the Financial RAG System is running:

```bash
# Option 1: Use the startup script
python run.py

# Option 2: Manual startup
python init_system.py  # First time only
python main.py
```

The server will be available at `http://localhost:8000`

## 🧪 **Testing Workflow**

### **Phase 1: System Health Checks**

Start with these endpoints to ensure the system is running:

1. **Health Check** (`GET /health`)
   - Verifies system is running
   - Expected: `200 OK` with status information

2. **System Statistics** (`GET /stats`)
   - Shows document counts and index information
   - Expected: `200 OK` with system metrics

3. **Root Endpoint** (`GET /`)
   - Basic system information
   - Expected: `200 OK` with welcome message

### **Phase 2: Main Query Testing**

Test the primary `/query` endpoint with different scenarios:

#### **Semantic Search Tests**
- **FAQ Query**: "What is a mutual fund?"
- **Technical Query**: "What is CAGR and how is it calculated?"
- **Conceptual Query**: "What is an index fund and how does it work?"

#### **Lexical Search Tests**
- **Performance Query**: "Which funds have the best Sharpe ratio?"
- **Risk Query**: "Which funds have the lowest volatility?"
- **Keyword Query**: "CAGR" (exact term matching)

#### **Hybrid Search Tests**
- **Category Query**: "Show me large cap equity funds"
- **Comparison Query**: "Compare Axis Bluechip Fund with HDFC Top 100 Fund"
- **Selection Query**: "How do I choose the right mutual fund for investment?"

### **Phase 3: Direct Search Testing**

Test individual search methods:

#### **Semantic Search** (`GET /search/semantic`)
- Query: "best performing funds"
- Query: "balanced funds"

#### **Lexical Search** (`GET /search/lexical`)
- Query: "Sharpe ratio"
- Query: "CAGR"

#### **Hybrid Search** (`GET /search/hybrid`)
- Query: "small cap funds" (alpha=0.7)
- Query: "debt funds" (alpha=0.5)

### **Phase 4: Advanced Query Testing**

Test complex financial scenarios:

1. **High Risk-High Return**: "Which funds offer high returns with high risk?"
2. **Tax Benefits**: "What are ELSS funds and their benefits?"
3. **Fund Selection**: "How do I choose the right mutual fund for investment?"

### **Phase 5: Error Handling Tests**

Test system robustness:

1. **Invalid Retrieval Mode**: Use `"retrieval_mode": "invalid_mode"`
2. **Empty Query**: Send empty string as query
3. **Large K Value**: Test with `"k": 100`

## 📊 **Expected Response Formats**

### **Successful Query Response**
```json
{
    "answer": "Generated answer based on retrieved context",
    "retrieved_sources": [
        {
            "document": {
                "id": "faq_0",
                "type": "faq",
                "content": "Q: What is a mutual fund?\nA: A mutual fund pools money...",
                "metadata": {...}
            },
            "score": 0.85,
            "type": "semantic"
        }
    ],
    "retrieval_mode": "semantic",
    "query": "What is a mutual fund?"
}
```

### **Error Response**
```json
{
    "detail": "Error message describing what went wrong"
}
```

## 🔍 **Testing Scenarios**

### **Scenario 1: FAQ Questions**
**Purpose**: Test semantic understanding of general financial concepts

**Test Cases**:
- "What is a mutual fund?"
- "What is CAGR?"
- "What is the Sharpe ratio?"
- "What is an index fund?"

**Expected Behavior**:
- Semantic search should work best
- Retrieved sources should include FAQ documents
- Answers should be clear and educational

### **Scenario 2: Fund Performance Analysis**
**Purpose**: Test retrieval of specific fund data and metrics

**Test Cases**:
- "Which funds have the best Sharpe ratio?"
- "Show me large cap equity funds"
- "Which funds have the lowest volatility?"

**Expected Behavior**:
- Lexical search should work well for specific metrics
- Retrieved sources should include fund documents
- Answers should include specific fund names and metrics

### **Scenario 3: Comparative Analysis**
**Purpose**: Test complex queries requiring multiple fund comparisons

**Test Cases**:
- "Compare Axis Bluechip Fund with HDFC Top 100 Fund"
- "Which small cap funds perform better than large cap?"

**Expected Behavior**:
- Hybrid search should work best
- Multiple fund documents should be retrieved
- Answers should provide comparative analysis

### **Scenario 4: Investment Advice**
**Purpose**: Test queries requiring both FAQ knowledge and fund data

**Test Cases**:
- "How do I choose the right mutual fund for investment?"
- "What are the benefits of ELSS funds?"

**Expected Behavior**:
- Should retrieve both FAQ and fund documents
- Answers should combine general advice with specific fund information

## 📈 **Performance Testing**

### **Response Time Expectations**
- **Health checks**: < 100ms
- **Simple queries**: < 2 seconds
- **Complex queries**: < 5 seconds
- **Large k values**: < 10 seconds

### **Load Testing**
1. Send multiple concurrent requests
2. Test with different k values (1, 5, 10, 20)
3. Test different retrieval modes simultaneously

## 🐛 **Troubleshooting**

### **Common Issues**

1. **Connection Refused**
   - Ensure server is running on port 8000
   - Check if port is available

2. **Timeout Errors**
   - Increase timeout in Postman settings
   - Check if OpenAI API is responding

3. **Empty Responses**
   - Verify data files (faqs.csv, funds.csv) exist
   - Check if system initialization completed

4. **Poor Search Results**
   - Try different retrieval modes
   - Adjust k parameter
   - Check query formulation

### **Debug Steps**

1. **Check System Status**:
   ```
   GET /health
   GET /stats
   ```

2. **Verify Data Loading**:
   - Check `/stats` for document counts
   - Ensure both FAQ and fund documents are loaded

3. **Test Individual Components**:
   - Test semantic search directly
   - Test lexical search directly
   - Compare results

## 📝 **Test Results Documentation**

### **Record These Metrics**:
- Response times for different query types
- Accuracy of retrieved sources
- Quality of generated answers
- Error rates and types
- Performance under different loads

### **Success Criteria**:
- All health checks pass
- Query responses are relevant and accurate
- Different retrieval modes show appropriate results
- Error handling works correctly
- System performs within expected time limits

## 🚀 **Advanced Testing**

### **Custom Queries**
Create your own test cases:
- Industry-specific questions
- Complex multi-part queries
- Edge cases and boundary conditions

### **Automated Testing**
- Use Postman's collection runner
- Set up automated test scripts
- Monitor performance over time

### **Integration Testing**
- Test with different data sets
- Verify system behavior with missing data
- Test recovery from errors

This comprehensive testing approach ensures the Financial RAG System works correctly across all scenarios and provides reliable financial question answering capabilities.
