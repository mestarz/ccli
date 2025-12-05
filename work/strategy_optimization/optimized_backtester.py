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

# --- Backtesting Engine ---
def run_capital_backtest(initial_capital: float, trade_size: float, exit_horizon: int, transaction_fee_pct: float, leverage: float, data_limit: int):
    """
    Performs an event-driven backtest with leverage and transaction fees.
    """
    logging.info(f"Starting capital backtest with initial capital ${initial_capital:,.2f}...")
    logging.info(f"Strategy: V7 (V1 + Fees + Leverage)")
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
        data_4h = {}
        all_dates = set()

        logging.info("Preparing data for all symbols in watchlist...")
        for symbol in watchlist:
            df_1h = fetch_and_prepare_data(workspace, market_provider, symbol, '1h', 50, data_limit)
            df_4h = fetch_and_prepare_data(workspace, market_provider, symbol, '4h', 50, data_limit)
            if df_1h is None or df_4h is None:
                continue

            # Signal Generation (Factor #8 Logic)
            df_1h['price_change_pct'] = df_1h['close'].pct_change(periods=3) * 100
            df_1h['vol_ma'] = df_1h['volume'].rolling(window=20).mean()
            df_1h['vol_filter'] = df_1h['volume'] > (df_1h['vol_ma'] * 2.0)
            df_1h['signal_1h'] = (df_1h['price_change_pct'] > 2.0) & df_1h['vol_filter']

            df_4h['trend_ma'] = df_4h['close'].rolling(window=20).mean()
            df_4h['trend_filter'] = df_4h['close'] > df_4h['trend_ma']
            
            df_4h_aligned = df_4h[['trend_filter']].reindex(df_1h.index, method='ffill')
            df_1h = pd.concat([df_1h, df_4h_aligned], axis=1)
            df_1h['trend_filter'] = df_1h['trend_filter'].fillna(False)
            df_1h['final_signal'] = df_1h['signal_1h'] & df_1h['trend_filter']
            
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
        wins = trades_df[trades_df['pnl'] > 0]
        losses = trades_df[trades_df['pnl'] <= 0]
        win_rate = len(wins) / len(trades_df) * 100 if not trades_df.empty else 0
        
        gross_profit = wins['pnl'].sum()
        gross_loss = abs(losses['pnl'].sum())
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else np.inf

        # --- Display Results ---
        print("\n" + "="*50)
        print("          CAPITAL BACKTEST RESULTS (V7: Leverage)")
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
        print(f"Avg. Trade P/L:       ${trades_df['pnl'].mean():,.2f}" if not trades_df.empty else "$0.00")
        print("="*50 + "\n")

        # Plot Equity Curve
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=equity_df.index, y=equity_df['equity'], mode='lines', name='Equity'))
        fig.update_layout(
            title=f'Portfolio Equity Curve (V7: {leverage}x Leverage)',
            xaxis_title='Date',
            yaxis_title='Portfolio Value ($)',
            template='plotly_dark'
        )
        # Save to file instead of showing
        fig.write_html("work/capital_backtest_equity_curve_v7.html")
        logging.info("Equity curve plot saved to work/capital_backtest_equity_curve_v7.html")

    except Exception as e:
        logging.error(f"An error occurred during capital backtest: {e}", exc_info=True)


@click.command()
@click.option('--initial-capital', default=10000.0, help='Initial capital for the backtest.')
@click.option('--trade-size', default=1000.0, help='Margin for each trade.')
@click.option('--exit-horizon', default=5, help='Number of hours to hold a position before exiting.')
@click.option('--transaction-fee-pct', default=0.1, help='Transaction fee percentage per trade side.')
@click.option('--leverage', default=1.0, help='Leverage to apply to each trade.')
@click.option('--data-limit', default=4500, help='Number of candles to fetch for the backtest.')
def main(initial_capital, trade_size, exit_horizon, transaction_fee_pct, leverage, data_limit):
    run_capital_backtest(initial_capital, trade_size, exit_horizon, transaction_fee_pct, leverage, data_limit)


if __name__ == '__main__':
    main()