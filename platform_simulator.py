import random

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

            enter_threshold = max_height * 0.95  # Example: Enter if current height is 95% of recent max
            exit_threshold = min_height * 1.05   # Example: Exit if current height is 105% of recent min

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

def generate_random_heights(num_seconds):
    return [random.randint(0, 100) for _ in range(num_seconds)]

def main():
    simulation_time_seconds = 10800  # 3 hours simulation
    heights_data = generate_random_heights(simulation_time_seconds)

    # Parameters for the platform simulator
    window_size = 100  # Adjust window size based on desired sensitivity to trends

    simulator = PlatformSimulator(heights_data, window_size=window_size)
    simulator.run_simulation()

    total_pe = simulator.calculate_total_pe()
    print(f"Total Potential Energy: {total_pe}")

if __name__ == "__main__":
    main()
