from typing import List, Dict, Any, Optional
from backend.utils.logger import get_logger

logger = get_logger("ElasticService")

class ElasticService:
    """Service to interface with Elasticsearch for storing and querying SentinelNIDS alerts."""

    def __init__(self, enabled: bool, hosts: str, index: str):
        self.enabled = enabled
        self.hosts = hosts
        self.index = index
        self.client = None

        if self.enabled:
            self._connect()

    def _connect(self):
        """Initializes Elasticsearch client connection."""
        try:
            from elasticsearch import Elasticsearch
            self.client = Elasticsearch([self.hosts], request_timeout=3)
            if self.client.ping():
                logger.info(f"Connected to Elasticsearch cluster at {self.hosts}")
            else:
                logger.warning(f"Elasticsearch ping failed at {self.hosts}")
                self.client = None
        except Exception as e:
            logger.warning(f"Elasticsearch initialization error: {e}")
            self.client = None

    def is_connected(self) -> bool:
        """Returns connection state."""
        if not self.enabled or not self.client:
            return False
        try:
            return self.client.ping()
        except Exception:
            return False

    def search_alerts(self, query_dict: Dict[str, Any], limit: int = 100) -> List[Dict[str, Any]]:
        """Executes search query against Elasticsearch index."""
        if not self.is_connected():
            return []

        try:
            res = self.client.search(
                index=self.index,
                body={"query": query_dict, "size": limit, "sort": [{"timestamp": {"order": "desc"}}]}
            )
            hits = res.get("hits", {}).get("hits", [])
            return [hit["_source"] for hit in hits]
        except Exception as e:
            logger.error(f"Elasticsearch search error: {e}")
            return []

    def get_aggregations(self) -> Dict[str, Any]:
        """Runs aggregations for severity and protocol distribution."""
        if not self.is_connected():
            return {}

        aggs_query = {
            "size": 0,
            "aggs": {
                "severity_split": {"terms": {"field": "alert.severity"}},
                "proto_split": {"terms": {"field": "proto"}},
                "top_attackers": {"terms": {"field": "src_ip", "size": 5}}
            }
        }
        try:
            res = self.client.search(index=self.index, body=aggs_query)
            return res.get("aggregations", {})
        except Exception as e:
            logger.error(f"Elasticsearch aggregation error: {e}")
            return {}
