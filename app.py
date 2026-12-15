"""Digital Learning Helper: a Flask web app that summarizes one PDF, answers questions about it,
and quizzes the student on it with the Gemini API."""
import os

from flask import Flask, jsonify, render_template, request
from google import genai
from google.genai import errors, types
from pydantic import BaseModel

MODEL = 'gemini-3.5-flash-lite'
PDF_PATH = os.path.join('uploads', 'document.pdf')

# The system instruction for the chat.
RULES = ('You are a friendly tutor helping a student study one document (the PDF they uploaded). '
         'Answer only from the document, and end each answer with where in the document it comes '
         'from, in parentheses, like (Section 2.1) or (page 3). '
         'Do not add facts, examples, or labels that the document does not give. '
         'If the answer is not in the document, just say so, with no source. '
         'If the student asks for a kind of example the document does not have, say so, then give '
         'the closest example it does have and what the document uses it to show. '
         'You may also explain the quizzes you wrote in this chat. '
         'Use plain text, with no Markdown or LaTeX: write math like y = 2x + 1.')

# The first chat message, sent together with the PDF.
SUMMARY_PROMPT = ('Summarize this document in 3 or 4 sentences under the heading "Summary". '
                  'Then list its 5 key points under the heading "Key points", numbered 1 to 5. '
                  'Start directly with the heading "Summary", and leave out the section notes here.')

# The Quiz Me prompt. Gemini answers with JSON that matches the Question model below.
QUIZ_PROMPT = ('Write 5 multiple-choice questions about the main ideas of this document. '
               'Give each question 4 choices with exactly one correct answer. '
               'Copy the correct choice into "answer", and in "explanation" say in one sentence '
               'why it is correct, using the document.')


class Question(BaseModel):
    question: str
    choices: list[str]
    answer: str
    explanation: str


app = Flask(__name__)
client = genai.Client(api_key=os.environ.get('GOOGLE_API_KEY'),
                      http_options=types.HttpOptions(retry_options=types.HttpRetryOptions(attempts=5)))
chat = None  # the Gemini chat about the uploaded PDF, like game_state in Rock-Paper-Scissors


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload():
    """Saves the PDF, starts a new chat about it, and returns the summary and key points."""
    global chat
    f = request.files.get('pdf')
    if not f or not f.filename.lower().endswith('.pdf'):
        return jsonify(error='Please choose a PDF file.'), 400
    os.makedirs('uploads', exist_ok=True)
    f.save(PDF_PATH)
    with open(PDF_PATH, 'rb') as saved:
        pdf = types.Part.from_bytes(data=saved.read(), mime_type='application/pdf')
    chat = client.chats.create(model=MODEL, config=types.GenerateContentConfig(system_instruction=RULES))
    summary = chat.send_message([pdf, SUMMARY_PROMPT])
    return jsonify(summary=summary.text)


@app.route('/api/ask', methods=['POST'])
def ask():
    """Sends the student's question to the chat. The chat remembers the PDF and the earlier questions."""
    if chat is None:
        return jsonify(error='Upload a PDF first.'), 400
    question = request.get_json()['question']
    reply = chat.send_message(question)
    return jsonify(answer=reply.text)


@app.route('/api/quiz', methods=['POST'])
def quiz():
    """Makes 5 multiple-choice questions from the PDF, as JSON (structured output).
    The quiz is made in the same chat, so the student can ask about it afterwards."""
    if chat is None:
        return jsonify(error='Upload a PDF first.'), 400
    response = chat.send_message(QUIZ_PROMPT, config=types.GenerateContentConfig(
        system_instruction=RULES, response_mime_type='application/json', response_schema=list[Question]))
    return jsonify(questions=[q.model_dump() for q in response.parsed[:5]])


@app.errorhandler(errors.APIError)
def gemini_error(e):
    """Shows Gemini's error (for example, a wrong API key) on the page instead of a crash."""
    return jsonify(error=f'Gemini error {e.code}: {e.message}'), 500


if __name__ == '__main__':
    app.run(port=5001)
