import os
import re
import networkx as nx
from pathlib import Path
from typing import Dict, List, Optional

class LogseqParser:
    def __init__(self):
        self.graph = nx.MultiDiGraph()
        self.id_map: Dict[str, str] = {}  # Map UUIDs to internal graph node IDs if needed, or just store directly

    def parse_graph(self, graph_path: str) -> nx.MultiDiGraph:
        """
        Traverses the graph directory and builds the networkx graph.
        """
        self.graph = nx.MultiDiGraph()
        pages_path = Path(graph_path) / "pages"
        journals_path = Path(graph_path) / "journals"

        if pages_path.exists():
            self._process_directory(pages_path)
        if journals_path.exists():
            self._process_directory(journals_path)

        return self.graph

    def _process_directory(self, directory: Path):
        for file_path in directory.glob("*.md"):
            self._parse_file(file_path)

    def _parse_file(self, file_path: Path):
        page_name = file_path.stem
        # Add page node
        self.graph.add_node(page_name, type="page", label=page_name)

        content = file_path.read_text(encoding="utf-8")

        # Simple link extraction [[Page Name]]
        # This is a basic regex and might need refinement for aliased links [[Page Name][Alias]]
        link_pattern = re.compile(r"\[\[(.*?)\]\]")

        # Block ID extraction id:: uuid
        # We process line by line to approximate block structure (simplified)

        lines = content.split('\n')
        current_block_id = None

        for line in lines:
            # Check for block properties (id::)
            block_id_match = re.search(r"id::\s*([a-zA-Z0-9\-]+)", line)
            if block_id_match:
                current_block_id = block_id_match.group(1)
                self.graph.add_node(current_block_id, type="block", page=page_name)
                # Add edge from page to block (containment)
                self.graph.add_edge(page_name, current_block_id, type="contains")

            # Check for links
            links = link_pattern.findall(line)
            for link in links:
                # Handle aliased links e.g. [[Target][Alias]] -> Target
                target = link.split('][')[0]

                # If we are in a block, the edge is Block -> Page
                if current_block_id:
                    self.graph.add_edge(current_block_id, target, type="reference")
                else:
                    # Page level link (or text without block ID yet) -> treat as Page -> Page for now
                    self.graph.add_edge(page_name, target, type="reference")

    def get_stats(self):
        return {
            "nodes": self.graph.number_of_nodes(),
            "edges": self.graph.number_of_edges()
        }
