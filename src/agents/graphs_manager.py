from langgraph.checkpoint.memory import MemorySaver

from .graph_agent import build_graph


class GraphManager:
    """Manage the creation and storage of LangGraph instances."""

    def __init__(self):
        """Initialize the graph manager and load the default model."""
        self.graphs: dict = {}
        self.memory = MemorySaver()

        self.build_load_graph(model_name="qwen3.5:4b")

    def _graph_exist(self, model_name: str):
        """Check whether a graph already exists for the given model.

        Args:
            model_name (str): Name of the model.

        Returns:
            bool: True if the graph exists, False otherwise.
        """
        if model_name in self.graphs.keys():
            return True
        return False

    def build_load_graph(self, model_name: str):
        """Build and store a graph if it does not already exist.

        Args:
            model_name (str): Name of the model to load.
        """
        if not self._graph_exist(model_name=model_name):
            graph = build_graph(model=model_name)
            comp_graph = graph.compile(checkpointer=self.memory)

            self.graphs[model_name] = comp_graph

    def get_graph(self, model_name: str):
        """Retrieve the graph associated with the given model.

        Args:
            model_name (str): Name of the model.

        Returns:
            CompiledStateGraph: The graph associated with the model.
        """
        return self.graphs[model_name]
