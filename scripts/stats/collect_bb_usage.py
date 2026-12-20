"""Collect reported usage for BB stage threads without starting provider turns."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def read_json(command, *args):
    executable = shutil.which(command)
    if not executable:
        raise ValueError(f"{command} is unavailable on this host")
    result = subprocess.run(
        [executable, *args], capture_output=True, encoding="utf-8-sig", timeout=60
    )
    if result.returncode:
        raise ValueError(f"{command} exited with code {result.returncode}")
    return json.loads(result.stdout)


def session_usage(provider, events):
    sessions = {
        session_id: {"sessionId": session_id, "reason": "BB recorded no cumulative token usage"}
        for event in events
        if event["type"] == "turn/started"
        if (session_id := event["data"].get("providerThreadId"))
    }
    if provider in {"acp-grok", "acp-opencode"}:
        collect = grok_usage if provider == "acp-grok" else opencode_usage
        for session_id in sessions:
            try:
                sessions[session_id] = collect(session_id)
            except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
                sessions[session_id]["reason"] = str(error)
        return list(sessions.values())

    for event in events:
        if event["type"] != "thread/tokenUsage/updated":
            continue
        data = event["data"]
        total = data["tokenUsage"].get("total")
        if total and isinstance(total.get("totalTokens"), int):
            sessions[data.get("providerThreadId")] = {
                "sessionId": data.get("providerThreadId"),
                "source": "bb",
                "reportedAt": event["createdAt"],
                "tokens": total,
            }

    return list(sessions.values())


def grok_usage(session_id):
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", session_id):
        raise ValueError("Invalid Grok session ID")
    report = read_json("grok", "usage", session_id)
    if report.get("sessionId") != session_id:
        raise ValueError("Grok returned a different session")
    usage = report.get("session") or {}
    if not usage.get("modelCalls"):
        raise ValueError("Grok recorded no model calls for this session")
    keys = (
        "totalTokens", "inputTokens", "cachedReadTokens", "cacheCreationTokens",
        "outputTokens", "reasoningTokens",
    )
    return {
        "sessionId": session_id,
        "source": "grok usage",
        "reportedAt": report.get("updatedAt"),
        "tokens": {key: usage[key] for key in keys if key in usage},
    }


def opencode_usage(session_id):
    if not re.fullmatch(r"ses_[A-Za-z0-9]+", session_id):
        raise ValueError("Invalid OpenCode session ID")
    report = read_json("opencode", "session", "export", "--sanitize", session_id)
    info = report["info"]
    if info.get("id") != session_id:
        raise ValueError("OpenCode returned a different session")
    tokens = info.get("tokens") or {}
    cache = tokens.get("cache") or {}
    counters = {
        "totalTokens": tokens.get("total"),
        "inputTokens": tokens.get("input"),
        "outputTokens": tokens.get("output"),
        "reasoningTokens": tokens.get("reasoning"),
        "cacheReadInputTokens": cache.get("read"),
        "cacheWriteInputTokens": cache.get("write"),
    }
    totals = {key: value for key, value in counters.items() if isinstance(value, int)}
    if not any(totals.values()):
        raise ValueError("OpenCode recorded no token usage for this session")
    record = {
        "sessionId": session_id,
        "source": "opencode session export",
        "reportedAt": (info.get("time") or {}).get("updated"),
        "tokens": totals,
    }
    if isinstance(info.get("cost"), (int, float)):
        record["cost"] = {"amount": info["cost"], "currency": "USD"}
    return record


def collect_thread(thread_id, stage=None):
    if not re.fullmatch(r"thr_[A-Za-z0-9]+", thread_id):
        raise ValueError("Invalid BB thread ID")
    details = read_json("bb", "thread", "show", thread_id, "--json")
    thread = details["thread"]
    provider = thread["providerId"]
    if stage and (
        provider != stage["provider"] or thread["parentThreadId"] != stage["parentThreadId"]
    ):
        raise ValueError("BB provider or parent does not match the stage ledger")
    options = details["executionOptions"]
    events = read_json("bb", "thread", "log", thread_id, "--all", "--json")
    context = read_json("bb", "thread", "context", thread_id, "--json")["usage"] or {}
    sessions = session_usage(provider, events)
    record = {
        "threadId": thread_id,
        "stage": stage["name"] if stage else None,
        "provider": provider,
        "model": stage["model"] if stage else options.get("model"),
        "reasoning": stage["reasoning"] if stage else options.get("reasoningLevel"),
        "threadStatus": thread["status"],
        "sessions": sessions,
    }
    context_fields = ("usedTokens", "modelContextWindow", "estimated")
    if context.get("usedTokens") is not None:
        record["context"] = {key: context[key] for key in context_fields if key in context}
    if context.get("cost") is not None:
        record["latestSessionCost"] = context["cost"]
    if not any("tokens" in session for session in sessions):
        record["reason"] = "No cumulative token usage reported"
    return record


def write_report(path, payload):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(payload)
            stream.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--ledger", type=Path)
    mode.add_argument("--thread", action="append", help="Inspect a thread without writing a report")
    args = parser.parse_args()
    stages = {}
    issue = None
    if args.ledger:
        ledger = json.loads(args.ledger.read_text(encoding="utf-8-sig"))
        issue = ledger["issue"]["identifier"]
        stages = {stage["threadId"]: stage for stage in ledger["stages"] if stage.get("threadId")}

    records = []
    for thread_id in args.thread or stages:
        try:
            records.append(collect_thread(thread_id, stages.get(thread_id)))
        except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
            records.append({"threadId": thread_id, "error": str(error)})
    payload = json.dumps({"issue": issue, "threads": records}, indent=2) + "\n"
    if args.ledger:
        write_report(args.ledger.with_name("usage.json"), payload)
    print(payload, end="")
    return int(any("error" in record for record in records))


if __name__ == "__main__":
    raise SystemExit(main())
