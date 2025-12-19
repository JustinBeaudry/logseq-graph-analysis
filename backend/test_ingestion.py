import os
import pytest
from ingestion import LogseqParser

GRAPH_PATH = "../tests/fixtures/simple_graph"

def test_graph_ingestion():
    parser = LogseqParser()
    graph = parser.parse_graph(GRAPH_PATH)

    assert graph.number_of_nodes() > 0
    assert graph.has_node("Page A")
    assert graph.has_node("Page B")

    # Check simple link: Page A -> [[Page B]]
    # Since Page A has no blocks with IDs in our fixture, it should be a Page->Page edge
    assert graph.has_edge("Page A", "Page B")

    # Check block link: Page C (block) -> [[Page A]]
    # Page C has a block 'uuid-block-1' that links to Page A
    assert graph.has_node("uuid-block-1")
    assert graph.has_edge("Page C", "uuid-block-1") # Containment
    assert graph.has_edge("uuid-block-1", "Page A") # Reference

if __name__ == "__main__":
    test_graph_ingestion()
