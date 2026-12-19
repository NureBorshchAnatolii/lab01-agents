import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from .errors import DecisionError

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

AGENT_INSTRUCTION = """
You are the decision component of a small educational AI agent that supports
the Menterview interview-preparation platform. The agent answers questions about
types of job-interview questions and how to structure answers to them.
You do not chat. On every call you choose exactly one action.

Available actions:
1. lookup_question_type
   Use it when verified information about an interview question type is needed
   (what it is, what it assesses, where the format comes from).
   Arguments: {"name": string}   e.g. "behavioral", "situational", "system-design"
2. get_answer_framework
   Use it when the goal asks how to structure or approach an answer to a
   question type. Not every type has a framework; the environment will tell you.
   Arguments: {"name": string}   e.g. "behavioral", "coding", "system-design"
3. finish
   Use it when the verified observations are enough to reach the goal,
   or when the environment reported that the information does not exist.
   Arguments: {"answer": string}   final answer in Ukrainian

Return valid JSON only:
{"action": "lookup_question_type | get_answer_framework | finish",
 "arguments": {...},
 "decision_summary": "one short sentence: why this action"}

Rules:
- Use only facts from VERIFIED OBSERVATIONS in the final answer.
- Call lookup_question_type once for every question type the goal mentions.
- If an observation starts with NOT_FOUND, say the information is missing; do not invent it.
- If an observation starts with ERROR, fix your previous decision.
- Do not repeat an action with the same arguments if it is already in the observations.
- decision_summary is one sentence; do not reveal hidden chain-of-thought.
"""

AVAILABLE_ACTIONS = "lookup_question_type, get_answer_framework, finish"

_client: genai.Client | None = None


def get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def build_observation(goal: str, observations: list[str], step: int, max_steps: int) -> str:
    known = "\n".join(f"- {item}" for item in observations) or "None yet."
    return (
        f"GOAL:\n{goal}\n\n"
        f"CURRENT STEP: {step} of {max_steps}\n\n"
        f"VERIFIED OBSERVATIONS:\n{known}\n\n"
        f"AVAILABLE ACTIONS: {AVAILABLE_ACTIONS}\n"
        "Choose the next action."
    )


def parse_decision(text: str | None) -> dict:
    try:
        decision = json.loads(text)
    except (json.JSONDecodeError, TypeError) as exc:
        raise DecisionError(f"invalid JSON from model: {exc}") from exc
    if not isinstance(decision, dict):
        raise DecisionError("decision must be a JSON object")
    return decision


def get_decision(goal: str, observations: list[str], step: int, max_steps: int) -> dict:
    prompt = build_observation(goal, observations, step, max_steps)
    response = get_client().models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=AGENT_INSTRUCTION,
            response_mime_type="application/json",
        ),
    )
    return parse_decision(response.text)
