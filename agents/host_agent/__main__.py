from a2a.types import AgentSkill, AgentCard, AgentCapabilities
import asyncclick as click
import uvicorn
import a2a.server.request_handlers import DefaultRequestHandler
from agents.host_agent.agent_executor import HostAgentExecutor
from a2a.server.tasks import InMemoryTaskStore
import asyncio

@click.command
@click.option('--host', default='localhost', help='Host for the agent server')
@click.option('--port', default=10001, help='Port for the agent server')
async def main(host:str, port:int):

    """ 
    Main function to create and run simple website builder agent
    """

    skill = AgentSkill(
        id="host_agent_skill",
        name="host_agent_skill",
        description="A simple orchestrator for orchestrating tasks with A2A agents and MCP tools",
        tags=["host", "orchestrator"],
        examples=[
            "Create a simple webpage with a header and foote using other agents/tools",
        ]
    )

    agent_card = AgentCard(
        name="host_agent",
        description="A simple orchestrator for orchestrating tasks",
        skills=[skill],
        url = f"http://{host}:{port}/",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=AgentCapabilities(streaming=True),
    )

    #Create agent executor
    agent_executor = HostAgentExecutor()
    await agent_executor.create()

    request_handler = DefaultRequestHandler(
        agent_executor = HostAgentExecutor(),
        task_score = InMemoryTaskStore()
    )

    server = A2AStarletteApplication(
        agent_card = agent_card,
        http_handler = request_handler
    )

    uvicorn.run(server.build(), host = host, port = port)

    if __name__ == "__main__":
        asyncio.run(main())
