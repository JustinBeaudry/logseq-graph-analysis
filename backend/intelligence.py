from abc import ABC, abstractmethod
from typing import List, Dict, Any
import random

# --- Abstract Base Classes ---

class BaseEmbedder(ABC):
    @abstractmethod
    def embed(self, text: str) -> List[float]:
        pass

class BaseLinkPredictor(ABC):
    @abstractmethod
    def predict_links(self, graph_context: Any, node_id: str) -> List[Dict[str, Any]]:
        """
        Returns a list of suggested links.
        Each suggestion should be a dict with:
        - 'target_id': str (UUID or Page Name)
        - 'score': float (confidence)
        - 'reason': str (explanation)
        """
        pass

class BaseLLM(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass

    @abstractmethod
    def extract_triplets(self, text: str) -> List[Dict[str, str]]:
        pass

# --- Mock Implementations ---

class MockEmbedder(BaseEmbedder):
    def embed(self, text: str) -> List[float]:
        # Return a random 384-dim vector (simulating MiniLM)
        return [random.random() for _ in range(384)]

class MockLinkPredictor(BaseLinkPredictor):
    def predict_links(self, graph_context: Any, node_id: str) -> List[Dict[str, Any]]:
        # Return dummy predictions
        return [
            {
                "target_id": "Page B",
                "score": 0.85,
                "reason": "Semantically similar content regarding 'Architecture'"
            },
            {
                "target_id": "Quantum Mechanics",
                "score": 0.72,
                "reason": "Structural pattern match detected"
            }
        ]

class MockLLM(BaseLLM):
    def generate(self, prompt: str) -> str:
        return "This is a mock response from the LLM based on the prompt."

    def extract_triplets(self, text: str) -> List[Dict[str, str]]:
        return [
            {"subject": "Logseq", "predicate": "is_a", "object": "PKM Tool"},
            {"subject": "Graph Analysis", "predicate": "enables", "object": "Insights"}
        ]
