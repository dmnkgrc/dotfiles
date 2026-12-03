#!/usr/bin/env python3

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


class RoutingError(RuntimeError):
    pass


def https_context() -> ssl.SSLContext:
    context = ssl.create_default_context()
    if (
        sys.platform == "darwin"
        and not any(name in os.environ for name in ("SSL_CERT_FILE", "SSL_CERT_DIR"))
        and context.cert_store_stats()["x509_ca"] == 0
    ):
        context.load_verify_locations(cafile="/etc/ssl/cert.pem")
    return context


ROUTES = {
    "investigation": "Read-only understanding of how the system works when nothing is reported broken: explain mechanics, trace ownership, recover history, or teach a subsystem.",
    "bug-fix": "A reported failure, error, timeout, crash, flaky behavior, or regression needs its cause found or fixed, including log and trace inspection, captured bug triage, and test-first fixes.",
    "verification": "The work is supposedly complete and needs direct proof against the real artifact.",
    "design": "Decide caller usage, types, interfaces, ownership, architecture, or migration shape before implementation.",
    "feature": "Implement new behavior outside a primarily visual or interaction change.",
    "refactoring": "Change internal structure while preserving behavior.",
    "UI": "Implement or change visual design, layout, accessibility, or interaction.",
    "check-repair": "Repair a known lint, formatting, typecheck, unit-test, build, or CI failure.",
    "review": "Read-only critique of a diff, plan, implementation, or blast radius.",
    "environment": "Install, configure, or repair local development tools, runtimes, dependencies, credentials, or environment setup.",
    "arena": "Produce multiple independent solutions to the same task and judge them with one rubric.",
    "swarm": "Divide separable slices of one task among workers and aggregate their results.",
    "custom": "No narrower route fits a large or unusual multi-part task, so design a bespoke workflow.",
    "resume": "Recover prior decisions and repository state before continuing earlier work.",
    "state": "Record a decision trail or resumable checkpoint.",
    "delegation": "The user explicitly wants another model or agent to do the work and report back.",
    "delivery": "Package already completed work: write the commit message or pull request description, commit, push, or open a pull request.",
}

MODEL_PROFILES = {
    "opus-5.5": "Feature implementation, behavior-preserving refactors and performance work, root-cause debugging, code review, large migrations, repository exploration and explanation, and the hardest long-horizon coding and terminal tasks.",
    "sonnet-5.5": {
        "what": "Well-scoped work that lives in the terminal or shell: CLI tools, scripts, build and environment commands, and shell-driven agent tasks with a clear check; also polished long-form prose such as documents and explanations.",
        "not_for": "Ordinary bounded code changes with clear acceptance criteria that a cheaper model handles, open-ended or ambiguous work, the hardest long-horizon tasks, consequential changes, or routine descriptions assembled from verified facts.",
    },
    "gpt-6-astra": "Frontend and web UI implementation, computer use, scientific or terminal-heavy work, judgment on ambiguous scope and architecture tradeoffs, and recall across very large inputs.",
    "gpt-6.1-sol": "Cost-efficient implementation with clear acceptance criteria, high-volume agent loops, parallel swarm slices, and routine tooling work.",
    "gpt-6-luna": "Deterministic mechanical work with a known check: proven renames, formatting, generated updates, obvious one-line changes, version bumps, and routine pull request descriptions assembled from verified facts.",
    "grok-4.7": "Low-cost bounded coding tasks when the frontier models are unavailable.",
    "gemini-4-neon": "An added third-vendor seat in review, design, and arena panels and cross-judging.",
}

# Panel pools list these models, but they never lead: the router picks the first seat from the rest.
PANEL_SEATS_ONLY = {"gemini-4-neon"}

MODEL_EXECUTORS = {
    "gemini-4-neon": ("pi",),
    "grok-4.7": ("pi",),
    "gpt-6.1-sol": ("pi",),
    "gpt-6-astra": ("pi",),
    "opus-5.5": ("claude", "pi"),
    "sonnet-5.5": ("claude", "pi"),
    "gpt-6-luna": ("pi",),
}

