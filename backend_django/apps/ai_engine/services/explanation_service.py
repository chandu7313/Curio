"""
Curio AI Engine — Explanation Orchestration Service

Coordinates streaming execution, pre-stream provider failover,
and Server-Sent Event (SSE) dispatching.

Critical Failover Rule:
  If the primary provider fails before any delta has been sent (delta_count == 0),
  Curio seamlessly attempts failover to the secondary configured provider.
  Once streaming starts (delta_count > 0), failover is strictly forbidden to avoid
  concatenating two disjointed partial responses.
"""
import logging
import uuid
from typing import Any, AsyncGenerator, Dict

from apps.ai_engine.services.provider_factory import ai_provider_factory
from apps.ai_engine.services.streaming_service import streaming_service
from apps.ai_engine.services.error_handler import normalize_ai_error

logger = logging.getLogger('apps.ai_engine.explanation_service')

class ExplanationService:
    """
    Coordinates asynchronous streaming explanations and follow-up Q&A sessions.
    """

    async def stream_explanation(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """
        Asynchronous generator yielding SSE events for explanation generation.
        """
        request_id = f"req_{uuid.uuid4()}"
        requested_provider_name = options.get('provider')
        primary_provider = ai_provider_factory.get_provider(requested_provider_name)
        active_provider = primary_provider

        delta_count = 0
        accumulated_chars = 0
        active_model = options.get('model') or active_provider.model

        logger.info("Starting explanation stream [%s] using provider: %s", request_id, active_provider.name)

        try:
            # 1. Emit start event
            yield streaming_service.start_event(
                request_id=request_id,
                provider=active_provider.name,
                model=active_model,
            )

            # 2. Stream incremental text deltas
            async for delta in active_provider.stream_explanation(options):
                if delta:
                    delta_count += 1
                    accumulated_chars += len(delta)
                    yield streaming_service.delta_event(delta)

            # 3. Emit done event
            yield streaming_service.done_event(
                request_id=request_id,
                provider=active_provider.name,
                model=active_model,
                usage=active_provider.last_usage,
            )

            logger.info(
                "Completed explanation stream [%s]. Total deltas: %d, chars: %d",
                request_id,
                delta_count,
                accumulated_chars,
            )

        except Exception as exc:
            logger.warning("Primary provider [%s] failed for [%s]: %s", active_provider.name, request_id, exc)

            # Pre-stream failover attempt: ONLY allowed if 0 deltas were emitted
            if delta_count == 0:
                fallback_provider = ai_provider_factory.get_fallback_provider(active_provider.name)
                if fallback_provider and fallback_provider.is_available():
                    logger.info(
                        "Attempting pre-stream failover to secondary provider [%s] for [%s]",
                        fallback_provider.name,
                        request_id,
                    )
                    try:
                        active_provider = fallback_provider
                        active_model = options.get('model') or active_provider.model

                        # Re-emit start event for the fallback provider
                        yield streaming_service.start_event(
                            request_id=request_id,
                            provider=active_provider.name,
                            model=active_model,
                        )

                        async for delta in active_provider.stream_explanation(options):
                            if delta:
                                delta_count += 1
                                accumulated_chars += len(delta)
                                yield streaming_service.delta_event(delta)

                        yield streaming_service.done_event(
                            request_id=request_id,
                            provider=active_provider.name,
                            model=active_model,
                            usage=active_provider.last_usage,
                        )
                        return
                    except Exception as fallback_exc:
                        logger.error(
                            "Fallback provider [%s] also failed for [%s]: %s",
                            fallback_provider.name,
                            request_id,
                            fallback_exc,
                        )
                        exc = fallback_exc

            # Error occurred mid-stream or failover was not possible
            norm = normalize_ai_error(exc, provider_name=active_provider.name)
            yield streaming_service.error_event(
                code=norm["code"],
                message=norm["message"],
                retryable=norm["retryable"],
            )

    async def stream_follow_up(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """
        Asynchronous generator yielding SSE events for follow-up conversational dialogue.
        """
        request_id = f"req_fu_{uuid.uuid4()}"
        requested_provider_name = options.get('provider')
        primary_provider = ai_provider_factory.get_provider(requested_provider_name)
        active_provider = primary_provider

        delta_count = 0
        accumulated_chars = 0
        active_model = options.get('model') or active_provider.model

        logger.info("Starting follow-up stream [%s] using provider: %s", request_id, active_provider.name)

        try:
            yield streaming_service.start_event(
                request_id=request_id,
                provider=active_provider.name,
                model=active_model,
            )

            async for delta in active_provider.stream_follow_up(options):
                if delta:
                    delta_count += 1
                    accumulated_chars += len(delta)
                    yield streaming_service.delta_event(delta)

            yield streaming_service.done_event(
                request_id=request_id,
                provider=active_provider.name,
                model=active_model,
                usage=active_provider.last_usage,
            )

            logger.info("Completed follow-up stream [%s]. Total deltas: %d", request_id, delta_count)

        except Exception as exc:
            logger.warning("Primary provider [%s] failed for follow-up [%s]: %s", active_provider.name, request_id, exc)

            if delta_count == 0:
                fallback_provider = ai_provider_factory.get_fallback_provider(active_provider.name)
                if fallback_provider and fallback_provider.is_available():
                    logger.info(
                        "Attempting pre-stream failover to secondary provider [%s] for follow-up [%s]",
                        fallback_provider.name,
                        request_id,
                    )
                    try:
                        active_provider = fallback_provider
                        active_model = options.get('model') or active_provider.model

                        yield streaming_service.start_event(
                            request_id=request_id,
                            provider=active_provider.name,
                            model=active_model,
                        )

                        async for delta in active_provider.stream_follow_up(options):
                            if delta:
                                delta_count += 1
                                accumulated_chars += len(delta)
                                yield streaming_service.delta_event(delta)

                        yield streaming_service.done_event(
                            request_id=request_id,
                            provider=active_provider.name,
                            model=active_model,
                            usage=active_provider.last_usage,
                        )
                        return
                    except Exception as fallback_exc:
                        logger.error("Fallback provider [%s] also failed for follow-up: %s", fallback_provider.name, fallback_exc)
                        exc = fallback_exc

            norm = normalize_ai_error(exc, provider_name=active_provider.name)
            yield streaming_service.error_event(
                code=norm["code"],
                message=norm["message"],
                retryable=norm["retryable"],
            )

explanation_service = ExplanationService()

