import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class PlatformSimulator:
    def __init__(self, heights_data, stop_loss_threshold=0.05, take_profit_threshold=0.1):
        self.heights_data = heights_data
        self.stop_loss_threshold = stop_loss_threshold
        self.take_profit_threshold = take_profit_threshold
        self.entries_exits = []

    def run_simulation(self):
        last_action = None
        entry_price = None

        for i in range(len(self.heights_data)):
            current_height = self.heights_data[i]

            if i > 0:
                max_height = max(self.heights_data[:i+1])
                min_height = min(self.heights_data[:i+1])
                volatility = np.std(self.heights_data[:i+1])

                enter_threshold = min_height + 0.5 * volatility
                exit_threshold = max_height - 0.5 * volatility

                # print(f"Day {i}: Current Height: {current_height}, Max Height: {max_height}, Min Height: {min_height}, Volatility: {volatility}, Enter Threshold: {enter_threshold}, Exit Threshold: {exit_threshold}")

                if current_height < enter_threshold and (last_action == 'exit' or last_action is None):
                    # Enter platform
                    self.entries_exits.append((i, 'enter'))
                    entry_price = current_height
                    last_action = 'enter'
                    # print(f"Day {i}: Entered platform")
                elif current_height > exit_threshold and last_action == 'enter':
                    # Exit platform
                    self.entries_exits.append((i, 'exit'))
                    last_action = 'exit'
                    # print(f"Day {i}: Exited platform")
                elif last_action == 'enter' and entry_price is not None:
                    # Stop-loss and take-profit mechanism
                    if (entry_price - current_height) / entry_price >= self.stop_loss_threshold:
                        self.entries_exits.append((i, 'exit'))
                        last_action = 'exit'
                        # print(f"Day {i}: Exited platform due to stop-loss")
                    elif (current_height - entry_price) / entry_price >= self.take_profit_threshold:
                        self.entries_exits.append((i, 'exit'))
                        last_action = 'exit'
                        # print(f"Day {i}: Exited platform due to take-profit")

        # Final exit if still on platform
        if last_action == 'enter':
            self.entries_exits.append((len(self.heights_data)-1, 'exit'))
            # print(f"Day {len(self.heights_data)-1}: Final exit from platform")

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

def run_daily_simulation(symbol, start_date, end_date):
    data = yf.download(symbol, start=start_date, end=end_date)
    daily_pe = []

    if data.empty:
        print(f"No data available for {symbol} between {start_date} and {end_date}")
        return daily_pe

    # Ensure data is sorted by date
    data.sort_index(inplace=True)

    for i in range(len(data)):
        single_date = data.index[i]
        heights_data = data['Close'][:i+1].tolist()

        # Initialize and run the platform simulator
        simulator = PlatformSimulator(heights_data)
        simulator.run_simulation()
        total_pe = simulator.calculate_total_pe()
        daily_pe.append(total_pe)
        # print(f"PE for {symbol} on {single_date}: {total_pe}")

    return daily_pe

def main():
    symbols = ["ADBE", "AAPL", "GOOGL", "MSFT", "AMZN", "NFLX", "TSLA", "META", "NVDA", "INTC"]
    end_date = datetime.today()
    start_date = end_date - timedelta(days=3*365)

    results = []

    for symbol in symbols:
        print(f"Running simulation for {symbol}...")
        daily_pe = run_daily_simulation(symbol, start_date, end_date)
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
# 0   ADBE          1.984355         1.379913     71.479919   -110.570099         42.483197
# 1   AAPL         19.959569        29.300003     35.180016     -1.820007         15.864728
# 2  GOOGL         12.193367        13.607506     23.437508    -15.549492         10.928610
# 3   MSFT         17.897918        13.290009     36.940002    -22.319992         18.514097
# 4   AMZN         29.366246        36.535995     53.375984     -1.322998         12.746417
# 5   NFLX       -158.107067      -197.469986     18.309998   -298.080002         93.161242
# 6   TSLA          5.528540        -1.726669     70.023346    -43.196663         22.125701
# 7   META       -129.465805      -179.459991     21.329987   -223.219994         72.034346
# 8   NVDA          2.700971         3.741502      3.741502     -3.310497          1.465821
# 9   INTC         -5.644907        -7.219992      6.790005    -14.299990          4.446280