MODEL_ALIASES = {
    "grok-4.7": {"grok-4.7", "grok-4.7@256k"},
    "opus-5.5": {"opus-5.5", "claude-opus-5-5", "opus-5.5@300k"},
    "sonnet-5.5": {"sonnet-5.5", "claude-sonnet-5-5", "claude-sonnet-5-5@300k"},
}


def parse_frontmatter(path: Path) -> dict[str, str] | None:
    try:
        text = path.read_text(errors="replace")
    except OSError:
        return None
    if not text.startswith("---\n") or "\n---" not in text[4:]:
        return None
    header, body = text[4:].split("\n---", 1)
    fields: dict[str, str] = {}
    current = ""
    for line in header.splitlines():
        match = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if match:
            current = match.group(1)
            fields[current] = match.group(2).strip().lstrip(">|-").strip()
        elif current and (line.startswith(" ") or line.startswith("\t")):
            fields[current] = f"{fields[current]} {line.strip()}".strip()
    name = fields.get("name", "").strip("'\"")
    description = " ".join(fields.get("description", "").strip("'\"").split())
    if not name or not description:
        return None
    return {"name": name, "description": description, "body": body.strip()}


def installed_skills(paths: list[Path]) -> dict[str, dict[str, str]]:
    skills: dict[str, dict[str, str]] = {}
    for root in paths:
        if not root.is_dir():
            continue
        for path in sorted(root.glob("*/SKILL.md")):
            parsed = parse_frontmatter(path)
            if parsed and parsed["name"] not in skills:
                skills[parsed["name"]] = parsed
    return skills


def configured_pools(path: Path, role: str) -> dict[str, list[dict[str, str]]]:
    try:
        lines = path.expanduser().read_text().splitlines()
    except OSError as error:
        raise RoutingError(f"Model configuration is unavailable: {error.filename}") from None
    pools: dict[str, list[dict[str, str]]] = {"primary": [], "fallback": []}
    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        raw_roles, raw_targets = (part.strip() for part in line.split(":", 1))
        kind = "fallback" if raw_roles.startswith("fallback ") else "primary"
        roles = [value.strip() for value in raw_roles.removeprefix("fallback ").split(",")]
        if role not in roles:
            continue
        for raw_target in raw_targets.split(","):
            if "@" not in raw_target:
                continue
            model, effort = (part.strip() for part in raw_target.rsplit("@", 1))
            if model in MODEL_PROFILES and not any(target["model"] == model for target in pools[kind]):
                pools[kind].append({"model": model, "effort": effort})
    if not pools["primary"]:
        raise RoutingError(f"Model configuration has no TypeSafe candidates for role: {role}")
    return pools


def remaining_window(name: str, used: Any, **details: Any) -> dict[str, Any] | None:
    if not isinstance(used, (int, float)):
        return None
    return {
        "name": name,
        "used_percent": max(0.0, min(100.0, float(used))),
        "remaining_percent": max(0.0, min(100.0, 100.0 - float(used))),
        **details,
    }


def parse_cursor_usage(payload: dict[str, Any]) -> dict[str, Any]:
    plan = payload.get("planUsage")
    if not isinstance(plan, dict):
        return {"source": "cursor", "known": False, "windows": []}
    windows = []
    for name, key in (("api", "apiPercentUsed"), ("auto", "autoPercentUsed")):
        window = remaining_window(name, plan.get(key))
        if window:
            windows.append(window)
    auto = next((window for window in windows if window["name"] == "auto"), None)
    return {
        "source": "cursor",
        "known": auto is not None,
        "available": auto is None or auto["remaining_percent"] > 0,
        "remaining_percent": auto["remaining_percent"] if auto else None,
        "window": "auto",
        "windows": windows,
    }


def select_usage_window(source: dict[str, Any], name: str) -> dict[str, Any]:
    window = next(
        (window for window in source.get("windows", []) if window.get("name") == name),
        None,
    )
    if not window:
        return {**source, "known": False, "available": None, "remaining_percent": None, "window": name}
    remaining = window["remaining_percent"]
    return {
        **source,
        "known": True,
        "available": remaining > 0,
        "remaining_percent": remaining,
        "window": name,
    }


