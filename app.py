import json
import sys
from django.conf import settings
from django.core.management import execute_from_command_line
from django.http import HttpResponse
from django.template import Context, Template
from django.urls import path

settings.configure(
    DEBUG=True,
    ROOT_URLCONF=__name__,
    SECRET_KEY="super-secret-key-for-quiz-brain-day-9",
    TEMPLATES=[
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": True,
        }
    ],
)

QUESTIONS = [
    {
        "text": "In Python, lists are mutable and can be modified after creation.",
        "answer": True,
        "topic": "Python Basics",
    },
    {
        "text": "Django follows the Model-View-Template (MVT) architectural pattern.",
        "answer": True,
        "topic": "Django Framework",
    },
    {
        "text": "HTTP GET requests are normally used when submitting sensitive login credentials.",
        "answer": False,
        "topic": "Web Fundamentals",
    },
    {
        "text": "In Python, a tuple can be changed in place after it is created.",
        "answer": False,
        "topic": "Python Basics",
    },
    {
        "text": "Django's CSRF token helps protect POST forms against cross-site request forgery.",
        "answer": True,
        "topic": "Web Security",
    },
    {
        "text": "In HTML, the <form> tag requires a method attribute to work at all.",
        "answer": False,
        "topic": "HTML5",
    },
]


def parse_bool_list(raw_json):
    if not raw_json:
        return []
    try:
        data = json.loads(raw_json)
        if isinstance(data, list):
            return [bool(x) for x in data]
    except (ValueError, TypeError):
        pass
    return []


def quiz_view(request):
    q_index = 0
    score = 0
    answers_given = []
    quiz_finished = False
    feedback = "Answer True or False to begin the quiz!"
    feedback_type = "info"

    if request.method == "POST":
        action = request.POST.get("action", "answer")
        if action == "restart":
            q_index = 0
            score = 0
            answers_given = []
            quiz_finished = False
            feedback = "Quiz restarted! Answer Question 1."
            feedback_type = "info"
        else:
            try:
                q_index = int(request.POST.get("q_index", "0"))
                score = int(request.POST.get("score", "0"))
            except ValueError:
                q_index = 0
                score = 0

            answers_given = parse_bool_list(request.POST.get("answers_json", "[]"))
            user_choice = request.POST.get("choice")

            if 0 <= q_index < len(QUESTIONS) and user_choice in ("true", "false"):
                chosen_bool = user_choice == "true"
                correct_bool = QUESTIONS[q_index]["answer"]
                answers_given.append(chosen_bool)

                if chosen_bool == correct_bool:
                    score += 1
                    feedback = f"Correct! Question {q_index + 1} answered right."
                    feedback_type = "win"
                else:
                    correct_label = "True" if correct_bool else "False"
                    feedback = f"Incorrect. Question {q_index + 1} answer was {correct_label}."
                    feedback_type = "lose"

                q_index += 1
                if q_index >= len(QUESTIONS):
                    quiz_finished = True
                    feedback = f"Quiz complete! You scored {score} out of {len(QUESTIONS)}."
                    feedback_type = "win" if score >= len(QUESTIONS) // 2 else "warn"

    current_question = QUESTIONS[q_index] if not quiz_finished else None
    question_number = min(q_index + 1, len(QUESTIONS))

    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Quiz Brain - Day 9 Django</title>
        <style>
            body { font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; text-align: center; margin-top: 50px; }
            .quiz-box { display: inline-block; background: #1e293b; padding: 34px; border-radius: 14px; width: 470px; box-shadow: 0 8px 25px rgba(0,0,0,0.45); border: 1px solid #334155; }
            h2 { color: #38bdf8; margin-top: 0; }
            .meta { display: flex; justify-content: space-between; font-size: 14px; color: #cbd5e1; margin-bottom: 16px; font-weight: bold; }
            .q-card { background: #0f172a; border: 1px solid #334155; border-radius: 10px; padding: 20px; margin: 14px 0; text-align: left; }
            .topic { font-size: 12px; color: #fbbf24; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px; }
            .q-text { font-size: 17px; line-height: 1.45; color: #f8fafc; }
            button { padding: 12px 24px; margin: 10px 6px 0 6px; border: none; border-radius: 8px; font-size: 15px; font-weight: bold; cursor: pointer; }
            .btn-true { background: #10b981; color: #052e16; }
            .btn-true:hover { background: #34d399; }
            .btn-false { background: #ef4444; color: #fff; }
            .btn-false:hover { background: #f87171; }
            .btn-restart { background: #3b82f6; color: #fff; }
            .btn-restart:hover { background: #60a5fa; }
            .msg { margin-top: 20px; padding: 13px; border-radius: 8px; font-size: 14px; font-weight: bold; }
            .info { background: rgba(56, 189, 248, 0.2); color: #bae6fd; }
            .win { background: rgba(16, 185, 129, 0.25); color: #6ee7b7; }
            .lose { background: rgba(239, 68, 68, 0.25); color: #fca5a5; }
            .warn { background: rgba(245, 158, 11, 0.25); color: #fcd34d; }
        </style>
    </head>
    <body>
        <div class="quiz-box">
            <h2>🧠 Quiz Brain</h2>

            <div class="meta">
                <span>Question: {{ question_number }} / {{ total_questions }}</span>
                <span>Score: {{ score }} / {{ total_questions }}</span>
            </div>

            {% if not quiz_finished and current_question %}
                <div class="q-card">
                    <div class="topic">{{ current_question.topic }}</div>
                    <div class="q-text">{{ current_question.text }}</div>
                </div>
            {% else %}
                <div class="q-card">
                    <div class="topic">Final Summary</div>
                    <div class="q-text">Your final score is <strong>{{ score }}</strong> out of <strong>{{ total_questions }}</strong>.</div>
                </div>
            {% endif %}

            <form method="POST">
                {% csrf_token %}
                <input type="hidden" name="q_index" value="{{ q_index }}">
                <input type="hidden" name="score" value="{{ score }}">
                <input type="hidden" name="answers_json" value="{{ answers_json }}">

                {% if not quiz_finished %}
                    <button type="submit" name="choice" value="true" class="btn-true">True</button>
                    <button type="submit" name="choice" value="false" class="btn-false">False</button>
                {% else %}
                    <button type="submit" name="action" value="restart" class="btn-restart">Play Again</button>
                {% endif %}
            </form>

            <div class="msg {{ feedback_type }}">{{ feedback }}</div>
        </div>
    </body>
    </html>
    """
    t = Template(html_content)
    c = Context({
        "q_index": q_index,
        "question_number": question_number,
        "total_questions": len(QUESTIONS),
        "score": score,
        "answers_json": json.dumps(answers_given),
        "current_question": current_question,
        "quiz_finished": quiz_finished,
        "feedback": feedback,
        "feedback_type": feedback_type,
        "request": request,
    })
    return HttpResponse(t.render(c))


urlpatterns = [
    path("", quiz_view),
]

if __name__ == "__main__":
    execute_from_command_line([sys.argv[0], "runserver"])