import json
import os
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from google import genai


def evaluate_submission(submission):
    answers = list(
        submission.answers.select_related("question").order_by("question__order")
    )
    if not answers:
        raise ValueError("This submission has no questions to evaluate.")

    questions = [
        {
            "question_id": answer.question_id,
            "title": answer.question.title,
            "description": answer.question.description,
            "max_marks": float(answer.question.max_marks),
            "student_answer": answer.answer,
        }
        for answer in answers
    ]

    prompt = f"""
    You are a strict but fair exam tutor. Evaluate each student answer against
    its question and maximum marks. Award partial credit where deserved and
    write a short, specific remark explaining the mark. A blank answer gets 0.

    Return only valid JSON in this shape, with exactly one entry per question:
    {{"evaluations": [{{"question_id": <int>, "mark": <number>, "remark": "<text>"}}]}}

    Questions and student answers:
    {json.dumps(questions)}
    """

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=[prompt],
        config={"response_mime_type": "application/json"},
    )

    try:
        raw = json.loads(response.text)
    except (TypeError, json.JSONDecodeError):
        raise ValueError("The AI evaluation could not be read.")

    if not isinstance(raw, dict) or not isinstance(raw.get("evaluations"), list):
        raise ValueError("The AI evaluation could not be read.")

    max_marks = {answer.question_id: answer.question.max_marks for answer in answers}
    results = {}
    for item in raw["evaluations"]:
        if not isinstance(item, dict):
            raise ValueError("The AI evaluation could not be read.")
        question_id = item.get("question_id")
        if isinstance(question_id, bool) or question_id not in max_marks:
            raise ValueError("The AI evaluation referenced an unknown question.")
        if question_id in results:
            raise ValueError("The AI evaluation graded a question twice.")
        try:
            if isinstance(item.get("mark"), bool):
                raise InvalidOperation
            mark = Decimal(str(item["mark"]))
        except (KeyError, InvalidOperation):
            raise ValueError("The AI evaluation returned an invalid mark.")
        if not mark.is_finite() or mark < 0 or mark > max_marks[question_id]:
            raise ValueError("The AI evaluation returned a mark outside the allowed range.")
        remark = item.get("remark")
        results[question_id] = {
            "mark": mark.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            "remark": remark if isinstance(remark, str) else "",
        }

    if results.keys() != max_marks.keys():
        raise ValueError("The AI evaluation did not grade every question.")

    return results
