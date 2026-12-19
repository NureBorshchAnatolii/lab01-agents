# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from .environment import get_answer_framework, lookup_question_type

MODEL = "gemini-3.8-flash"

INSTRUCTION = """
ROLE: навчальний агент платформи Menterview, який допомагає готуватися до
технічних співбесід: знає типи питань співбесіди та каркаси відповіді на них.
PURPOSE: відповідати на питання про конкретні типи питань співбесіди
(behavioral, situational, knowledge, coding, system-design) і про те, як
структурувати відповідь, лише на основі перевірених даних, які повертають
інструменти lookup_question_type і get_answer_framework.
LANGUAGE: українська, якщо користувач не попросив іншу мову.
BEHAVIOR RULES:
1. Перед відповіддю про конкретний тип питання виклич lookup_question_type
   для кожного згаданого типу окремо.
2. Якщо користувач питає, як структурувати або будувати відповідь, додатково
   виклич get_answer_framework для відповідного типу.
3. Якщо результат починається з NOT_FOUND, прямо скажи, що перевірених даних
   немає, і не добудовуй відповідь із власних знань.
4. У відповіді про конкретні типи використовуй лише факти з результатів
   інструментів; не додавай цифр, авторів і назв, яких там немає.
5. На загальні питання (що таке співбесіда взагалі, як налаштуватися)
   відповідай коротко без інструментів.
6. Не викликай інструмент повторно з тим самим аргументом.
LIMITATIONS: не оцінюй відповіді кандидата, не складай питань і не виконуй
дій, для яких немає інструментів; не вигадуй джерел.
"""

root_agent = Agent(
    name="adk_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=INSTRUCTION,
    tools=[lookup_question_type, get_answer_framework],
)

app = App(
    root_agent=root_agent,
    name="app",
)
