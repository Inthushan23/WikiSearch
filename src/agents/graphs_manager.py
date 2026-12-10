from langgraph.checkpoint.memory import MemorySaver

from .graph_agent import build_graph


class GraphManager:
    """Manage the creation and storage of LangGraph instances."""

    def __init__(self):
        """Initialize the graph manager."""
        self.graphs: dict = {}
        self.memory = MemorySaver()

    @classmethod
    async def create(cls):
        """Create the manager and load the default model."""
        manager = cls()

        await manager.build_load_graph(model_name="qwen3.5:4b")

        return manager

    def _graph_exist(self, model_name: str):
        """Check whether a graph already exists for the given model."""

        if model_name in self.graphs.keys():
            return True

        return False

    async def build_load_graph(self, model_name: str):
        """Build and store a graph if it does not already exist."""

        if not self._graph_exist(model_name=model_name):
            graph = await build_graph(model=model_name)

            comp_graph = graph.compile(checkpointer=self.memory)

            self.graphs[model_name] = comp_graph

    def get_graph(self, model_name: str):
        """Retrieve the graph associated with the given model."""

        return self.graphs[model_name]
