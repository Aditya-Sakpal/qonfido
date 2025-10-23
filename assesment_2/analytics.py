"""
Financial analytics module for calculating fund performance metrics.
Calculates CAGR, Volatility, Sharpe Ratio, and other financial metrics.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FinancialAnalytics:
    """Handles financial analytics calculations for fund performance."""
    
    def __init__(self, risk_free_rate: float = 4.0):
        """
        Initialize analytics with risk-free rate.
        
        Args:
            risk_free_rate: Annual risk-free rate in percentage (default: 4%)
        """
        self.risk_free_rate = risk_free_rate / 100  # Convert to decimal
        logger.info(f"Initialized analytics with risk-free rate: {risk_free_rate}%")
    
    def calculate_returns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate daily returns for each fund.
        
        Args:
            df: DataFrame with NAV data sorted by fund_id and date
            
        Returns:
            DataFrame with additional 'daily_return' column
        """
        df = df.copy()
        df['daily_return'] = df.groupby('fund_id')['nav'].pct_change()
        return df
    
    def calculate_cagr(self, df: pd.DataFrame, years: Optional[float] = None) -> Dict[str, float]:
        """
        Calculate Compound Annual Growth Rate (CAGR) for each fund.
        
        Args:
            df: DataFrame with NAV data
            years: Number of years for CAGR calculation. If None, uses full period.
            
        Returns:
            Dictionary with fund_id as key and CAGR as value
        """
        cagr_results = {}
        
        for fund_id in df['fund_id'].unique():
            fund_data = df[df['fund_id'] == fund_id].copy()
            fund_data = fund_data.sort_values('date')
            
            if len(fund_data) < 2:
                cagr_results[fund_id] = 0.0
                continue
            
            # Get start and end NAV
            start_nav = fund_data['nav'].iloc[0]
            end_nav = fund_data['nav'].iloc[-1]
            
            # Calculate time period
            start_date = fund_data['date'].iloc[0]
            end_date = fund_data['date'].iloc[-1]
            
            if years is None:
                # Use actual time period
                time_period = (end_date - start_date).days / 365.25
            else:
                time_period = years
            
            if time_period <= 0 or start_nav <= 0:
                cagr_results[fund_id] = 0.0
                continue
            
            # Calculate CAGR: (End Value / Start Value)^(1/Time) - 1
            cagr = (end_nav / start_nav) ** (1 / time_period) - 1
            cagr_results[fund_id] = round(cagr * 100, 4)  # Convert to percentage
        
        return cagr_results
    
    def calculate_volatility(self, df: pd.DataFrame, annualized: bool = True) -> Dict[str, float]:
        """
        Calculate volatility (standard deviation of returns) for each fund.
        
        Args:
            df: DataFrame with NAV data
            annualized: If True, annualize the volatility (multiply by sqrt(252))
            
        Returns:
            Dictionary with fund_id as key and volatility as value
        """
        volatility_results = {}
        
        # Calculate daily returns first
        df_with_returns = self.calculate_returns(df)
        
        for fund_id in df['fund_id'].unique():
            fund_returns = df_with_returns[df_with_returns['fund_id'] == fund_id]['daily_return']
            
            # Remove NaN values
            fund_returns = fund_returns.dropna()
            
            if len(fund_returns) < 2:
                volatility_results[fund_id] = 0.0
                continue
            
            # Calculate standard deviation
            volatility = fund_returns.std()
            
            if annualized:
                # Annualize by multiplying by sqrt(252) trading days
                volatility = volatility * np.sqrt(252)
            
            volatility_results[fund_id] = round(volatility * 100, 4)  # Convert to percentage
        
        return volatility_results
    
    def calculate_sharpe_ratio(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate Sharpe ratio for each fund.
        Sharpe Ratio = (Fund Return - Risk-free Rate) / Volatility
        
        Args:
            df: DataFrame with NAV data
            
        Returns:
            Dictionary with fund_id as key and Sharpe ratio as value
        """
        sharpe_results = {}
        
        # Calculate CAGR and volatility
        cagr_results = self.calculate_cagr(df)
        volatility_results = self.calculate_volatility(df, annualized=True)
        
        for fund_id in df['fund_id'].unique():
            cagr = cagr_results[fund_id] / 100  # Convert back to decimal
            volatility = volatility_results[fund_id] / 100  # Convert back to decimal
            
            if volatility == 0:
                sharpe_results[fund_id] = 0.0
                continue
            
            # Calculate Sharpe ratio
            excess_return = cagr - self.risk_free_rate
            sharpe_ratio = excess_return / volatility
            sharpe_results[fund_id] = round(sharpe_ratio, 4)
        
        return sharpe_results
    
    def calculate_max_drawdown(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate maximum drawdown for each fund.
        
        Args:
            df: DataFrame with NAV data
            
        Returns:
            Dictionary with fund_id as key and max drawdown as value
        """
        drawdown_results = {}
        
        for fund_id in df['fund_id'].unique():
            fund_data = df[df['fund_id'] == fund_id].copy()
            fund_data = fund_data.sort_values('date')
            
            if len(fund_data) < 2:
                drawdown_results[fund_id] = 0.0
                continue
            
            # Calculate running maximum
            fund_data['running_max'] = fund_data['nav'].cummax()
            
            # Calculate drawdown
            fund_data['drawdown'] = (fund_data['nav'] - fund_data['running_max']) / fund_data['running_max']
            
            # Get maximum drawdown
            max_drawdown = fund_data['drawdown'].min()
            drawdown_results[fund_id] = round(max_drawdown * 100, 4)  # Convert to percentage
        
        return drawdown_results
    
    def calculate_beta(self, df: pd.DataFrame, benchmark_fund: str = None) -> Dict[str, float]:
        """
        Calculate beta for each fund relative to a benchmark.
        
        Args:
            df: DataFrame with NAV data
            benchmark_fund: Fund ID to use as benchmark. If None, uses first fund.
            
        Returns:
            Dictionary with fund_id as key and beta as value
        """
        beta_results = {}
        
        # Select benchmark fund
        if benchmark_fund is None:
            benchmark_fund = df['fund_id'].iloc[0]
        
        # Calculate returns for all funds
        df_with_returns = self.calculate_returns(df)
        
        # Get benchmark returns
        benchmark_returns = df_with_returns[df_with_returns['fund_id'] == benchmark_fund]['daily_return'].dropna()
        
        if len(benchmark_returns) < 2:
            logger.warning("Insufficient benchmark data for beta calculation")
            return {fund_id: 0.0 for fund_id in df['fund_id'].unique()}
        
        for fund_id in df['fund_id'].unique():
            if fund_id == benchmark_fund:
                beta_results[fund_id] = 1.0
                continue
            
            fund_returns = df_with_returns[df_with_returns['fund_id'] == fund_id]['daily_return'].dropna()
            
            if len(fund_returns) < 2:
                beta_results[fund_id] = 0.0
                continue
            
            # Align returns by date
            fund_data = df_with_returns[df_with_returns['fund_id'] == fund_id][['date', 'daily_return']]
            benchmark_data = df_with_returns[df_with_returns['fund_id'] == benchmark_fund][['date', 'daily_return']]
            
            merged = pd.merge(fund_data, benchmark_data, on='date', suffixes=('_fund', '_benchmark'))
            merged = merged.dropna()
            
            if len(merged) < 2:
                beta_results[fund_id] = 0.0
                continue
            
            # Calculate beta: Covariance(fund, benchmark) / Variance(benchmark)
            covariance = np.cov(merged['daily_return_fund'], merged['daily_return_benchmark'])[0, 1]
            benchmark_variance = np.var(merged['daily_return_benchmark'])
            
            if benchmark_variance == 0:
                beta_results[fund_id] = 0.0
            else:
                beta = covariance / benchmark_variance
                beta_results[fund_id] = round(beta, 4)
        
        return beta_results
    
    def get_comprehensive_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate all metrics for each fund and return as DataFrame.
        
        Args:
            df: DataFrame with NAV data
            
        Returns:
            DataFrame with all calculated metrics
        """
        logger.info("Calculating comprehensive metrics for all funds...")
        
        # Calculate all metrics
        cagr_results = self.calculate_cagr(df)
        volatility_results = self.calculate_volatility(df)
        sharpe_results = self.calculate_sharpe_ratio(df)
        drawdown_results = self.calculate_max_drawdown(df)
        beta_results = self.calculate_beta(df)
        
        # Create results DataFrame
        results = []
        for fund_id in df['fund_id'].unique():
            fund_name = df[df['fund_id'] == fund_id]['fund_name'].iloc[0]
            
            results.append({
                'fund_id': fund_id,
                'fund_name': fund_name,
                'cagr_%': cagr_results[fund_id],
                'volatility_%': volatility_results[fund_id],
                'sharpe_ratio': sharpe_results[fund_id],
                'max_drawdown_%': drawdown_results[fund_id],
                'beta': beta_results[fund_id]
            })
        
        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values('sharpe_ratio', ascending=False)
        
        logger.info(f"Calculated metrics for {len(results_df)} funds")
        return results_df
    
    def get_top_performers(self, df: pd.DataFrame, metric: str = 'sharpe_ratio', top_n: int = 5) -> pd.DataFrame:
        """
        Get top performing funds by specified metric.
        
        Args:
            df: DataFrame with NAV data
            metric: Metric to rank by ('sharpe_ratio', 'cagr_%', 'volatility_%')
            top_n: Number of top performers to return
            
        Returns:
            DataFrame with top performing funds
        """
        metrics_df = self.get_comprehensive_metrics(df)
        
        if metric not in metrics_df.columns:
            raise ValueError(f"Invalid metric: {metric}")
        
        # Sort by metric (descending for most metrics, ascending for volatility)
        ascending = metric == 'volatility_%'
        top_performers = metrics_df.nlargest(top_n, metric) if not ascending else metrics_df.nsmallest(top_n, metric)
        
        return top_performers


if __name__ == "__main__":
    # Test the analytics module
    from data_cleaner import DataCleaner
    
    # Load and clean data
    cleaner = DataCleaner()
    df = cleaner.load_data('fund_navs_10funds.csv')
    cleaned_df = cleaner.clean_data(df)
    
    # Initialize analytics
    analytics = FinancialAnalytics(risk_free_rate=4.0)
    
    # Calculate comprehensive metrics
    print("=== Comprehensive Fund Metrics ===")
    metrics_df = analytics.get_comprehensive_metrics(cleaned_df)
    print(metrics_df)
    
    # Get top performers by Sharpe ratio
    print("\n=== Top 5 Funds by Sharpe Ratio ===")
    top_sharpe = analytics.get_top_performers(cleaned_df, 'sharpe_ratio', 5)
    print(top_sharpe)
    
    # Get top performers by CAGR
    print("\n=== Top 5 Funds by CAGR ===")
    top_cagr = analytics.get_top_performers(cleaned_df, 'cagr_%', 5)
    print(top_cagr)
