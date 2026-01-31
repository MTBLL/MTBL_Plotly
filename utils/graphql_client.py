"""
GraphQL client for Hasura DDN API.
"""

import requests
from typing import Any, Dict, Optional


class GraphQLClient:
    """Client for interacting with Hasura GraphQL endpoint."""

    def __init__(self, endpoint: str):
        """Initialize GraphQL client with endpoint URL."""
        self.endpoint = endpoint

    def query(
        self,
        query: str,
        variables: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Execute a GraphQL query.

        Args:
            query: GraphQL query string
            variables: Optional query variables
            headers: Optional HTTP headers

        Returns:
            Response data dictionary

        Raises:
            requests.HTTPError: If the request fails
        """
        payload: Dict[str, Any] = {"query": query}
        if variables:
            payload["variables"] = variables

        response = requests.post(
            self.endpoint,
            json=payload,
            headers=headers or {},
        )
        response.raise_for_status()

        result: Dict[str, Any] = response.json()

        if "errors" in result:
            raise Exception(f"GraphQL errors: {result['errors']}")

        data: Dict[str, Any] = result.get("data", {})
        return data


# Singleton instance
_client: Optional[GraphQLClient] = None


def get_client(endpoint: str = "https://oriented-mosquito-4344.ddn.hasura.app/graphql") -> GraphQLClient:
    """Get or create the GraphQL client singleton."""
    global _client
    if _client is None:
        _client = GraphQLClient(endpoint)
    return _client
