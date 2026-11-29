import os
import json
from typing import List
from a2a.types import (
    AgentCard, 

)

class AgentDiscovery:
    """
    Discovers A2A agents by reading a registry file of URLs and
    querying each one's /.well-known/agent.json endpoint to retrieve and agent card.

    Attributes:
        registry_file(str): Path to the agent registry file.
        base_urls (List[str]): List of base URLs for A2A agents.
    """

    def __init__(self, registry_file: str = None):
        """
        Initialize the AgentDiscovery
        Args:
            registry_file (str): Path to the agent registry file.
            Defaults to 'utilities/a2a/agent_registry.json'
        """

        if registry_file:
            self.registry_file = registry_file
        else:
            self.registry_file = os.path.join(os.path.dirname(__file__), 'agent_registry.json')
        
        self.base_urls = self._load_registry()

    def _load_registry(self) -> List[str]:
        """
        Load and parse the registry JSON file into a list of URLs
        Returns:
            list[str]: List of base URLs for A2A agents.
        """

        try:
            with open(self.registry_file, 'r') as file:
                data = json.load(file)
                if not isinstance(data, list):
                    raise ValueError("Registry file must contain a list of URLs.")
                return data
        except FileNotFoundError:
            print(f"Registry file '{self.registry_file}' not found.")
            return []
        except (ValueError,json.JSONDecodeError) as e:
            print(f"Error parsing registry file: {e}")
            return []

    async def list_agent_cards(self) -> list[AgentCard]:
        """
        Asynchronously fetches the AgentCards from each base URL in the registry.

        Returns:
            list[AgentCard]: List of AgentCards retrieved from the agents.
        """
        agent_cards = []
        for base_url in self.base_urls:
            try:
                #Simulate a HTTP GET request to the agent's .well-known endpoint.
                response = await self._fetch_agent_card(base_url)
                if response:
                    agent_cards.append(response)
            except Exception as e:
                print(f"Error fetching agent card from {base_url}: {e}")
        return agent_cards


        




