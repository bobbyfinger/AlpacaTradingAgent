import chromadb
from chromadb.config import Settings
import numpy as np
import os
import logging
from tradingagents.dataflows.config import get_api_key
from tradingagents.llm_providers.get_embedding import get_embedding, get_embedding_dimension

logger = logging.getLogger(__name__)


class FinancialSituationMemory:
    """
    Memory system for financial situations using Chroma DB with configurable embedding providers.
    
    Supports multiple embedding providers:
    - OpenAI (default): text-embedding-ada-002, text-embedding-3-small, text-embedding-3-large
    - Chutes.ai (optional): E5-large-v2 (50x cheaper), Nomic, BGE, E5-small
    
    The provider and model can be configured via:
    1. Environment variables: EMBEDDING_PROVIDER, EMBEDDING_MODEL
    2. Constructor parameters: provider, model
    3. Defaults: OpenAI text-embedding-ada-002
    """
    
    def __init__(self, name, provider=None, model=None):
        """
        Initialize FinancialSituationMemory with configurable embedding provider.
        
        Args:
            name: Collection name in Chroma DB
            provider: Embedding provider ("openai" or "chutes"), defaults to env or "openai"
            model: Embedding model name, defaults to provider default
        """
        # Store configuration
        self.provider = provider or os.getenv("EMBEDDING_PROVIDER", "openai")
        self.model = model or os.getenv("EMBEDDING_MODEL", None)
        
        # Initialize Chroma DB
        self.chroma_client = chromadb.Client(Settings(allow_reset=True))
        
        # Get embedding dimension for the selected provider/model
        try:
            self.embedding_dimension = get_embedding_dimension(self.provider, self.model)
        except ValueError as e:
            logger.warning(f"Invalid embedding config: {e}, falling back to OpenAI")
            self.provider = "openai"
            self.model = None
            self.embedding_dimension = get_embedding_dimension(self.provider, self.model)
        
        # Create or get collection with correct embedding dimension
        self.situation_collection = self.chroma_client.get_or_create_collection(
            name=name,
            metadata={"hnsw:space": "cosine"}  # Use cosine distance
        )
        
        logger.info(
            f"Initialized FinancialSituationMemory with {self.provider} "
            f"(model: {self.model or 'default'}, dimension: {self.embedding_dimension})"
        )

    def get_embedding(self, text):
        """
        Get embedding for text using configured provider.
        
        Automatically truncates text if needed for the embedding model's token limit.
        Different models have different token limits:
        - OpenAI: ~8192 tokens (~24000 characters)
        - Chutes E5-large: ~512 tokens (~1536 characters)
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats representing the embedding
        """
        # Estimate max characters based on provider/model
        # Conservative estimate: ~3 characters per token for safety
        if self.provider == "openai":
            max_chars = 24000  # ~8000 tokens for ada-002/3-small
        elif self.provider == "chutes":
            max_chars = 1500  # Conservative for most Chutes models
        else:
            max_chars = 24000  # Default to OpenAI limit
        
        # Truncate if necessary
        if len(text) > max_chars:
            half_chars = max_chars // 2
            original_length = len(text)
            text = text[:half_chars] + "\n...[TRUNCATED]...\n" + text[-half_chars:]
            logger.warning(
                f"[MEMORY] Text truncated from {original_length} to {len(text)} chars "
                f"for {self.provider} embedding"
            )
        
        # Use the new get_embedding factory function
        embedding = get_embedding(
            text,
            provider=self.provider,
            model=self.model
        )
        
        return embedding

    def add_situations(self, situations_and_advice):
        """Add financial situations and their corresponding advice. Parameter is a list of tuples (situation, rec)"""

        situations = []
        advice = []
        ids = []
        embeddings = []

        offset = self.situation_collection.count()

        for i, (situation, recommendation) in enumerate(situations_and_advice):
            situations.append(situation)
            advice.append(recommendation)
            ids.append(str(offset + i))
            embeddings.append(self.get_embedding(situation))

        self.situation_collection.add(
            documents=situations,
            metadatas=[{"recommendation": rec} for rec in advice],
            embeddings=embeddings,
            ids=ids,
        )

    def get_memories(self, current_situation, n_matches=1):
        """Find matching recommendations using OpenAI embeddings"""
        query_embedding = self.get_embedding(current_situation)

        results = self.situation_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_matches,
            include=["metadatas", "documents", "distances"],
        )

        matched_results = []
        for i in range(len(results["documents"][0])):
            matched_results.append(
                {
                    "matched_situation": results["documents"][0][i],
                    "recommendation": results["metadatas"][0][i]["recommendation"],
                    "similarity_score": 1 - results["distances"][0][i],
                }
            )

        return matched_results


if __name__ == "__main__":
    # Example usage
    matcher = FinancialSituationMemory()

    # Example data
    example_data = [
        (
            "High inflation rate with rising interest rates and declining consumer spending",
            "Consider defensive sectors like consumer staples and utilities. Review fixed-income portfolio duration.",
        ),
        (
            "Tech sector showing high volatility with increasing institutional selling pressure",
            "Reduce exposure to high-growth tech stocks. Look for value opportunities in established tech companies with strong cash flows.",
        ),
        (
            "Strong dollar affecting emerging markets with increasing forex volatility",
            "Hedge currency exposure in international positions. Consider reducing allocation to emerging market debt.",
        ),
        (
            "Market showing signs of sector rotation with rising yields",
            "Rebalance portfolio to maintain target allocations. Consider increasing exposure to sectors benefiting from higher rates.",
        ),
    ]

    # Add the example situations and recommendations
    matcher.add_situations(example_data)

    # Example query
    current_situation = """
    Market showing increased volatility in tech sector, with institutional investors 
    reducing positions and rising interest rates affecting growth stock valuations
    """

    try:
        recommendations = matcher.get_memories(current_situation, n_matches=2)

        for i, rec in enumerate(recommendations, 1):
            print(f"\nMatch {i}:")
            print(f"Similarity Score: {rec['similarity_score']:.2f}")
            print(f"Matched Situation: {rec['matched_situation']}")
            print(f"Recommendation: {rec['recommendation']}")

    except Exception as e:
        print(f"Error during recommendation: {str(e)}")
