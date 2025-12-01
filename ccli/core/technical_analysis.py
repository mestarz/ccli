import pandas as pd
import pandas_ta as ta

def calculate_rsi(kline_data: list[dict], period: int = 14) -> float | None:
    """
    Calculates the RSI for a given period from a list of k-line data.

    :param kline_data: A list of dictionaries, where each dictionary
                       represents a candle and must contain a 'close' key.
    :param period: The RSI period.
    :return: The latest RSI value as a float, or None if calculation is not possible.
    """
    if not kline_data or len(kline_data) < period:
        return None

    try:
        # Convert list of dicts to a pandas DataFrame
        df = pd.DataFrame(kline_data)
        
        # Ensure 'close' column is numeric
        df['close'] = pd.to_numeric(df['close'])

        # Calculate RSI using pandas-ta
        # The 'append=True' argument adds the RSI column to the DataFrame
        df.ta.rsi(length=period, append=True)

        # Get the last RSI value
        # The column name will be something like 'RSI_14'
        rsi_column_name = f'RSI_{period}'
        if rsi_column_name in df.columns:
            # .iloc[-1] gets the last value of the column
            last_rsi = df[rsi_column_name].iloc[-1]
            return float(last_rsi)
        else:
            return None
    except Exception:
        # In case of any error during calculation (e.g., non-numeric data)
        return None
