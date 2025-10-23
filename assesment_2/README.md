# Financial Data ETL & Analytics System

A comprehensive FastAPI-based system for analyzing mutual fund performance with advanced analytics, portfolio optimization, and AI-powered insights.

## 🚀 Features

### Core Requirements
- **Data Cleaning**: Handles missing values, duplicates, and data consistency
- **Financial Analytics**: Calculates CAGR, Volatility, Sharpe Ratio, and more
- **FastAPI Endpoints**: RESTful API for fund analysis
- **Fund Metrics**: Individual fund performance analysis

### Bonus Features
- **Portfolio Analytics**: Weighted portfolio metrics and risk analysis
- **AI Integration**: OpenAI-powered insights and recommendations
- **Risk Management**: VaR, CVaR, and drawdown analysis
- **Portfolio Optimization**: Automated weight optimization

## 📊 Analytics Capabilities

### Individual Fund Metrics
- **CAGR**: Compound Annual Growth Rate
- **Volatility**: Standard deviation of returns (annualized)
- **Sharpe Ratio**: Risk-adjusted return metric
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Beta**: Correlation with market benchmark

### Portfolio Metrics
- **Weighted CAGR**: Portfolio-level return calculation
- **Portfolio Volatility**: Risk-adjusted portfolio volatility
- **Value at Risk (VaR)**: 95% confidence level risk metric
- **Conditional VaR (CVaR)**: Expected loss beyond VaR
- **Portfolio Drawdown**: Maximum portfolio decline

### AI-Powered Features
- **Fund Insights**: AI-generated performance analysis
- **Risk Classification**: Automated risk profile assessment
- **Market Insights**: Sector-wide performance analysis
- **Portfolio Recommendations**: AI-driven rebalancing suggestions

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.10+ (for local development)
- Docker and Docker Compose (for containerized deployment)
- uv (for virtual environment management)

### Option 1: Docker Deployment (Recommended)

1. **Clone and Navigate**
   ```bash
   cd assesment_2
   ```

2. **Configure Environment (Optional)**
   ```bash
   cp env_example.txt .env
   # Edit .env with your OpenAI API key for AI features
   ```

3. **Build and Run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Access the API**
   - API: `http://localhost:8000`
   - Documentation: `http://localhost:8000/docs`

### Option 2: Local Development

1. **Clone and Navigate**
   ```bash
   cd assesment_2
   ```

2. **Create Virtual Environment**
   ```bash
   uv venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # Linux/Mac
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment (Optional)**
   ```bash
   cp env_example.txt .env
   # Edit .env with your OpenAI API key for AI features
   ```

5. **Run the Application**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## 🐳 Docker Deployment

### Quick Start with Docker

1. **Build and run the container**
   ```bash
   docker-compose up --build
   ```

2. **Access the API**
   - API: `http://localhost:8000`
   - Documentation: `http://localhost:8000/docs`

### Docker Commands

```bash
# Build the image
docker build -t financial-analytics-api .

# Run the container
docker run -p 8000:8000 --env-file .env financial-analytics-api

# Run with Docker Compose
docker-compose up --build

# Stop the services
docker-compose down

# View logs
docker-compose logs -f

# Run in detached mode
docker-compose up -d --build
```

### Environment Variables

Create a `.env` file with the following variables:

```bash
OPENAI_API_KEY=your_openai_api_key_here
RISK_FREE_RATE=4.0
HOST=0.0.0.0
PORT=8000
```

### Docker Features

- **Multi-stage build** for optimized image size
- **Health checks** for container monitoring
- **Volume mounting** for data persistence
- **Environment variable** configuration
- **Automatic restart** on failure

## 📚 API Documentation

### Core Endpoints

#### Fund Analytics
- `GET /funds/summary` - Summary of all funds with top performers
- `GET /funds/{fund_id}` - Detailed metrics for specific fund
- `GET /funds/{fund_id}/metrics` - Specific metrics for a fund
- `GET /funds/rankings/{metric}` - Fund rankings by metric

#### Data Quality
- `GET /data/quality` - Data cleaning report

### Bonus Endpoints

#### Portfolio Analytics
- `POST /portfolio/analyze` - Analyze portfolio with given weights
- `GET /portfolio/optimize` - Get optimized portfolio weights

#### AI-Powered Features
- `GET /ai/insights/{fund_id}` - AI insights for specific fund
- `GET /ai/risk-profile/{fund_id}` - AI risk classification
- `GET /ai/market-insights` - AI market analysis
- `POST /ai/portfolio-recommendations` - AI portfolio recommendations

