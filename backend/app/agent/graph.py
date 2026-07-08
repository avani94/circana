"""Assembles the 5-node LangGraph agent:
Context Loader -> Intent Classifier -> Tool Caller -> Reasoning Engine -> Response Streamer.
"""
from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes.context_loader import load_context
from app.agent.nodes.intent_classifier import classify_intent
from app.agent.nodes.tool_caller import call_tool
from app.agent.nodes.reasoning_engine import reason
from app.agent.nodes.response_streamer import stream_response


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("context_loader", load_context)
    graph.add_node("intent_classifier", classify_intent)
    graph.add_node("tool_caller", call_tool)
    graph.add_node("reasoning_engine", reason)
    graph.add_node("response_streamer", stream_response)

    graph.set_entry_point("context_loader")
    graph.add_edge("context_loader", "intent_classifier")
    graph.add_edge("intent_classifier", "tool_caller")
    graph.add_edge("tool_caller", "reasoning_engine")
    graph.add_edge("reasoning_engine", "response_streamer")
    graph.add_edge("response_streamer", END)

    return graph.compile()


_compiled_graph = None


def get_agent():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph
