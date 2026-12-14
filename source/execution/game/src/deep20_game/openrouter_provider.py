from __future__ import annotations

import copy
import threading
import time
from decimal import Decimal
from typing import Any, Self

import httpx
from deep20_backends.budget import HttpSpendingGuard, backend_error_cause
from deep20_oracle.diagnostics import provider_failure_code as _provider_failure_code
from deep20_oracle.models import (
    ProviderOutputCapture,
    ProviderTrace,
    ProviderUsage,
    RecoveryMetrics,
    RecoveryReason,
)
from deep20_oracle.openrouter_retry import (
    ProviderDeadlineExceeded,
    embedded_status_code,
    hard_deadline,
    is_malformed_response_error,
    is_transport_error,
    no_sdk_retry_config,
    parse_retry_after_ms,
    recovery_reason,
    retry_delay_ms,
)
from deep20_oracle.provider_output import capture_provider_output, raw_provider_output
from deep20_oracle.recovery import (
    RecoveryAttemptLimitExceeded,
    combine_usage,
    current_recovery_budget,
    logical_recovery_budget,
    recovery_reason_counts,
)
from deep20_oracle.util import timestamp
from openrouter import OpenRouter

from .config import (
    CacheControl,
    ModelConfig,
    ReasoningControl,
    StructuredOutputMode,
)
from .errors import GameProviderError
from .models import GameProviderExchange, GameProviderRequest

_NO_RESULT_RETRY_DELAY_MS = 1_000


class _RecordingClient:
    """Capture credential-free response details omitted by generated SDK models."""

    def __init__(self, timeout_seconds: int, guard: HttpSpendingGuard | None = None):
        self._client = httpx.Client(timeout=timeout_seconds)
        if guard is not None:
            self._client.event_hooks = {"request": [guard.before], "response": [guard.after]}
        self.last_json: dict[str, Any] | None = None
        self.last_status_code: int | None = None
        self.last_response_cache_status: str | None = None
        self.request_attempts = 0
        self.last_retry_after_ms: int | None = None
        self.retry_after_ms: int | None = None

    def build_request(self, *args: Any, **kwargs: Any) -> httpx.Request:
        return self._client.build_request(*args, **kwargs)

    def send(self, *args: Any, **kwargs: Any) -> httpx.Response:
        budget = current_recovery_budget()
        if budget is not None:
            budget.reserve_request_attempt()
        self.request_attempts += 1
        self.last_json = None
        self.last_status_code = None
        self.last_response_cache_status = None
        self.last_retry_after_ms = None
        response = self._client.send(*args, **kwargs)
        self.last_status_code = response.status_code
        self.last_response_cache_status = response.headers.get("x-openrouter-cache-status")
        retry_after_ms = parse_retry_after_ms(response.headers)
        if retry_after_ms is not None:
            self.last_retry_after_ms = retry_after_ms
            self.retry_after_ms = retry_after_ms
        try:
            parsed = response.json()
            self.last_json = parsed if isinstance(parsed, dict) else None
        except ValueError, RuntimeError:
            self.last_json = None
        return response

    def close(self) -> None:
        self._client.close()


