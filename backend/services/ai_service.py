"""AI Service — Groq LLM integration for study planning, quizzes, and chat."""

import json
import re
from groq import AsyncGroq
from config import get_settings
from datetime import date

settings = get_settings()
groq_client = AsyncGroq(api_key=settings.GROQ_API_KEY)

MODEL = "llama-3.3-70b-versatile"


def _extract_json(text: str) -> dict | list:
    """Extract JSON from LLM response, handling markdown code blocks."""
    # Try to find JSON in code blocks
    match = re.search(r"```(?:json)?\s*\n?([\s\S]*?)\n?```", text)
    if match:
        text = match.group(1)
    # Try to find JSON array or object
    text = text.strip()
    if not text.startswith(("{", "[")):
        # Find first { or [
        idx_obj = text.find("{")
        idx_arr = text.find("[")
        if idx_obj == -1 and idx_arr == -1:
            raise ValueError(f"No JSON found in response: {text[:200]}")
        if idx_obj == -1:
            idx = idx_arr
        elif idx_arr == -1:
            idx = idx_obj
        else:
            idx = min(idx_obj, idx_arr)
        text = text[idx:]
    # Find matching closing bracket
    return json.loads(text)


async def generate_study_plan(
    subject_name: str,
    topics: list[dict],
    exam_date: date,
    daily_study_hours: float,
    rest_days: list[int],
    start_date: date | None = None,
) -> dict:
    """Generate a structured daily study plan using AI."""
    if start_date is None:
        start_date = date.today()

    days_available = (exam_date - start_date).days
    if days_available <= 0:
        raise ValueError("Exam date must be in the future")

    topics_str = json.dumps(topics, indent=2, default=str)

    prompt = f"""You are an expert study planner. Create a detailed day-by-day study plan.

INPUTS:
- Subject: {subject_name}
- Topics: {topics_str}
- Start date: {start_date.isoformat()}
- Exam date: {exam_date.isoformat()} ({days_available} days available)
- Daily study hours: {daily_study_hours}
- Rest days (0=Mon, 6=Sun): {rest_days}

RULES:
1. Distribute topics based on difficulty and priority (harder/higher-priority topics get more time)
2. Include revision days in the last 20% of the schedule
3. Leave the day before the exam as a light review day
4. Respect rest days — no studying on those weekdays
5. If subtopics exist, break them into individual tasks
6. Each task should have a realistic hour allocation

Return ONLY a JSON array of day plans:
[
  {{
    "date": "YYYY-MM-DD",
    "tasks": [
      {{"topic": "Topic Name", "subtopic": "Subtopic or null", "hours": 1.5, "notes": "Focus on..."}},
    ],
    "is_rest_day": false,
    "is_revision_day": false,
    "total_hours": 3.0
  }},
  ...
]

Return ONLY valid JSON, no other text."""

    response = await groq_client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a study planning AI. Return only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=8000,
    )

    result = _extract_json(response.choices[0].message.content)
    return result


async def reschedule_plan(
    current_plan: list[dict],
    missed_dates: list[str],
    exam_date: date,
    daily_study_hours: float,
    rest_days: list[int],
) -> dict:
    """Reschedule the plan when days are missed."""
    today = date.today()

    # Collect incomplete tasks from missed days
    missed_tasks = []
    for day in current_plan:
        if day["date"] in missed_dates:
            for task in day.get("tasks", []):
                if not task.get("completed", False):
                    missed_tasks.append(task)

    # Collect future incomplete tasks
    future_tasks = []
    for day in current_plan:
        day_date = date.fromisoformat(day["date"]) if isinstance(day["date"], str) else day["date"]
        if day_date > today and day["date"] not in missed_dates:
            for task in day.get("tasks", []):
                if not task.get("completed", False):
                    future_tasks.append(task)

    all_remaining_tasks = missed_tasks + future_tasks
    days_remaining = (exam_date - today).days

    prompt = f"""You are an expert study planner. A student missed some study days and needs a revised plan.

MISSED TASKS (need to be redistributed):
{json.dumps(missed_tasks, indent=2, default=str)}

REMAINING SCHEDULED TASKS:
{json.dumps(future_tasks, indent=2, default=str)}

TODAY: {today.isoformat()}
EXAM DATE: {exam_date.isoformat()} ({days_remaining} days remaining)
DAILY STUDY HOURS: {daily_study_hours}
REST DAYS (0=Mon, 6=Sun): {rest_days}

Create a revised plan from tomorrow onwards. Prioritize high-importance missed topics.
Keep revision days near the end. Be realistic about daily workload.

Return ONLY a JSON array of day plans (same format as before):
[
  {{
    "date": "YYYY-MM-DD",
    "tasks": [{{"topic": "...", "subtopic": null, "hours": 1.5, "notes": "..."}}],
    "is_rest_day": false,
    "is_revision_day": false,
    "total_hours": 3.0
  }}
]

Return ONLY valid JSON."""

    response = await groq_client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a study planning AI. Return only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=8000,
    )

    return _extract_json(response.choices[0].message.content)