def parse_claude_usage(payload: dict[str, Any]) -> dict[str, Any]:
    if payload.get("local_command") != "usage" or not isinstance(payload.get("result"), str):
        return {"source": "claude", "known": False, "windows": []}
    windows = []
    for label, used in re.findall(r"^(Current (?:session|week[^:]*)):\s*(\d+(?:\.\d+)?)% used", payload["result"], re.MULTILINE):
        window = remaining_window(label.removeprefix("Current ").lower(), float(used))
        if window:
            windows.append(window)
    general = next((window for window in windows if window["name"] == "week (all models)"), None)
    remaining = general["remaining_percent"] if general else None
    return {
        "source": "claude",
        "known": general is not None,
        "available": remaining is None or remaining > 0,
        "remaining_percent": remaining,
        "windows": windows,
    }


def unknown_usage(source: str, reason: str) -> dict[str, Any]:
    return {"source": source, "known": False, "available": None, "remaining_percent": None, "windows": [], "reason": reason}


def claude_usage() -> dict[str, Any]:
    executable = shutil.which("claude")
    if not executable:
        return unknown_usage("claude", "executor-not-installed")
    try:
        result = subprocess.run(
            [executable, "-p", "/usage", "--output-format", "json", "--max-turns", "1"],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        payload = json.loads(result.stdout)
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError, UnicodeDecodeError):
        return unknown_usage("claude", "query-failed")
    return parse_claude_usage(payload) if isinstance(payload, dict) else unknown_usage("claude", "invalid-response")


