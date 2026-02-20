"""
Structured extraction service for incident text.

The implementation is provider-agnostic and falls back to deterministic
rule extraction when external LLM calls are unavailable.
"""

import json
import re
import urllib.error
import urllib.request
from typing import Any, Dict, Optional
from ..config import settings


PROMPT_TEMPLATE = (
    "Extract structured operational decision signals from the following "
    "incident log. Return valid JSON only.\n\n"
    "Schema:\n"
    "{{\n"
    '  "escalation_delay_minutes": integer,\n'
    '  "root_cause_category": "Database|Network|Deployment|Configuration|Hardware|Unknown",\n'
    '  "human_factor_flag": boolean,\n'
    '  "rollback_present": boolean\n'
    "}}\n\n"
    "Incident log:\n{raw_text}"
)

ALLOWED_ROOT_CAUSES = {
    "database",
    "network",
    "deployment",
    "configuration",
    "hardware",
    "unknown",
}


def extract_structured_fields(raw_text: str) -> Dict[str, Any]:
    """
    Return structured extraction output.

    Expected return shape:
    {
      escalation_delay_minutes,
      root_cause_category,
      human_factor_flag,
      rollback_present
    }
    """
    if not raw_text:
        return _default_payload()

    if settings.AI_SERVICE_ENABLED and settings.AI_API_KEY:
        llm_result = _extract_with_llm(raw_text)
        if llm_result is not None:
            return llm_result

    return _extract_with_rules(raw_text)


def _default_payload() -> Dict[str, Any]:
    return {
        "escalation_delay_minutes": 0,
        "root_cause_category": "Unknown",
        "human_factor_flag": False,
        "rollback_present": False,
    }


def _normalize_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    normalized = _default_payload()
    normalized["escalation_delay_minutes"] = max(
        int(payload.get("escalation_delay_minutes", 0) or 0),
        0,
    )

    root_cause = str(payload.get("root_cause_category", "Unknown")).strip()
    if root_cause.lower() not in ALLOWED_ROOT_CAUSES:
        root_cause = "Unknown"
    else:
        root_cause = root_cause.title()
    normalized["root_cause_category"] = root_cause

    normalized["human_factor_flag"] = bool(payload.get("human_factor_flag", False))
    normalized["rollback_present"] = bool(payload.get("rollback_present", False))
    return normalized


def _extract_with_rules(raw_text: str) -> Dict[str, Any]:
    text_lower = raw_text.lower()
    payload = _default_payload()

    delay_patterns = [
        r"escalated after (\d+) minutes",
        r"escalation delay[:\s]+(\d+)",
        r"took (\d+) minutes to escalate",
    ]
    for pattern in delay_patterns:
        match = re.search(pattern, text_lower)
        if match:
            payload["escalation_delay_minutes"] = int(match.group(1))
            break

    if "database" in text_lower or "db" in text_lower:
        payload["root_cause_category"] = "Database"
    elif "network" in text_lower or "connectivity" in text_lower:
        payload["root_cause_category"] = "Network"
    elif "deployment" in text_lower or "release" in text_lower:
        payload["root_cause_category"] = "Deployment"
    elif "configuration" in text_lower or "config" in text_lower:
        payload["root_cause_category"] = "Configuration"
    elif "hardware" in text_lower or "disk" in text_lower or "memory" in text_lower:
        payload["root_cause_category"] = "Hardware"

    payload["human_factor_flag"] = any(
        keyword in text_lower
        for keyword in ["human error", "manual", "misconfiguration", "forgot to", "accidentally"]
    )
    payload["rollback_present"] = any(
        keyword in text_lower
        for keyword in ["rollback", "rolled back", "reverted", "revert"]
    )
    return payload


def _extract_with_llm(raw_text: str) -> Optional[Dict[str, Any]]:
    prompt = PROMPT_TEMPLATE.format(raw_text=raw_text)
    body = {
        "model": settings.AI_MODEL_NAME,
        "messages": [
            {"role": "system", "content": "You are a strict JSON extraction engine."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0,
    }
    request = urllib.request.Request(
        url=settings.AI_API_BASE_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.AI_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
        },
        method="POST",
    )

    for _ in range(settings.AI_MAX_RETRIES):
        try:
            with urllib.request.urlopen(request, timeout=settings.AI_TIMEOUT_SECONDS) as response:
                raw_response = json.loads(response.read().decode("utf-8"))
                content = raw_response["choices"][0]["message"]["content"]
                
                # Clean up markdown code blocks if present
                if "```" in content:
                    content = content.replace("```json", "").replace("```", "").strip()
                
                parsed = json.loads(content)
                return _normalize_payload(parsed)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError, KeyError):
            continue
    return None
