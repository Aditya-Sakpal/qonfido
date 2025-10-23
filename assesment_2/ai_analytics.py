"""
AI-powered analytics module for intelligent fund analysis.
Uses OpenAI API for generating insights and recommendations.
"""

import os
import logging
from typing import Dict, List, Optional, Tuple
import pandas as pd
import json
from openai import OpenAI
from analytics import FinancialAnalytics

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIAnalytics:
    """AI-powered analytics for generating insights and recommendations."""
    
    def __init__(self, analytics: FinancialAnalytics):
        """
        Initialize AI analytics.
        
        Args:
            analytics: FinancialAnalytics instance
        """
        self.analytics = analytics
        self.client = None
        
        # Initialize OpenAI client if API key is available
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            self.client = OpenAI(api_key=api_key)
            logger.info("OpenAI client initialized")
        else:
            logger.warning("OpenAI API key not found. AI features will be limited.")
    
    def generate_fund_insights(self, df: pd.DataFrame, fund_id: str) -> Dict[str, str]:
        """
        Generate AI-powered insights for a specific fund.
        
        Args:
            df: DataFrame with NAV data
            fund_id: Fund identifier
            
        Returns:
            Dictionary with AI-generated insights
        """
        if not self.client:
            return {"insights": "AI features require OpenAI API key", "recommendation": "N/A"}
        
        try:
            # Get fund metrics
            fund_data = df[df['fund_id'] == fund_id]
            if fund_data.empty:
                return {"error": f"Fund {fund_id} not found"}
            
            # Calculate metrics
            cagr = self.analytics.calculate_cagr(df).get(fund_id, 0)
            volatility = self.analytics.calculate_volatility(df).get(fund_id, 0)
            sharpe = self.analytics.calculate_sharpe_ratio(df).get(fund_id, 0)
            drawdown = self.analytics.calculate_max_drawdown(df).get(fund_id, 0)
            
            # Prepare context for AI
            fund_name = fund_data['fund_name'].iloc[0]
            data_points = len(fund_data)
            start_date = fund_data['date'].min().strftime('%Y-%m-%d')
            end_date = fund_data['date'].max().strftime('%Y-%m-%d')
            
            context = f"""
            Fund Analysis for {fund_name} ({fund_id}):
            - Data Period: {start_date} to {end_date} ({data_points} data points)
            - CAGR: {cagr:.2f}%
            - Volatility: {volatility:.2f}%
            - Sharpe Ratio: {sharpe:.4f}
            - Max Drawdown: {drawdown:.2f}%
            - Risk-free Rate: {self.analytics.risk_free_rate * 100:.1f}%
            """
            
            # Generate AI insights
            prompt = f"""
            As a financial analyst, provide insights and recommendations for this mutual fund:
            
            {context}
            
            Please provide:
            1. A brief performance assessment (2-3 sentences)
            2. Risk analysis (2-3 sentences)
            3. Investment recommendation (1-2 sentences)
            4. Key considerations for investors (2-3 bullet points)
            
            Keep the response concise and professional.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a professional financial analyst with expertise in mutual fund analysis."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            
            return {
                "insights": ai_response,
                "metrics_summary": {
                    "cagr": cagr,
                    "volatility": volatility,
                    "sharpe_ratio": sharpe,
                    "max_drawdown": drawdown
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating AI insights: {e}")
            return {"error": f"Failed to generate insights: {str(e)}"}
    
    def generate_portfolio_recommendations(
        self, 
        df: pd.DataFrame, 
        portfolio_weights: Dict[str, float],
        risk_tolerance: str = "moderate"
    ) -> Dict[str, str]:
        """
        Generate AI-powered portfolio recommendations.
        
        Args:
            df: DataFrame with NAV data
            portfolio_weights: Current portfolio weights
            risk_tolerance: Risk tolerance level (conservative, moderate, aggressive)
            
        Returns:
            Dictionary with AI recommendations
        """
        if not self.client:
            return {"recommendations": "AI features require OpenAI API key"}
        
        try:
            # Calculate portfolio metrics
            from portfolio_analytics import PortfolioAnalytics
            portfolio_analytics = PortfolioAnalytics(self.analytics)
            
            portfolio_metrics = portfolio_analytics.calculate_portfolio_metrics(df, portfolio_weights)
            risk_metrics = portfolio_analytics.calculate_portfolio_risk_metrics(df, portfolio_weights)
            
            # Get individual fund metrics
            all_metrics = self.analytics.get_comprehensive_metrics(df)
            
            # Prepare context
            context = f"""
            Portfolio Analysis:
            - Portfolio CAGR: {portfolio_metrics['portfolio_cagr']:.2f}%
            - Portfolio Volatility: {portfolio_metrics['portfolio_volatility']:.2f}%
            - Portfolio Sharpe Ratio: {portfolio_metrics['portfolio_sharpe']:.4f}
            - VaR (95%): {risk_metrics['var_95']:.2f}%
            - Max Drawdown: {risk_metrics['max_drawdown']:.2f}%
            - Risk Tolerance: {risk_tolerance}
            
            Current Portfolio Weights:
            {json.dumps(portfolio_weights, indent=2)}
            
            Top Performing Funds:
            {all_metrics.head(3)[['fund_name', 'cagr_%', 'sharpe_ratio']].to_string()}
            """
            
            prompt = f"""
            As a portfolio manager, analyze this mutual fund portfolio and provide recommendations:
            
            {context}
            
            Please provide:
            1. Portfolio performance assessment (2-3 sentences)
            2. Risk analysis and concerns (2-3 sentences)
            3. Specific recommendations for rebalancing (3-4 bullet points)
            4. Alternative fund suggestions if applicable (2-3 bullet points)
            
            Consider the risk tolerance level: {risk_tolerance}
            Keep recommendations actionable and specific.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert portfolio manager with deep knowledge of mutual fund investing and risk management."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            
            return {
                "recommendations": ai_response,
                "portfolio_metrics": portfolio_metrics,
                "risk_metrics": risk_metrics
            }
            
        except Exception as e:
            logger.error(f"Error generating portfolio recommendations: {e}")
            return {"error": f"Failed to generate recommendations: {str(e)}"}
    
    def generate_market_insights(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Generate AI-powered market insights based on fund performance.
        
        Args:
            df: DataFrame with NAV data
            
        Returns:
            Dictionary with market insights
        """
        if not self.client:
            return {"insights": "AI features require OpenAI API key"}
        
        try:
            # Calculate market-wide metrics
            all_metrics = self.analytics.get_comprehensive_metrics(df)
            
            # Get summary statistics
            avg_cagr = all_metrics['cagr_%'].mean()
            avg_volatility = all_metrics['volatility_%'].mean()
            avg_sharpe = all_metrics['sharpe_ratio'].mean()
            
            # Get date range
            start_date = df['date'].min().strftime('%Y-%m-%d')
            end_date = df['date'].max().strftime('%Y-%m-%d')
            
            context = f"""
            Market Analysis for {len(df['fund_id'].unique())} mutual funds:
            - Analysis Period: {start_date} to {end_date}
            - Average CAGR: {avg_cagr:.2f}%
            - Average Volatility: {avg_volatility:.2f}%
            - Average Sharpe Ratio: {avg_sharpe:.4f}
            - Best Performing Fund: {all_metrics.iloc[0]['fund_name']} (CAGR: {all_metrics.iloc[0]['cagr_%']:.2f}%)
            - Most Volatile Fund: {all_metrics.loc[all_metrics['volatility_%'].idxmax(), 'fund_name']} (Vol: {all_metrics['volatility_%'].max():.2f}%)
            """
            
            prompt = f"""
            As a market analyst, provide insights on this mutual fund market segment:
            
            {context}
            
            Please provide:
            1. Overall market performance assessment (2-3 sentences)
            2. Key trends and patterns observed (2-3 sentences)
            3. Risk assessment for the sector (2-3 sentences)
            4. Investment outlook and recommendations (3-4 bullet points)
            
            Focus on actionable insights for investors.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a senior market analyst with expertise in mutual fund markets and investment trends."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            
            return {
                "market_insights": ai_response,
                "market_metrics": {
                    "avg_cagr": avg_cagr,
                    "avg_volatility": avg_volatility,
                    "avg_sharpe": avg_sharpe,
                    "total_funds": len(df['fund_id'].unique())
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating market insights: {e}")
            return {"error": f"Failed to generate market insights: {str(e)}"}
    
    def classify_risk_profile(self, df: pd.DataFrame, fund_id: str) -> Dict[str, str]:
        """
        Classify fund risk profile using AI.
        
        Args:
            df: DataFrame with NAV data
            fund_id: Fund identifier
            
        Returns:
            Dictionary with risk classification
        """
        if not self.client:
            return {"risk_profile": "AI features require OpenAI API key"}
        
        try:
            # Get fund metrics
            fund_data = df[df['fund_id'] == fund_id]
            if fund_data.empty:
                return {"error": f"Fund {fund_id} not found"}
            
            # Calculate metrics
            cagr = self.analytics.calculate_cagr(df).get(fund_id, 0)
            volatility = self.analytics.calculate_volatility(df).get(fund_id, 0)
            sharpe = self.analytics.calculate_sharpe_ratio(df).get(fund_id, 0)
            drawdown = self.analytics.calculate_max_drawdown(df).get(fund_id, 0)
            
            fund_name = fund_data['fund_name'].iloc[0]
            
            context = f"""
            Fund: {fund_name} ({fund_id})
            - CAGR: {cagr:.2f}%
            - Volatility: {volatility:.2f}%
            - Sharpe Ratio: {sharpe:.4f}
            - Max Drawdown: {drawdown:.2f}%
            """
            
            prompt = f"""
            Classify this mutual fund's risk profile based on its metrics:
            
            {context}
            
            Please classify as one of:
            - Conservative (low risk, stable returns)
            - Moderate (balanced risk-return)
            - Aggressive (high risk, high potential returns)
            - Speculative (very high risk)
            
            Provide:
            1. Risk classification
            2. Brief justification (1-2 sentences)
            3. Suitable investor profile (1-2 sentences)
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a risk management expert specializing in mutual fund risk assessment."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.5
            )
            
            ai_response = response.choices[0].message.content
            
            return {
                "risk_classification": ai_response,
                "metrics": {
                    "cagr": cagr,
                    "volatility": volatility,
                    "sharpe_ratio": sharpe,
                    "max_drawdown": drawdown
                }
            }
            
        except Exception as e:
            logger.error(f"Error classifying risk profile: {e}")
            return {"error": f"Failed to classify risk profile: {str(e)}"}


if __name__ == "__main__":
    # Test AI analytics (requires OpenAI API key)
    from data_cleaner import DataCleaner
    from analytics import FinancialAnalytics
    
    # Load and clean data
    cleaner = DataCleaner()
    df = cleaner.load_data('fund_navs_10funds.csv')
    cleaned_df = cleaner.clean_data(df)
    
    # Initialize analytics
    analytics = FinancialAnalytics(risk_free_rate=4.0)
    ai_analytics = AIAnalytics(analytics)
    
    # Test AI features (only if API key is available)
    if ai_analytics.client:
        print("=== AI Fund Insights ===")
        insights = ai_analytics.generate_fund_insights(cleaned_df, 'F001')
        print(insights)
        
        print("\n=== AI Market Insights ===")
        market_insights = ai_analytics.generate_market_insights(cleaned_df)
        print(market_insights)
    else:
        print("OpenAI API key not available. AI features disabled.")
