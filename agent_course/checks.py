"""Fail-closed validators for the active local course tier."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

from .sources import bundled_note, source_route
from .models import ModelConfig, ModelConfigError


@dataclass(frozen=True)
class CheckResult:
    ok: bool
    mode: str
    issues: tuple[str, ...]


def _post_json(url: str, payload: dict, headers: dict | None = None) -> dict:
    request = Request(url, data=json.dumps(payload).encode("utf-8"),
                      headers={"Content-Type": "application/json", **(headers or {})}, method="POST")
    with build_opener(ProxyHandler({})).open(request, timeout=20) as response:
        return json.load(response)


def _call_post(post, url: str, payload: dict, headers: dict) -> dict:
    if post is _post_json:
        return post(url, payload, headers)
    try:
        return post(url, payload, headers)
    except TypeError:
        return post(url, payload)


def lookup_foundations_note(response: dict) -> dict[str, str] | None:
    """Resolve a valid structured lookup to the fixed bundled foundations note."""
    try:
        ollama_calls = response.get("message", {}).get("tool_calls") or []
        choices = response.get("choices") or [{}]
        openai_calls = choices[0].get("message", {}).get("tool_calls") or []
        calls = [item.get("function", {}) for item in (*ollama_calls, *openai_calls)]
        content = response.get("content") or []
        calls.extend(
            {"name": item.get("name"), "arguments": item.get("input")}
            for item in content if isinstance(item, dict) and item.get("type") == "tool_use"
        )
        candidates = response.get("candidates") or [{}]
        parts = candidates[0].get("content", {}).get("parts") or []
        calls.extend(
            {"name": item["functionCall"].get("name"), "arguments": item["functionCall"].get("args")}
            for item in parts if "functionCall" in item
        )
        if len(calls) != 1 or calls[0].get("name") != "lookup_note":
            return None
        arguments = calls[0].get("arguments")
        if isinstance(arguments, str):
            arguments = json.loads(arguments)
        if not isinstance(arguments, dict) or arguments.keys() != {"topic"}:
            return None
        topic = arguments["topic"]
        if not isinstance(topic, str) or topic.strip().casefold() not in {
            "agents", "agent foundations", "agent foundations note", "agent basics",
        }:
            return None
        return bundled_note()
    except (AttributeError, IndexError, TypeError, ValueError):
        return None


def check_tool_response(response: dict) -> bool:
    return lookup_foundations_note(response) is not None


def check_embedding_response(response: dict) -> bool:
    try:
        vector = response.get("embeddings", [None])[0]
        if vector is None:
            vector = response.get("data", [{}])[0].get("embedding")
        if vector is None:
            vector = response.get("embedding", {}).get("values")
        return bool(vector) and all(type(value) in (float, int) and math.isfinite(value) for value in vector)
    except (KeyError, IndexError, TypeError, ValueError):
        return False


def check_tier_zero(root: Path, *, post=None, search=None) -> CheckResult:
    """Verify local tool calling + local embeddings + a labeled source route."""
    post = post or _post_json
    search = search or source_route
    try:
        config = ModelConfig.from_env()
        chat_url, chat_payload, chat_headers = config.chat_request()
        embed_url, embed_payload, embed_headers = config.embed_request()
    except ModelConfigError as exc:
        return CheckResult(False, "", (f"Model configuration unavailable: {exc}",))
    try:
        chat = _call_post(post, chat_url, chat_payload, chat_headers)
    except (OSError, ValueError, TypeError) as exc:
        provider_name = "Ollama" if config.chat_provider == "ollama" else config.chat_provider
        return CheckResult(False, "", (f"{provider_name} chat unavailable: {type(exc).__name__}",))
    if not check_tool_response(chat):
        return CheckResult(False, "", (f"{config.chat_provider} model did not return a valid lookup_note tool call for the foundations note",))
    try:
        embedding = _call_post(post, embed_url, embed_payload, embed_headers)
    except (OSError, ValueError, TypeError) as exc:
        provider_name = "Ollama" if config.embed_provider == "ollama" else config.embed_provider
        return CheckResult(False, "", (f"{provider_name} embedding unavailable: {type(exc).__name__}",))
    if not check_embedding_response(embedding):
        return CheckResult(False, "", ("Local embedding response was empty or invalid",))
    try:
        mode, sources = search("AI agent model tools memory routing")
    except (OSError, ValueError, TypeError) as exc:
        return CheckResult(False, "", (f"Source route unavailable: {type(exc).__name__}",))
    if mode not in ("online", "offline") or not isinstance(sources, list) or not sources:
        return CheckResult(False, "", ("No usable public or bundled source route",))
    return CheckResult(True, mode, ())


def notes_ok(tier: int, path: Path) -> tuple[bool, str]:
    required = {
        0: ("Concepts", "Local observations", "Source route", "Limits"),
        1: ("Live run", "Failure analysis", "Reflection"),
        2: ("Retrieval decisions", "Grounding evidence", "No-answer case"),
        3: ("Held-out set", "Metrics", "Failure analysis"),
        4: ("Baseline and customization", "Approval evidence", "Reflection"),
        5: ("Plan and delegation", "Memory and budgets", "Denied action"),
        6: ("Threat model", "Positive and negative tests", "Injection regression"),
        7: ("Tools and context cost", "Portable skill", "Governance and limits"),
    }.get(tier)
    if required is None:
        return False, f"Tier {tier} evidence validator unavailable"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return False, f"Cannot read Tier {tier} notes"
    headings = list(re.finditer(r"(?m)^#{1,6}\s+(.+?)\s*$", text))
    sections = {}
    for index, match in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        sections[match.group(1).strip().casefold()] = text[match.end():end].strip()
    for title in required:
        if not sections.get(title.casefold()):
            return False, f"Missing or empty {title} section"
    return True, ""


def run_check(tier: int, root: Path) -> CheckResult:
    if tier == 0:
        return check_tier_zero(root)
    if tier == 1:
        from .tier1 import check_tier_one
        return check_tier_one(root)
    if tier in range(2, 8):
        from .advanced import (
            check_tier_two, check_tier_three, check_tier_four, check_tier_five,
            check_tier_six, check_tier_seven,
        )
        return {
            2: check_tier_two, 3: check_tier_three, 4: check_tier_four,
            5: check_tier_five, 6: check_tier_six, 7: check_tier_seven,
        }[tier](root)
    return CheckResult(False, "", (f"Unknown tier {tier}",))
