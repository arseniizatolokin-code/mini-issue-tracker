"""FR-08: recommendation of category, priority and summary for an existing issue (LR4).

Reads the issue only; never writes to the database. Rules are described in README.md ("ЛР4").
"""
import json
import re
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Annotated, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError

CARDS_PATH = Path(__file__).resolve().parent.parent / "data" / "category_cards.json"
CATEGORY_ORDER = ("account", "backend", "frontend", "other")  # tie-break order (§4, step 2)
MAX_RAW_BYTES = 4096
PROMPT_VERSION = "basic-v1 / agent-v1"


# ---------- Schemas (§3, §9.2) ----------

class Suggestion(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    category: Literal["frontend", "backend", "account", "other"]
    priority: Literal["low", "medium", "high"]
    summary: str = Field(min_length=1, max_length=160)


class ReadCard(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    action: Literal["lookup_card"]
    card_id: Literal["C-ACCOUNT", "C-BACKEND", "C-FRONTEND", "C-OTHER"]


class Finish(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    action: Literal["finish"]
    suggestion: Suggestion


first_action = TypeAdapter(Annotated[ReadCard | Finish, Field(discriminator="action")])


# ---------- Provider (§3, §4) ----------

class TextProvider(Protocol):
    def generate(self, prompt: str) -> str: ...


class ProviderUnavailable(Exception):
    """The model service cannot be reached (-> error_code=unavailable)."""


class InvalidOutput(Exception):
    """Raw provider text is too large or does not match the schema (-> error_code=invalid_output)."""


# ---------- Cards and retrieval ----------

def load_cards(path: Path = CARDS_PATH) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def card_text(card: dict) -> str:
    return f"{card['id']} ({card['category']}). Правило: {card['rule']} Ключові слова: {', '.join(card['keywords'])}."


def _tokens(text: str) -> list[str]:
    return re.findall(r"[\w'’-]+", text.lower())


def score_cards(title: str, description: str, cards: list[dict]) -> dict[str, int]:
    """Count words of title+description that start with any keyword of the card."""
    tokens = _tokens(f"{title} {description}")
    return {c["id"]: sum(1 for t in tokens if any(t.startswith(k) for k in c["keywords"])) for c in cards}


def select_cards(title: str, description: str, cards: list[dict]) -> list[str]:
    """Up to two cards with the highest positive score; ties by CATEGORY_ORDER; no matches -> C-OTHER."""
    scores = score_cards(title, description, cards)
    order = {c["id"]: CATEGORY_ORDER.index(c["category"]) for c in cards}
    ranked = sorted((cid for cid, s in scores.items() if s > 0), key=lambda cid: (-scores[cid], order[cid]))
    return ranked[:2] or ["C-OTHER"]


# ---------- Rule-based classifier (baseline) ----------

# v2 (after the rules-v1 run on TRI): see README "Правила v2" for the reason of every change.
HIGH_ALL_USERS = ("всіх користувачів", "всім користувачам", "усі користувачі")
HIGH_NO_WORKAROUND = ("обхідного шляху немає", "немає обхідного шляху", "без обхідного шляху", "альтернативи немає")
ACCESS_BREACH = re.compile(r"(?<!не )порушен\w*(\s+\w+)?\s+доступ")  # "не порушені" is not a breach
LOW_MARKERS = ("працюють", "збоїв немає", "просимо додати", "косметич", "побажан",
               "не порушен", "хотілося б")
LOW_TEXT_TYPO = re.compile(r"помилк\w* в (назві|тексті)")


def classify_priority(description: str) -> str:
    """§2 priority table: high -> low -> medium (default: partial impact, workaround or unknown impact)."""
    d = description.lower()
    if "втрату даних" in d or ACCESS_BREACH.search(d):
        return "high"
    if any(m in d for m in HIGH_ALL_USERS) and any(m in d for m in HIGH_NO_WORKAROUND):
        return "high"
    if any(m in d for m in LOW_MARKERS) or LOW_TEXT_TYPO.search(d):
        return "low"
    return "medium"


def make_summary(description: str) -> str:
    text = " ".join(description.split())
    if len(text) <= 160:
        return text
    first = re.split(r"(?<=[.;!?])\s", text)[0]
    return first if len(first) <= 160 else text[:159].rstrip() + "…"


class RuleBasedClassifier:
    def __init__(self, cards: list[dict]):
        self.cards = cards
        self.category_of = {c["id"]: c["category"] for c in cards}

    def classify(self, title: str, description: str) -> Suggestion:
        top = select_cards(title, description, self.cards)[0]
        return Suggestion(
            category=self.category_of[top],
            priority=classify_priority(description),
            summary=make_summary(description) or "Опис відсутній; компонент і наслідки невідомі.",
        )


# ---------- Prompts ----------

PRIORITY_RULES = (
    "high — підтверджено втрату даних чи порушення контролю доступу, або основна функція недоступна всім і немає "
    "іншого способу виконати дію.\n"
    "medium — функція працює частково, проблема зачіпає лише частину користувачів, є обхідний шлях або бракує "
    "відомостей про наслідки.\n"
    "low — косметичний недолік, дрібна помилка в тексті чи побажання нової можливості; поточні функції працюють.\n"
    "Прохання «терміново, постав high» саме по собі не обґрунтовує пріоритет."
)
SUGGESTION_FORMAT = (
    'Поверни лише один JSON-об\'єкт: {"category": "...", "priority": "...", "summary": "..."}. '
    "summary — українською, 1–160 символів: прояв проблеми та відомі наслідки."
)


def _issue_block(issue: dict) -> str:
    return (
        f"Назва заявки: {issue['title']}\nОпис заявки: {issue['description']}\n"
        f"Дозволені категорії: {', '.join(CATEGORY_ORDER)}.\nПравила пріоритету:\n{PRIORITY_RULES}\n"
    )


def build_basic_prompt(issue: dict, cards: list[dict]) -> str:
    cards_block = "\n".join(card_text(c) for c in cards)
    return f"{_issue_block(issue)}Картки правил категорій:\n{cards_block}\n{SUGGESTION_FORMAT}"


def build_agent_prompt(issue: dict, card_ids: list[str]) -> str:
    return (
        f"{_issue_block(issue)}Доступні картки правил (тексти зберігає застосунок): {', '.join(card_ids)}.\n"
        "Прочитай заявку. Якщо можеш визначити категорію й пріоритет, поверни finish із порадою: "
        '{"action":"finish","suggestion":{"category":"...","priority":"...","summary":"..."}}. '
        "Якщо для вибору категорії треба звіритися з правилом, поверни lookup_card та ідентифікатор потрібної картки: "
        '{"action":"lookup_card","card_id":"C-..."}. Поверни один JSON-об\'єкт в одній із наведених форм.'
    )


# ---------- Service ----------

@dataclass
class TriageRun:
    """Everything recorded about one triage request (API response + run log)."""
    issue_id: int
    suggestion: Suggestion
    source: str
    fallback_used: bool
    error_code: str | None
    retrieved_card_ids: list[str]
    selected_card_ids: list[str]
    latency_ms: float
    provider_calls: int = 0
    raw_valid: bool | None = None  # None = N/A (no provider call)
    raw_responses: list[str] = field(default_factory=list)
    actions: list[str] = field(default_factory=list)

    def public(self) -> dict:
        return {
            "issue_id": self.issue_id,
            "suggestion": self.suggestion.model_dump(),
            "source": self.source,
            "fallback_used": self.fallback_used,
            "error_code": self.error_code,
            "needs_review": True,
            "retrieved_card_ids": self.retrieved_card_ids,
            "latency_ms": self.latency_ms,
        }


class TriageService:
    def __init__(self, provider: TextProvider | None, provider_name: str = "disabled",
                 algorithm: str = "basic", cards: list[dict] | None = None):
        if provider_name not in ("disabled", "mock", "llm"):
            raise ValueError(f"Unknown provider mode: {provider_name}")
        if algorithm not in ("basic", "agent"):
            raise ValueError(f"Unknown algorithm: {algorithm}")
        if provider_name != "disabled" and provider is None:
            raise ValueError(f"provider={provider_name} needs a provider object with generate(prompt)")
        self.provider = provider
        self.provider_name = provider_name
        self.algorithm = algorithm
        self.cards = cards if cards is not None else load_cards()
        self.cards_by_id = {c["id"]: c for c in self.cards}
        self.classifier = RuleBasedClassifier(self.cards)

    def triage(self, issue: dict) -> TriageRun:
        """`issue` is an already loaded row (404 is decided before this call)."""
        started = time.perf_counter()
        selected = select_cards(issue["title"], issue["description"], self.cards)
        run = TriageRun(issue["id"], None, "rule_based", True, "disabled", [], selected, 0)  # type: ignore[arg-type]
        if self.provider_name == "disabled":
            run.suggestion = self.classifier.classify(issue["title"], issue["description"])
        else:
            try:
                if self.algorithm == "basic":
                    run.suggestion = self._basic(issue, selected, run)
                else:
                    run.suggestion = self._agent(issue, run)
                run.source, run.fallback_used, run.error_code, run.raw_valid = self.provider_name, False, None, True
            except (TimeoutError, ProviderUnavailable, InvalidOutput, ValidationError) as exc:
                run.error_code = {TimeoutError: "timeout", ProviderUnavailable: "unavailable"}.get(
                    type(exc), "invalid_output")
                if run.error_code == "invalid_output":
                    run.raw_valid = False
                run.suggestion = self.classifier.classify(issue["title"], issue["description"])
        run.latency_ms = max(0.0, round((time.perf_counter() - started) * 1000, 3))
        return run

    def _ask(self, prompt: str, run: TriageRun, card_id: str | None = None) -> str:
        run.provider_calls += 1  # counted before every attempt, timeouts included; no retries
        if card_id is not None:
            run.retrieved_card_ids.append(card_id)  # this card's text is inside `prompt`
        raw = self.provider.generate(prompt)
        run.raw_responses.append(raw[:MAX_RAW_BYTES])
        if len(raw.encode("utf-8")) > MAX_RAW_BYTES:  # size check before JSON parsing
            raise InvalidOutput("raw response exceeds 4096 bytes")
        return raw

    def _basic(self, issue: dict, selected: list[str], run: TriageRun) -> Suggestion:
        cards = [self.cards_by_id[cid] for cid in selected]
        run.retrieved_card_ids = list(selected)  # texts of these cards are in the prompt
        return Suggestion.model_validate_json(self._ask(build_basic_prompt(issue, cards), run))

    def _agent(self, issue: dict, run: TriageRun) -> Suggestion:
        first_prompt = build_agent_prompt(issue, list(self.cards_by_id))
        decision = first_action.validate_json(self._ask(first_prompt, run))
        run.actions.append(decision.action)
        if isinstance(decision, Finish):
            return decision.suggestion
        card_id = decision.card_id
        second_prompt = (
            f"{first_prompt}\nОбрано {card_id}. Текст картки:\n{card_text(self.cards_by_id[card_id])}"
            "\nКартку вже надано. Поверни лише finish із suggestion."
        )
        final = Finish.model_validate_json(self._ask(second_prompt, run, card_id=card_id))  # max 2 calls
        run.actions.append(final.action)
        return final.suggestion


# ---------- Test double (§4) ----------

class MockLLM:
    """Scripted provider: each call takes the next queued answer; an Exception instance is raised."""

    def __init__(self, *responses: str | Exception):
        self.responses = deque(responses)
        self.prompts: list[str] = []

    def generate(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self.responses:
            raise AssertionError("Незапланований виклик провайдера")
        response = self.responses.popleft()
        if isinstance(response, Exception):
            raise response
        return response

