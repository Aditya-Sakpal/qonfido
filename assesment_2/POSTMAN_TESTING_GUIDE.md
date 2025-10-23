# Financial Analytics API - Postman Testing Guide

## 🚀 Quick Start

### 1. Import Collection and Environment
1. **Import Collection**: `Financial_Analytics_API.postman_collection.json`
2. **Import Environment**: `Financial_Analytics_API.postman_environment.json`
3. **Select Environment**: Choose "Financial Analytics API Environment"

### 2. Start the API Server
```bash
cd assesment_2
.venv\Scripts\activate
python main.py
```

### 3. Verify API is Running
- Visit: `http://localhost:8000/docs` (Interactive API documentation)
- Or test: `GET http://localhost:8000/health`

## 📋 Collection Structure

### Core Endpoints
- **Root - API Information**: Basic API info and available endpoints
- **Health Check**: API status and data loading verification
- **Data Quality Report**: Data cleaning statistics and quality metrics

### Fund Analytics
- **Funds Summary**: Overview of all funds with top performers
- **Fund Details**: Individual fund analysis (F001, F002, etc.)
- **Fund Metrics**: Specific metrics (CAGR, Volatility, Sharpe Ratio, etc.)

### Fund Rankings
- **By Sharpe Ratio**: Top funds ranked by risk-adjusted returns
- **By CAGR**: Top funds ranked by compound annual growth rate
- **By Volatility**: Most stable funds (lowest volatility)

### Portfolio Analytics
- **Analyze Portfolio**: Calculate portfolio metrics with custom weights
- **Optimize Portfolio**: Get optimized portfolio weights
- **Risk Analysis**: VaR, CVaR, and drawdown analysis

### AI-Powered Features
- **AI Fund Insights**: GPT-powered fund analysis and recommendations
- **AI Risk Profile**: Automated risk classification
- **AI Market Insights**: Sector-wide performance analysis
- **AI Portfolio Recommendations**: Intelligent rebalancing suggestions

## 🧪 Testing Scenarios

### Scenario 1: Basic Fund Analysis
1. **Health Check** → Verify API is running
2. **Funds Summary** → Get overview of all funds
3. **Fund Details (F001)** → Deep dive into specific fund
4. **Fund Metrics (F001)** → Get specific performance metrics

### Scenario 2: Portfolio Construction
1. **Fund Rankings (Sharpe Ratio)** → Identify top performers
2. **Analyze Portfolio (Equal Weight)** → Test equal-weight portfolio
3. **Analyze Portfolio (Concentrated)** → Test concentrated portfolio
4. **Optimize Portfolio** → Get optimized weights

### Scenario 3: AI-Enhanced Analysis
1. **AI Fund Insights (F002)** → Get AI analysis of top fund
2. **AI Risk Profile (F001)** → Get risk classification
3. **AI Market Insights** → Get sector-wide analysis
4. **AI Portfolio Recommendations** → Get AI-powered suggestions

## 📊 Expected Responses

### Fund Summary Response
```json
{
  "total_funds": 10,
  "data_period": "2022-01-01 to 2022-01-31",
  "risk_free_rate": 4.0,
  "top_performers": [
    {
      "fund_id": "F002",
      "fund_name": "HDFC Top 100 Fund",
      "cagr_percent": 15.25,
      "volatility_percent": 12.5,
      "sharpe_ratio": 0.89,
      "max_drawdown_percent": -8.2,
      "beta": 0.95
    }
  ]
}
```

### Portfolio Analysis Response
```json
{
  "portfolio_metrics": {
    "portfolio_cagr": 12.45,
    "portfolio_volatility": 10.8,
    "portfolio_sharpe": 0.78,
    "total_weight": 1.0
  },
  "risk_metrics": {
    "var_95": -2.5,
    "cvar_95": -3.8,
    "max_drawdown": -5.2
  },
  "weights": {
    "F001": 0.2,
    "F002": 0.2,
    "F003": 0.2,
    "F004": 0.2,
    "F005": 0.2
  }
}
```

## 🔧 Configuration

### Environment Variables
- **base_url**: `http://localhost:8000` (API server URL)
- **api_version**: `1.0.0` (API version)
- **risk_free_rate**: `4.0` (Risk-free rate for Sharpe ratio)
- **openai_api_key**: Your OpenAI API key (for AI features)

### Customizing Requests
1. **Change Fund IDs**: Replace F001, F002, etc. with actual fund IDs
2. **Adjust Portfolio Weights**: Modify JSON payloads for different allocations
3. **Update Limits**: Change `limit` parameter in ranking requests
4. **Risk Tolerance**: Modify `risk_tolerance` parameter for AI recommendations

## 🚨 Troubleshooting

### Common Issues

1. **Connection Refused**
   - Ensure API server is running: `python main.py`
   - Check if port 8000 is available
   - Verify base_url in environment

2. **404 Not Found**
   - Check fund IDs exist in the dataset
   - Verify endpoint URLs are correct
   - Ensure API server is fully loaded

3. **500 Internal Server Error**
   - Check server logs for detailed error messages
   - Verify data file exists: `fund_navs_10funds.csv`
   - Ensure all dependencies are installed

4. **AI Features Not Working**
   - Verify OpenAI API key is set in environment
   - Check API key is valid and has credits
   - AI features will show "API key required" message if not configured

### Data Validation
- **Fund IDs**: F001, F002, F003, F004, F005, F006, F007, F008, F009, F010
- **Metrics**: cagr, volatility, sharpe_ratio, max_drawdown, beta
- **Risk Tolerance**: conservative, moderate, aggressive

## 📈 Performance Testing

### Load Testing
1. **Concurrent Requests**: Test multiple simultaneous API calls
2. **Large Portfolios**: Test with all 10 funds in portfolio
3. **AI Endpoints**: Test AI features with various fund combinations

### Expected Performance
- **Response Time**: < 100ms for most endpoints
- **AI Features**: 2-5 seconds (depends on OpenAI API)
- **Portfolio Analysis**: < 500ms for complex portfolios

## 🎯 Best Practices

### Request Organization
1. **Start with Health Check** → Verify API status
2. **Get Overview** → Use summary endpoints first
3. **Drill Down** → Use specific fund endpoints
4. **Test Portfolios** → Use portfolio analysis endpoints
5. **AI Enhancement** → Use AI features for insights

### Data Validation
1. **Check Response Codes** → 200 for success, 404 for not found, 500 for errors
2. **Validate Response Structure** → Ensure all expected fields are present
3. **Test Edge Cases** → Invalid fund IDs, extreme portfolio weights
4. **Performance Monitoring** → Track response times

### Environment Management
1. **Use Environment Variables** → For base URLs and API keys
2. **Separate Environments** → Development, staging, production
3. **Secure API Keys** → Use Postman's secret variable type
4. **Version Control** → Export collections for team sharing

## 📚 Additional Resources

- **API Documentation**: `http://localhost:8000/docs`
- **OpenAPI Spec**: `http://localhost:8000/openapi.json`
- **Health Check**: `http://localhost:8000/health`
- **Data Quality**: `http://localhost:8000/data/quality`

## 🔄 Collection Updates

To update the collection:
1. Export current collection from Postman
2. Update JSON file with new endpoints
3. Re-import into Postman
4. Test all endpoints to ensure compatibility

---

**Happy Testing!** 🚀

This collection provides comprehensive testing coverage for all Financial Analytics API features, from basic fund analysis to advanced AI-powered insights.
