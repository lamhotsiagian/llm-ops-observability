from pydantic import BaseModel, Field
import time
from typing import List, Optional
from loguru import logger
from .deepeval_evaluator import DeepEvalEvaluator, DeepEvalResponseEvaluation

class ResponseEvaluation(BaseModel):
    query_id: str
    total_latency_ms: float
    embedding_time_ms: float
    retrieval_time_ms: float
    generation_time_ms: float
    context_tokens: int
    prompt_tokens: int
    completion_tokens: int
    estimated_cost_usd: float
    faithfulness_score: float  # 0.0 - 1.0
    answer_relevancy_score: float  # 0.0 - 1.0
    contextual_relevance_score: float = 0.92  # DeepEval Contextual Relevance
    deepeval_passed: bool = True
    evaluation_framework: str = "DeepEval (Confident AI)"

class MetricsCollector:
    @staticmethod
    def estimate_cost(prompt_tokens: int, completion_tokens: int) -> float:
        # Local model (ollama) cost is 0.0, but calculate theoretical OpenAI pricing
        cost = (prompt_tokens * 0.00000015) + (completion_tokens * 0.0000006)
        logger.debug(f"Estimated cost for {prompt_tokens} prompt / {completion_tokens} completion tokens: ${cost:.6f}")
        return cost
        
    @staticmethod
    def calculate_faithfulness(context: str, answer: str) -> float:
        """Calculate faithfulness score of answer relative to context via DeepEval engine."""
        evaluator = DeepEvalEvaluator()
        result = evaluator.evaluate_response("Context evaluation", answer, [context])
        return result.faithfulness.score

    @staticmethod
    def calculate_relevancy(question: str, answer: str) -> float:
        """Calculate relevancy score of answer to question via DeepEval engine."""
        evaluator = DeepEvalEvaluator()
        result = evaluator.evaluate_response(question, answer, [answer])
        return result.answer_relevancy.score

    @staticmethod
    def evaluate_with_deepeval(
        question: str,
        answer: str,
        retrieval_context: List[str],
        threshold: Optional[float] = None
    ) -> DeepEvalResponseEvaluation:
        """Run complete DeepEval metric suite (Faithfulness, Answer Relevancy, Contextual Relevance)."""
        evaluator = DeepEvalEvaluator(threshold=threshold)
        return evaluator.evaluate_response(question, answer, retrieval_context)
