"""
Portfolio-level analytics module for calculating weighted metrics.
Handles portfolio composition and weighted performance calculations.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from analytics import FinancialAnalytics

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PortfolioAnalytics:
    """Handles portfolio-level analytics and weighted calculations."""
    
    def __init__(self, analytics: FinancialAnalytics):
        """
        Initialize portfolio analytics.
        
        Args:
            analytics: FinancialAnalytics instance for individual fund calculations
        """
        self.analytics = analytics
        logger.info("Portfolio analytics initialized")
    
    def calculate_portfolio_metrics(
        self, 
        df: pd.DataFrame, 
        portfolio_weights: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Calculate portfolio-level metrics using weighted averages.
        
        Args:
            df: DataFrame with NAV data
            portfolio_weights: Dictionary with fund_id as key and weight as value
            
        Returns:
            Dictionary with portfolio metrics
        """
        # Validate weights sum to 1.0
        total_weight = sum(portfolio_weights.values())
        if abs(total_weight - 1.0) > 0.01:
            logger.warning(f"Portfolio weights sum to {total_weight}, normalizing...")
            portfolio_weights = {k: v/total_weight for k, v in portfolio_weights.items()}
        
        # Calculate individual fund metrics
        cagr_results = self.analytics.calculate_cagr(df)
        volatility_results = self.analytics.calculate_volatility(df)
        sharpe_results = self.analytics.calculate_sharpe_ratio(df)
        
        # Calculate weighted portfolio metrics
        weighted_cagr = sum(
            cagr_results.get(fund_id, 0) * weight 
            for fund_id, weight in portfolio_weights.items()
        )
        
        # For portfolio volatility, we need to calculate correlation matrix
        portfolio_volatility = self._calculate_portfolio_volatility(df, portfolio_weights)
        
        # Portfolio Sharpe ratio
        portfolio_sharpe = (weighted_cagr - self.analytics.risk_free_rate * 100) / portfolio_volatility
        
        return {
            'portfolio_cagr': round(weighted_cagr, 4),
            'portfolio_volatility': round(portfolio_volatility, 4),
            'portfolio_sharpe': round(portfolio_sharpe, 4),
            'total_weight': sum(portfolio_weights.values())
        }
    
    def _calculate_portfolio_volatility(
        self, 
        df: pd.DataFrame, 
        portfolio_weights: Dict[str, float]
    ) -> float:
        """
        Calculate portfolio volatility using correlation matrix.
        
        Args:
            df: DataFrame with NAV data
            portfolio_weights: Dictionary with fund weights
            
        Returns:
            Portfolio volatility as percentage
        """
        # Calculate daily returns for all funds
        df_with_returns = self.analytics.calculate_returns(df)
        
        # Create returns matrix
        returns_matrix = []
        fund_ids = list(portfolio_weights.keys())
        
        for fund_id in fund_ids:
            fund_returns = df_with_returns[df_with_returns['fund_id'] == fund_id]['daily_return'].dropna()
            returns_matrix.append(fund_returns.values)
        
        # Align returns by length (use minimum length)
        min_length = min(len(returns) for returns in returns_matrix)
        aligned_returns = np.array([returns[:min_length] for returns in returns_matrix])
        
        if min_length < 2:
            logger.warning("Insufficient data for portfolio volatility calculation")
            return 0.0
        
        # Calculate covariance matrix
        cov_matrix = np.cov(aligned_returns)
        
        # Calculate portfolio variance: w^T * Σ * w
        weights_vector = np.array([portfolio_weights[fund_id] for fund_id in fund_ids])
        portfolio_variance = np.dot(weights_vector, np.dot(cov_matrix, weights_vector))
        
        # Annualize volatility
        portfolio_volatility = np.sqrt(portfolio_variance) * np.sqrt(252) * 100
        
        return portfolio_volatility
    
    def calculate_portfolio_risk_metrics(
        self, 
        df: pd.DataFrame, 
        portfolio_weights: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Calculate additional portfolio risk metrics.
        
        Args:
            df: DataFrame with NAV data
            portfolio_weights: Dictionary with fund weights
            
        Returns:
            Dictionary with risk metrics
        """
        # Calculate Value at Risk (VaR) at 95% confidence
        var_95 = self._calculate_var(df, portfolio_weights, confidence=0.95)
        
        # Calculate Conditional Value at Risk (CVaR)
        cvar_95 = self._calculate_cvar(df, portfolio_weights, confidence=0.95)
        
        # Calculate maximum drawdown for portfolio
        portfolio_drawdown = self._calculate_portfolio_drawdown(df, portfolio_weights)
        
        return {
            'var_95': round(var_95, 4),
            'cvar_95': round(cvar_95, 4),
            'max_drawdown': round(portfolio_drawdown, 4)
        }
    
    def _calculate_var(
        self, 
        df: pd.DataFrame, 
        portfolio_weights: Dict[str, float], 
        confidence: float = 0.95
    ) -> float:
        """Calculate Value at Risk for portfolio."""
        # Calculate portfolio returns
        portfolio_returns = self._calculate_portfolio_returns(df, portfolio_weights)
        
        if len(portfolio_returns) == 0:
            return 0.0
        
        # Calculate VaR
        var_percentile = (1 - confidence) * 100
        var = np.percentile(portfolio_returns, var_percentile)
        
        return var * 100  # Convert to percentage
    
    def _calculate_cvar(
        self, 
        df: pd.DataFrame, 
        portfolio_weights: Dict[str, float], 
        confidence: float = 0.95
    ) -> float:
        """Calculate Conditional Value at Risk for portfolio."""
        # Calculate portfolio returns
        portfolio_returns = self._calculate_portfolio_returns(df, portfolio_weights)
        
        if len(portfolio_returns) == 0:
            return 0.0
        
        # Calculate CVaR
        var_threshold = np.percentile(portfolio_returns, (1 - confidence) * 100)
        tail_returns = portfolio_returns[portfolio_returns <= var_threshold]
        
        if len(tail_returns) == 0:
            return 0.0
        
        cvar = np.mean(tail_returns)
        
        return cvar * 100  # Convert to percentage
    
    def _calculate_portfolio_drawdown(
        self, 
        df: pd.DataFrame, 
        portfolio_weights: Dict[str, float]
    ) -> float:
        """Calculate maximum drawdown for portfolio."""
        # Calculate portfolio NAV series
        portfolio_nav = self._calculate_portfolio_nav(df, portfolio_weights)
        
        if len(portfolio_nav) < 2:
            return 0.0
        
        # Calculate running maximum
        running_max = portfolio_nav.cummax()
        
        # Calculate drawdown
        drawdown = (portfolio_nav - running_max) / running_max
        
        # Get maximum drawdown
        max_drawdown = drawdown.min()
        
        return max_drawdown * 100  # Convert to percentage
    
    def _calculate_portfolio_returns(
        self, 
        df: pd.DataFrame, 
        portfolio_weights: Dict[str, float]
    ) -> np.ndarray:
        """Calculate daily returns for the portfolio."""
        # Calculate individual fund returns
        df_with_returns = self.analytics.calculate_returns(df)
        
        # Get returns for each fund in portfolio
        fund_returns = {}
        for fund_id in portfolio_weights.keys():
            fund_data = df_with_returns[df_with_returns['fund_id'] == fund_id]
            if not fund_data.empty:
                fund_returns[fund_id] = fund_data['daily_return'].dropna()
        
        if not fund_returns:
            return np.array([])
        
        # Align returns by date
        min_length = min(len(returns) for returns in fund_returns.values())
        if min_length < 2:
            return np.array([])
        
        # Calculate weighted portfolio returns
        portfolio_returns = np.zeros(min_length)
        for fund_id, weight in portfolio_weights.items():
            if fund_id in fund_returns:
                fund_ret = fund_returns[fund_id].values[:min_length]
                portfolio_returns += weight * fund_ret
        
        return portfolio_returns
    
    def _calculate_portfolio_nav(
        self, 
        df: pd.DataFrame, 
        portfolio_weights: Dict[str, float]
    ) -> pd.Series:
        """Calculate NAV series for the portfolio."""
        # Get NAV data for each fund
        fund_navs = {}
        for fund_id in portfolio_weights.keys():
            fund_data = df[df['fund_id'] == fund_id].sort_values('date')
            if not fund_data.empty:
                fund_navs[fund_id] = fund_data.set_index('date')['nav']
        
        if not fund_navs:
            return pd.Series()
        
        # Align NAVs by date
        common_dates = set(fund_navs[list(fund_navs.keys())[0]].index)
        for fund_id, nav_series in fund_navs.items():
            common_dates = common_dates.intersection(set(nav_series.index))
        
        if len(common_dates) < 2:
            return pd.Series()
        
        # Calculate weighted portfolio NAV
        portfolio_nav = pd.Series(index=sorted(common_dates), dtype=float)
        for date in sorted(common_dates):
            nav_value = 0
            for fund_id, weight in portfolio_weights.items():
                if fund_id in fund_navs and date in fund_navs[fund_id].index:
                    nav_value += weight * fund_navs[fund_id][date]
            portfolio_nav[date] = nav_value
        
        return portfolio_nav
    
    def optimize_portfolio_weights(
        self, 
        df: pd.DataFrame, 
        target_return: Optional[float] = None,
        max_volatility: Optional[float] = None
    ) -> Dict[str, float]:
        """
        Optimize portfolio weights using mean-variance optimization.
        
        Args:
            df: DataFrame with NAV data
            target_return: Target annual return (optional)
            max_volatility: Maximum allowed volatility (optional)
            
        Returns:
            Dictionary with optimized weights
        """
        # This is a simplified optimization - in practice, you'd use scipy.optimize
        # For now, we'll use equal weights as a baseline
        fund_ids = df['fund_id'].unique()
        equal_weight = 1.0 / len(fund_ids)
        
        weights = {fund_id: equal_weight for fund_id in fund_ids}
        
        logger.info(f"Using equal weights for {len(fund_ids)} funds")
        return weights


if __name__ == "__main__":
    # Test portfolio analytics
    from data_cleaner import DataCleaner
    from analytics import FinancialAnalytics
    
    # Load and clean data
    cleaner = DataCleaner()
    df = cleaner.load_data('fund_navs_10funds.csv')
    cleaned_df = cleaner.clean_data(df)
    
    # Initialize analytics
    analytics = FinancialAnalytics(risk_free_rate=4.0)
    portfolio_analytics = PortfolioAnalytics(analytics)
    
    # Test portfolio with equal weights
    fund_ids = cleaned_df['fund_id'].unique()
    equal_weights = {fund_id: 1.0/len(fund_ids) for fund_id in fund_ids}
    
    print("=== Portfolio Metrics ===")
    portfolio_metrics = portfolio_analytics.calculate_portfolio_metrics(cleaned_df, equal_weights)
    print(portfolio_metrics)
    
    print("\n=== Portfolio Risk Metrics ===")
    risk_metrics = portfolio_analytics.calculate_portfolio_risk_metrics(cleaned_df, equal_weights)
    print(risk_metrics)
