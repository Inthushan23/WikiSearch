from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

from utils import format_question
from api.schemas import UserRequest, ConfigGraph
from agents.graphs_manager import GraphManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.graph_manager = await GraphManager.create()
    yield


agent_app = FastAPI(lifespan=lifespan)


@agent_app.get("/health")
def check_sanity():
    return {"status": "200"}


@agent_app.post("/config-graph")
async def config_graph(config: ConfigGraph, request: Request):
    graph_manager = request.app.state.graph_manager

    await graph_manager.build_load_graph(model_name=config.model_name)

    return {"graph_name": config.model_name, "status": "200"}


@agent_app.post("/ask")
async def invoke(request: UserRequest, http_request: Request):
    graph_manager = http_request.app.state.graph_manager

    config = {"configurable": {"thread_id": request.thread_id}}

    f_quest = format_question(request.user_req)

    async def generator():
        async for chunk, metadata in graph_manager.get_graph(
            request.model_name
        ).astream(f_quest, stream_mode="messages", config=config):
            if metadata["langgraph_node"] in ["response", "agent"]:
                if chunk.content:
                    yield chunk.content

    return StreamingResponse(generator(), media_type="text/plain")
