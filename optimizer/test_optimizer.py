from optimizer import GreenScaleOptimizer


clouds = [
    {
        "provider": "AWS",
        "available_cpu": 32,
        "available_memory": 64,
        "cost_per_hour": 0.50,
        "carbon_intensity": 350,
        "latency_ms": 60
    },
    {
        "provider": "Azure",
        "available_cpu": 32,
        "available_memory": 64,
        "cost_per_hour": 0.504,
        "carbon_intensity": 294,
        "latency_ms": 70
    },
    {
        "provider": "GCP",
        "available_cpu": 32,
        "available_memory": 64,
        "cost_per_hour": 0.403,
        "carbon_intensity": 231,
        "latency_ms": 77
    }
]


workload = {
    "cpu_required": 4,
    "memory_required": 8
}


optimizer = GreenScaleOptimizer()

result = optimizer.optimize(
    clouds,
    workload
)


print("\nGreenScale Optimization Result")
print("--------------------------------")

print("Selected Cloud:")
print(result["selected_provider"])

print("\nGreenScore:")
print(result["green_score"])

print("\nCloud Ranking:")

for cloud in result["ranking"]:
    print(
        cloud["provider"],
        "->",
        cloud["green_score"]
    )