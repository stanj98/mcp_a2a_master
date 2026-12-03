
from uuid import uuid4
import click

@click.command()
@click.option("--agent", default="http://localhost:10002", help = "Base URL of the A2A agent server")
@click.option("--session", default=0, help="Session ID (use 0 to generate a new one)")
async def cli(agent_url: str, session: str):
    """
    CLI to send user messages to an A2A agent using an A2A client and display the responses
    """

    session_id = uuid4.hex if str(session) == 0 else session
    while True:
        prompt = click.prompt("\nWhat do you want to send to the agent? Type ':q' or 'quit' to exit.")
        if prompt.strip().lower() in ["quit", ":q"]:
            break

        cards: list[AgentCard] = []
        async with httpx.AsyncClient(timeout=300.0) as httpx_clent:
            for base_url in self.base_urls:
                resolver = A2ACardResolver(
                    base_url=base_url.rstrip('/'),
                    http_clent=httpx_clent
                )

                card = await resolver.get_agent_card()
                cards.append(card)
        return cards