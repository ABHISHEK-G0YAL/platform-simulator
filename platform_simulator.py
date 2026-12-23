import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class PlatformSimulator:
    def __init__(self, heights_data, window_size=50, stop_loss_threshold=0.05, verbose=False):
        self.heights_data = heights_data
        self.window_size = window_size
        self.stop_loss_threshold = stop_loss_threshold
        self.verbose = verbose
        self.entries_exits = []

    def log(self, message):
        if self.verbose:
            print(message)

    def run_simulation(self):
        max_height = 0
        min_height = float('inf')
        last_action = None
        entry_price = None

        for i in range(len(self.heights_data)):
            current_height = self.heights_data[i]

            if i >= self.window_size:
                max_height = max(self.heights_data[i-self.window_size:i])
                min_height = min(self.heights_data[i-self.window_size:i])
                volatility = np.std(self.heights_data[i-self.window_size:i])
            else:
                max_height = max(self.heights_data[:i+1])
                min_height = min(self.heights_data[:i+1])
                volatility = np.std(self.heights_data[:i+1])

            enter_threshold = max_height - volatility  # Enter threshold adjusted by volatility
            exit_threshold = min_height + volatility   # Exit threshold adjusted by volatility

            self.log(f"Day {i}: Current Height: {current_height}, Max Height: {max_height}, Min Height: {min_height}, Volatility: {volatility}, Enter Threshold: {enter_threshold}, Exit Threshold: {exit_threshold}")

            if i == 0:
                continue

            if current_height > enter_threshold and (last_action == 'exit' or last_action is None):
                # Enter platform
                self.entries_exits.append((i, 'enter'))
                entry_price = current_height
                last_action = 'enter'
                self.log(f"Day {i}: Entered platform")
            elif current_height < exit_threshold and last_action == 'enter':
                # Exit platform
                self.entries_exits.append((i, 'exit'))
                last_action = 'exit'
                self.log(f"Day {i}: Exited platform")
            elif last_action == 'enter' and entry_price is not None:
                # Stop-loss mechanism
                if (entry_price - current_height) / entry_price >= self.stop_loss_threshold:
                    self.entries_exits.append((i, 'exit'))
                    last_action = 'exit'
                    self.log(f"Day {i}: Exited platform due to stop-loss")

        # Final exit if still on platform
        if last_action == 'enter':
            self.entries_exits.append((len(self.heights_data)-1, 'exit'))
            self.log(f"Day {len(self.heights_data)-1}: Final exit from platform")

    def calculate_total_pe(self):
        total_pe = 0
        
        for i in range(1, len(self.entries_exits)):
            if self.entries_exits[i][1] == 'exit' and self.entries_exits[i-1][1] == 'enter':
                enter_time = self.entries_exits[i-1][0]
                exit_time = self.entries_exits[i][0]
                pe_gain = self.heights_data[exit_time] - self.heights_data[enter_time]
                total_pe += pe_gain
        
        return total_pe

def fetch_stock_data(symbol, start_date, end_date):
    # Unadjusted closes and flat column names, whatever the yfinance version's defaults are
    return yf.download(symbol, start=start_date, end=end_date, auto_adjust=False,
                       multi_level_index=False, progress=False)

def run_daily_simulation(symbol, start_date, end_date, window_size):
    data = fetch_stock_data(symbol, start_date, end_date)
    daily_pe = []

    if data.empty:
        print(f"No data available for {symbol} between {start_date} and {end_date}")
        return daily_pe

    # Sort by date and skip days without a closing price (Yahoo can return the latest day blank)
    data = data.sort_index().dropna(subset=['Close'])

    for i in range(len(data)):
        if i < window_size - 1:
            # Skip until we have enough data points for the window size
            continue

        heights_data = data['Close'].iloc[i - window_size + 1:i + 1].tolist()

        # Initialize and run the platform simulator
        simulator = PlatformSimulator(heights_data, window_size=window_size)
        simulator.run_simulation()
        total_pe = simulator.calculate_total_pe()
        daily_pe.append(total_pe)

    return daily_pe

def main():
    symbols = ["ADBE", "AAPL", "GOOGL", "MSFT", "AMZN", "NFLX", "TSLA", "META", "NVDA", "INTC"]
    end_date = datetime.today()
    start_date = end_date - timedelta(days=3*365)

    window_size = 100  # Adjust window size based on desired sensitivity to trends

    results = []

    for symbol in symbols:
        print(f"Running simulation for {symbol}...")
        daily_pe = run_daily_simulation(symbol, start_date, end_date, window_size)
        average_pe = np.mean(daily_pe) if daily_pe else float('nan')
        median_pe = np.median(daily_pe) if daily_pe else float('nan')
        max_pe = np.max(daily_pe) if daily_pe else float('nan')
        min_pe = np.min(daily_pe) if daily_pe else float('nan')
        std_dev_pe = np.std(daily_pe) if daily_pe else float('nan')
        results.append((symbol, average_pe, median_pe, max_pe, min_pe, std_dev_pe))
        print(f"{symbol}: Average Daily Potential Energy: {average_pe}, Median: {median_pe}, Max: {max_pe}, Min: {min_pe}, Std Dev: {std_dev_pe}")

    # Summary of results
    results_df = pd.DataFrame(results, columns=['Symbol', 'Average_Daily_PE', 'Median_Daily_PE', 'Max_Daily_PE', 'Min_Daily_PE', 'Std_Dev_Daily_PE'])
    print("\nSummary of results:")
    print(results_df.to_string())

if __name__ == "__main__":
    main()