async def calculate_motivation_score(
    plan_days: list[dict],
    exam_date: date,
) -> dict:
    """Calculate an AI motivation score based on progress."""
    today = date.today()
    days_remaining = max((exam_date - today).days, 0)

    total_tasks = 0
    completed_tasks = 0
    skipped_days = 0
    total_days = 0
    total_hours = 0
    completed_hours = 0

    for day in plan_days:
        day_date = date.fromisoformat(day["date"]) if isinstance(day["date"], str) else day["date"]
        if day.get("is_rest_day"):
            continue
        total_days += 1
        if day.get("skipped"):
            skipped_days += 1
        for task in day.get("tasks", []):
            total_tasks += 1
            total_hours += task.get("hours", 1)
            if task.get("completed"):
                completed_tasks += 1
                completed_hours += task.get("hours", 1)

    # Calculate base score
    if total_tasks == 0:
        completion_rate = 0
    else:
        completion_rate = completed_tasks / total_tasks

    # Past days that should have been completed
    past_due_tasks = 0
    past_completed = 0
    for day in plan_days:
        day_date = date.fromisoformat(day["date"]) if isinstance(day["date"], str) else day["date"]
        if day_date <= today and not day.get("is_rest_day"):
            for task in day.get("tasks", []):
                past_due_tasks += 1
                if task.get("completed"):
                    past_completed += 1

    if past_due_tasks > 0:
        on_track_rate = past_completed / past_due_tasks
    else:
        on_track_rate = 1.0

    # Weighted score
    score = (on_track_rate * 70) + (completion_rate * 20) + (min(days_remaining / 7, 1) * 10)
    score = round(min(max(score, 0), 100), 1)

    # Determine message and tips
    if score >= 90:
        message = "🔥 Outstanding! You're crushing it! Keep this momentum!"
        tips = ["Stay consistent", "Start your revision phase early", "You're ahead of schedule!"]
    elif score >= 70:
        message = "💪 Great progress! You're on track to succeed!"
        tips = ["Keep up the daily habit", "Focus on difficult topics first", "Take short breaks between sessions"]
    elif score >= 50:
        message = "⚡ You can do this! Time to pick up the pace a bit."
        tips = ["Try to cover missed topics this week", "Set specific time blocks", "Remove distractions during study time"]
    elif score >= 30:
        message = "⚠️ Falling behind — but it's not too late! Focus on high-priority topics."
        tips = ["Prioritize the most important topics", "Consider extending daily study hours", "Use active recall and spaced repetition"]
    else:
        message = "🚨 Critical! Intensive catch-up needed. Focus on core topics only."
        tips = ["Focus ONLY on high-weight exam topics", "Increase daily study hours", "Consider getting help from a study group or tutor"]

    on_track = on_track_rate >= 0.7

    return {
        "score": score,
        "message": message,
        "tips": tips,
        "completed_topics": completed_tasks,
        "total_topics": total_tasks,
        "days_remaining": days_remaining,
        "hours_remaining": round(total_hours - completed_hours, 1),
        "on_track": on_track,
    }


async def generate_quiz(
    topic: str,
    subtopic: str | None = None,
    difficulty: int = 3,
    num_questions: int = 5,
) -> list[dict]:
    """Generate quiz questions using AI."""
    topic_str = f"{topic}" + (f" — {subtopic}" if subtopic else "")
    diff_labels = {1: "very easy", 2: "easy", 3: "medium", 4: "hard", 5: "very hard"}

    prompt = f"""Generate {num_questions} quiz questions about "{topic_str}" at {diff_labels.get(difficulty, 'medium')} difficulty.

Mix of question types:
- {max(1, num_questions - 2)} multiple choice questions (MCQ) with 4 options (A, B, C, D)
- {min(2, num_questions - 1)} short answer questions

Return ONLY a JSON array:
[
  {{
    "id": 1,
    "question": "What is...?",
    "type": "mcq",
    "options": [
      {{"label": "A", "text": "Option 1"}},
      {{"label": "B", "text": "Option 2"}},
      {{"label": "C", "text": "Option 3"}},
      {{"label": "D", "text": "Option 4"}}
    ],
    "correct_answer": "B",
    "explanation": "Because..."
  }},
  {{
    "id": 2,
    "question": "Explain...",
    "type": "short_answer",
    "options": [],
    "correct_answer": "The answer is...",
    "explanation": "This is because..."
  }}
]

Return ONLY valid JSON."""

    response = await groq_client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are an educational quiz generator. Return only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=4000,
    )

    return _extract_json(response.choices[0].message.content)