## 🔧 Usage Examples

### Basic Fund Analysis

```python
import requests

# Get fund summary
response = requests.get("http://localhost:8000/funds/summary")
print(response.json())

# Get specific fund details
response = requests.get("http://localhost:8000/funds/F001")
print(response.json())
```

### Portfolio Analysis

```python
# Analyze a portfolio
portfolio_weights = {
    "F001": 0.3,
    "F002": 0.3,
    "F003": 0.4
}

response = requests.post(
    "http://localhost:8000/portfolio/analyze",
    json=portfolio_weights
)
print(response.json())
```

### AI-Powered Insights

```python
# Get AI insights for a fund
response = requests.get("http://localhost:8000/ai/insights/F001")
print(response.json())

# Get AI portfolio recommendations
response = requests.post(
    "http://localhost:8000/ai/portfolio-recommendations",
    json=portfolio_weights,
    params={"risk_tolerance": "moderate"}
)
print(response.json())
```

## 📈 Data Structure

### Input Data Format
The system expects a CSV file with the following columns:
- `fund_id`: Unique fund identifier
- `fund_name`: Fund name
- `date`: Date in YYYY-MM-DD format
- `nav`: Net Asset Value (float)

### Data Quality Features
- **Missing Value Handling**: Forward/backward fill for missing NAVs
- **Duplicate Removal**: Automatic duplicate detection and removal
- **Data Validation**: Negative NAV detection and correction
- **Extreme Value Capping**: Outlier detection and capping

## 🎯 Design Decisions & Trade-offs

### Architecture Choices

1. **Modular Design**: Separated concerns into distinct modules
   - `data_cleaner.py`: Data preprocessing
   - `analytics.py`: Financial calculations
   - `portfolio_analytics.py`: Portfolio-level analysis
   - `ai_analytics.py`: AI-powered features

2. **FastAPI Framework**: Chosen for its automatic documentation and type safety
   - Automatic OpenAPI/Swagger documentation
   - Built-in request/response validation
   - Async support for better performance

3. **Pandas for Data Processing**: Efficient for financial time series analysis
   - Built-in time series functions
   - Groupby operations for fund-level calculations
   - Easy data manipulation and cleaning

### Performance Optimizations

1. **Caching Strategy**: Pre-calculated metrics during startup
2. **Vectorized Operations**: NumPy/Pandas for efficient calculations
3. **Memory Management**: Efficient data structures for large datasets

### Error Handling

1. **Graceful Degradation**: System continues without AI if API key missing
2. **Comprehensive Logging**: Detailed error tracking and debugging
3. **Input Validation**: Pydantic models for request/response validation

## 🔒 Security Considerations

1. **Environment Variables**: Sensitive data stored in environment variables
2. **Input Sanitization**: All inputs validated and sanitized
3. **Error Messages**: No sensitive information in error responses

## 🚀 Future Enhancements

1. **Database Integration**: Persistent storage for historical data
2. **Real-time Updates**: WebSocket support for live data
3. **Advanced Optimization**: Mean-variance optimization algorithms
4. **Machine Learning**: Predictive models for fund performance
5. **Visualization**: Charts and graphs for better insights

## 📋 Testing

### Manual Testing
```bash
# Test data cleaning
python data_cleaner.py

# Test analytics
python analytics.py

# Test portfolio analytics
python portfolio_analytics.py

# Test AI analytics (requires OpenAI API key)
python ai_analytics.py
```

### API Testing
Visit `http://localhost:8000/docs` for interactive API documentation.

## 🐛 Troubleshooting

### Common Issues

1. **Missing Dependencies**: Ensure all packages are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **OpenAI API Errors**: Check API key configuration
   ```bash
   # Set in .env file
   OPENAI_API_KEY=your_key_here
   ```

3. **Data Loading Issues**: Ensure CSV file is in correct format
   - Check column names: fund_id, fund_name, date, nav
   - Verify date format: YYYY-MM-DD
   - Ensure NAV values are numeric

### Performance Issues

1. **Slow Startup**: Large datasets may take time to process
2. **Memory Usage**: Monitor memory usage with large datasets
3. **API Timeouts**: AI features may take longer due to OpenAI API calls

## 📞 Support

For issues or questions:
1. Check the logs for detailed error messages
2. Verify data format and API key configuration
3. Review the API documentation at `/docs`

## 📄 License

This project is part of the Qonfido Founding Engineer Assessment.
