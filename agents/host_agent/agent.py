from utilities.common.file_loader import load_instructions_file
from collections.abc import AsynIterable
from utilities.mcp.mcp_connect import MCPConnector
from utilities.a2a.agent_discovery import AgentDiscovery
from utilities.a2a.agent_connect import AgentConnector
from a2a.types import AgentCard
from google.adk.agents import LlmAgent
from google.adk.tools.function_tool import FunctionTool
from google.adk import Runner
from googe.adk.artifacts import InMemoryArtifactService
from google.adk.sessions import InMemorySessionService
from google.adk.in_memory_memory_service import InMemoryMemoryService
from google.genai import types
from uuid import uuid4
from google.genai import types
from rich import print as rprint
from rich.syntax import Syntax

class HostAgent:
    """
    Orchestrator agent
    - Discover A2A agents via agent discovery
    - Discover the MCP servers via MCP connectors and load the MCP tools
    - Routes the user query by picking the correct agent/tool
    """
    
    def __init__(self):
        self.system_instruction = load_instructions_file("agents/host_agent_simple/instructions.txt")
        self.description = load_instructions_file("agents/host_agent_simple/description.txt")
        self.MCPConnector = MCPConnector()
        self.AgentDiscovery = AgentDiscovery()
        self._agent = None
        self._user_id = "host_simple_agent_user"
        self._runner = None

    async def create(self):
        self._agent = await self._build_agent()
        self._runner = Runner(
            app_name = self._agent_name,
            agent = self._agent,
            artifact_service = InMemoryArtifactService(),
            session_service = InMemorySessionService(),
            memory_service = InMemoryMemoryService()
        )

    async def _list_agents(self) -> list[dict]:
        """
        A2A tool: returns the list of dictionaries with agent card objects of registered child agents

        Returns:
            list[dict]: List of agent card object dictionaries
        """
        cards = await self.AgentDiscovery.list_agent_cards()
        
        return [card.model_dump(exclude_none = True) for card in cards]

    async def _delegate_task(agent_name: str, message: str) -> str:
        cards = await self.AgentDiscovery.list_agent_cards()

        matched_card = None
        for card in cards:
            if card.name.lower() == agent_name.lower():
                matched_card = card
            elif getattr(card, "id", "").lower() == agent_name.lower():
                matched_card = card

        if matched_card is None:
            return "agent not found"

        connector = AgentConnector(agent_card = matched_card)
        return await connector.send_task(message=message, session_id=str(uuid4()))


    async def _build_agent(self) -> LlmAgent:
        mcp_tools = await self.MCPConnector.get_tools()
        return LlmAgent(
            name="host_agent",
            model="gemini-2.0-flash",
            instruction=self.system_instruction,
            description=self.description,
            tools = [
                FunctionTool(self._delegate_task),
                FunctionTool(self._list_agents),
                *mcp_tools
            ]
        )
    
    async def invoke(self, query: str, session_id: str) -> AsynIterable[dict]:
        """
        Invoke the agent
        Return the stream of updates back to the caller as the agent processes the query

        {
            'is_task_complete': bool, #indicates if the task is complete
            updates: str, #updates on the task progress
            content: str, $Final result of the task is complete
        }
        """
        session = await self._runner.session_service.get_session(
            app_name = self._agent_name,
            session_id= session_id,
            user_id = self._user_id
        )

        if not session:
            session = await self._runner.session_service.create_session(
                app_name = self._agent_name,
                session_id= session_id,
                user_id = self._user_id
            )

        user_content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=query)]
        )

        async for event in self._runner.run_async(
            user_id = self._user_id,
            session_id= session_id,
            new_message = user_content
        ):
            print_json_response(event, "-------------NEW EVENT-------------")
            print(f"is_final_response: {event.is_final_response()}")

            if event.is_final_response():
                final_response = ""
                if event.content and event.content.parts and event.content.parts[-1].text:
                    final_response = event.content.parts[-1].text
            
                yield {
                    'is_task_complete': True,
                    'updates': "Task completed succesfully",
                    "content": final_response
                }
            else:
                yield {
                    'is_task_complete': False,
                    'updates': "Agent is processing your request"
                }

def print_json_response(response: Any, title: str) -> None:
    #Displays a formatted and color-highlighted view of the response
    print(f"\n--- {title} ---") #section title for clarity
    try: 
        if hasattr(response, "root"): #check if response is wrapped by sdk
            data = response.root.model_dump(mode = "json", exclude_none = True)
        else:
            data = response.model_dump(mode = "json", exclude_none = True)

        json_str = json.dumps(data, indent = 2, ensure_ascii=False) #convert dict to pretty Json strings
        syntax = Syntax(json_str, "json", theme = "monokai", line_numbers = False) #apply syntax highlighting
        rprint(syntax)
    except Exception as e:
        #print fallback text is something fails
        rprint(f"[red bold] Error printing JSON:[/red bold] {e}")
        rprint(repr(response))