async def evaluate_quiz(
    questions: list[dict],
    answers: list[dict],
) -> dict:
    """Evaluate quiz answers using AI for short-answer questions."""
    results = []
    score = 0

    # Build answer map
    answer_map = {a["question_id"]: a["user_answer"] for a in answers}

    for q in questions:
        qid = q["id"]
        user_answer = answer_map.get(qid, "")
        correct_answer = q["correct_answer"]
        is_correct = False

        if q["type"] == "mcq":
            is_correct = user_answer.strip().upper() == correct_answer.strip().upper()
        else:
            # For short answer, use AI to evaluate
            eval_prompt = f"""Question: {q['question']}
Correct answer: {correct_answer}
Student answer: {user_answer}

Is the student's answer correct or substantially correct? Reply with ONLY a JSON object:
{{"is_correct": true/false, "explanation": "brief explanation"}}"""

            eval_response = await groq_client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": "You are a fair quiz grader. Return only valid JSON."},
                    {"role": "user", "content": eval_prompt},
                ],
                temperature=0.1,
                max_tokens=200,
            )
            eval_result = _extract_json(eval_response.choices[0].message.content)
            is_correct = eval_result.get("is_correct", False)

        if is_correct:
            score += 1

        results.append({
            "question_id": qid,
            "question": q["question"],
            "user_answer": user_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "explanation": q.get("explanation", ""),
        })

    total = len(questions)
    percentage = round((score / total * 100) if total > 0 else 0, 1)

    if percentage >= 90:
        feedback = "🎯 Excellent! You've mastered this topic!"
    elif percentage >= 70:
        feedback = "👍 Good job! Review the missed questions to solidify your understanding."
    elif percentage >= 50:
        feedback = "📚 Decent effort! Spend more time on this topic before moving on."
    else:
        feedback = "📖 This topic needs more work. Re-read your notes and try again."

    return {
        "score": score,
        "total": total,
        "percentage": percentage,
        "results": results,
        "feedback": feedback,
    }


async def chat(
    message: str,
    history: list[dict] = None,
    context: str = "",
) -> dict:
    """AI study assistant chat."""
    system_prompt = f"""You are an AI study assistant. Help students with their studies.
Be encouraging, clear, and educational. Use examples when explaining concepts.
If the student asks about study techniques, give evidence-based advice.

{f'CONTEXT about the student: {context}' if context else ''}

At the end of your response, suggest 2-3 follow-up questions the student might want to ask.
Format suggestions as a JSON array in a special tag: <suggestions>["q1", "q2", "q3"]</suggestions>"""

    messages = [{"role": "system", "content": system_prompt}]
    if history:
        for h in history[-10:]:  # Keep last 10 messages for context
            messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": message})

    response = await groq_client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.7,
        max_tokens=2000,
    )

    reply = response.choices[0].message.content

    # Extract suggestions
    suggestions = []
    sugg_match = re.search(r"<suggestions>(.*?)</suggestions>", reply, re.DOTALL)
    if sugg_match:
        try:
            suggestions = json.loads(sugg_match.group(1))
        except json.JSONDecodeError:
            pass
        reply = reply[: sugg_match.start()].strip()

    return {
        "message": reply,
        "suggestions": suggestions,
    }


async def extract_syllabus_from_text(text: str) -> dict:
    """Extract syllabus structured data from raw document text using AI."""
    prompt = f"""You are an expert curriculum parser. Analyze the following document text and extract the syllabus structure.

DOCUMENT TEXT:
{text}

Extract the main subject name and all the topics.
For each topic, assign an estimated time to study (in hours, typically 1 to 5), a difficulty (1-5), and a priority (1-5).
If there are subtopics mentioned, list them.

Return ONLY a JSON object in this format:
{{
  "subject_name": "Name of Subject",
  "topics": [
    {{
      "name": "Topic 1",
      "estimated_hours": 2.0,
      "difficulty": 3,
      "priority": 4,
      "subtopics": [
        {{"name": "Subtopic A", "estimated_hours": 1.0, "difficulty": 3}}
      ]
    }}
  ]
}}

Return ONLY valid JSON.
"""

    response = await groq_client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a data extraction AI. Return only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=4000,
    )

    return _extract_json(response.choices[0].message.content)
