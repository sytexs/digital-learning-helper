# Digital Learning Helper

CSCI250 Final Project (Digital Agora) by Nathan Campos.

A small Flask web app that helps a student study one PDF with the Gemini API
(`google-genai`, model `gemini-3.5-flash-lite`):

1. **Upload and Summary**: upload a PDF and get a short summary and its 5 key points.
2. **Ask the Helper**: ask questions about the document. Answers come only from the document and end
   with where in it they come from. Follow-up questions work, and if the answer is not in the document,
   the helper says so.
3. **Quiz Me**: one click makes 5 multiple-choice questions from the document (structured output with a
   Pydantic model). Click **Show answer** under a question to see its answer.

## How to run it

You need Python 3.10 or newer and a Gemini API key. Open a terminal in this folder (the one with
`app.py`) and run these commands, with your key in place of `your-key`.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:GOOGLE_API_KEY="your-key"
.venv\Scripts\python app.py
```

**macOS / Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export GOOGLE_API_KEY="your-key"
.venv/bin/python app.py
```

Then open http://127.0.0.1:5001 in your browser. To stop the app, press Ctrl+C in the terminal.

If Windows says `python` is not found, use `py` instead of `python` in the first command.

## How to use it

1. Click **Choose File**, pick a PDF of about 20 pages or fewer, and click **Upload**.
   For a quick test, use `sample/machine-learning-basics.pdf` from this repository.
2. Type a question under **Ask the Helper** and click **Ask**.
3. Click **Quiz Me**, then **Show answer** under any question. You can also ask the helper about the
   quiz, for example: "Why is the answer to question 3 correct?"

## Files

| File | What it does |
| --- | --- |
| `app.py` | The Flask routes and the Gemini calls |
| `templates/index.html` | The web page |
| `static/script.js` | Sends the PDF and the questions to Flask with `fetch()` and shows the replies |
| `static/style.css` | The look of the page |
| `requirements.txt` | The Python packages |
| `sample/machine-learning-basics.pdf` | A 10-page PDF to test with |

The app keeps the uploaded PDF in `uploads/document.pdf` and the chat in memory: one user at a time,
no database and no logins.

## Sample PDF

`sample/machine-learning-basics.pdf` is pages 265–274 of *Principles of Data Science* (OpenStax,
©2025 Rice University): the Chapter 6 opening and section 6.1, "What Is Machine Learning?".
Textbook content produced by OpenStax is licensed under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Only these 10 pages were kept;
they are otherwise unchanged. Access for free at
[openstax.org](https://openstax.org/details/books/principles-data-science).
