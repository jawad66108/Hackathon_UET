# CONTRACT - AI Notes Summarizer (EXAMPLE)

> STATUS: EXAMPLE. It matches the working dry-run app and shows the format. On competition day, Prompt 2 in PROMPTS.md produces a new contract: overwrite this whole file with it.
> This file is the ONLY thing the frontend and the backend share. Change it only after both people agree, and log the change in section 10.

## 1. Idea
- Name: AI Notes Summarizer
- One line: a student pastes class notes and gets a short summary.
- User input -> AI output: pasted notes (text) -> a 2-3 line summary (text).
- AI integration: the page sends the notes to our Lambda, the Lambda calls the Groq LLM, and the summary is shown on the same page.

## 2. Fixed stack (do not change)
- Frontend: plain HTML + CSS + JavaScript, NO npm, NO build step, NO framework. Files live in frontend/ and are hosted by AWS Amplify (auto-deploys from GitHub main). Live link: https://hackathon-uet.amplify.app
- Backend: ONE AWS Lambda function in Python 3, standard library only (urllib, json, os), no pip packages. It has a public Function URL (auth NONE) in region ap-southeast-2 that already exists: https://l73nb3ulkc5i45jiz4lgy5pkwy0aztue.lambda-url.ap-southeast-2.on.aws/
- AI: Groq API (OpenAI-compatible, https://api.groq.com/openai/v1/chat/completions), model openai/gpt-oss-20b. The API key lives only in the Lambda environment variable GROQ_API_KEY. Requests must send the header User-Agent: Mozilla/5.0, otherwise Groq returns 403.
- CORS is configured on the Function URL (origin *, header content-type, method POST). The Python code must NOT add CORS headers.
- ONE endpoint only. If the app has more than one AI feature, add an "action" field to the request to choose the feature.
- No database, login, file upload or extra AWS services in the core build.

## 3. Files and owners

```
Hackathon_UET/
  frontend/                 FRONTEND only
    index.html              page with input box, button and output box (CSS and JS inside)
  backend/                  BACKEND only
    lambda_function.py      Lambda code (pasted into the Lambda console to deploy)
    sample_event.json       Lambda test event (same as the example request below)
  README.md                 FRONTEND (written on the day)
  docs/                     FRONTEND (slides, notes)
  amplify.yml               BACKEND (do not edit during the event)
  CONTRACT.md               SHARED (this file)
  PROMPTS.md                SHARED (do not edit during the event)
```

## 4. API contract

- Method: POST
- URL: https://l73nb3ulkc5i45jiz4lgy5pkwy0aztue.lambda-url.ap-southeast-2.on.aws/
- Headers: Content-Type: application/json

**Request body (JSON)**

| field | type | required | rules |
|---|---|---|---|
| text | string | yes | 1 to 6000 characters, plain text |

**Success response (HTTP 200)**

| field | type | meaning |
|---|---|---|
| summary | string | the AI summary, 2-3 short lines |

**Error response (HTTP 400 or 500)**: always `{"error": "<short message>"}`
- 400: `text` is missing, not a string, empty, or longer than 6000 characters.
- 500: the AI service failed, timed out, or is busy.

Example request:

```json
{"text": "Photosynthesis is the process by which plants use sunlight, water and carbon dioxide to make glucose and oxygen. It happens in the chloroplasts, which contain chlorophyll."}
```

Example success response:

```json
{"summary": "Plants turn sunlight, water and carbon dioxide into glucose and oxygen. This happens in the chloroplasts, using chlorophyll."}
```

Example error response (400):

```json
{"error": "Please paste some notes first."}
```

## 5. Frontend spec
- Title: "AI Notes Summarizer", with a one-line description under it.
- Element ids: `notes-input` (textarea), `summarize-btn` (main button), `sample-btn` ("Try sample" button), `status-text` (small text for loading and error messages), `result-box` (the summary), `copy-btn` ("Copy result" button).
- Flow: user pastes notes (or clicks Try sample) -> clicks Summarize -> button disabled and status "Summarizing..." -> the summary appears in `result-box`.
- States: empty (status "Please paste some notes first.", no request is sent), loading, success, error (show the `error` text from the server in `status-text`).
- Request sent: {"text": <value of notes-input>}.
- Mock response (used while USE_MOCK = true): the example success response in section 4.

## 6. Backend spec
- Model: openai/gpt-oss-20b.
- Instruction sent to the AI: "Summarize the following notes in 2-3 short lines in simple English. Reply with the summary only." followed by a blank line, "Notes:", and the text.
- Validation: `text` must be a non-empty string of at most 6000 characters, otherwise 400 with {"error": "..."}.
- Output: return {"summary": <AI reply, trimmed>}.
- Errors: any AI failure, timeout, empty answer or Groq 429 -> 500 with {"error": "The AI is busy. Please try again."}.

## 7. Naming rules
- JSON keys: lowercase snake_case.
- HTML ids: kebab-case, exactly as listed in section 5.
- Python: snake_case. JavaScript: camelCase. Function names inside each side are private and do not need to match the other side.
- Never rename a JSON field without changing this file first.

## 8. Definition of done

Backend
- [ ] Lambda console Test with `sample_event.json` returns statusCode 200 and a `summary`.
- [ ] Empty `text` returns 400 with `error`.
- [ ] PowerShell `Invoke-RestMethod` against the Function URL returns the same shape.
- [ ] Timeout is 30 seconds, `GROQ_API_KEY` is set, and the code is committed in `backend/lambda_function.py`.

Frontend
- [ ] Works in mock mode by double-clicking `frontend/index.html`.
- [ ] Empty, loading, success and error states are all tested.
- [ ] Looks fine at phone width.

Integration
- [ ] `USE_MOCK = false`, and the live Amplify link returns a real summary, tested on mobile data.

## 9. Facts for README and slides
- Problem: students have long notes and little time to revise.
- Solution: paste the notes, get an AI summary in seconds.
- AWS services: Amplify (hosts the page), Lambda (runs the backend logic), Lambda Function URL (public HTTPS endpoint).
- AI: Groq LLM (openai/gpt-oss-20b) called from Lambda, so the key never reaches the browser.
- Security: the API key is stored only in a Lambda environment variable, not in the repo.

## 10. Change log

| time | change | agreed by |
|---|---|---|
| - | initial contract | both |
