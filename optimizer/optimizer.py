class GreenScaleOptimizer:

    def __init__(
        self,
        carbon_weight=0.50,
        cost_weight=0.30,
        latency_weight=0.20
    ):
        self.carbon_weight = carbon_weight
        self.cost_weight = cost_weight
        self.latency_weight = latency_weight

    def normalize(self, value, minimum, maximum):
        if maximum == minimum:
            return 0

        return (value - minimum) / (maximum - minimum)

    def optimize(self, cloud_metrics, workload):

        # Filter clouds that have enough resources
        eligible_clouds = []

        for cloud in cloud_metrics:
            if (
                cloud["available_cpu"] >= workload["cpu_required"]
                and
                cloud["available_memory"] >= workload["memory_required"]
            ):
                eligible_clouds.append(cloud)

        if not eligible_clouds:
            return {
                "success": False,
                "message": "No cloud has sufficient resources."
            }

        # Get metric ranges
        carbon_values = [
            cloud["carbon_intensity"]
            for cloud in eligible_clouds
        ]

        cost_values = [
            cloud["cost_per_hour"]
            for cloud in eligible_clouds
        ]

        latency_values = [
            cloud["latency_ms"]
            for cloud in eligible_clouds
        ]

        min_carbon = min(carbon_values)
        max_carbon = max(carbon_values)

        min_cost = min(cost_values)
        max_cost = max(cost_values)

        min_latency = min(latency_values)
        max_latency = max(latency_values)

        # Calculate GreenScore
        results = []

        for cloud in eligible_clouds:

            carbon_score = self.normalize(
                cloud["carbon_intensity"],
                min_carbon,
                max_carbon
            )

            cost_score = self.normalize(
                cloud["cost_per_hour"],
                min_cost,
                max_cost
            )

            latency_score = self.normalize(
                cloud["latency_ms"],
                min_latency,
                max_latency
            )

            green_score = (
                self.carbon_weight * carbon_score
                + self.cost_weight * cost_score
                + self.latency_weight * latency_score
            )

            results.append({
                "provider": cloud["provider"],
                "carbon_score": round(carbon_score, 4),
                "cost_score": round(cost_score, 4),
                "latency_score": round(latency_score, 4),
                "green_score": round(green_score, 4)
            })

        # Lowest GreenScore = best choice
        best_cloud = min(
            results,
            key=lambda cloud: cloud["green_score"]
        )

        return {
            "success": True,
            "selected_provider": best_cloud["provider"],
            "green_score": best_cloud["green_score"],
            "ranking": sorted(
                results,
                key=lambda cloud: cloud["green_score"]
            )
        }