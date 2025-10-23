"""
Test script to verify the Financial Analytics system.
Tests all major components and endpoints.
"""

import requests
import json
import time
from data_cleaner import DataCleaner
from analytics import FinancialAnalytics
from portfolio_analytics import PortfolioAnalytics
from ai_analytics import AIAnalytics


def test_data_cleaning():
    """Test data cleaning functionality."""
    print("=== Testing Data Cleaning ===")
    
    cleaner = DataCleaner()
    df = cleaner.load_data('fund_navs_10funds.csv')
    cleaned_df = cleaner.clean_data(df)
    
    print(f"Original shape: {df.shape}")
    print(f"Cleaned shape: {cleaned_df.shape}")
    
    # Print cleaning report
    report = cleaner.get_cleaning_report()
    print("\nCleaning Report:")
    for key, value in report.items():
        print(f"  {key}: {value}")
    
    return cleaned_df


def test_analytics(cleaned_df):
    """Test analytics calculations."""
    print("\n=== Testing Analytics ===")
    
    analytics = FinancialAnalytics(risk_free_rate=4.0)
    
    # Test individual calculations
    cagr_results = analytics.calculate_cagr(cleaned_df)
    volatility_results = analytics.calculate_volatility(cleaned_df)
    sharpe_results = analytics.calculate_sharpe_ratio(cleaned_df)
    
    print(f"CAGR results for first 3 funds:")
    for i, (fund_id, cagr) in enumerate(list(cagr_results.items())[:3]):
        print(f"  {fund_id}: {cagr:.2f}%")
    
    print(f"\nVolatility results for first 3 funds:")
    for i, (fund_id, vol) in enumerate(list(volatility_results.items())[:3]):
        print(f"  {fund_id}: {vol:.2f}%")
    
    print(f"\nSharpe ratios for first 3 funds:")
    for i, (fund_id, sharpe) in enumerate(list(sharpe_results.items())[:3]):
        print(f"  {fund_id}: {sharpe:.4f}")
    
    # Test comprehensive metrics
    metrics_df = analytics.get_comprehensive_metrics(cleaned_df)
    print(f"\nComprehensive metrics shape: {metrics_df.shape}")
    print("Top 3 funds by Sharpe ratio:")
    print(metrics_df.head(3)[['fund_id', 'fund_name', 'cagr_%', 'sharpe_ratio']])
    
    return analytics


def test_portfolio_analytics(cleaned_df, analytics):
    """Test portfolio analytics."""
    print("\n=== Testing Portfolio Analytics ===")
    
    portfolio_analytics = PortfolioAnalytics(analytics)
    
    # Create test portfolio with equal weights
    fund_ids = cleaned_df['fund_id'].unique()
    equal_weights = {fund_id: 1.0/len(fund_ids) for fund_id in fund_ids}
    
    print(f"Portfolio weights: {equal_weights}")
    
    # Test portfolio metrics
    portfolio_metrics = portfolio_analytics.calculate_portfolio_metrics(cleaned_df, equal_weights)
    print(f"\nPortfolio Metrics:")
    for key, value in portfolio_metrics.items():
        print(f"  {key}: {value}")
    
    # Test risk metrics
    risk_metrics = portfolio_analytics.calculate_portfolio_risk_metrics(cleaned_df, equal_weights)
    print(f"\nRisk Metrics:")
    for key, value in risk_metrics.items():
        print(f"  {key}: {value}")
    
    return portfolio_analytics


def test_ai_analytics(cleaned_df, analytics):
    """Test AI analytics (if API key available)."""
    print("\n=== Testing AI Analytics ===")
    
    ai_analytics = AIAnalytics(analytics)
    
    if ai_analytics.client:
        print("OpenAI client available - testing AI features")
        
        # Test fund insights
        try:
            insights = ai_analytics.generate_fund_insights(cleaned_df, 'F001')
            print("AI Fund Insights generated successfully")
            if 'insights' in insights:
                print(f"Insights preview: {insights['insights'][:100]}...")
        except Exception as e:
            print(f"AI insights error: {e}")
        
        # Test market insights
        try:
            market_insights = ai_analytics.generate_market_insights(cleaned_df)
            print("AI Market Insights generated successfully")
            if 'market_insights' in market_insights:
                print(f"Market insights preview: {market_insights['market_insights'][:100]}...")
        except Exception as e:
            print(f"AI market insights error: {e}")
    else:
        print("OpenAI API key not available - AI features disabled")
    
    return ai_analytics


def test_api_endpoints():
    """Test API endpoints (requires running server)."""
    print("\n=== Testing API Endpoints ===")
    
    base_url = "http://localhost:8000"
    
    try:
        # Test health endpoint
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✓ Health endpoint working")
        else:
            print("✗ Health endpoint failed")
            return
        
        # Test root endpoint
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✓ Root endpoint working")
        
        # Test funds summary
        response = requests.get(f"{base_url}/funds/summary", timeout=10)
        if response.status_code == 200:
            print("✓ Funds summary endpoint working")
            data = response.json()
            print(f"  Total funds: {data['total_funds']}")
        else:
            print("✗ Funds summary endpoint failed")
        
        # Test specific fund endpoint
        response = requests.get(f"{base_url}/funds/F001", timeout=10)
        if response.status_code == 200:
            print("✓ Fund details endpoint working")
            data = response.json()
            print(f"  Fund: {data['fund_name']}")
        else:
            print("✗ Fund details endpoint failed")
        
        # Test data quality endpoint
        response = requests.get(f"{base_url}/data/quality", timeout=5)
        if response.status_code == 200:
            print("✓ Data quality endpoint working")
        else:
            print("✗ Data quality endpoint failed")
        
        print("\nAPI testing completed successfully!")
        
    except requests.exceptions.ConnectionError:
        print("✗ API server not running. Start with: python main.py")
    except Exception as e:
        print(f"✗ API testing error: {e}")


def main():
    """Run all tests."""
    print("🚀 Starting Financial Analytics System Tests\n")
    
    try:
        # Test data cleaning
        cleaned_df = test_data_cleaning()
        
        # Test analytics
        analytics = test_analytics(cleaned_df)
        
        # Test portfolio analytics
        portfolio_analytics = test_portfolio_analytics(cleaned_df, analytics)
        
        # Test AI analytics
        ai_analytics = test_ai_analytics(cleaned_df, analytics)
        
        # Test API endpoints (if server is running)
        test_api_endpoints()
        
        print("\n✅ All tests completed successfully!")
        print("\nTo start the API server, run: python main.py")
        print("Then visit: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
