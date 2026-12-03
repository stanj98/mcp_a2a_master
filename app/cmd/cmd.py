
from uuid import uuid4
from agents.host_agent.agent import AgentConnector
from a2a.client import A2ACardResolver
from a2a.types import (
    AgentCard
)
import click
import asyncio
import httpx

@click.command()
@click.option("--agent", default="http://localhost:10002", help = "Base URL of the A2A agent server")
@click.option("--session", default=0, help="Session ID (use 0 to generate a new one)")
async def cli(agent: str, session: str):
    """
    CLI to send user messages to an A2A agent using an A2A client and display the responses
    """

    session_id = uuid4.hex if str(session) == 0 else session
    while True:
        prompt = click.prompt("\nWhat do you want to send to the agent? Type ':q' or 'quit' to exit.")
        if prompt.strip().lower() in ["quit", ":q"]:
            break

        card: AgentCard = []
        async with httpx.AsyncClient(timeout=300.0) as httpx_clent:
            
            resolver = A2ACardResolver(
                base_url=agent.rstrip('/'),
                http_clent=httpx_clent
            )

            card = await resolver.get_agent_card()
            connector = AgentConnector(card)
            return await connector.send_task(message=prompt, session_id=session_id)

if __name__ == "__main__":
    asyncio.run(cli())