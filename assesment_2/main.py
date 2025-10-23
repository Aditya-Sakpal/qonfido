"""
FastAPI application for Financial Data ETL & Analytics.
Provides endpoints for fund performance analysis and metrics.
"""

import os
import logging
from typing import Dict, List, Optional
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
from dotenv import load_dotenv

from data_cleaner import DataCleaner
from analytics import FinancialAnalytics
from portfolio_analytics import PortfolioAnalytics
from ai_analytics import AIAnalytics

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for data and analytics
data_cleaner = DataCleaner()
analytics = None
portfolio_analytics = None
ai_analytics = None
cleaned_data = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown."""
    global analytics, portfolio_analytics, ai_analytics, cleaned_data
    
    # Startup
    try:
        logger.info("Starting Financial Analytics API...")
        
        # Load and clean data
        logger.info("Loading and cleaning data...")
        raw_data = data_cleaner.load_data('fund_navs_10funds.csv')
        cleaned_data = data_cleaner.clean_data(raw_data)
        
        # Initialize analytics with risk-free rate from environment
        risk_free_rate = float(os.getenv('RISK_FREE_RATE', 4.0))
        analytics = FinancialAnalytics(risk_free_rate=risk_free_rate)
        portfolio_analytics = PortfolioAnalytics(analytics)
        ai_analytics = AIAnalytics(analytics)
        
        logger.info(f"API initialized successfully with {len(cleaned_data)} data points")
        logger.info(f"Risk-free rate set to {risk_free_rate}%")
        
    except Exception as e:
        logger.error(f"Failed to initialize API: {e}")
        raise
    
    yield
    
    # Shutdown (if needed)

# Initialize FastAPI app
app = FastAPI(
    title="Financial Fund Analytics API",
    description="API for analyzing mutual fund performance metrics",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for API responses
class FundMetrics(BaseModel):
    fund_id: str
    fund_name: str
    cagr_percent: float
    volatility_percent: float
    sharpe_ratio: float
    max_drawdown_percent: float
    beta: float

class FundSummary(BaseModel):
    total_funds: int
    data_period: str
    risk_free_rate: float
    top_performers: List[FundMetrics]

class FundDetail(BaseModel):
    fund_id: str
    fund_name: str
    metrics: FundMetrics
    data_points: int
    date_range: str

class ErrorResponse(BaseModel):
    error: str
    detail: str


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Financial Fund Analytics API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=Dict[str, str])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "data_loaded": str(cleaned_data is not None),
        "analytics_ready": str(analytics is not None)
    }


@app.get("/funds/summary", response_model=FundSummary)
async def get_funds_summary():
    """
    Get summary analytics for all funds.
    Returns top performers and overall statistics.
    """
    if analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="Analytics not initialized")
    
    try:
        # Calculate comprehensive metrics
        metrics_df = analytics.get_comprehensive_metrics(cleaned_data)
        
        # Get data period
        start_date = cleaned_data['date'].min().strftime('%Y-%m-%d')
        end_date = cleaned_data['date'].max().strftime('%Y-%m-%d')
        data_period = f"{start_date} to {end_date}"
        
        # Get top 5 performers by Sharpe ratio
        top_performers = []
        for _, row in metrics_df.head(5).iterrows():
            top_performers.append(FundMetrics(
                fund_id=row['fund_id'],
                fund_name=row['fund_name'],
                cagr_percent=row['cagr_%'],
                volatility_percent=row['volatility_%'],
                sharpe_ratio=row['sharpe_ratio'],
                max_drawdown_percent=row['max_drawdown_%'],
                beta=row['beta']
            ))
        
        return FundSummary(
            total_funds=len(metrics_df),
            data_period=data_period,
            risk_free_rate=analytics.risk_free_rate * 100,
            top_performers=top_performers
        )
        
    except Exception as e:
        logger.error(f"Error in funds summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/funds/{fund_id}", response_model=FundDetail)
async def get_fund_details(fund_id: str):
    """
    Get detailed metrics for a specific fund.
    
    Args:
        fund_id: The fund identifier (e.g., F001, F002, etc.)
    """
    if analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="Analytics not initialized")
    
    try:
        # Check if fund exists
        fund_data = cleaned_data[cleaned_data['fund_id'] == fund_id]
        if fund_data.empty:
            raise HTTPException(status_code=404, detail=f"Fund {fund_id} not found")
        
        # Calculate metrics for this fund
        metrics_df = analytics.get_comprehensive_metrics(cleaned_data)
        fund_metrics = metrics_df[metrics_df['fund_id'] == fund_id]
        
        if fund_metrics.empty:
            raise HTTPException(status_code=404, detail=f"Metrics not available for fund {fund_id}")
        
        row = fund_metrics.iloc[0]
        
        # Get fund details
        fund_name = fund_data['fund_name'].iloc[0]
        data_points = len(fund_data)
        start_date = fund_data['date'].min().strftime('%Y-%m-%d')
        end_date = fund_data['date'].max().strftime('%Y-%m-%d')
        date_range = f"{start_date} to {end_date}"
        
        return FundDetail(
            fund_id=fund_id,
            fund_name=fund_name,
            metrics=FundMetrics(
                fund_id=row['fund_id'],
                fund_name=row['fund_name'],
                cagr_percent=row['cagr_%'],
                volatility_percent=row['volatility_%'],
                sharpe_ratio=row['sharpe_ratio'],
                max_drawdown_percent=row['max_drawdown_%'],
                beta=row['beta']
            ),
            data_points=data_points,
            date_range=date_range
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting fund details for {fund_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/funds/{fund_id}/metrics", response_model=Dict[str, float])
async def get_fund_metrics(
    fund_id: str,
    metric: Optional[str] = Query(None, description="Specific metric to return (cagr, volatility, sharpe, drawdown, beta)")
):
    """
    Get specific metrics for a fund.
    
    Args:
        fund_id: The fund identifier
        metric: Optional specific metric to return
    """
    if analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="Analytics not initialized")
    
    try:
        # Check if fund exists
        fund_data = cleaned_data[cleaned_data['fund_id'] == fund_id]
        if fund_data.empty:
            raise HTTPException(status_code=404, detail=f"Fund {fund_id} not found")
        
        # Calculate all metrics
        cagr_results = analytics.calculate_cagr(cleaned_data)
        volatility_results = analytics.calculate_volatility(cleaned_data)
        sharpe_results = analytics.calculate_sharpe_ratio(cleaned_data)
        drawdown_results = analytics.calculate_max_drawdown(cleaned_data)
        beta_results = analytics.calculate_beta(cleaned_data)
        
        # Prepare response
        metrics = {
            'cagr': cagr_results.get(fund_id, 0.0),
            'volatility': volatility_results.get(fund_id, 0.0),
            'sharpe_ratio': sharpe_results.get(fund_id, 0.0),
            'max_drawdown': drawdown_results.get(fund_id, 0.0),
            'beta': beta_results.get(fund_id, 0.0)
        }
        
        if metric:
            if metric not in metrics:
                raise HTTPException(status_code=400, detail=f"Invalid metric: {metric}")
            return {metric: metrics[metric]}
        
        return metrics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting metrics for {fund_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/funds/rankings/{metric}", response_model=List[FundMetrics])
async def get_fund_rankings(
    metric: str,
    limit: int = Query(10, description="Number of top funds to return")
):
    """
    Get fund rankings by specified metric.
    
    Args:
        metric: Metric to rank by
        limit: Number of top funds to return
    """
    if analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="Analytics not initialized")
    
    try:
        # Get top performers
        top_performers = analytics.get_top_performers(cleaned_data, metric, limit)
        
        # Convert to response format
        rankings = []
        for _, row in top_performers.iterrows():
            rankings.append(FundMetrics(
                fund_id=row['fund_id'],
                fund_name=row['fund_name'],
                cagr_percent=row['cagr_%'],
                volatility_percent=row['volatility_%'],
                sharpe_ratio=row['sharpe_ratio'],
                max_drawdown_percent=row['max_drawdown_%'],
                beta=row['beta']
            ))
        
        return rankings
        
    except Exception as e:
        logger.error(f"Error getting rankings: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/data/quality", response_model=Dict)
async def get_data_quality_report():
    """Get data quality report from the cleaning process."""
    if data_cleaner is None:
        raise HTTPException(status_code=500, detail="Data cleaner not initialized")
    
    try:
        report = data_cleaner.get_cleaning_report()
        
        # Convert numpy types to native Python types for JSON serialization
        serializable_report = {}
        for key, value in report.items():
            if hasattr(value, 'item'):  # numpy scalar
                serializable_report[key] = value.item()
            elif hasattr(value, 'tolist'):  # numpy array
                serializable_report[key] = value.tolist()
            else:
                serializable_report[key] = value
        
        return serializable_report
        
    except Exception as e:
        logger.error(f"Error getting data quality report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Bonus endpoints for portfolio analytics
@app.post("/portfolio/analyze", response_model=Dict)
async def analyze_portfolio(portfolio_weights: Dict[str, float]):
    """
    Analyze a portfolio with given weights.
    
    Args:
        portfolio_weights: Dictionary with fund_id as key and weight as value
    """
    if portfolio_analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="Portfolio analytics not initialized")
    
    try:
        # Calculate portfolio metrics
        portfolio_metrics = portfolio_analytics.calculate_portfolio_metrics(cleaned_data, portfolio_weights)
        risk_metrics = portfolio_analytics.calculate_portfolio_risk_metrics(cleaned_data, portfolio_weights)
        
        return {
            "portfolio_metrics": portfolio_metrics,
            "risk_metrics": risk_metrics,
            "weights": portfolio_weights
        }
        
    except Exception as e:
        logger.error(f"Error analyzing portfolio: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/portfolio/optimize", response_model=Dict)
async def optimize_portfolio():
    """Get optimized portfolio weights using equal weights as baseline."""
    if portfolio_analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="Portfolio analytics not initialized")
    
    try:
        # Get optimized weights (simplified equal weights for now)
        optimized_weights = portfolio_analytics.optimize_portfolio_weights(cleaned_data)
        
        # Calculate metrics for optimized portfolio
        portfolio_metrics = portfolio_analytics.calculate_portfolio_metrics(cleaned_data, optimized_weights)
        
        return {
            "optimized_weights": optimized_weights,
            "portfolio_metrics": portfolio_metrics
        }
        
    except Exception as e:
        logger.error(f"Error optimizing portfolio: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# AI-powered endpoints
@app.get("/ai/insights/{fund_id}", response_model=Dict)
async def get_ai_fund_insights(fund_id: str):
    """Get AI-powered insights for a specific fund."""
    if ai_analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="AI analytics not initialized")
    
    try:
        insights = ai_analytics.generate_fund_insights(cleaned_data, fund_id)
        return insights
        
    except Exception as e:
        logger.error(f"Error generating AI insights for {fund_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/ai/risk-profile/{fund_id}", response_model=Dict)
async def get_ai_risk_profile(fund_id: str):
    """Get AI-powered risk profile classification for a fund."""
    if ai_analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="AI analytics not initialized")
    
    try:
        risk_profile = ai_analytics.classify_risk_profile(cleaned_data, fund_id)
        return risk_profile
        
    except Exception as e:
        logger.error(f"Error generating risk profile for {fund_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/ai/market-insights", response_model=Dict)
async def get_ai_market_insights():
    """Get AI-powered market insights for all funds."""
    if ai_analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="AI analytics not initialized")
    
    try:
        market_insights = ai_analytics.generate_market_insights(cleaned_data)
        return market_insights
        
    except Exception as e:
        logger.error(f"Error generating market insights: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ai/portfolio-recommendations", response_model=Dict)
async def get_ai_portfolio_recommendations(
    portfolio_weights: Dict[str, float],
    risk_tolerance: str = Query("moderate", description="Risk tolerance: conservative, moderate, aggressive")
):
    """Get AI-powered portfolio recommendations."""
    if ai_analytics is None or cleaned_data is None:
        raise HTTPException(status_code=500, detail="AI analytics not initialized")
    
    try:
        recommendations = ai_analytics.generate_portfolio_recommendations(
            cleaned_data, portfolio_weights, risk_tolerance
        )
        return recommendations
        
    except Exception as e:
        logger.error(f"Error generating portfolio recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    # Get configuration from environment
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 8000))
    
    # Run the application
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