def cursor_tokens() -> list[str]:
    tokens = []
    if sys.platform == "darwin":
        try:
            result = subprocess.run(
                ["security", "find-generic-password", "-s", "cursor-access-token", "-a", "cursor-user", "-w"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            if result.returncode == 0 and result.stdout.strip():
                tokens.append(result.stdout.strip())
        except (OSError, subprocess.TimeoutExpired):
            pass
    token = os.environ.get("CURSOR_API_KEY", "").strip()
    if token and token not in tokens:
        tokens.append(token)
    return tokens


def cursor_usage() -> dict[str, Any]:
    tokens = cursor_tokens()
    if not tokens:
        return unknown_usage("cursor", "no-token")
    for token in tokens:
        request = urllib.request.Request(
            "https://api2.cursor.sh/aiserver.v1.DashboardService/GetCurrentPeriodUsage",
            data=b"{}",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "Connect-Protocol-Version": "1"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=8, context=https_context()) as response:
                payload = json.load(response)
        except (OSError, urllib.error.HTTPError, json.JSONDecodeError, UnicodeDecodeError):
            continue
        if isinstance(payload, dict):
            return parse_cursor_usage(payload)
    return unknown_usage("cursor", "query-failed")


def exe_vm() -> bool:
    return Path("/home/exedev").is_dir()


def configured_pi_models() -> set[str]:
    path = Path.home() / ".pi/agent/settings.json"
    try:
        settings = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return set()
    names: list[str] = []
    default = settings.get("defaultModel")
    if isinstance(default, str):
        names.append(default)
    enabled = settings.get("enabledModels")
    if isinstance(enabled, list):
        names.extend(item for item in enabled if isinstance(item, str))
    return {name.split("/", 1)[-1] for name in names if name}


def pi_models() -> set[str]:
    if exe_vm():
        return configured_pi_models()
    executable = shutil.which("pi")
    if not executable:
        return set()
    try:
        result = subprocess.run(
            [executable, "--offline", "--list-models"], capture_output=True, text=True, timeout=8, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return set()
    models = set()
    for line in result.stdout.splitlines()[1:]:
        columns = line.split()
        if len(columns) >= 2:
            models.add(columns[1])
    return models


def conductor_agents() -> dict[str, set[str]]:
    """Agents Conductor can start in this workspace; a local executor binary is not required there."""
    if not os.environ.get("CONDUCTOR_WORKSPACE_ID"):
        return {}
    executable = shutil.which("conductor")
    if not executable:
        return {}
    try:
        result = subprocess.run([executable, "--json", "model"], capture_output=True, text=True, timeout=15, check=False)
        if result.returncode != 0:
            return {}
        payload = json.loads(result.stdout or "{}")
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return {}
    return {
        agent["agent"]: set(agent["models"])
        for agent in payload.get("agents", [])
        if isinstance(agent, dict) and agent.get("agent") and agent.get("models")
    }


def normalize_models(
    sources: dict[str, dict[str, Any]], catalog: set[str], conductor: dict[str, set[str]] | None = None
) -> dict[str, dict[str, Any]]:
    launchable = conductor_agents() if conductor is None else conductor
    installed = {
        "claude": shutil.which("claude") is not None or "claude" in launchable,
        "pi": bool(catalog),
    }
    normalized = {}
    # Inside Amp (and not Conductor), threads and subagents launch every configured model.
    in_amp = bool(os.environ.get("AMP_THREAD_ID")) and not os.environ.get("CONDUCTOR_WORKSPACE_ID")
    for model, executors in MODEL_EXECUTORS.items():
        if in_amp:
            normalized[model] = {
                "available": True,
                "remaining_percent": None,
                "usage_known": False,
                "executors": ["amp"],
                "sources": [unknown_usage("amp", "not-queried")],
            }
            continue
        aliases = MODEL_ALIASES.get(model, {model})
        pi_supports = bool(aliases & catalog)
        if model.startswith("gpt-") and os.environ.get("CONDUCTOR_WORKSPACE_ID"):
            usable = ["codex"] if aliases & launchable.get("codex", set()) else []
        else:
            usable = [executor for executor in executors if installed[executor] and (executor != "pi" or pi_supports)]
        provider_sources = []
        if model.startswith("gpt-") and usable:
            provider_sources.append(unknown_usage("codex", "not-queried"))
        if model == "grok-4.7" and "pi" in usable:
            provider_sources.append(select_usage_window(sources["cursor"], "auto"))
        if model in {"opus-5.5", "sonnet-5.5"}:
            if "claude" in usable:
                provider_sources.append(sources["claude"])
            if "pi" in usable:
                provider_sources.append(select_usage_window(sources["cursor"], "api"))
        known_remaining = [source["remaining_percent"] for source in provider_sources if source.get("known") and isinstance(source.get("remaining_percent"), (int, float)) and source.get("available") is not False]
        has_unknown = any(
            not source.get("known")
            or (source.get("available") is not False and not isinstance(source.get("remaining_percent"), (int, float)))
            for source in provider_sources
        )
        available = bool(usable) and (has_unknown or bool(known_remaining))
        remaining = max(known_remaining, default=None)
        normalized[model] = {
            "available": available,
            "remaining_percent": remaining,
            "usage_known": not has_unknown and bool(provider_sources),
            "executors": usable,
            "sources": provider_sources,
        }
    return normalized


def eligible_pool(
    pools: dict[str, list[dict[str, str]]], models: dict[str, dict[str, Any]]
) -> tuple[list[dict[str, str]], str | None]:
    reasons = []
    for kind in ("primary", "fallback"):
        targets = pools[kind]
        unavailable = [target["model"] for target in targets if not models[target["model"]]["available"]]
        usable = [target for target in targets if models[target["model"]]["available"]]
        healthy = [target for target in usable if state_is_healthy(models[target["model"]])]
        if unavailable:
            reasons.append(f"excluded unavailable or exhausted {kind} candidates: {', '.join(unavailable)}")
        if healthy:
            scarce = [target["model"] for target in usable if target not in healthy]
            if scarce:
                reasons.append(f"excluded scarce {kind} candidates at or below 10%: {', '.join(scarce)}")
            if kind == "fallback":
                reasons.append("no healthy primary candidate remained; using healthy fallback candidates")
            return healthy, "; ".join(reasons) or None

    for kind in ("primary", "fallback"):
        scarce = [target for target in pools[kind] if models[target["model"]]["available"]]
        if scarce:
            reasons.append(f"no healthy candidate remained; scarce {kind} candidates retained")
            return scarce, "; ".join(reasons)
    reasons.append("no available candidate")
    return [], "; ".join(reasons)


def state_is_healthy(state: dict[str, Any]) -> bool:
    remaining = state.get("remaining_percent")
    return not state.get("usage_known") or not isinstance(remaining, (int, float)) or remaining > 10


def difficulty(task: str, route: str) -> str:
    lowered = task.lower()
    migration_risk = "migration" in lowered and any(
        word in lowered for word in ("concurrent", "old and new", "rollback", "schema", "writer")
    )
    if migration_risk or any(
        word in lowered
        for word in (
            "security",
            "money",
            "financial",
            "concurrency",
            "data loss",
            "irreversible",
            "zero-downtime",
        )
    ):
        return "consequential"
    if any(word in lowered for word in ("unknown", "intermittent", "flaky", "investigate", "diagnose", "unclear", "unfamiliar")) or route in {"custom", "design"}:
        return "uncertain"
    if any(word in lowered for word in ("rename", "format", "version bump", "unused import", "regenerate", "one-line", "typo")) and route in {"refactoring", "check-repair", "environment", "verification"}:
        return "mechanical"
    return "bounded"


def model_role(route: str, level: str) -> str:
    if level == "mechanical":
        return "fast mechanical work"
    if level == "bounded" and route in {
        "check-repair",
        "environment",
        "feature",
        "refactoring",
    }:
        return "general implementation"
    return {
        "investigation": "how explorer",
        "bug-fix": "bug-fix",
        "verification": "bug-fix",
        "design": "architect runners",
        "feature": "feature",
        "refactoring": "refactoring",
        "UI": "UI",
        "check-repair": "bug-fix",
        "review": "interrogate reviewers",
        "environment": "bug-fix",
        "arena": "arena runners",
        "swarm": "swarm workers",
        "custom": "hardest tasks",
        "resume": "how explorer",
        "state": "judgment",
        "delegation": "general implementation",
        "delivery": "prose",
    }[route]


def effort_for(configured: str, level: str) -> str:
    return "high" if level == "consequential" else configured


def validate_key(value: str) -> str | None:
    key = value.strip()
    if any(not 33 <= ord(char) <= 126 for char in key):
        raise RoutingError("TYPESAFE_API_KEY must be a single printable ASCII token")
    return key or None


def read_key(command: list[str]) -> str | None:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    parts = result.stdout.split("\0")
    if result.returncode != 0 or len(parts) != 3:
        return None
    return validate_key(parts[1])


def typesafe_key() -> str | None:
    key = validate_key(os.environ.get("TYPESAFE_API_KEY", ""))
    if key:
        return key
    env_file = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "dmnkstack" / "typesafe.env"
    if env_file.is_file():
        key = read_key(["/bin/sh", "-c", r'set -a; . "$1" || exit; printf "\0%s\0" "$TYPESAFE_API_KEY"', "sh", str(env_file)])
        if key:
            return key
    for name in ("fish", "bash", "zsh"):
        shell = shutil.which(name)
        if not shell:
            continue
        key = read_key([shell, "-lc", r'printf "\0%s\0" "$TYPESAFE_API_KEY"'])
        if key:
            return key
    return None


def typesafe_call(key: str, state: dict[str, Any], questions: dict[str, Any]) -> dict[str, Any]:
    validated_key = validate_key(key)
    if not validated_key:
        raise RoutingError("TYPESAFE_API_KEY is not configured")
    url = os.environ.get("TYPESAFE_BASE_URL", "https://api.typesafe.ai").rstrip("/") + "/v1/systemone"
    body = json.dumps({"state": state, "model": os.environ.get("TYPESAFE_DEFAULT_MODEL", "jev-latest"), "questions": questions}).encode()
    request = urllib.request.Request(
        url,
        data=body,
        headers={"Authorization": f"Bearer {validated_key}", "Accept": "application/json", "Content-Type": "application/json", "User-Agent": "dmnkstack-router/1"},
        method="POST",
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=12, context=https_context()) as response:
                payload = json.load(response)
            break
        except urllib.error.HTTPError as error:
            if error.code not in {429, 529} or attempt == 2:
                raise RoutingError(f"TypeSafe API returned HTTP {error.code}") from None
            time.sleep(0.5 * 2**attempt)
        except (OSError, ValueError) as error:
            raise RoutingError(f"TypeSafe API request failed: {type(error).__name__}") from None
    if not isinstance(payload, dict) or not isinstance(payload.get("answers"), dict):
        raise RoutingError("TypeSafe API returned an invalid response")
    return payload


def choice(payload: dict[str, Any], name: str, allowed: set[str]) -> dict[str, Any]:
    answer = payload["answers"].get(name)
    if not isinstance(answer, dict) or answer.get("choice") not in allowed:
        raise RoutingError(f"TypeSafe API omitted a valid {name} choice")
    probabilities = answer.get("probabilities")
    confidence = answer.get("confidence")
    if not isinstance(probabilities, dict) or not isinstance(confidence, (int, float)):
        raise RoutingError(f"TypeSafe API returned an invalid {name} answer")
    return {
        "choice": answer["choice"],
        "confidence": float(confidence),
        "probabilities": {
            key: float(value)
            for key, value in probabilities.items()
            if key in allowed and isinstance(value, (int, float))
        },
    }


def usage(payloads: list[dict[str, Any]]) -> dict[str, int]:
    totals = {"input_tokens": 0, "output_tokens": 0}
    for payload in payloads:
        raw = payload.get("usage")
        if not isinstance(raw, dict):
            raise RoutingError("TypeSafe API returned invalid token usage")
        for name in totals:
            value = raw.get(name)
            if not isinstance(value, int):
                raise RoutingError("TypeSafe API returned invalid token usage")
            totals[name] += value
    return totals


def default_skill_roots() -> list[Path]:
    home = Path.home()
    roots = [
        Path.cwd() / ".agents/skills",
        Path.cwd() / ".pi/skills",
        home / ".agents/skills",
        home / ".pi/agent/skills",
        Path(__file__).resolve().parents[2],
    ]
    packages = home / ".pi/agent/npm/node_modules"
    roots.extend(packages.glob("*/skills"))
    roots.extend(packages.glob("@*/*/skills"))
    roots.extend((home / ".pi/agent/git").glob("*/*/*/skills"))
    return roots


def default_models_path() -> Path:
    root = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(root) / "dmnkstack/models.md"


def run(args: argparse.Namespace) -> dict[str, Any]:
    started = time.perf_counter()
    key = typesafe_key()
    if not key:
        return {
            "status": "local",
            "typesafe": {"calls": 0},
            "reason": "TYPESAFE_API_KEY is not configured",
            "next_step": "Choose the route, installed skill, and configured model locally using references/routing.md",
        }
    skills = installed_skills(args.skills or default_skill_roots())
    if not skills:
        raise RoutingError("No installed skill frontmatter was found")
    skill_criteria = {name: skill["description"] for name, skill in skills.items() if name != "dmnkstack"}
    skill_criteria["none"] = "No installed skill specifically fits this request."
    conversation_state = args.conversation_state or ("continuation" if args.active_route else "new")
    state = {"latest_request": args.task, "conversation_state": conversation_state}
    if args.prior_task:
        state["prior_active_task"] = args.prior_task
    if args.active_route:
        state["active_route"] = args.active_route
    with ThreadPoolExecutor(max_workers=4) as executor:
        quota_futures = {
            "claude": executor.submit(claude_usage),
            "cursor": executor.submit(cursor_usage),
        }
        catalog_future = executor.submit(pi_models)
        first = typesafe_call(
            key,
            state,
            {
                "route": {"type": "choice", "instructions": "Choose the semantic Dmnkstack task route. The supplied conversation state is authoritative: corrections override prior work; continuations retain the active route unless the task class changed. Never infer authorization to publish or act externally.", "criteria": ROUTES},
                "skill": {"type": "choice", "instructions": "Choose the installed skill whose frontmatter specifically fits the latest request. Choose none when no listed skill is a real match.", "criteria": skill_criteria},
            },
        )
        sources = {name: future.result() for name, future in quota_futures.items()}
        catalog = catalog_future.result()
    route = choice(first, "route", set(ROUTES))
    selected_skill = choice(first, "skill", set(skill_criteria))
    level = difficulty(args.task, route["choice"])
    role = model_role(route["choice"], level)
    models = normalize_models(sources, catalog)
    pools = configured_pools(args.models, role)
    configured = [target["model"] for kind in ("primary", "fallback") for target in pools[kind]]
    eligible_targets, substitution = eligible_pool(
        pools, {name: models[name] for name in configured}
    )
    eligible = [target["model"] for target in eligible_targets]
    if not eligible:
        raise RoutingError("No configured model is available after deterministic availability and quota checks")
    leads = [name for name in eligible if name not in PANEL_SEATS_ONLY] or eligible
    questions: dict[str, Any] = {}
    if len(leads) > 1:
        questions["model"] = {"type": "choice", "instructions": "Which model is the best fit for `task`, given its `route`, `role`, and `difficulty`? Choose only by the capability profiles.", "criteria": {name: MODEL_PROFILES[name] for name in leads}}
    reranked = False
    probabilities = selected_skill["probabilities"]
    ranked = sorted((name for name in probabilities if name != "none"), key=lambda name: probabilities[name], reverse=True)
    top_gap = probabilities.get(ranked[0], 0) - probabilities.get(ranked[1], 0) if len(ranked) > 1 else 1
    if selected_skill["choice"] != "none" and ((selected_skill["confidence"] or 0) < 0.8 or top_gap < 0.25):
        shortlist = ranked[:3]
        if selected_skill["choice"] not in shortlist:
            shortlist.append(selected_skill["choice"])
        detailed = {name: f'{skills[name]["description"]} {skills[name]["body"][:900]}' for name in shortlist}
        detailed["none"] = "None of these skills specifically fits the request."
        questions["skill"] = {"type": "choice", "instructions": "Rerank these close skill candidates using their detailed instructions. Choose none if all are near-matches.", "criteria": detailed}
        reranked = True
    payloads = [first]
    model = {"choice": leads[0], "confidence": 1.0, "probabilities": {leads[0]: 1.0}}
    if questions:
        second = typesafe_call(key, {"task": args.task, "route": route["choice"], "role": role, "difficulty": level}, questions)
        payloads.append(second)
        if "model" in questions:
            model = choice(second, "model", set(leads))
        if reranked:
            selected_skill = choice(second, "skill", set(questions["skill"]["criteria"]))
    target = next(target for target in eligible_targets if target["model"] == model["choice"])
    return {
        "status": "routed",
        "typesafe": {"model": payloads[-1].get("model") or first.get("model"), "calls": len(payloads), "token_usage": usage(payloads)},
        "route": route,
        "skill": {**selected_skill, "reranked": reranked},
        "model": {**model, "effort": effort_for(target["effort"], level)},
        "difficulty": level,
        "role": role,
        "quota": {"models": {name: models[name] for name in configured}, "sources": sources, "eligible": eligible},
        "substitution_reason": substitution,
        "latency_ms": round((time.perf_counter() - started) * 1000),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Route through TypeSafe Jev when configured; otherwise hand off to local routing")
    parser.add_argument("task")
    parser.add_argument("--prior-task")
    parser.add_argument("--active-route", choices=sorted(ROUTES))
    parser.add_argument("--conversation-state", choices=("new", "continuation", "correction", "pause", "resume"))
    parser.add_argument("--skills", type=Path, action="append")
    parser.add_argument("--models", type=Path, default=default_models_path())
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), sort_keys=True))
        return 0
    except RoutingError as error:
        print(json.dumps({"status": "error", "routed": False, "error": str(error)}, sort_keys=True))
        return 2
    except Exception as error:
        print(json.dumps({"status": "error", "routed": False, "error": f"Router failed: {type(error).__name__}"}, sort_keys=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
