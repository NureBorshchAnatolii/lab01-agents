"""Середовище агента Menterview: перевірені відомості про типи питань співбесіди.

Предметна область: типи питань технічної співбесіди та каркаси відповіді на них.
Зв'язок із кваліфікаційною роботою: платформа Menterview готує до співбесід;
агент надає модулю зворотного зв'язку перевірену структуру відповіді замість
вигаданої поради.

Детермінований код без LLM. Джерела фактів (дата перевірки 13.12.2026):

[1] Latham G. P., Saari L. M., Pursell E. D., Campion M. A. The situational
    interview // Journal of Applied Psychology, 1980, 65(4), 422-427.
[2] Janz T. Initial comparisons of patterned behavior description interviews
    versus unstructured interviews // Journal of Applied Psychology, 1982,
    67, 577-580.
[3] Taylor P. J., Small B. Asking applicants what they would do versus what
    they did do: a meta-analytic comparison of situational and past behaviour
    employment interview questions // Journal of Occupational and
    Organizational Psychology, 2002.
[4] Huffcutt A. I., Conway J. M., Roth P. L., Stone N. J. Identification and
    meta-analytic assessment of psychological constructs measured in
    employment interviews // Journal of Applied Psychology, 2001, 86(5),
    897-913.
[5] U.S. Office of Personnel Management. Structured Interviews
    (opm.gov, розділ Assessment and Selection).
[6] Laakmann McDowell G. Cracking the Coding Interview, 6th ed., CareerCup,
    2015; пам'ятка CareerCup "Cracking the Coding Skills" (7 кроків).
[7] Xu A. System Design Interview: An Insider's Guide, 2020,
    розділ 3 "A framework for system design interview questions".
[8] MIT Career Advising & Professional Development, "The STAR method for
    behavioral interviews"; Northwestern University Career Advancement,
    "Behavioral Interviewing & The STAR Approach".
"""

QUESTION_TYPES: dict[str, str] = {
    "behavioral": (
        "Поведінкове питання (behavior description question) просить розповісти "
        "про конкретний випадок із власного минулого досвіду, наприклад "
        "«Розкажіть про ситуацію, коли…». Формат ґрунтується на припущенні, що "
        "минула поведінка передбачає майбутню; структурований варіант такого "
        "інтерв'ю запропонував Janz (1982). У мета-аналізі Taylor і Small (2002) "
        "питання про минулу поведінку з описово-якірними шкалами оцінювання мали "
        "вищу валідність (0,63), ніж ситуаційні (0,47)."
    ),
    "situational": (
        "Ситуаційне питання описує гіпотетичну робочу ситуацію й запитує, що "
        "кандидат зробив би в ній; такі ситуації виводять з аналізу вимог до "
        "посади. Формат запропонували Latham, Saari, Pursell і Campion (1980). "
        "Мета-аналізи оцінюють середню скориговану валідність ситуаційного "
        "інтерв'ю в межах 0,41-0,47."
    ),
    "knowledge": (
        "Питання на знання посади (job knowledge) перевіряє, чи володіє кандидат "
        "фактами й поняттями, потрібними для роботи, наприклад основами баз "
        "даних чи мереж. У таксономії Huffcutt та ін. (2001) знання й навички, "
        "потрібні для роботи, є одним із семи типів конструктів, які оцінює "
        "співбесіда."
    ),
    "coding": (
        "Питання з програмування (live coding) пропонує розв'язати алгоритмічну "
        "задачу й реалізувати розв'язок кодом під час співбесіди. Типову "
        "послідовність підходу до таких задач описала Gayle Laakmann McDowell у "
        "книзі «Cracking the Coding Interview»."
    ),
    "system-design": (
        "Питання на проєктування системи є відкритою задачею: кандидат "
        "проєктує архітектуру великого сервісу, а єдиної правильної відповіді "
        "немає. Підхід до таких співбесід описано в розділі 3 книги Alex Xu "
        "«System Design Interview: An Insider's Guide»."
    ),
}

ANSWER_FRAMEWORKS: dict[str, str] = {
    "behavioral": (
        "Метод STAR: Situation - контекст ситуації; Task - ваше завдання або "
        "мета; Action - що саме ви особисто зробили; Result - результат ваших дій."
    ),
    "coding": (
        "Сім кроків (G. Laakmann McDowell): 1 Listen - уважно вислухати умову; "
        "2 Example - навести власний приклад; 3 Brute Force - назвати простий "
        "розв'язок і його складність; 4 Optimize - оптимізувати; 5 Walk Through - "
        "докладно пройти оптимальний розв'язок; 6 Implement - написати код; "
        "7 Test - перевірити код."
    ),
    "system-design": (
        "Чотири кроки (A. Xu): 1 Understand the problem and establish design "
        "scope - зрозуміти задачу й уточнити межі; 2 Propose high-level design "
        "and get buy-in - запропонувати високорівневий дизайн і погодити його з "
        "інтерв'юером; 3 Design deep dive - деталізувати ключові компоненти; "
        "4 Wrap up - підсумувати, обговорити вузькі місця й покращення."
    ),
}

ALIASES: dict[str, str] = {
    "behavioural": "behavioral",
    "live-coding": "coding",
    "job-knowledge": "knowledge",
    "technical-knowledge": "knowledge",
}

NOT_FOUND = "NOT_FOUND"


def normalize_name(name: str) -> str:
    key = name.strip().lower().replace(" ", "-").replace("_", "-")
    return ALIASES.get(key, key)


def lookup_question_type(name: str) -> str:
    """Return verified information about one interview question type.

    Use it when the user asks what a specific type of interview question is,
    what it assesses or where the format comes from. Known types include
    behavioral, situational, knowledge, coding and system-design.

    Args:
        name: identifier of the question type, for example "behavioral" or
            "system-design".

    Returns:
        "<id>: <description>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    if key not in QUESTION_TYPES:
        return f"{NOT_FOUND}: no verified information about '{name}'."
    return f"{key}: {QUESTION_TYPES[key]}"


def get_answer_framework(name: str) -> str:
    """Return the verified answer framework for one interview question type.

    Use it when the user asks how to structure or approach an answer to a
    question of this type. Not every type has a named framework: if there is
    none in the verified sources, the result starts with NOT_FOUND.

    Args:
        name: identifier of the question type, for example "behavioral",
            "coding" or "system-design".

    Returns:
        "<id> framework: <steps>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    if key not in QUESTION_TYPES:
        return f"{NOT_FOUND}: no verified information about '{name}'."
    if key not in ANSWER_FRAMEWORKS:
        return f"{NOT_FOUND}: no verified answer framework for '{key}'."
    return f"{key} framework: {ANSWER_FRAMEWORKS[key]}"


def list_question_types() -> str:
    return ", ".join(sorted(QUESTION_TYPES))
