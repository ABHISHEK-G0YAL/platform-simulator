# platform-simulator

A small Python experiment that treats a stock price as a moving platform: step on when it is high and
rising, step off when it drops, and add up the height gained or lost along the way.

It downloads about three years of daily prices from Yahoo Finance for ten large US tech stocks, runs a simple
entry and exit rule over them (three to choose from), and prints summary statistics for each one.

> For learning only. This is not financial advice, and the results are not a realistic backtest
> (see [Limitations](#limitations)).

## The idea

| In the code | In market terms |
|---|---|
| Platform height | Closing price |
| Entering the platform | Buying one share |
| Exiting the platform | Selling it |
| Potential energy (PE) | Total price change while on the platform, in dollars per share |

PE here means *potential energy*, not the price-to-earnings ratio.

## The rules

Choose one with `--strategy`. All three close any open position on the last day, and none is claimed to be
profitable.

### `volatility` (default)

Buys strength. For each day in a window, using the prices seen so far in that window:

- **Volatility** is the standard deviation of those prices.
- **Enter** when the price is above `highest price - volatility`.
- **Exit** when the price is below `lowest price + volatility`, or when it has fallen 5% or more from the
  entry price (stop-loss).

The simulation is repeated for every 100-day window, moving forward one trading day at a time. The PE of all
those windows is then summarised as an average, median, maximum, minimum and standard deviation.

### `dip`

Buys weakness, using all prices since the start date.

- **Enter** when the price is below `lowest price + half the volatility`.
- **Exit** when the price is above `highest price - half the volatility`, after a 5% loss, or after a 10% gain.

### `ema`

Buys an early recovery, using exponential moving averages (EMA) over 12 and 26 days.

- **Enter** when the price is above the 12-day EMA but still below the 26-day EMA. The first 13 days are skipped.
- **Exit** when the price falls below the 12-day EMA, after a 5% loss, or after a 10% gain.

`dip` and `ema` don't use 100-day windows. Their statistics summarise the running total PE on each day since
the start date, so don't compare them directly with the `volatility` numbers.

## Run it

Needs Python 3.10+ and an internet connection.

```sh
git clone https://github.com/ABHISHEK-G0YAL/platform-simulator.git
cd platform-simulator
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python platform_simulator.py                  # volatility rule
.venv/bin/python platform_simulator.py --strategy dip   # or: --strategy ema
```

## Example output

The `volatility` rule in June 2024. Your numbers will differ, because the script always uses the latest three years.

```
  Symbol  Average_Daily_PE  Median_Daily_PE  Max_Daily_PE  Min_Daily_PE  Std_Dev_Daily_PE
0   ADBE         -5.395682       -20.344986    180.349976   -130.150024         69.810505
1   AAPL          0.916832        -1.155006     49.360001    -34.200012         17.936701
2  GOOGL         -3.537814        -7.479984     38.750000    -39.771469         16.770939
3   MSFT         11.283532         3.964996    106.279999    -64.120010         38.847412
4   AMZN          2.172229        -2.467499     50.409996    -45.397995         20.281240
5   NFLX         41.401546        22.535004    217.610016   -131.719971         66.950503
6   TSLA         -1.546354       -15.340012    179.743332   -122.919983         52.692876
7   META         32.592801         0.000000    208.789978   -106.879990         71.093124
8   NVDA          9.123266         4.841500     68.248001    -10.346996         15.742560
9   INTC         -1.586392        -2.059998     11.669998    -11.500004          5.093796
```

For this rule, `Average_Daily_PE` is the average result of one 100-day window, not a gain per day.

## Change the settings

- **Stocks, date range and window size:** `symbols`, `start_date` and `window_size` in `main()`.
- **Stop-loss and take-profit:** `stop_loss_threshold` and `take_profit_threshold` (`0.05` means 5%).
  The `volatility` rule has no take-profit.
- **Classes:** `PlatformSimulator` (`volatility`), `DipSimulator` (`dip`) and `EmaSimulator` (`ema`).
- **Your own prices, with a day-by-day log:**

```python
from platform_simulator import PlatformSimulator

simulator = PlatformSimulator([100, 102, 105, 103, 99, 101], verbose=True)
simulator.run_simulation()
print(simulator.entries_exits)
print(simulator.calculate_total_pe())
```

## Limitations

- No trading fees, taxes, slippage or dividends.
- It trades at the same closing price that triggers the signal, which isn't possible in practice.
- With `volatility`, windows overlap heavily, so their results are not independent and can't be added up into a total return.
- PE is in dollars per share, so expensive stocks show bigger numbers. Don't compare stocks by it directly.
- There is no comparison with simply buying and holding.

Prices come from Yahoo Finance through [yfinance](https://github.com/ranaroussi/yfinance), which is not
affiliated with Yahoo. Check Yahoo's terms before using the data for anything beyond personal use.

## License

[MIT](LICENSE) © 2026 Abhishek Goyal
