import json
import time

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.models.schemas import (
    QueryRequest,
    QueryResponse,
    SourceDocument,
    HealthResponse,
    CacheStatsResponse,
    EvalRequest,
    EvalResponse,
)
from app.core.retriever import get_retriever
from app.core.generator import generate_answer, generate_answer_stream, _select_prompt_type
from app.core.context_manager import get_context_manager
from app.core.intent_detector import get_intent_detector
from app.cache.cache_manager import get_cache_manager
from app.evaluation.ragas_eval import run_evaluation
from app.utils.logger import setup_logging, log_query, log_retrieval

setup_logging()

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse()


@router.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    start = time.time()
    cache = get_cache_manager()
    context_used = False

    # ── 上下文管理 ──
    context_text = ""
    if req.session_id:
        cm = get_context_manager()
        context_text = cm.get_context(req.session_id)

    # 构建完整查询（上下文 + 当前问题）
    full_query = req.question
    if context_text:
        full_query = f"【对话历史】\n{context_text}\n用户：{req.question}\n\n【当前问题】\n请根据以上对话历史，回答用户的最新问题。"
        context_used = True

    # ── 意图判断 ──
    if req.check_intent:
        detector = get_intent_detector()
        intent = detector.is_question(req.question, context_text)
        if not intent.get("need_reply", True):
            return QueryResponse(
                answer="",
                sources=[],
                cached=False,
                latency_ms=int((time.time() - start) * 1000),
                need_reply=False,
                intent_reason=intent.get("reason", ""),
                context_used=context_used,
            )

    # L3: 答案缓存（用原始 question 做 key，避免上下文变化导致缓存失效）
    if req.use_cache:
        cached_answer = cache.get_answer(req.question)
        if cached_answer is not None:
            return QueryResponse(
                answer=cached_answer["answer"],
                sources=[SourceDocument(**s) for s in cached_answer.get("sources", [])],
                cached=True,
                latency_ms=int((time.time() - start) * 1000),
                need_reply=True if req.check_intent else None,
                context_used=context_used,
            )

    retriever = get_retriever()

    # L2: 检索缓存（用原始 question 检索）
    retrieval_start = time.time()
    if req.use_cache:
        cached_results = cache.get_retrieval(req.question)
        if cached_results is not None:
            results = cached_results
        else:
            results = await retriever.retrieve_async(req.question, req.top_k)
            cache.set_retrieval(req.question, results)
    else:
        results = await retriever.retrieve_async(req.question, req.top_k)
    retrieval_ms = int((time.time() - retrieval_start) * 1000)

    log_retrieval(
        query=req.question,
        results_count=len(results),
        sources=[r.source for r in results],
        latency_ms=retrieval_ms,
    )

    # 生成回答（用 full_query，含上下文）
    answer = generate_answer(full_query, results)

    sources = []
    if req.include_sources:
        sources = [
            SourceDocument(
                chunk_id=r.chunk_id,
                title=r.title,
                category_path=r.category_path,
                content=r.content,
                score=r.score,
                source=r.source,
                images=r.images,
            )
            for r in results
        ]

    # 写入答案缓存
    if req.use_cache:
        cache.set_answer(req.question, {
            "answer": answer,
            "sources": [s.model_dump() for s in sources],
        })

    # ── 存储对话历史 ──
    if req.session_id:
        cm = get_context_manager()
        cm.add_message(req.session_id, "user", req.question)
        cm.add_message(req.session_id, "assistant", answer)

    latency = int((time.time() - start) * 1000)
    log_query(
        query=req.question,
        latency_ms=latency,
        cached=False,
        results_count=len(results),
        prompt_type=_select_prompt_type(req.question),
    )

    return QueryResponse(
        answer=answer,
        sources=sources,
        cached=False,
        latency_ms=latency,
        need_reply=True if req.check_intent else None,
        context_used=context_used,
    )


