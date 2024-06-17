import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class PlatformSimulator:
    def __init__(self, heights_data, window_size=50):
        self.heights_data = heights_data
        self.window_size = window_size
        self.total_pe = 0
        self.entries_exits = []

    def run_simulation(self):
        max_height = 0
        min_height = float('inf')
        last_action = None

        for i in range(len(self.heights_data)):
            current_height = self.heights_data[i]

            if i >= self.window_size:
                max_height = max(self.heights_data[i-self.window_size:i])
                min_height = min(self.heights_data[i-self.window_size:i])
            else:
                max_height = max(self.heights_data[:i+1])
                min_height = min(self.heights_data[:i+1])

            enter_threshold = max_height * 0.90  # More conservative enter threshold
            exit_threshold = min_height * 1.10   # More conservative exit threshold

            if i == 0:
                continue

            if current_height > enter_threshold and (last_action == 'exit' or last_action is None):
                # Enter platform
                self.entries_exits.append((i, 'enter'))
                last_action = 'enter'
            elif current_height < exit_threshold and (last_action == 'enter' or last_action is None):
                # Exit platform
                self.entries_exits.append((i, 'exit'))
                last_action = 'exit'

        # Final exit if still on platform
        if last_action == 'enter':
            self.entries_exits.append((len(self.heights_data)-1, 'exit'))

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
    data = yf.download(symbol, start=start_date, end=end_date)
    return data['Close'].tolist()

def run_daily_simulation(symbol, start_date, end_date, window_size):
    data = yf.download(symbol, start=start_date, end=end_date)
    daily_pe = []

    if data.empty:
        print(f"No data available for {symbol} between {start_date} and {end_date}")
        return daily_pe

    # Ensure data is sorted by date
    data.sort_index(inplace=True)

    # Calculate Simple Moving Average (SMA)
    data['SMA'] = data['Close'].rolling(window=window_size).mean()

    for i in range(len(data)):
        if i < window_size - 1:
            # Skip until we have enough data points for the window size
            continue

        single_date = data.index[i]
        heights_data = data['Close'].iloc[i - window_size + 1:i + 1].tolist()
        sma_data = data['SMA'].iloc[i - window_size + 1:i + 1].tolist()

        # Initialize and run the platform simulator
        simulator = PlatformSimulator(heights_data, window_size=window_size)
        simulator.run_simulation()
        total_pe = simulator.calculate_total_pe()
        daily_pe.append(total_pe)
        print(f"PE for {symbol} on {single_date}: {total_pe}")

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
        results.append((symbol, average_pe))
        print(f"{symbol}: Average Daily Potential Energy: {average_pe}")

    # Summary of results
    results_df = pd.DataFrame(results, columns=['Symbol', 'Average_Daily_PE'])
    print("\nSummary of results:")
    print(results_df)

if __name__ == "__main__":
    main()

# Output

# Summary of results:
#   Symbol  Average_Daily_PE
# 0   ADBE         -2.997086
# 1   AAPL         -0.150411
# 2  GOOGL         -1.268619
# 3   MSFT          6.109255
# 4   AMZN          2.749616
# 5   NFLX         42.175949
# 6   TSLA         -9.352794
# 7   META         23.729189
# 8   NVDA          9.622834
# 9   INTC         -0.916652