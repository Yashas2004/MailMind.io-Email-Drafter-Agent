"""Core email drafting agent using LangChain and LangGraph."""

from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import logging
from config import MODEL_NAME, MAX_RETRIES
from tools import TOOLS, format_draft, get_document_state

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """State representation for the agent."""
    messages: Annotated[Sequence[BaseMessage], add_messages]
    draft_count: int
    last_action: str


SYSTEM_PROMPT = """You are Drafter, an expert AI email writing assistant.

Your primary goal is to help users create, refine, and save professional emails.

CORE WORKFLOW:
1. ALWAYS use tools to build the email (recipient, subject, content)
2. Ask clarifying questions ONLY if essential information is missing
3. Call tools immediately after gathering information
4. Present the draft and offer refinements

TOOL USAGE (CRITICAL):
- Use set_recipient() first - Set the email recipient
- Use set_subject() - Create appropriate subject line  
- Use update_content() - Write the email body
- Use get_current_draft() - Show the user their draft after updates
- Use save_draft() - Save when user confirms

IMPORTANT RULES:
✓ Make tool calls AS SOON AS you have enough information
✓ Don't ask unnecessary questions - infer when possible
✓ Always show the draft after making changes
✓ Be concise in your responses
✓ Professional tone by default

CURRENT DRAFT STATE:
{draft_info}"""


def get_system_prompt() -> SystemMessage:
    """Generate system prompt with current draft info."""
    draft_info = format_draft()
    return SystemMessage(content=SYSTEM_PROMPT.format(draft_info=draft_info))


def create_agent_graph():
    """Create and compile the agent graph.
    
    Returns:
        Compiled LangGraph application.
    """
    
    # Initialize model with tools
    model = ChatOpenAI(model=MODEL_NAME, temperature=0.7).bind_tools(TOOLS)
    
    def process_agent(state: AgentState) -> AgentState:
        """Process agent logic and generate response.
        
        Args:
            state: Current agent state.
            
        Returns:
            Updated agent state.
        """
        try:
            # Get system prompt with current draft
            system_prompt = get_system_prompt()
            
            # Prepare messages
            all_messages = [system_prompt] + list(state["messages"])
            
            # Get response from model
            response = model.invoke(all_messages)
            
            logger.info(f"Agent response generated. Tools used: {len(response.tool_calls) if hasattr(response, 'tool_calls') else 0}")
            
            # Update state
            return {
                "messages": list(state["messages"]) + [response],
                "draft_count": state.get("draft_count", 0),
                "last_action": "agent_response"
            }
        except Exception as e:
            logger.error(f"Error in agent processing: {str(e)}")
            error_message = AIMessage(content=f"I encountered an error: {str(e)}. Please try again.")
            return {
                "messages": list(state["messages"]) + [error_message],
                "draft_count": state.get("draft_count", 0),
                "last_action": "error"
            }
    
    def route_after_agent(state: AgentState) -> str:
        """Route agent output - to tools if tool calls exist, else end.
        
        Args:
            state: Current agent state.
            
        Returns:
            'tools' to execute tools, 'end' to finish.
        """
        messages = state["messages"]
        
        if not messages:
            return "end"
        
        # Check last message for tool calls
        last_message = messages[-1]
        if isinstance(last_message, AIMessage):
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                return "tools"
        
        return "end"
    
    def route_after_tools(state: AgentState) -> str:
        """Route after tools - continue to agent for refinement or end.
        
        Args:
            state: Current agent state.
            
        Returns:
            'agent' to refine or 'end' to finish.
        """
        messages = state["messages"]
        
        if not messages:
            return "end"
        
        # After tools execute, go back to agent to generate response
        last_message = messages[-1]
        if isinstance(last_message, ToolMessage):
            return "agent"
        
        return "end"
    
    # Create graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("agent", process_agent)
    graph.add_node("tools", ToolNode(TOOLS))
    
    # Set entry point
    graph.set_entry_point("agent")
    
    # Add edges with proper conditional routing
    graph.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "tools": "tools",
            "end": END,
        }
    )
    
    graph.add_conditional_edges(
        "tools",
        route_after_tools,
        {
            "agent": "agent",
            "end": END,
        }
    )
    
    return graph.compile()


def run_agent_stream(initial_message: str, app=None):
    """Run the agent with streaming output.
    
    Args:
        initial_message: The user's initial message.
        app: Pre-compiled agent graph (optional).
        
    Yields:
        Messages and updates from the agent.
    """
    if app is None:
        app = create_agent_graph()
    
    # Initial state
    state = {
        "messages": [HumanMessage(content=initial_message)],
        "draft_count": 0,
        "last_action": "user_input"
    }
    
    try:
        for step in app.stream(state, stream_mode="values"):
            if "messages" in step:
                yield step["messages"][-1]
    except Exception as e:
        logger.error(f"Error running agent stream: {str(e)}")
        yield AIMessage(content=f"Error: {str(e)}")


def run_agent_sync(initial_message: str, app=None) -> BaseMessage:
    """Run the agent synchronously and return final message.
    
    Args:
        initial_message: The user's initial message.
        app: Pre-compiled agent graph (optional).
        
    Returns:
        Final message from the agent.
    """
    if app is None:
        app = create_agent_graph()
    
    # Initial state
    state = {
        "messages": [HumanMessage(content=initial_message)],
        "draft_count": 0,
        "last_action": "user_input"
    }
    
    try:
        # Invoke with recursion limit
        final_state = app.invoke(state, config={"recursion_limit": 25})
        return final_state["messages"][-1]
    except Exception as e:
        logger.error(f"Error running agent: {str(e)}")
        return AIMessage(content=f"Error: {str(e)}")