@router.post("/query/stream")
async def query_stream(req: QueryRequest):
    start = time.time()
    cache = get_cache_manager()

    # 上下文管理
    context_text = ""
    if req.session_id:
        cm = get_context_manager()
        context_text = cm.get_context(req.session_id)

    full_query = req.question
    if context_text:
        full_query = f"【对话历史】\n{context_text}\n用户：{req.question}\n\n【当前问题】\n请根据以上对话历史，回答用户的最新问题。"

    # 意图判断
    if req.check_intent:
        detector = get_intent_detector()
        intent = detector.is_question(req.question, context_text)
        if not intent.get("need_reply", True):
            async def empty_stream():
                yield f"event: done\ndata: {json.dumps({'answer': '', 'latency_ms': 0, 'cached': False, 'need_reply': False, 'intent_reason': intent.get('reason', '')}, ensure_ascii=False)}\n\n"
            return StreamingResponse(empty_stream(), media_type="text/event-stream")

    # L3: 答案缓存
    if req.use_cache:
        cached_answer = cache.get_answer(req.question)
        if cached_answer is not None:
            async def cached_stream():
                answer = cached_answer["answer"]
                yield f"event: token\ndata: {json.dumps({'text': answer}, ensure_ascii=False)}\n\n"
                sources_data = cached_answer.get("sources", [])
                yield f"event: sources\ndata: {json.dumps(sources_data, ensure_ascii=False)}\n\n"
                latency = int((time.time() - start) * 1000)
                yield f"event: done\ndata: {json.dumps({'latency_ms': latency, 'cached': True}, ensure_ascii=False)}\n\n"
            return StreamingResponse(cached_stream(), media_type="text/event-stream")

    retriever = get_retriever()

    # L2: 检索缓存
    retrieval_start = time.time()
    if req.use_cache:
        cached_results = cache.get_retrieval(req.question)
        if cached_results is not None:
            results = cached_results
        else:
            results = await retriever.retrieve_async(req.question, req.top_k)
            cache.set_retrieval(req.question, results)
    else:
        results = await retriever.retrieve_async(req.question, req.top_k)
    retrieval_ms = int((time.time() - retrieval_start) * 1000)

    log_retrieval(
        query=req.question,
        results_count=len(results),
        sources=[r.source for r in results],
        latency_ms=retrieval_ms,
    )

    sources = []
    if req.include_sources:
        sources = [
            SourceDocument(
                chunk_id=r.chunk_id,
                title=r.title,
                category_path=r.category_path,
                content=r.content,
                score=r.score,
                source=r.source,
                images=r.images,
            )
            for r in results
        ]

    async def event_stream():
        answer_text = ""
        async for chunk in generate_answer_stream(full_query, results):
            answer_text += chunk
            yield f"event: token\ndata: {json.dumps({'text': chunk}, ensure_ascii=False)}\n\n"

        # 写入答案缓存
        if req.use_cache:
            cache.set_answer(req.question, {
                "answer": answer_text,
                "sources": [s.model_dump() for s in sources],
            })

        # 存储对话历史
        if req.session_id:
            cm = get_context_manager()
            cm.add_message(req.session_id, "user", req.question)
            cm.add_message(req.session_id, "assistant", answer_text)

        sources_data = [s.model_dump() for s in sources]
        yield f"event: sources\ndata: {json.dumps(sources_data, ensure_ascii=False)}\n\n"

        latency = int((time.time() - start) * 1000)
        log_query(
            query=req.question,
            latency_ms=latency,
            cached=False,
            results_count=len(results),
            prompt_type=_select_prompt_type(req.question),
        )
        yield f"event: done\ndata: {json.dumps({'latency_ms': latency, 'cached': False}, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/cache/stats", response_model=CacheStatsResponse)
async def cache_stats():
    cache = get_cache_manager()
    stats = cache.stats()
    return CacheStatsResponse(
        embedding_cache_size=stats["embedding_cache_size"],
        retrieval_cache_size=stats["retrieval_cache_size"],
        answer_cache_size=stats["answer_cache_size"],
        embedding_cache_maxsize=stats["embedding_cache_maxsize"],
        retrieval_cache_maxsize=stats["retrieval_cache_maxsize"],
        answer_cache_maxsize=stats["answer_cache_maxsize"],
    )


@router.post("/evaluate", response_model=EvalResponse)
async def evaluate_rag(req: EvalRequest):
    result = run_evaluation(req.questions, req.ground_truths)
    return EvalResponse(
        metrics=result["metrics"],
        details=result["details"],
    )
