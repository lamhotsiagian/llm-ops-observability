import pytest
from app.evaluation.deepeval_evaluator import DeepEvalEvaluator

SAMPLE_TEST_CASES = [
    {
        "id": "sample_1_concept",
        "query": "What is Retrieval-Augmented Generation (RAG) and how does PostgreSQL pgvector enable vector search?",
        "actual_output": "Retrieval-Augmented Generation (RAG) enhances LLMs by retrieving relevant documents from a database before generating answers. PostgreSQL pgvector enables fast vector similarity search using HNSW indexing and cosine distance calculations on high-dimensional embeddings.",
        "retrieval_context": [
            "Retrieval-Augmented Generation (RAG) enhances LLMs by retrieving relevant documents from a database before generating answers.",
            "PostgreSQL pgvector extension enables fast vector similarity search using HNSW indexing and cosine distance calculations on high-dimensional embeddings."
        ]
    },
    {
        "id": "sample_2_report",
        "query": "What were the key growth drivers in the Q3 2026 performance report?",
        "actual_output": "The Q3 2026 growth drivers were accelerated enterprise SaaS adoption, 45% expansion in multi-tenant cloud usage, and improved API throughput latency.",
        "retrieval_context": [
            "Q3 2026 performance report shows growth drivers were accelerated enterprise SaaS adoption, 45% expansion in multi-tenant cloud usage, and improved API throughput latency."
        ]
    },
    {
        "id": "sample_3_metrics",
        "query": "What is the latency target and faithfulness metric in the metrics sample?",
        "actual_output": "The target latency SLA is under 500ms for p95 requests, and the faithfulness metric target is >= 0.85 evaluated via DeepEval.",
        "retrieval_context": [
            "Target latency SLA is under 500ms for p95 requests, and faithfulness metric target is >= 0.85 evaluated via DeepEval."
        ]
    },
    {
        "id": "sample_4_architecture",
        "query": "List the core components of the system architecture tech stack.",
        "actual_output": "The tech stack comprises FastAPI, Next.js, PostgreSQL with pgvector, LangGraph for agent orchestration, Redis for queueing, OpenLLMetry for OpenTelemetry tracing, and DeepEval for evaluation.",
        "retrieval_context": [
            "Tech stack comprises FastAPI, Next.js, PostgreSQL with pgvector, LangGraph for agent orchestration, Redis for queueing, OpenLLMetry for OpenTelemetry tracing, and DeepEval for evaluation."
        ]
    },
    {
        "id": "sample_5_multitenancy",
        "query": "Explain multi-tenant isolation and role-based access control (RBAC) in enterprise AI architectures.",
        "actual_output": "Multi-tenant isolation enforces organization-level partition keys across database tables, preventing cross-tenant data leakage. RBAC defines granular privileges for Admin, Tenant Admin, Member, and Viewer roles.",
        "retrieval_context": [
            "Multi-tenant isolation enforces organization-level partition keys across database tables, preventing cross-tenant data leakage. RBAC defines granular privileges for Admin, Tenant Admin, Member, and Viewer roles."
        ]
    }
]


def test_deepeval_evaluation_suite():
    """Verify that all 5 sample RAG test cases pass DeepEval metrics (Faithfulness, Relevancy, Contextual Relevance)."""
    evaluator = DeepEvalEvaluator(threshold=0.60)

    for case in SAMPLE_TEST_CASES:
        result = evaluator.evaluate_response(
            query=case["query"],
            actual_output=case["actual_output"],
            retrieval_context=case["retrieval_context"]
        )

        assert result.faithfulness.score >= 0.6, f"[{case['id']}] Faithfulness score low: {result.faithfulness.score}"
        assert result.answer_relevancy.score >= 0.6, f"[{case['id']}] Relevancy score low: {result.answer_relevancy.score}"
        assert result.contextual_relevance.score >= 0.6, f"[{case['id']}] Contextual score low: {result.contextual_relevance.score}"
        assert result.overall_passed is True, f"[{case['id']}] DeepEval evaluation failed."


def test_deepeval_hallucination_detection():
    """Verify that DeepEval flags ungrounded hallucinations correctly."""
    evaluator = DeepEvalEvaluator(threshold=0.8)

    unsupported_output = "The company was founded on Mars in the year 1820 by space explorers."
    context = ["Company X was incorporated in Delaware in 2021 by software engineers."]

    result = evaluator.evaluate_response(
        query="Where and when was the company founded?",
        actual_output=unsupported_output,
        retrieval_context=context
    )

    assert result.faithfulness.score < 0.6, "Faithfulness score should fail for hallucinated claims."
    assert result.overall_passed is False, "Hallucinated output should fail overall DeepEval check."
