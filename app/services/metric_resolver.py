import json
import logging

logger = logging.getLogger(__name__)

class MetricResolver:
    def __init__(self, metrics_path: str = "app/templates/metrics.json"):
        self.metrics_path = metrics_path
        self.metrics_map = {}
        self._load_metrics()

    def _load_metrics(self):
        try:
            with open(self.metrics_path, "r", encoding="utf-8") as f:
                self.metrics_map = json.load(f)
            logger.info(f"Loaded {len(self.metrics_map)} metrics definitions.")
        except Exception as e:
            logger.error(f"Failed to load metrics definitions: {e}")

    def resolve(self, metric_name: str) -> str:
        """Returns the SQL fragment for a given semantic metric."""
        if metric_name in self.metrics_map:
            return self.metrics_map[metric_name]
        logger.warning(f"Metric '{metric_name}' not found. Falling back to COUNT(*).")
        return "COUNT(*)"

metric_resolver = MetricResolver()
