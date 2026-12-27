import csv
import matplotlib.pyplot as plt

results = []
with open("traffic_results.csv", "r") as file:
    reader = csv.DictReader(file)
    for row in reader:
        results.append(row)

static_wait = []
adaptive_wait = []

for row in results:
    wait = float(row["Average Wait (s)"])

    if row["Mode"] == "static":
        static_wait.append(wait)
    elif row["Mode"] == "adaptive":
        adaptive_wait.append(wait)

traffic = ["Low", "Medium", "High"]
x = [0, 1, 2]
width = 0.35

plt.bar([i - width / 2 for i in x], static_wait,
        width, label="Static")
plt.bar([i + width / 2 for i in x], adaptive_wait,
        width, label="Adaptive")

plt.xticks(x, traffic)
plt.xlabel("Traffic density")
plt.ylabel("Average wait (s)")
plt.title("Average Waiting Time: Static vs Adaptive")
plt.legend()
plt.tight_layout()

plt.savefig("average_wait.png", dpi=300)
plt.show()
static_queue = []
adaptive_queue = []

for row in results:
    queue = float(row["Average Queue"])

    if row["Mode"] == "static":
        static_queue.append(queue)
    else:
        adaptive_queue.append(queue)

plt.figure()

plt.bar([i - width / 2 for i in x], static_queue,
        width, label="Static")
plt.bar([i + width / 2 for i in x], adaptive_queue,
        width, label="Adaptive")

plt.xticks(x, traffic)
plt.xlabel("Traffic density")
plt.ylabel("Average queue")
plt.title("Average Queue: Static vs Adaptive")
plt.legend()
plt.tight_layout()

plt.savefig("average_queue.png", dpi=300)
plt.show()

static_passed = []
adaptive_passed = []

for row in results:
    passed = int(row["Vehicles Passed"])

    if row["Mode"] == "static":
        static_passed.append(passed)
    else:
        adaptive_passed.append(passed)

plt.figure()

plt.bar([i - width / 2 for i in x], static_passed,
        width, label="Static")
plt.bar([i + width / 2 for i in x], adaptive_passed,
        width, label="Adaptive")

plt.xticks(x, traffic)
plt.xlabel("Traffic density")
plt.ylabel("Vehicles passed")
plt.title("Throughput: Static vs Adaptive")
plt.legend()
plt.tight_layout()

plt.savefig("throughput.png", dpi=300)
plt.show()