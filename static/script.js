// Digital Learning Helper: sends the PDF and the questions to the Flask app with fetch() and shows the replies.

const summary = document.getElementById('summary');
const chatLog = document.getElementById('chat-log');
const quiz = document.getElementById('quiz');

// Sends a POST request to the app. Returns its JSON, or throws the error message the app sent.
async function post(url, body, headers = {}) {
  const response = await fetch(url, {method: 'POST', body, headers});
  const data = await response.json().catch(() => ({error: `the server answered ${response.status}`}));
  if (!response.ok) throw new Error(data.error);
  return data;
}

// Runs one request. While Gemini works, the button is off (one click = one request)
// and the output shows a waiting message; if something fails, the output shows the error.
async function run(button, output, waitingText, work) {
  button.disabled = true;
  output.textContent = waitingText;
  try {
    await work();
  } catch (error) {
    output.textContent = 'Error: ' + error.message;
  } finally {
    button.disabled = false;
  }
}

// 1. Upload and Summary
document.getElementById('upload-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const form = new FormData();
  form.append('pdf', document.getElementById('pdf').files[0]);
  chatLog.replaceChildren();  // a new document starts a new chat and a new quiz
  quiz.replaceChildren();
  run(event.target.querySelector('button'), summary, 'Reading your PDF...', async () => {
    summary.textContent = (await post('/api/upload', form)).summary;
  });
});

// 2. Ask the Helper
document.getElementById('ask-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const input = document.getElementById('question');
  const question = input.value;
  input.value = '';
  addMessage('you', question);
  const answer = addMessage('helper', '');
  run(event.target.querySelector('button'), answer, 'Thinking...', async () => {
    const data = await post('/api/ask', JSON.stringify({question}), {'Content-Type': 'application/json'});
    answer.textContent = data.answer;
  });
});

// Adds one message to the chat and returns it.
function addMessage(who, text) {
  const message = document.createElement('p');
  message.className = who;
  message.textContent = text;
  chatLog.append(message);
  return message;
}

// 3. Quiz Me
document.getElementById('quiz-button').addEventListener('click', (event) => {
  run(event.target, quiz, 'Writing your quiz...', async () => {
    const data = await post('/api/quiz');
    quiz.replaceChildren(...data.questions.map(showQuestion));
  });
});

// Shows one quiz question with its choices A-D and a "Show answer" button (a <details> element).
function showQuestion(q, i) {
  const item = document.createElement('div');
  item.className = 'question';

  const title = document.createElement('p');
  title.textContent = `${i + 1}. ${q.question}`;

  const choices = document.createElement('ol');
  choices.type = 'A';
  for (const choice of q.choices) {
    const li = document.createElement('li');
    li.textContent = choice;
    choices.append(li);
  }

  const reveal = document.createElement('details');
  const button = document.createElement('summary');
  button.textContent = 'Show answer';
  const index = q.choices.indexOf(q.answer);
  const answer = document.createElement('p');
  answer.textContent = 'Answer: ' + (index >= 0 ? 'ABCD'[index] + '. ' : '') + q.answer;
  const why = document.createElement('p');
  why.textContent = q.explanation;
  reveal.append(button, answer, why);

  item.append(title, choices, reveal);
  return item;
}