class OpenRouterGameProvider:
    """Exact-route JSON-output adapter with prompt caching and no web tools."""

    def __init__(self, api_key: str, config: ModelConfig, *, title: str,
                 http_guard: HttpSpendingGuard | None = None):
        if config.gateway != "openrouter":
            raise ValueError("OpenRouter provider requires an openrouter gateway")
        if not api_key:
            raise ValueError("OpenRouter API key is required")
        self.config = config
        self.http_client = _RecordingClient(config.timeout_seconds, http_guard)
        self.client = OpenRouter(
            api_key=api_key,
            x_open_router_title=title,
            timeout_ms=config.timeout_seconds * 1_000,
            client=self.http_client,
        )
        self._lock = threading.Lock()

    def close(self) -> None:
        self.http_client.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def complete(self, request: GameProviderRequest) -> GameProviderExchange:
        budget = current_recovery_budget()
        if budget is None:
            with logical_recovery_budget(
                self.config.recovery,
                self.config.timeout_seconds,
            ):
                return self.complete(request)
        provider_request = self._request_payload(request)
        requested_at = timestamp()
        started = time.monotonic()
        raw_response: dict[str, Any] | None = None
        prior_usage = ProviderUsage()
        discarded_error_outputs: list[ProviderOutputCapture] = []
        retry_reasons: list[RecoveryReason] = []
        no_result_retries = 0
        recovery_started: float | None = None
        recovery_exhausted = False
        with self._lock:
            self.http_client.last_json = None
            self.http_client.last_status_code = None
            self.http_client.last_response_cache_status = None
            self.http_client.request_attempts = 0
            self.http_client.last_retry_after_ms = None
            self.http_client.retry_after_ms = None
            try:
                with hard_deadline(
                    budget.remaining_seconds
                ):
                    while True:
                        try:
                            response = self.client.chat.send(
                                **provider_request,
                                retries=no_sdk_retry_config(),
                            )
                        except Exception as error:
                            if blocked := backend_error_cause(error):
                                raise blocked from None
                            raw_response = self.http_client.last_json
                            if _provider_failure_code(
                                raw_response, self.http_client.last_status_code
                            ) == "provider_content_policy_blocked":
                                # An HTTP-200 error envelope can resemble a malformed reply.
                                raise
                            transport_error = is_transport_error(error)
                            malformed_response = is_malformed_response_error(error)
                            status_code = embedded_status_code(
                                raw_response,
                                self.http_client.last_status_code,
                            )
                            reason = recovery_reason(
                                status_code=status_code,
                                connection_error=transport_error,
                                malformed_response=malformed_response,
                            )
                            if reason is None:
                                raise
                            retry_reasons.append(reason)
                            recovery_started = recovery_started or time.monotonic()
                            delay_ms = retry_delay_ms(
                                status_code=status_code,
                                connection_error=transport_error,
                                malformed_response=malformed_response,
                                request_attempts=self.http_client.request_attempts,
                                logical_request_attempts=max(
                                    budget.request_attempts,
                                    self.http_client.request_attempts,
                                ),
                                retry_after_ms=self.http_client.last_retry_after_ms,
                                elapsed_ms=int(
                                    (time.monotonic() - recovery_started) * 1_000
                                ),
                                max_elapsed_seconds=(
                                    self.config.recovery.max_elapsed_seconds
                                ),
                                max_request_attempts=(
                                    self.config.recovery.max_request_attempts
                                ),
                                rate_limit_max_elapsed_seconds=(
                                    self.config.recovery.rate_limit_max_elapsed_seconds
                                ),
                                rate_limit_max_request_attempts=(
                                    self.config.recovery.rate_limit_max_request_attempts
                                ),
                                jitter_ms=self.config.recovery.retry_jitter_ms,
                            )
                            if delay_ms is None:
                                recovery_exhausted = True
                                raise
                            if reason is RecoveryReason.HTTP_429:
                                budget.extend_for_rate_limit()
                            captured = capture_provider_output(
                                raw_response,
                                attempt_number=self.http_client.request_attempts,
                            )
                            if captured is not None:
                                discarded_error_outputs.append(captured)
                            prior_usage = combine_usage(
                                prior_usage,
                                self._usage(raw_response),
                            )
                            time.sleep(delay_ms / 1_000)
                            continue
                        raw_response = self.http_client.last_json
                        if raw_response is None:
                            raw_response = response.model_dump(mode="json")
                        reason = self._no_result_reason(response, raw_response)
                        if reason is None:
                            break
                        retry_reasons.append(reason)
                        recovery_started = recovery_started or time.monotonic()
                        if reason is RecoveryReason.OUTPUT_LIMIT_EXCEEDED:
                            # Resending an identical request after the model burned its
                            # whole output budget is model behavior, not a transient
                            # provider fault; fail fast instead of retrying.
                            recovery_exhausted = True
                            break
                        if not self._can_retry_no_result_response(
                            recovery_started,
                            no_result_retries,
                        ):
                            recovery_exhausted = True
                            break
                        captured = capture_provider_output(
                            raw_response,
                            attempt_number=self.http_client.request_attempts,
                        )
                        if captured is not None:
                            discarded_error_outputs.append(captured)
                        prior_usage = combine_usage(
                            prior_usage,
                            self._usage(raw_response),
                        )
                        no_result_retries += 1
                        time.sleep(_NO_RESULT_RETRY_DELAY_MS / 1_000)
            except Exception as error:
                if blocked := backend_error_cause(error):
                    raise GameProviderError(str(blocked), code=blocked.code) from None
                raw_response = self.http_client.last_json
                if isinstance(error, ProviderDeadlineExceeded):
                    retry_reasons.append(RecoveryReason.HARD_DEADLINE_EXCEEDED)
                    recovery_exhausted = True
                elif isinstance(error, RecoveryAttemptLimitExceeded):
                    recovery_exhausted = True
                trace = self._trace(
                    provider_request,
                    raw_response,
                    requested_at,
                    timestamp(),
                    int((time.monotonic() - started) * 1_000),
                    prior_usage=prior_usage,
                    retry_reasons=tuple(retry_reasons),
                    recovery_started=recovery_started,
                    recovery_exhausted=recovery_exhausted,
                    discarded_error_outputs=tuple(discarded_error_outputs),
                )
                raise GameProviderError(
                    "OpenRouter request failed",
                    code=(
                        "provider_hard_deadline_exceeded"
                        if isinstance(error, ProviderDeadlineExceeded)
                        else (
                            "provider_recovery_attempts_exhausted"
                            if isinstance(error, RecoveryAttemptLimitExceeded)
                            else _provider_failure_code(
                                raw_response,
                                self.http_client.last_status_code,
                            )
                        )
                    ),
                    details={
                        "exception_type": type(error).__name__,
                        "provider_trace": trace.model_dump(mode="json"),
                    },
                ) from error

        completed_at = timestamp()
        latency_ms = int((time.monotonic() - started) * 1_000)
        if raw_response is None:
            raw_response = response.model_dump(mode="json")
        trace = self._trace(
            provider_request,
            raw_response,
            requested_at,
            completed_at,
            latency_ms,
            prior_usage=prior_usage,
            retry_reasons=tuple(retry_reasons),
            recovery_started=recovery_started,
            recovery_exhausted=recovery_exhausted,
            discarded_error_outputs=tuple(discarded_error_outputs),
        )
        if not response.choices or str(response.choices[0].finish_reason) != "stop":
            finish_reason = trace.finish_reason
            raise GameProviderError(
                "OpenRouter did not return a completed choice",
                code=(
                    "provider_output_limit_exceeded"
                    if finish_reason == "length"
                    else "provider_incomplete_response"
                ),
                details={"provider_trace": trace.model_dump(mode="json")},
            )
        raw_output = raw_provider_output(raw_response)
        if not raw_output:
            raise GameProviderError(
                "OpenRouter returned no textual structured output",
                code="provider_empty_response",
                details={"provider_trace": trace.model_dump(mode="json")},
            )
        return GameProviderExchange(raw_output=raw_output, trace=trace)

    def _request_payload(self, request: GameProviderRequest) -> dict[str, Any]:
        response_format: dict[str, Any]
        if (
            self.config.structured_output_mode
            is StructuredOutputMode.STRICT_JSON_SCHEMA
        ):
            schema = copy.deepcopy(request.output_schema)
            self._make_schema_strict(schema)
            response_format = {
                "type": "json_schema",
                "json_schema": {
                    "name": request.schema_name,
                    "strict": True,
                    "schema": schema,
                },
            }
        else:
            response_format = {"type": "json_object"}
        payload: dict[str, Any] = {
            "model": self.config.model,
            "messages": list(request.messages),
            "max_tokens": self.config.max_output_tokens,
            "response_format": response_format,
            "provider": {
                "only": [self.config.provider],
                "allow_fallbacks": self.config.allow_fallbacks,
                "require_parameters": True,
            },
            "session_id": request.session_id,
            "prompt_cache_key": request.prompt_cache_key,
            "x_open_router_metadata": "enabled",
            "stream": False,
        }
        if self.config.reasoning_effort.casefold() != "none":
            if self.config.reasoning_control is ReasoningControl.GENERIC:
                payload["reasoning"] = {
                    "effort": self.config.reasoning_effort,
                }
            else:
                payload["reasoning_effort"] = self.config.reasoning_effort
        if request.seed is not None:
            payload["seed"] = request.seed
        if self.config.prompt_cache.control is CacheControl.EPHEMERAL_5M:
            payload["cache_control"] = {"type": "ephemeral", "ttl": "5m"}
        elif self.config.prompt_cache.control is CacheControl.EPHEMERAL_1H:
            payload["cache_control"] = {"type": "ephemeral", "ttl": "1h"}
        return payload

    def _trace(
        self,
        provider_request: dict[str, Any],
        raw_response: dict[str, Any] | None,
        requested_at: str,
        completed_at: str,
        latency_ms: int,
        *,
        prior_usage: ProviderUsage | None = None,
        retry_reasons: tuple[RecoveryReason, ...] = (),
        recovery_started: float | None = None,
        recovery_exhausted: bool = False,
        discarded_error_outputs: tuple[ProviderOutputCapture, ...] = (),
    ) -> ProviderTrace:
        metadata = (raw_response or {}).get("openrouter_metadata") or {}
        attempts = metadata.get("attempts") or []
        choices = (raw_response or {}).get("choices") or []
        finish_reason = choices[0].get("finish_reason") if choices else None
        resolved_provider = (raw_response or {}).get("provider")
        if resolved_provider is None and attempts:
            last_attempt = attempts[-1]
            resolved_provider = last_attempt.get("provider_name") or last_attempt.get("provider")
        request_attempts = max(
            int(getattr(self.http_client, "request_attempts", 1)),
            1,
        )
        return ProviderTrace(
            requested_at=requested_at,
            completed_at=completed_at,
            latency_ms=latency_ms,
            http_status_code=getattr(self.http_client, "last_status_code", None),
            response_id=(raw_response or {}).get("id"),
            response_cache_status=getattr(
                self.http_client,
                "last_response_cache_status",
                None,
            ),
            finish_reason=(finish_reason if isinstance(finish_reason, str) else None),
            request_attempts=request_attempts,
            retry_after_ms=getattr(self.http_client, "retry_after_ms", None),
            recovery=RecoveryMetrics(
                request_attempts=request_attempts,
                retried_calls=int(request_attempts > 1),
                recovered_calls=int(bool(retry_reasons) and not recovery_exhausted),
                exhausted_retries=int(recovery_exhausted),
                reasons=recovery_reason_counts(retry_reasons),
                retry_usage=prior_usage or ProviderUsage(),
                retry_latency_ms=(
                    int((time.monotonic() - recovery_started) * 1_000)
                    if recovery_started is not None
                    else 0
                ),
            ),
            requested_model=self.config.model,
            resolved_model=(raw_response or {}).get("model"),
            requested_provider=self.config.provider,
            resolved_provider=resolved_provider,
            fallback_occurred=(False if not self.config.allow_fallbacks else len(attempts) > 1),
            request=provider_request,
            response=raw_response,
            raw_output=raw_provider_output(raw_response),
            discarded_error_outputs=discarded_error_outputs,
            annotations=(),
            usage=combine_usage(
                prior_usage or ProviderUsage(),
                self._usage(raw_response),
            ),
        )

    def _can_retry_no_result_response(
        self,
        recovery_started: float,
        retries_used: int,
    ) -> bool:
        if (
            self.config.recovery.max_elapsed_seconds == 0
            or retries_used >= self.config.recovery.no_result_retries
            or self.http_client.request_attempts
            >= self.config.recovery.max_request_attempts
            or (
                (budget := current_recovery_budget()) is not None
                and budget.request_attempts_remaining == 0
            )
        ):
            return False
        elapsed_ms = int((time.monotonic() - recovery_started) * 1_000)
        return (
            elapsed_ms + _NO_RESULT_RETRY_DELAY_MS
            <= self.config.recovery.max_elapsed_seconds * 1_000
        )

    def _no_result_reason(
        self,
        response: object,
        raw_response: dict[str, Any],
    ) -> RecoveryReason | None:
        choices = getattr(response, "choices", ())
        finish_reason = str(choices[0].finish_reason) if choices else None
        response_cache_hit = (
            self.http_client.last_response_cache_status or ""
        ).casefold() == "hit"
        if response_cache_hit:
            return None
        if finish_reason == "length":
            return RecoveryReason.OUTPUT_LIMIT_EXCEEDED
        if finish_reason == "stop" and not raw_provider_output(raw_response):
            return RecoveryReason.EMPTY_RESPONSE
        if finish_reason != "stop":
            return RecoveryReason.INCOMPLETE_RESPONSE
        return None

    @staticmethod
    def _usage(raw_response: dict[str, Any] | None) -> ProviderUsage:
        usage_raw = (raw_response or {}).get("usage") or {}
        prompt_details = usage_raw.get("prompt_tokens_details") or {}
        completion_details = usage_raw.get("completion_tokens_details") or {}
        cost = usage_raw.get("cost")
        cache_discount = usage_raw.get("cache_discount")
        if cache_discount is None:
            cache_discount = (raw_response or {}).get("cache_discount")
        return ProviderUsage(
            input_tokens=int(usage_raw.get("prompt_tokens") or 0),
            cached_input_tokens=int(prompt_details.get("cached_tokens") or 0),
            cache_write_tokens=int(prompt_details.get("cache_write_tokens") or 0),
            output_tokens=int(usage_raw.get("completion_tokens") or 0),
            reasoning_tokens=int(completion_details.get("reasoning_tokens") or 0),
            search_count=0,
            cost_usd=Decimal(str(cost)) if cost is not None else None,
            cache_discount_usd=(
                Decimal(str(cache_discount)) if cache_discount is not None else None
            ),
        )

    @classmethod
    def _make_schema_strict(cls, node: dict[str, Any]) -> None:
        for unsupported in (
            "default",
            "format",
            "maxItems",
            "maxLength",
            "minItems",
            "minLength",
            "pattern",
        ):
            node.pop(unsupported, None)
        properties = node.get("properties")
        if node.get("type") == "object" and isinstance(properties, dict):
            node["additionalProperties"] = False
            node["required"] = list(properties)
            for child in properties.values():
                if isinstance(child, dict):
                    cls._make_schema_strict(child)
        if node.get("type") == "array" and isinstance(node.get("items"), dict):
            cls._make_schema_strict(node["items"])
        for keyword in ("anyOf", "oneOf", "allOf"):
            for child in node.get(keyword, []):
                if isinstance(child, dict):
                    cls._make_schema_strict(child)
        for key in ("$defs", "definitions"):
            for child in node.get(key, {}).values():
                if isinstance(child, dict):
                    cls._make_schema_strict(child)
