import pandas as pd
import numpy as np
import click
from ccli.workspace.manager import Workspace
from ccli.db.cache_manager import get_kline_from_cache, save_kline_to_cache
import logging
from tabulate import tabulate
import plotly.graph_objects as go

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Data Fetching (Re-used from previous factors) ---
def fetch_and_prepare_data(workspace, market_provider, symbol, interval, required_candles, data_limit):
    # Fetch a much larger dataset to support a 6-month backtest
    df = get_kline_from_cache(workspace.db_path, symbol, 'okx', interval, limit=data_limit)
    if df is None or len(df) <= required_candles:
        logging.info(f"Cache miss or insufficient data for {symbol} on {interval}. Fetching {data_limit} candles...")
        try:
            # OKX API limit is 100 per request, so we need to loop if we want more.
            # For simplicity, we assume the provider's get_historical_data can handle a larger limit internally
            # or we are mostly relying on a pre-populated cache. Let's fetch a large number.
            fetched_data = market_provider.get_historical_data(symbol=symbol, interval=interval, limit=data_limit)
            if fetched_data and len(fetched_data) > required_candles:
                df = pd.DataFrame(fetched_data)
                save_kline_to_cache(workspace.db_path, symbol, 'okx', interval, df)
                logging.info(f"Fetched and cached {len(df)} candles for {symbol}.")
            else:
                logging.warning(f"Could not fetch sufficient data for {symbol}. Skipping.")
                return None
        except Exception as e:
            logging.error(f"Error fetching data for {symbol} on {interval}: {e}")
            return None
    else:
        logging.info(f"Loaded {len(df)} candles from cache for {symbol} on {interval}.")

    if df is not None:
        if 'date' in df.columns:
            df.rename(columns={'date': 'dt'}, inplace=True)
        df['dt'] = pd.to_datetime(df['dt'])
        df.set_index('dt', inplace=True)
        # Ensure numeric types
        for col in ['open', 'high', 'low', 'close', 'volume']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        df.dropna(inplace=True)
    return df

# Helper functions for common alpha operations
def get_vwap(df):
    # Ensure volume is not zero to avoid division by zero
    valid_volume = df['volume'].replace(0, np.nan)
    return (df['close'] * valid_volume).rolling(window=10).sum() / valid_volume.rolling(window=10).sum()

def ts_argmax(series, period):
    return series.rolling(period).apply(lambda x: period - 1 - np.argmax(x), raw=True)

def ts_rank(series, period):
    # Time-series percentage rank
    return series.rolling(period).apply(lambda x: pd.Series(x).rank(pct=True).iloc[-1], raw=True)

def signed_power(series, power):
    return np.sign(series) * (np.abs(series)**power)

