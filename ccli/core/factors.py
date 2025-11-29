import pandas as pd

def calculate_continuation_factors(df: pd.DataFrame):
    """
    Calculates c1 and c2 trend continuation factors.

    c1: Probability that the next candle has the same direction as the previous one.
    c2: Probability that the next candle has the same direction, given the previous two were in the same direction.
    """
    if df.empty or len(df) < 3:
        return {'c1': 0, 'c2': 0}

    # Determine direction: +1 for up, -1 for down
    df['direction'] = df.apply(lambda row: 1 if row['close'] > row['open'] else -1, axis=1)

    # --- Calculate c1 ---
    # Shift directions to compare previous with current
    df['prev_direction'] = df['direction'].shift(1)
    
    # Count times where current direction is same as previous
    same_as_prev = (df['direction'] == df['prev_direction']).sum()
    
    # Total number of valid comparisons
    total_comparisons_c1 = len(df) - 1
    
    c1 = (same_as_prev / total_comparisons_c1) * 100 if total_comparisons_c1 > 0 else 0

    # --- Calculate c2 ---
    # Find where the previous two candles had the same direction
    df['prev2_direction'] = df['direction'].shift(2)
    trending_conditions = (df['prev_direction'] == df['prev2_direction'])
    
    # Total number of times a trend of 2 candles was established
    total_trending_opportunities = trending_conditions.sum()
    
    if total_trending_opportunities == 0:
        c2 = 0
    else:
        # Among those trending opportunities, count how many times the next candle continued the trend
        trend_continued = (df[trending_conditions]['direction'] == df[trending_conditions]['prev_direction']).sum()
        c2 = (trend_continued / total_trending_opportunities) * 100

    return {
        'c1': round(c1, 2),
        'c2': round(c2, 2)
    }

def calculate_historical_factor(df: pd.DataFrame, factor_name: str, calc_window: int = 400, periods: int = 20):
    """
    Calculates the historical values of a given factor over a rolling window.
    """
    if factor_name not in ['c1', 'c2']:
        raise ValueError("Unsupported factor. Only 'c1' and 'c2' are supported.")

    if len(df) < calc_window + periods:
        raise ValueError(f"Insufficient data. Need at least {calc_window + periods} candles, but got {len(df)}.")

    historical_values = []
    
    # Ensure 'date' column is in datetime format if it's not the index
    if 'date' in df.columns and not isinstance(df.index, pd.DatetimeIndex):
        df['date'] = pd.to_datetime(df['date'])
        df.set_index('date', inplace=True)
        df.sort_index(inplace=True)

    # Loop backwards from the most recent period
    for i in range(periods):
        # Define the window for the calculation
        end_index = len(df) - i
        start_index = end_index - calc_window
        
        if start_index < 0:
            break
            
        window_df = df.iloc[start_index:end_index]
        
        # Get the date for this specific calculation point
        end_date = window_df.index[-1].strftime('%Y-%m-%d')
        
        # Calculate factors for this window
        factors = calculate_continuation_factors(window_df.copy()) # Use copy to avoid SettingWithCopyWarning
        
        historical_values.append({
            "Date": end_date,
            factor_name: factors[factor_name]
        })
        
    # The loop calculates backwards, so we reverse the list for chronological display
    historical_values.reverse()
    return historical_values
