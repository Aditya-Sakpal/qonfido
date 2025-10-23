"""
Data cleaning module for financial NAV data.
Handles missing values, duplicates, and data consistency.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataCleaner:
    """Handles cleaning and preprocessing of financial NAV data."""
    
    def __init__(self):
        self.cleaned_data = None
        self.cleaning_report = {}
    
    def load_data(self, file_path: str) -> pd.DataFrame:
        """Load data from CSV file."""
        try:
            df = pd.read_csv(file_path)
            logger.info(f"Loaded data with shape: {df.shape}")
            return df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the financial data by handling missing values, duplicates, and data consistency.
        
        Args:
            df: Raw DataFrame with NAV data
            
        Returns:
            Cleaned DataFrame
        """
        logger.info("Starting data cleaning process...")
        
        # Store original shape
        original_shape = df.shape
        self.cleaning_report['original_shape'] = original_shape
        
        # 1. Parse and normalize dates
        df['date'] = pd.to_datetime(df['date'])
        logger.info("Converted date column to datetime format")
        
        # 2. Handle missing NAV values
        missing_nav_count = df['nav'].isnull().sum()
        logger.info(f"Found {missing_nav_count} missing NAV values")
        
        # Forward fill missing NAV values (common practice for financial data)
        df['nav'] = df.groupby('fund_id')['nav'].fillna(method='ffill')
        
        # If still missing values at the beginning, use backward fill
        df['nav'] = df.groupby('fund_id')['nav'].fillna(method='bfill')
        
        # Drop any remaining rows with missing NAV (should be minimal)
        df = df.dropna(subset=['nav'])
        
        # 3. Remove duplicates
        duplicate_count = df.duplicated().sum()
        logger.info(f"Found {duplicate_count} duplicate rows")
        df = df.drop_duplicates()
        
        # 4. Ensure data consistency
        # Check for negative NAV values (shouldn't exist)
        negative_nav_count = (df['nav'] < 0).sum()
        if negative_nav_count > 0:
            logger.warning(f"Found {negative_nav_count} negative NAV values, removing them")
            df = df[df['nav'] > 0]
        
        # Check for extremely high NAV values (potential data errors)
        nav_q99 = df['nav'].quantile(0.99)
        extreme_values = (df['nav'] > nav_q99 * 10).sum()
        if extreme_values > 0:
            logger.warning(f"Found {extreme_values} potentially erroneous high NAV values")
            # Cap extreme values at 99th percentile * 2
            df['nav'] = df['nav'].clip(upper=nav_q99 * 2)
        
        # 5. Sort by fund_id and date for proper time series analysis
        df = df.sort_values(['fund_id', 'date']).reset_index(drop=True)
        
        # Update cleaning report
        self.cleaning_report.update({
            'missing_nav_handled': missing_nav_count,
            'duplicates_removed': duplicate_count,
            'negative_nav_removed': negative_nav_count,
            'extreme_values_capped': extreme_values,
            'final_shape': df.shape,
            'data_quality_score': self._calculate_quality_score(df)
        })
        
        self.cleaned_data = df
        logger.info(f"Data cleaning completed. Final shape: {df.shape}")
        return df
    
    def _calculate_quality_score(self, df: pd.DataFrame) -> float:
        """Calculate a data quality score (0-100)."""
        total_rows = len(df)
        if total_rows == 0:
            return 0.0
        
        # Factors affecting quality
        completeness = (1 - df.isnull().sum().sum() / (total_rows * len(df.columns))) * 100
        consistency = (1 - df.duplicated().sum() / total_rows) * 100
        
        # Penalize for missing data in critical columns
        nav_completeness = (1 - df['nav'].isnull().sum() / total_rows) * 100
        
        quality_score = (completeness + consistency + nav_completeness) / 3
        return round(quality_score, 2)
    
    def get_cleaning_report(self) -> Dict:
        """Return detailed cleaning report."""
        return self.cleaning_report
    
    def validate_fund_consistency(self, df: pd.DataFrame) -> Dict[str, List]:
        """
        Validate fund-level data consistency.
        
        Returns:
            Dictionary with fund_id as key and list of issues as value
        """
        issues = {}
        
        for fund_id in df['fund_id'].unique():
            fund_data = df[df['fund_id'] == fund_id]
            fund_issues = []
            
            # Check for gaps in date sequence
            expected_dates = pd.date_range(
                start=fund_data['date'].min(),
                end=fund_data['date'].max(),
                freq='D'
            )
            actual_dates = set(fund_data['date'])
            missing_dates = set(expected_dates) - actual_dates
            
            if missing_dates:
                fund_issues.append(f"Missing {len(missing_dates)} dates in sequence")
            
            # Check for duplicate dates
            duplicate_dates = fund_data['date'].duplicated().sum()
            if duplicate_dates > 0:
                fund_issues.append(f"Found {duplicate_dates} duplicate dates")
            
            # Check for non-monotonic NAV values (unusual but not necessarily wrong)
            nav_changes = fund_data['nav'].pct_change().abs()
            extreme_changes = (nav_changes > 0.5).sum()  # >50% daily change
            if extreme_changes > 0:
                fund_issues.append(f"Found {extreme_changes} extreme daily NAV changes (>50%)")
            
            if fund_issues:
                issues[fund_id] = fund_issues
        
        return issues
    
    def get_fund_summary(self, df: pd.DataFrame) -> pd.DataFrame:
        """Get summary statistics for each fund."""
        summary = df.groupby('fund_id').agg({
            'fund_name': 'first',
            'date': ['min', 'max', 'count'],
            'nav': ['min', 'max', 'mean', 'std']
        }).round(4)
        
        # Flatten column names
        summary.columns = ['fund_name', 'start_date', 'end_date', 'data_points', 
                          'min_nav', 'max_nav', 'avg_nav', 'nav_std']
        
        return summary.reset_index()


if __name__ == "__main__":
    # Test the data cleaner
    cleaner = DataCleaner()
    
    # Load and clean data
    df = cleaner.load_data('fund_navs_10funds.csv')
    cleaned_df = cleaner.clean_data(df)
    
    # Print cleaning report
    report = cleaner.get_cleaning_report()
    print("\n=== Data Cleaning Report ===")
    for key, value in report.items():
        print(f"{key}: {value}")
    
    # Print fund summary
    print("\n=== Fund Summary ===")
    summary = cleaner.get_fund_summary(cleaned_df)
    print(summary)
    
    # Validate fund consistency
    print("\n=== Fund Consistency Issues ===")
    issues = cleaner.validate_fund_consistency(cleaned_df)
    for fund_id, fund_issues in issues.items():
        print(f"{fund_id}: {fund_issues}")
