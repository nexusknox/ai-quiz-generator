import csv
import io

from scoring import calculate_score, missed_questions, results_csv

QUIZ = [
    {"question": "2 + 2?", "options": ["3", "4", "5", "6"], "correct_answer": "4", "explanation": "Basic sum."},
    {"question": "Capital of Kenya?", "options": ["Mombasa", "Kisumu", "Nairobi", "Nakuru"],
     "correct_answer": "Nairobi", "explanation": "Nairobi is the capital."},
]


def test_score_and_missed():
    answers = ["4", "Mombasa"]
    assert calculate_score(QUIZ, answers) == 1
    missed = missed_questions(QUIZ, answers)
    assert [q["question"] for q in missed] == ["Capital of Kenya?"]
    assert sorted(missed[0]["options"]) == sorted(QUIZ[1]["options"])
    assert QUIZ[1]["options"] == ["Mombasa", "Kisumu", "Nairobi", "Nakuru"]  # original untouched


def test_results_csv():
    rows = list(csv.DictReader(io.StringIO(results_csv("Mixed", QUIZ, ["4", "Mombasa"]))))
    assert [r["result"] for r in rows] == ["correct", "wrong"]
    assert rows[1]["correct_answer"] == "Nairobi"


def test_csv_neutralises_spreadsheet_formulas():
    # Regression: AI-written text starting with = + - @ was written as-is, so opening the
    # CSV in Excel or Google Sheets would run it as a formula (CSV injection).
    quiz = [{"question": '=HYPERLINK("http://example.com","click")', "options": ["@SUM(1)", "b", "c", "d"],
             "correct_answer": "+1", "explanation": "-2+3"}]
    rows = list(csv.reader(io.StringIO(results_csv("=topic", quiz, ["@SUM(1)"]))))
    topic, _, question, your_answer, correct, _, explanation = rows[1]
    for cell in (topic, question, your_answer, correct, explanation):
        assert cell.startswith("'"), cell
    assert question == '\'=HYPERLINK("http://example.com","click")'  # text kept, only prefixed


def test_csv_leaves_ordinary_text_alone():
    rows = list(csv.reader(io.StringIO(results_csv("Maths", QUIZ, ["4", None]))))
    assert rows[1][2] == "2 + 2?" and rows[2][3] == ""