# --- Alpha Factor Calculation Functions ---
def calculate_alpha(df: pd.DataFrame, alpha_num: int) -> pd.Series:
    """
    Calculates the specified Alpha factor for a given DataFrame.
    """
    # Ensure necessary columns are numeric
    for col in ['open', 'high', 'low', 'close', 'volume']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    df = df.dropna(subset=['open', 'high', 'low', 'close', 'volume'])

    if alpha_num == 1:
        # Alpha#1: (rank(Ts_ArgMax(SignedPower(((returns < 0) ? stddev(returns, 20) : close), 2.), 5)) - 0.5)
        returns = df['close'].pct_change()
        
        condition = returns < 0
        stddev_returns_20 = returns.rolling(20).std()
        
        # This will contain either stddev_returns_20 or close
        # Use .values to ensure alignment in np.where
        val_for_signed_power = pd.Series(np.where(condition.values, stddev_returns_20.values, df['close'].values), index=df.index)
        
        signed_power_val = signed_power(val_for_signed_power, 2.)
        
        # Ts_ArgMax(x, 5) finds the periods ago that the max value occurred
        ts_argmax_val = ts_argmax(signed_power_val, 5)
        
        # IMPORTANT SIMPLIFICATION: Using ts_rank instead of cross-sectional rank.
        # For a true cross-sectional rank, the backtester structure would need significant modification
        # to collect data across all symbols at each timestamp before ranking.
        # Here, we use a time-series rank over a period (e.g., 60 periods).
        alpha1_val = ts_rank(ts_argmax_val, 60) - 0.5
        
        return alpha1_val.fillna(0) # Fill NaN values that occur due to rolling windows
    elif alpha_num == 2:
        # Alpha#2: (-1 * correlation(rank(delta(log(volume), 2)), rank(((close - open) / open)), 6))
        
        log_volume_delta_2 = np.log(df['volume']).diff(2)
        rank_log_volume_delta_2 = ts_rank(log_volume_delta_2, 60) # ts_rank simplification
        
        close_open_diff_pct = (df['close'] - df['open']) / df['open']
        rank_close_open_diff_pct = ts_rank(close_open_diff_pct, 60) # ts_rank simplification
        
        correlation_val = rank_log_volume_delta_2.rolling(6).corr(rank_close_open_diff_pct)
        
        alpha2_val = -1 * correlation_val
        
        return alpha2_val.fillna(0)
    elif alpha_num == 3:
        # Alpha#3: (-1 * correlation(rank(open), rank(volume), 10))
        rank_open = ts_rank(df['open'], 60) # ts_rank simplification
        rank_volume = ts_rank(df['volume'], 60) # ts_rank simplification
        
        correlation_val = rank_open.rolling(10).corr(rank_volume)
        
        alpha3_val = -1 * correlation_val
        
        return alpha3_val.fillna(0)
    elif alpha_num == 4:
        # Alpha#4: (-1 * Ts_Rank(rank(low), 9))
        rank_low = ts_rank(df['low'], 60) # ts_rank simplification
        
        ts_rank_val = ts_rank(rank_low, 9)
        
        alpha4_val = -1 * ts_rank_val
        
        return alpha4_val.fillna(0)
    elif alpha_num == 5:
        # Alpha#5: (rank((open - (sum(vwap, 10) / 10))) * (-1 * abs(rank((close - vwap)))))
        
        # Calculate vwap per bar as (high + low + close) / 3
        df['vwap_per_bar'] = (df['high'] + df['low'] + df['close']) / 3
        
        # Calculate 10-period SMA of vwap_per_bar
        df['vwap_10_sma'] = df['vwap_per_bar'].rolling(10).mean()
        
        # rank((open - (sum(vwap, 10) / 10)))
        term1 = df['open'] - df['vwap_10_sma']
        rank_term1 = ts_rank(term1, 60) # ts_rank simplification
        
        # rank((close - vwap))
        term2 = df['close'] - df['vwap_per_bar']
        rank_term2 = ts_rank(term2, 60) # ts_rank simplification
        
        # -1 * abs(rank((close - vwap)))
        term3 = -1 * np.abs(rank_term2)
        
        alpha5_val = rank_term1 * term3
        
        # Drop temporary columns
        df.drop(columns=['vwap_per_bar', 'vwap_10_sma'], inplace=True)
        
        return alpha5_val.fillna(0)
    elif alpha_num == 6:
        # Alpha#6: (-1 * correlation(open, volume, 10))
        
        # Consistent with previous simplifications, use ts_rank for open and volume
        rank_open = ts_rank(df['open'], 60)
        rank_volume = ts_rank(df['volume'], 60)
        
        correlation_val = rank_open.rolling(10).corr(rank_volume)
        
        alpha6_val = -1 * correlation_val
        
        return alpha6_val.fillna(0)
    elif alpha_num == 7:
        # Alpha#7: ((adv20 < volume) ? ((-1 * ts_rank(abs(delta(close, 7)), 60)) * sign(delta(close, 7))) : (-1 * 1))
        
        # Calculate adv20 as average volume * close over 20 periods
        adv20 = (df['volume'] * df['close']).rolling(20).mean()
        
        # Condition: adv20 < volume
        condition = adv20 < df['volume']
        
        # Part 1: ((-1 * ts_rank(abs(delta(close, 7)), 60)) * sign(delta(close, 7)))
        abs_delta_close_7 = np.abs(df['close'].diff(7))
        ts_rank_abs_delta_close_7 = ts_rank(abs_delta_close_7, 60)
        sign_delta_close_7 = np.sign(df['close'].diff(7))
        
        part1 = (-1 * ts_rank_abs_delta_close_7) * sign_delta_close_7
        
        # Part 2: (-1 * 1)
        part2 = -1
        
        alpha7_val = pd.Series(np.where(condition.values, part1.values, part2), index=df.index)
        
        return alpha7_val.fillna(0)
    elif alpha_num == 8:
        # Alpha#8: (-1 * rank(((sum(open, 5) * sum(returns, 5)) - delay((sum(open, 5) * sum(returns, 5)), 10))))
        
        sum_open_5 = df['open'].rolling(5).sum()
        returns = df['close'].pct_change()
        sum_returns_5 = returns.rolling(5).sum()
        
        term1 = sum_open_5 * sum_returns_5
        
        # Delay term1 by 10 periods
        delay_term1_10 = term1.shift(10)
        
        # Calculate the difference and then its rank
        diff_term = term1 - delay_term1_10
        rank_diff_term = ts_rank(diff_term, 60) # ts_rank simplification
        
        alpha8_val = -1 * rank_diff_term
        
        return alpha8_val.fillna(0)
    elif alpha_num == 9:
        # Alpha#9: ((0 < ts_min(delta(close, 1), 5)) ? delta(close, 1) : ((ts_max(delta(close, 1), 5) < 0) ? delta(close, 1) : (-1 * delta(close, 1))))
        
        delta_close_1 = df['close'].diff(1)
        ts_min_delta_close_1_5 = delta_close_1.rolling(5).min()
        ts_max_delta_close_1_5 = delta_close_1.rolling(5).max()
        
        condition1 = 0 < ts_min_delta_close_1_5
        condition2 = ts_max_delta_close_1_5 < 0
        
        # Using np.select for multiple conditions
        conditions = [condition1, condition2]
        choices = [delta_close_1, delta_close_1]
        # The 'else' part of the formula
        default_choice = -1 * delta_close_1
        
        alpha9_val = pd.Series(np.select(conditions, choices, default=default_choice), index=df.index)
        
        return alpha9_val.fillna(0)
    elif alpha_num == 10:
        # Alpha#10: rank(((0 < ts_min(delta(close, 1), 4)) ? delta(close, 1) : ((ts_max(delta(close, 1), 4) < 0) ? delta(close, 1) : (-1 * delta(close, 1)))))
        
        delta_close_1 = df['close'].diff(1)
        ts_min_delta_close_1_4 = delta_close_1.rolling(4).min()
        ts_max_delta_close_1_4 = delta_close_1.rolling(4).max()
        
        condition1 = 0 < ts_min_delta_close_1_4
        condition2 = ts_max_delta_close_1_4 < 0
        
        choices = [delta_close_1, delta_close_1]
        default_choice = -1 * delta_close_1
        
        inner_val = pd.Series(np.select([condition1, condition2], choices, default=default_choice), index=df.index)
        
        alpha10_val = ts_rank(inner_val, 60) # ts_rank simplification
        
        return alpha10_val.fillna(0)
    elif alpha_num == 11:
        # Alpha#11: ((rank(ts_max((vwap - close), 3)) + rank(ts_min((vwap - close), 3))) * rank(delta(volume, 3)))
        
        # Using per-bar vwap for consistency with Alpha #5's interpretation
        vwap_per_bar = (df['high'] + df['low'] + df['close']) / 3
        
        vwap_minus_close = vwap_per_bar - df['close']
        
        # rank(ts_max((vwap - close), 3))
        ts_max_vwap_minus_close_3 = vwap_minus_close.rolling(3).max()
        rank_ts_max = ts_rank(ts_max_vwap_minus_close_3, 60) # ts_rank simplification
        
        # rank(ts_min((vwap - close), 3))
        ts_min_vwap_minus_close_3 = vwap_minus_close.rolling(3).min()
        rank_ts_min = ts_rank(ts_min_vwap_minus_close_3, 60) # ts_rank simplification
        
        # rank(delta(volume, 3))
        delta_volume_3 = df['volume'].diff(3)
        rank_delta_volume = ts_rank(delta_volume_3, 60) # ts_rank simplification
        
        alpha11_val = (rank_ts_max + rank_ts_min) * rank_delta_volume
        
        return alpha11_val.fillna(0)
    elif alpha_num == 12:
        # Alpha#12: (sign(delta(volume, 1)) * (-1 * delta(close, 1)))
        close_delta = df['close'].diff(1)
        volume_delta = df['volume'].diff(1)
        return np.sign(volume_delta) * (-1 * close_delta).fillna(0)
    elif alpha_num == 13:
        # Alpha#13: (-1 * rank(covariance(rank(close), rank(volume), 5)))
        
        rank_close = ts_rank(df['close'], 60) # ts_rank simplification
        rank_volume = ts_rank(df['volume'], 60) # ts_rank simplification
        
        # Calculate rolling covariance
        covariance_val = rank_close.rolling(5).cov(rank_volume)
        
        rank_covariance = ts_rank(covariance_val, 60) # ts_rank simplification
        
        alpha13_val = -1 * rank_covariance
        
        return alpha13_val.fillna(0)
    elif alpha_num == 14:
        # Alpha#14: ((-1 * rank(delta(returns, 3))) * correlation(open, volume, 10))
        
        returns = df['close'].pct_change()
        
        # rank(delta(returns, 3))
        delta_returns_3 = returns.diff(3)
        rank_delta_returns = ts_rank(delta_returns_3, 60) # ts_rank simplification
        
        # correlation(open, volume, 10)
        rank_open = ts_rank(df['open'], 60) # ts_rank simplification
        rank_volume = ts_rank(df['volume'], 60) # ts_rank simplification
        correlation_val = rank_open.rolling(10).corr(rank_volume)
        
        alpha14_val = (-1 * rank_delta_returns) * correlation_val
        
        return alpha14_val.fillna(0)
    elif alpha_num == 15:
        # Alpha#15: (-1 * sum(rank(correlation(rank(high), rank(volume), 3)), 3))
        
        rank_high = ts_rank(df['high'], 60) # ts_rank simplification
        rank_volume = ts_rank(df['volume'], 60) # ts_rank simplification
        
        correlation_val = rank_high.rolling(3).corr(rank_volume)
        rank_correlation = ts_rank(correlation_val, 60) # ts_rank simplification
        
        alpha15_val = -1 * rank_correlation.rolling(3).sum()
        
        return alpha15_val.fillna(0)
    elif alpha_num == 16:
        # Alpha#16: (-1 * rank(covariance(rank(high), rank(volume), 5)))
        
        rank_high = ts_rank(df['high'], 60) # ts_rank simplification
        rank_volume = ts_rank(df['volume'], 60) # ts_rank simplification
        
        # Calculate rolling covariance
        covariance_val = rank_high.rolling(5).cov(rank_volume)
        
        rank_covariance = ts_rank(covariance_val, 60) # ts_rank simplification
        
        alpha16_val = -1 * rank_covariance
        
        return alpha16_val.fillna(0)
    elif alpha_num == 17:
        # Alpha#17: (((-1 * rank(ts_rank(close, 10))) * rank(delta(delta(close, 1), 1))) * rank(ts_rank((volume / adv20), 5)))
        
        # Part 1: (-1 * rank(ts_rank(close, 10)))
        ts_rank_close_10 = ts_rank(df['close'], 10)
        rank_ts_rank_close = ts_rank(ts_rank_close_10, 60) # outer ts_rank simplification
        part1 = -1 * rank_ts_rank_close
        
        # Part 2: rank(delta(delta(close, 1), 1))
        delta_close_1 = df['close'].diff(1)
        delta_delta_close_1_1 = delta_close_1.diff(1)
        rank_delta_delta_close = ts_rank(delta_delta_close_1_1, 60) # ts_rank simplification
        part2 = rank_delta_delta_close
        
        # Part 3: rank(ts_rank((volume / adv20), 5))
        adv20 = (df['volume'] * df['close']).rolling(20).mean() # approximated adv20
        volume_div_adv20 = df['volume'] / adv20
        ts_rank_volume_div_adv20_5 = ts_rank(volume_div_adv20, 5)
        rank_ts_rank_volume_div_adv20 = ts_rank(ts_rank_volume_div_adv20_5, 60) # outer ts_rank simplification
        part3 = rank_ts_rank_volume_div_adv20
        
        alpha17_val = part1 * part2 * part3
        
        return alpha17_val.fillna(0)
    else:
        raise ValueError(f"Alpha factor #{alpha_num} not implemented yet.")


