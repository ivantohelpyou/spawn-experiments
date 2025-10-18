"""
Quick Demo of M/M/1 Queue Animation
Runs for 20 minutes (simulation time) for faster demonstration
"""

import salabim as sim
import time
import os


class Customer(sim.Component):
    def setup(self, arrival_num):
        self.arrival_num = arrival_num
        self.arrival_time = env.now()

    def process(self):
        self.enter(queue)
        stats['total_arrivals'] += 1
        if server.ispassive():
            server.activate()
        yield self.passivate()
        wait_time = env.now() - self.arrival_time
        stats['total_wait_time'] += wait_time


class Server(sim.Component):
    def process(self):
        global current_customer
        while True:
            if len(queue) == 0:
                current_customer = None
                yield self.passivate()
            customer = queue.pop()
            current_customer = customer
            stats['total_served'] += 1
            service_time = sim.Exponential(rate=mu).sample()
            yield self.hold(service_time)
            current_customer = None
            customer.activate()


class CustomerGenerator(sim.Component):
    def process(self):
        arrival_count = 0
        while True:
            inter_arrival = sim.Exponential(rate=lambda_rate).sample()
            yield self.hold(inter_arrival)
            arrival_count += 1
            customer = Customer(arrival_num=arrival_count)


class AnimationDisplay(sim.Component):
    def process(self):
        while True:
            yield self.hold(0.5)
            os.system('clear' if os.name != 'nt' else 'cls')

            print("=" * 80)
            print("M/M/1 QUEUE DEMO (20-minute simulation)".center(80))
            print("=" * 80)
            print()
            print(f"Arrival Rate: {lambda_rate}/min | Service Rate: {mu}/min | Utilization: {lambda_rate/mu:.0%}")
            print(f"Time: {env.now():.1f} / {duration} min")
            print()

            # Queue visualization
            queue_len = len(queue)
            queue_str = "█" * min(queue_len, 20)
            if queue_len > 20:
                queue_str += f"...+{queue_len-20}"

            print("┌" + "─" * 78 + "┐")
            print(f"│ Queue: [{queue_str}]".ljust(79) + "│")
            print(f"│ Server: [{'BUSY ●' if current_customer else 'IDLE ○'}]".ljust(79) + "│")
            print("└" + "─" * 78 + "┘")
            print()
            print(f"Arrivals: {stats['total_arrivals']:3d} | Served: {stats['total_served']:3d} | Queue: {queue_len:3d}")
            if stats['total_served'] > 0:
                print(f"Avg Wait: {stats['total_wait_time']/stats['total_served']:.2f} min")


# Parameters
lambda_rate = 0.8
mu = 1.0
duration = 20  # Shorter for demo

stats = {'total_arrivals': 0, 'total_served': 0, 'total_wait_time': 0.0}

env = sim.Environment(trace=False, yieldless=False)
current_customer = None
queue = sim.Queue('waiting_queue')
server = Server(name='server')
generator = CustomerGenerator()
display = AnimationDisplay()

print("\nStarting 20-minute M/M/1 Queue Demo...")
print("Watch the animation for 10 seconds...\n")
time.sleep(2)

env.run(duration)

os.system('clear' if os.name != 'nt' else 'cls')
print("\n" + "="*60)
print("DEMO RESULTS")
print("="*60)
print(f"Arrivals: {stats['total_arrivals']}")
print(f"Served: {stats['total_served']}")
print(f"Avg Wait: {stats['total_wait_time']/stats['total_served']:.2f} min" if stats['total_served'] > 0 else "Avg Wait: N/A")
print(f"Mean Queue Length: {queue.length.mean():.2f}")
print("="*60 + "\n")
