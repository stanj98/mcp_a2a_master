import os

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
        

        




