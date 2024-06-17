import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class PlatformSimulator:
    def __init__(self, heights_data, window_size=50, stop_loss_threshold=0.05):
        self.heights_data = heights_data
        self.window_size = window_size
        self.stop_loss_threshold = stop_loss_threshold
        self.total_pe = 0
        self.entries_exits = []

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

            print(f"Day {i}: Current Height: {current_height}, Max Height: {max_height}, Min Height: {min_height}, Volatility: {volatility}, Enter Threshold: {enter_threshold}, Exit Threshold: {exit_threshold}")

            if i == 0:
                continue

            if current_height > enter_threshold and (last_action == 'exit' or last_action is None):
                # Enter platform
                self.entries_exits.append((i, 'enter'))
                entry_price = current_height
                last_action = 'enter'
                print(f"Day {i}: Entered platform")
            elif current_height < exit_threshold and last_action == 'enter':
                # Exit platform
                self.entries_exits.append((i, 'exit'))
                last_action = 'exit'
                print(f"Day {i}: Exited platform")
            elif last_action == 'enter' and entry_price is not None:
                # Stop-loss mechanism
                if (entry_price - current_height) / entry_price >= self.stop_loss_threshold:
                    self.entries_exits.append((i, 'exit'))
                    last_action = 'exit'
                    print(f"Day {i}: Exited platform due to stop-loss")

        # Final exit if still on platform
        if last_action == 'enter':
            self.entries_exits.append((len(self.heights_data)-1, 'exit'))
            print(f"Day {len(self.heights_data)-1}: Final exit from platform")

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
        # print(f"PE for {symbol} on {single_date}: {total_pe}")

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
    print(results_df)

if __name__ == "__main__":
    main()

# Output

# Summary of results:
#   Symbol  Average_Daily_PE  Median_Daily_PE  Max_Daily_PE  Min_Daily_PE  Std_Dev_Daily_PE
# 0   ADBE         -5.395682       -20.344986    180.349976   -130.150024         69.810505
# 1   AAPL          0.916832        -1.155006     49.360001    -34.200012         17.936701
# 2  GOOGL         -3.537814        -7.479984     38.750000    -39.771469         16.770939
# 3   MSFT         11.283532         3.964996    106.279999    -64.120010         38.847412
# 4   AMZN          2.172229        -2.467499     50.409996    -45.397995         20.281240
# 5   NFLX         41.401546        22.535004    217.610016   -131.719971         66.950503
# 6   TSLA         -1.546354       -15.340012    179.743332   -122.919983         52.692876
# 7   META         32.592801         0.000000    208.789978   -106.879990         71.093124
# 8   NVDA          9.123266         4.841500     68.248001    -10.346996         15.742560
# 9   INTC         -1.586392        -2.059998     11.669998    -11.500004          5.093796