# --- Backtesting Engine ---
def run_capital_backtest(initial_capital: float, trade_size: float, exit_horizon: int, transaction_fee_pct: float, leverage: float, data_limit: int, alpha_num: int):
    """
    Performs an event-driven backtest with leverage and transaction fees.
    """
    logging.info(f"Starting capital backtest with initial capital ${initial_capital:,.2f}...")
    logging.info(f"Strategy: Alpha #{alpha_num}")
    logging.info(f"Parameters: Fee={transaction_fee_pct}%, Leverage={leverage}x")

    try:
        workspace = Workspace()
        watchlist = list(workspace.securities.crypto_watchlist)
        
        # --- Portfolio Initialization ---
        portfolio = {
            'cash': initial_capital,
            'equity': initial_capital,
            'open_positions': {}, # Keyed by symbol
            'history': [], # To track equity over time
            'trades': [] # To record trade details
        }
        
        # --- Data Preparation ---
        from ccli.core.providers.factory import get_provider
        market_provider = get_provider(workspace, 'crypto', 'market')

        data_1h = {}
        all_dates = set()

        logging.info("Preparing data for all symbols in watchlist...")
        for symbol in watchlist:
            df_1h = fetch_and_prepare_data(workspace, market_provider, symbol, '1h', 50, data_limit)
            if df_1h is None:
                continue

            # Signal Generation
            df_1h['alpha_value'] = calculate_alpha(df_1h, alpha_num)
            # Default signal: long when alpha value > 0
            if alpha_num == 4:
                # For Alpha #4, alpha_value is always between -1 and 0.
                # Use a heuristic threshold to generate trades for evaluation.
                df_1h['final_signal'] = df_1h['alpha_value'] < -0.5
            elif alpha_num == 5:
                # For Alpha #5, alpha_value is always between -1 and 0.
                # Use a heuristic threshold to generate trades for evaluation.
                df_1h['final_signal'] = df_1h['alpha_value'] < -0.5
            elif alpha_num == 6:
                # For Alpha #6, use a simple threshold
                df_1h['final_signal'] = df_1h['alpha_value'] > 0
            elif alpha_num == 7:
                # For Alpha #7, use a simple threshold
                df_1h['final_signal'] = df_1h['alpha_value'] > 0
            elif alpha_num == 8:
                # For Alpha #8, alpha_value is always between -1 and 0.
                # Use a heuristic threshold to generate trades for evaluation.
                df_1h['final_signal'] = df_1h['alpha_value'] < -0.5
            elif alpha_num == 9:
                # For Alpha #9, use a simple threshold
                df_1h['final_signal'] = df_1h['alpha_value'] > 0
            elif alpha_num == 10:
                # For Alpha #10, use a simple threshold
                df_1h['final_signal'] = df_1h['alpha_value'] > 0
            elif alpha_num == 11:
                # For Alpha #11, use a simple threshold
                df_1h['final_signal'] = df_1h['alpha_value'] > 0
            elif alpha_num == 13:
                # For Alpha #13, alpha_value is always between -1 and 0.
                # Use a heuristic threshold to generate trades for evaluation.
                df_1h['final_signal'] = df_1h['alpha_value'] < -0.5
            elif alpha_num == 14:
                # For Alpha #14, use a simple threshold
                df_1h['final_signal'] = df_1h['alpha_value'] > 0
            elif alpha_num == 15:
                # For Alpha #15, alpha_value is always between -3 and 0.
                # Use a heuristic threshold to generate trades for evaluation.
                df_1h['final_signal'] = df_1h['alpha_value'] < -2
            elif alpha_num == 16:
                # For Alpha #16, alpha_value is always between -1 and 0.
                # Use a heuristic threshold to generate trades for evaluation.
                df_1h['final_signal'] = df_1h['alpha_value'] < -0.5
            elif alpha_num == 17:
                # For Alpha #17, use a simple threshold
                df_1h['final_signal'] = df_1h['alpha_value'] > 0
            else:
                df_1h['final_signal'] = df_1h['alpha_value'] > 0
            
            data_1h[symbol] = df_1h
            all_dates.update(df_1h.index)
        
        # --- Event Loop ---
        sorted_dates = sorted(list(all_dates))
        logging.info(f"Starting event loop over {len(sorted_dates)} unique timestamps...")

        for dt in sorted_dates:
            # Update equity at the start of each timestamp
            current_equity = portfolio['cash']
            for symbol, pos in portfolio['open_positions'].items():
                if symbol in data_1h and dt in data_1h[symbol].index:
                    current_price = data_1h[symbol].loc[dt, 'close']
                    return_pct = (current_price - pos['entry_price']) / pos['entry_price']
                    current_value = pos['leveraged_size'] * (1 + return_pct)
                    pnl = current_value - pos['leveraged_size']
                    current_equity += (pos['margin'] + pnl)
                else: # If no current price, value position at margin value
                    current_equity += pos['margin']
            portfolio['history'].append({'date': dt, 'equity': current_equity})

            # Use a copy of keys to allow modification during iteration
            for symbol in list(portfolio['open_positions'].keys()):
                if symbol not in data_1h or dt not in data_1h[symbol].index:
                    continue
                
                pos = portfolio['open_positions'][symbol]
                current_candle = data_1h[symbol].loc[dt]
                current_price = current_candle['close']

                # 1. Check for Exits
                if (dt - pos['entry_time']).total_seconds() / 3600 >= exit_horizon:
                    leveraged_position_size = pos['leveraged_size']
                    return_pct = (current_price - pos['entry_price']) / pos['entry_price']
                    profit_loss = leveraged_position_size * return_pct
                    
                    # Deduct transaction fee on exit, based on leveraged size
                    exit_fee = leveraged_position_size * (transaction_fee_pct / 100)
                    profit_loss -= exit_fee

                    portfolio['cash'] += pos['margin'] + profit_loss
                    
                    logging.info(f"EXIT {symbol} at ${current_price:.4f}. P/L: ${profit_loss:,.2f} (incl. fee)")
                    
                    pos['exit_time'] = dt
                    pos['exit_price'] = current_price
                    pos['pnl'] = profit_loss
                    portfolio['trades'].append(pos)
                    del portfolio['open_positions'][symbol]

            # 2. Check for Entries
            for symbol in watchlist:
                if symbol not in data_1h or dt not in data_1h[symbol].index:
                    continue
                
                current_candle = data_1h[symbol].loc[dt]
                current_price = current_candle['close']

                if current_candle['final_signal']:
                    # trade_size is now the margin
                    margin = trade_size
                    leveraged_position_size = margin * leverage
                    
                    # Fee is on the leveraged size
                    entry_fee = leveraged_position_size * (transaction_fee_pct / 100)
                    
                    # Required cash is margin + fee
                    required_cash = margin + entry_fee

                    if symbol not in portfolio['open_positions'] and portfolio['cash'] >= required_cash:
                        portfolio['cash'] -= required_cash
                        position = {
                            'symbol': symbol,
                            'entry_time': dt,
                            'entry_price': current_price,
                            'margin': margin,
                            'leveraged_size': leveraged_position_size,
                            'leverage': leverage
                        }
                        portfolio['open_positions'][symbol] = position
                        logging.info(f"ENTRY {symbol} at ${current_price:.4f} on {dt} (Margin: ${margin:,.2f}, Size: ${leveraged_position_size:,.2f}, Fee: ${entry_fee:,.2f})")

            # Update end-of-period equity
            final_equity = portfolio['cash']
            for symbol, pos in portfolio['open_positions'].items():
                 # Re-calculate PnL for open positions at the end of the timestamp for accurate equity
                if symbol in data_1h and dt in data_1h[symbol].index:
                    current_price = data_1h[symbol].loc[dt, 'close']
                    return_pct = (current_price - pos['entry_price']) / pos['entry_price']
                    pnl = pos['leveraged_size'] * return_pct
                    final_equity += (pos['margin'] + pnl)
                else: # If no current price, value position at margin value
                    final_equity += pos['margin']
            portfolio['equity'] = final_equity


        # --- Performance Calculation ---
        logging.info("Backtest finished. Calculating performance metrics...")
        equity_df = pd.DataFrame(portfolio['history']).set_index('date')
        trades_df = pd.DataFrame(portfolio['trades'])

        total_return = (portfolio['equity'] / initial_capital - 1) * 100
        
        # Max Drawdown
        roll_max = equity_df['equity'].cummax()
        daily_drawdown = equity_df['equity'] / roll_max - 1.0
        max_drawdown = daily_drawdown.min() * 100
        
        # Win Rate & Profit Factor
        if not trades_df.empty:
            wins = trades_df[trades_df['pnl'] > 0]
            losses = trades_df[trades_df['pnl'] <= 0]
            win_rate = len(wins) / len(trades_df) * 100
            
            gross_profit = wins['pnl'].sum()
            gross_loss = abs(losses['pnl'].sum())
            profit_factor = gross_profit / gross_loss if gross_loss > 0 else np.inf
            avg_trade_pnl = trades_df['pnl'].mean()
        else:
            wins = pd.DataFrame()
            losses = pd.DataFrame()
            win_rate = 0
            gross_profit = 0
            gross_loss = 0
            profit_factor = 0 # Or np.nan, depending on desired representation for no trades
            avg_trade_pnl = 0

        # --- Display Results ---
        print("\n" + "="*50)
        print(f"          CAPITAL BACKTEST RESULTS (Alpha #{alpha_num})")
        print("="*50)
        print(f"Parameters:           Fee={transaction_fee_pct}%, Leverage={leverage}x")
        print(f"Initial Capital:      ${initial_capital:,.2f}")
        print(f"Ending Equity:        ${portfolio['equity']:,.2f}")
        print(f"Total Return:         {total_return:.2f}%")
        print(f"Max Drawdown:         {max_drawdown:.2f}%")
        print("-"*50)
        print(f"Total Trades:         {len(trades_df)}")
        print(f"Win Rate:             {win_rate:.2f}%")
        print(f"Profit Factor:        {profit_factor:.2f}")
        print(f"Avg. Trade P/L:       ${avg_trade_pnl:,.2f}")
        print("="*50 + "\n")

        # Plot Equity Curve
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=equity_df.index, y=equity_df['equity'], mode='lines', name='Equity'))
        fig.update_layout(
            title=f'Portfolio Equity Curve (Alpha #{alpha_num}, {leverage}x Leverage)',
            xaxis_title='Date',
            yaxis_title='Portfolio Value ($)',
            template='plotly_dark'
        )
        # Save to file instead of showing
        fig.write_html(f"work/capital_backtest_equity_curve_alpha{alpha_num}.html")
        logging.info(f"Equity curve plot saved to work/capital_backtest_equity_curve_alpha{alpha_num}.html")

    except Exception as e:
        logging.error(f"An error occurred during capital backtest: {e}", exc_info=True)


@click.command()
@click.option('--initial-capital', default=10000.0, help='Initial capital for the backtest.')
@click.option('--trade-size', default=1000.0, help='Margin for each trade.')
@click.option('--exit-horizon', default=5, help='Number of hours to hold a position before exiting.')
@click.option('--transaction-fee-pct', default=0.0, help='Transaction fee percentage per trade side.')
@click.option('--leverage', default=1.0, help='Leverage to apply to each trade.')
@click.option('--data-limit', default=4500, help='Number of candles to fetch for the backtest.')
@click.option('--alpha-num', type=int, default=12, help='The Alpha factor number to test.')
def main(initial_capital, trade_size, exit_horizon, transaction_fee_pct, leverage, data_limit, alpha_num):
    run_capital_backtest(initial_capital, trade_size, exit_horizon, transaction_fee_pct, leverage, data_limit, alpha_num)


if __name__ == '__main__':
    main()