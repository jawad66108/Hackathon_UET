# PROMPTS.md - Hackathon Prompt Kit (team of 2, 2 hours)

Reusable on any chat or account. If you hit a message limit, open a new chat and paste the prompt you need from this file.

**How to use a prompt:** copy the block, replace every [BRACKET] with your own text, paste it into a NEW chat. One chat per role. Never mix roles in one chat.

**Roles**
- BACKEND person: Lambda, Groq AI call, AWS, demo video. Owns `backend/` and `amplify.yml`.
- FRONTEND person: web page, README, slides. Owns `frontend/`, `docs/` and `README.md`.

**Our pipeline (already built and tested)**
Browser -> Amplify page (`frontend/`) -> Lambda Function URL -> Lambda (`backend/lambda_function.py`) -> Groq AI -> answer back to the page.

Contents: 1 Plan | 2 Golden rules | 3 Prompts 1-8 | 4 Fix table | 5 Checklists

---

## 1. The plan (2 hours, adjust to the real time)

| Time | BACKEND person | FRONTEND person |
|---|---|---|
| 0:00-0:15 | Read the problem together, brainstorm, pick ONE idea. Prompt 1 only if stuck. | Same |
| 0:15-0:25 | Run Prompt 2 (Blueprint). Save the result as `CONTRACT.md`, push it, and paste a copy in WhatsApp. | `git pull` (or copy from WhatsApp). Read CONTRACT.md. |
| 0:25-1:05 | Prompt 3 (Backend). Deploy to Lambda and test. | Prompt 4 (Frontend). Build with mock data first. |
| every 15 min | commit + pull + push, then WhatsApp "pushed" | Same |
| 1:05-1:15 | MERGE: frontend sets `USE_MOCK = false`, pushes, both test the live link. | Same |
| 1:15-1:40 | Fix bugs (Prompt 5). Record the demo video (Prompt 8). | README and slides (Prompt 7). Polish the UI. |
| 1:40-1:55 | Judge prep (Prompt 6). Practice the 2-minute pitch. | Same |
| 1:55-2:00 | Final checks (section 5). STOP coding. | Same |

If the live link does not work by 1:15, stop adding features and fix only the pipeline (section 4).

---

## 2. Golden rules

1. CONTRACT.md is the ONLY thing the two halves share. Function names, file internals and styling can be different. The URL, JSON field names and error format must match exactly.
2. Edit only your own folder. Then Git never conflicts.
3. Never change CONTRACT.md alone. Send "CONTRACT CHANGE: ..." on WhatsApp first, both people update their chat, then log it in section 10 of CONTRACT.md.
4. Never put an API key in a chat, in code, or on GitHub. The key lives only in the Lambda environment variable `GROQ_API_KEY`.
5. Every ~15 minutes run this routine (change `backend` to your own folder), then WhatsApp "pushed":

   ```
   git add backend
   git commit -m "backend: what you did"
   git pull --no-edit
   git push
   ```

6. Amplify redeploys on every push. Frontend: open `frontend/index.html` in the browser and click through before you push.
7. Backend: after every Lambda deploy, commit `backend/lambda_function.py` so the repo matches what is running.
8. Each of you must be able to explain your own code to the judges. Use Prompt 6.

---

## 3. The prompts

### Prompt 1 - Idea shortlist (BOTH, optional: only if you are stuck after 10 minutes)

````text
You are a hackathon mentor. We are a team of 2 and have 2 hours to build a small web app.

PROBLEM STATEMENT:
[PASTE THE PROBLEM STATEMENT]

OUR STACK (fixed): a static web page (HTML/CSS/JS) calls one AWS Lambda function (Python), which calls an LLM API (Groq). Hosted on AWS Amplify + Lambda.

TASK: suggest 3 different ideas. Every idea must follow this pattern:
the user types or pastes something in OUR page -> our Lambda calls the LLM -> the AI result is shown on our page.

Hard limits for every idea (2 hours, 2 people):
- 1 page (2 at most), 1 backend endpoint, no login, no database, no file upload, no payments, no image or voice features.
- It must clearly solve the problem statement for a real user.
- It must be demo-able in under 2 minutes with sample data.

For each idea give: name, one-line pitch, what the user inputs, what the AI returns, why judges will like it (impact + AI + cloud), main risk, build time estimate.
Then pick the best one and explain why in 2 lines.
````

### Prompt 2 - Blueprint (BACKEND person, once per idea)

The answer is your new CONTRACT.md. Save it in the repo root (overwrite the old one), push it, and paste a copy in WhatsApp.
If the blueprint is too big, reply "Cut it to the smallest demo-able version" and let it regenerate.

````text
You are a senior engineer planning a 2-hour hackathon build for a team of 2. The two people will build in PARALLEL in two separate AI chats that cannot talk to each other, so your output is the ONLY thing that keeps them in sync. Be precise, minimal and consistent.

PROBLEM STATEMENT:
[PASTE THE PROBLEM STATEMENT]

OUR CHOSEN IDEA:
[3-5 LINES: who the user is, what they type in, what the AI should give back]

TEAM:
- FRONTEND person: web page, README, slides.
- BACKEND person: Lambda function, AI call, AWS, demo video.

FIXED STACK (do not change it or suggest alternatives):
- Frontend: plain HTML + CSS + JavaScript, NO npm, NO build step, NO framework. Files live in frontend/ and are hosted by AWS Amplify (auto-deploys from GitHub main). Live link: https://hackathon-uet.amplify.app
- Backend: ONE AWS Lambda function in Python 3, standard library only (urllib, json, os), no pip packages. It has a public Function URL (auth NONE) in region ap-southeast-2 that already exists: https://l73nb3ulkc5i45jiz4lgy5pkwy0aztue.lambda-url.ap-southeast-2.on.aws/
- AI: Groq API (OpenAI-compatible, https://api.groq.com/openai/v1/chat/completions), model openai/gpt-oss-20b. The API key lives only in the Lambda environment variable GROQ_API_KEY. Requests must send the header User-Agent: Mozilla/5.0, otherwise Groq returns 403.
- CORS is configured on the Function URL (origin *, header content-type, method POST). The Python code must NOT add CORS headers.
- ONE endpoint only. If the app has more than one AI feature, add an "action" field to the request to choose the feature.
- No database, login, file upload or extra AWS services in the core build.

SCOPE RULES: one page (two at most), at most 2 AI features, and each person must be able to finish in about 40 minutes. Prefer ONE file frontend/index.html with the CSS and JavaScript inside it. Cut everything that is not needed for the demo.

OUTPUT: one complete CONTRACT.md inside ONE code block that starts and ends with four backticks. Inside it, show JSON examples indented by 4 spaces (no nested code fences). Use EXACTLY these sections:

# CONTRACT - <app name>
## 1. Idea (name, one line, user input -> AI output, how the AI is integrated inside our app)
## 2. Fixed stack (copy the FIXED STACK list above word for word)
## 3. Files and owners (a tree of every file, each marked FRONTEND or BACKEND. frontend/ files are FRONTEND; backend/ files (lambda_function.py, sample_event.json) are BACKEND; README.md and docs/ are FRONTEND; amplify.yml is BACKEND; CONTRACT.md and PROMPTS.md are SHARED)
## 4. API contract (method, URL, headers; request JSON with every field, type, required/optional and limits; success response JSON (200) with every field and type; error response always {"error": "<message>"} with status 400 for bad input and 500 for AI or server failure; one realistic full example request and response, which is used for mock data and for testing; one example error response)
## 5. Frontend spec (page sections, element ids, user flow, UI states: empty, loading, success, error; a "Try sample" button; the exact mock response object)
## 6. Backend spec (the exact instruction text sent to the AI, input validation and maximum length, how to parse the AI output, error handling)
## 7. Naming rules (JSON keys snake_case, HTML ids kebab-case, Python snake_case, JavaScript camelCase; function names inside each side are private)
## 8. Definition of done (short checklists for backend, frontend, and integration)
## 9. Facts for README and slides (problem, solution, AWS services used and why, where the AI is used)
## 10. Change log (a table with columns: time | change | agreed by; first row "initial contract")

After the code block add at most 6 lines: the demo flow in order (what we click and what the judges see), the 3 biggest risks, and ONE optional stretch feature that would add another AWS service (for example saving history in DynamoDB), clearly marked STRETCH and not part of the contract.
Do not write any application code.
````

### Prompt 3 - Backend (BACKEND person)

````text
ROLE: You are the BACKEND developer in a 2-person hackathon team (2-hour build). My teammate builds the frontend in a SEPARATE chat and our AIs cannot talk to each other. The CONTRACT below is the ONLY interface between our halves. Follow it exactly: URL, field names, types, status codes and error format. Do not rename, add or remove fields. If you think the contract has a problem, do not work around it silently: write "CONTRACT CHANGE REQUEST: <what and why>" at the very top of your answer so I can tell my teammate.

YOU OWN ONLY: backend/lambda_function.py and backend/sample_event.json. Do not write frontend code.

TECH RULES (these come from problems we already hit):
1. AWS Lambda, Python 3, STANDARD LIBRARY ONLY (urllib.request, json, os, base64). No requests, no pip packages.
2. Entry point: lambda_handler(event, context) in lambda_function.py.
3. The event can come from the Lambda console Test (a dict that already contains the fields) OR from the Function URL (event["body"] is a JSON string, base64-encoded when event.get("isBase64Encoded") is true). Handle both.
4. Return {"statusCode": <int>, "body": json.dumps(<dict>)} for success AND for errors. Do NOT add CORS headers: the Function URL already does that, and doing both breaks the browser.
5. Call Groq at https://api.groq.com/openai/v1/chat/completions with the model named in the contract. Headers: Authorization: Bearer <key>, Content-Type: application/json, User-Agent: Mozilla/5.0 (without this Groq returns 403). Use urllib timeout=25.
6. Read the key ONLY from os.environ["GROQ_API_KEY"]. Never hardcode, print, log or return it.
7. Validate the input exactly as the contract says (missing, wrong type, empty, too long, unknown action). Bad input -> 400 with {"error": "..."}. Wrap the AI call in try/except: any failure, an empty AI answer, or Groq 429 -> 500 with a short friendly {"error": "..."} (no stack trace, no secrets).
8. If the contract needs structured output (for example a quiz as JSON), tell the model to reply with JSON only, then parse defensively: remove any markdown code fences, take the text from the first { to the last }, json.loads it, and return the 500 error if that still fails. Return exactly the fields in the contract.
9. Use print() for short debug lines (they show in the Lambda test log and in CloudWatch). Never print the key or the full user text.
10. Keep the code short and readable, with small helper functions and simple comments, because I must explain every part to the judges.

CONTRACT:
[PASTE THE WHOLE CONTRACT.md HERE]

YOUR ANSWER, IN THIS ORDER, with no introduction and no closing summary:
1. backend/lambda_function.py (complete file, no "..." placeholders).
2. backend/sample_event.json (the contract's example request, for the Lambda console Test).
3. A PowerShell test using Invoke-RestMethod against the Function URL, with the JSON body in a here-string (@' ... '@) so quotes inside the text do not break it. Not curl.
4. A deploy checklist: paste the code in the Lambda console and click Deploy, GROQ_API_KEY is set, Timeout is 30 seconds, run Test with sample_event.json.
5. "Explain to judges": 5 short bullets on what the code does, in simple English.
6. Anything in the contract you could not satisfy.
````

### Prompt 4 - Frontend (FRONTEND person)

````text
ROLE: You are the FRONTEND developer in a 2-person hackathon team (2-hour build). My teammate builds the backend (AWS Lambda) in a SEPARATE chat and our AIs cannot talk to each other. The CONTRACT below is the ONLY interface between our halves. Use the exact URL, field names, types and error format from it. Do not rename, add or remove fields. If you think the contract has a problem, write "CONTRACT CHANGE REQUEST: <what and why>" at the very top of your answer so I can tell my teammate.

YOU OWN ONLY the files in frontend/ that the contract lists (usually just frontend/index.html with the CSS and JavaScript inside it). Do not write backend code.

TECH RULES:
1. Plain HTML, CSS and JavaScript only. NO npm, NO build step, NO React/Vue, NO framework that needs compiling. The files are hosted as static files by AWS Amplify from the frontend/ folder, so index.html must be inside frontend/ and files link to each other with relative paths.
2. At the top of the script put:
   const API_URL = "<the Function URL from the contract>";
   const USE_MOCK = true;
   While USE_MOCK is true, do NOT call the network: wait about 800 ms, then return the contract's example SUCCESS response, so the page works before the backend is ready. Add a comment: "set USE_MOCK = false when the backend is ready".
3. Real call: fetch(API_URL, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(<request exactly as in the contract>)}). Wrap res.json() in try/catch. If the response is not OK, show data.error if it exists, otherwise "Something went wrong. Please try again." Never show raw errors or stack traces.
4. UI: clean modern look, readable font, works on a phone, one big obvious primary button, a title and a one-line description. States: empty-input check (no request is sent), loading (button disabled and "Working..." text), success, error. Add a "Try sample" button that fills the input with the contract's example. Add a "Copy result" button if the output is text.
5. Use the element ids named in the contract. Put server text on the page with textContent, never innerHTML.
6. No API keys anywhere in the frontend code.
7. Keep the code short, with simple comments in plain English, because I must explain it to the judges.

CONTRACT:
[PASTE THE WHOLE CONTRACT.md HERE]

YOUR ANSWER, IN THIS ORDER, with no introduction and no closing summary:
1. Every file in frontend/ in full, each under a heading with its path (no "..." placeholders).
2. How to test: double-click frontend/index.html (mock mode), then what to change to go live (USE_MOCK = false).
3. "Explain to judges": 5 short bullets on how the page works.
4. Anything in the contract you could not satisfy.
````

### Prompt 5 - Fix a mismatch (either person)

````text
We are a 2-person hackathon team. I am the [BACKEND / FRONTEND] person. The other half is built in a different chat, so I will paste the facts and you must decide who is wrong.

CONTRACT (the agreed interface):
[PASTE CONTRACT.md]

WHAT HAPPENS (fill in what you have):
- Where I see the problem: [browser page / browser console / Lambda test / PowerShell / Amplify build / git]
- Exact error text: [PASTE]
- Request being sent (browser F12 -> Network -> click the request -> Payload): [PASTE]
- Response received (Network -> Response, or the Lambda test output): [PASTE]
- My relevant code (only the part that sends or handles the request): [PASTE]

TASK:
1. Compare the request and response with the contract field by field and say which side breaks it: frontend, backend, or the contract itself.
2. Give the smallest possible fix for MY side only, as exact replacement code.
3. If the other side must change, write a 2-line message I can send them on WhatsApp.
4. If the contract itself must change, write the exact new lines for CONTRACT.md and the change log row.
Do not rewrite everything.
````

### Prompt 6 - Judge prep (BOTH, each with their own code)

````text
I must explain my part of this project to hackathon judges, and I did not write every line myself. Teach it to me fast.

PROJECT CONTRACT: [PASTE CONTRACT.md]
MY ROLE: [backend / frontend]
MY CODE: [PASTE MY FILES]

Give me:
1. A 60-second walkthrough of my code in simple English, in the order the code runs.
2. A line-by-line explanation of the 5 most important parts.
3. The 10 questions judges are most likely to ask about my part, each with a short answer I can say out loud. Include: why this AWS service, how the API key is protected, what happens if the AI fails, how it would scale, what we would add next.
4. Anything in my code that is weak or risky, and how to explain it honestly.
````

### Prompt 7 - README, slides, pitch (FRONTEND person)

````text
We built a hackathon project. Write our submission documents.

CONTRACT (describes the app): [PASTE CONTRACT.md]
LIVE LINK: [PASTE THE AMPLIFY LINK]
GITHUB REPO: [PASTE]
TEAM: [names and roles]
WHAT TO CREDIT:
- AI coding assistants we used: [e.g. ChatGPT, Claude, Gemini]
- AI inside the app: Groq API, model openai/gpt-oss-20b, called from AWS Lambda
- Template: we reused our own pre-tested starter pipeline (Amplify + Lambda Function URL + Groq call) prepared before the event. The idea-specific code was written during the event.

Write:
1. README.md with these sections: project title and one-line pitch; Problem; Solution; Live demo (link); How it works (a simple text diagram: Browser -> Amplify page -> Lambda Function URL -> Groq AI -> back to the page); AWS services used (Amplify, Lambda, Function URL, plus any others) with one line each on WHY; AI integration (where and how the AI is called inside our app); Tech stack; Security (the API key is stored in a Lambda environment variable and never in the repo); How to run locally; Team; AI Tools Credits (use this wording: "We used <tools> for code assistance. All code was reviewed and can be explained by the team.").
2. A 3-slide PowerPoint outline. Slide 1: Problem. Slide 2: Demo (what to click, in order). Slide 3: AWS architecture. For each slide: a title, at most 4 short bullets, and speaker notes.
3. A 2-minute pitch script split by time (0:00-0:20 problem, 0:20-1:20 live demo, 1:20-1:50 AWS and AI, 1:50-2:00 closing), written to be spoken aloud.
Keep the language simple and confident. Do not invent features we do not have.
````

### Prompt 8 - Demo video script (BACKEND person)

````text
Write a screen-recording script for a hackathon demo video.

APP (sections 1 and 4 of our contract): [PASTE]
LIVE LINK: [PASTE]
LENGTH: [60-90] seconds

Give me a table with 3 columns: time, what I do on screen, what I say (voice-over). Start with the problem in one sentence, show the live link, use the sample input, show the AI result, then quickly show the AWS console (the Amplify app and the Lambda function), and end with a one-line closing.
Add 3 tips to avoid mistakes while recording (for example: close other tabs, use sample data, record the live link and not localhost).
````

---

## 4. Fix table (errors we already hit, so you do not need to ask a chat)

| Symptom | Cause | Fix |
|---|---|---|
| Browser: "Failed to fetch" or a CORS error | Function URL CORS is wrong, or the Python code also adds CORS headers | Lambda -> Configuration -> Function URL -> Edit: allow origin `*`, allow headers `content-type`, allow methods `POST`, Save. Remove CORS headers from the Python code. |
| Lambda test: `HTTP Error 403: Forbidden` | Groq blocks Python's default user agent | Add the header `"User-Agent": "Mozilla/5.0"` to the request. |
| `Task timed out after 3.00 seconds` | Default Lambda timeout | Configuration -> General configuration -> Edit -> Timeout 30 sec. |
| `KeyError: 'GROQ_API_KEY'` | Environment variable missing or misspelled | Configuration -> Environment variables -> Edit. The name must be exactly `GROQ_API_KEY`. |
| Groq `401` | Wrong, deleted or space-padded key | Paste a fresh key in the Lambda environment variable. |
| Groq `404` / model not found | Model ID changed | List models (command below), pick a chat model, update the code and CONTRACT.md. |
| Groq `429` | Rate limit | Wait a minute, send less text, or swap in your teammate's key in the environment variable. |
| Page shows `undefined` or an empty result | JSON field mismatch | Compare the response (F12 -> Network -> Response) with CONTRACT.md. Use Prompt 5. |
| Amplify build fails with `npm install` / `package.json` | Amplify uses its saved console build settings | Amplify -> Settings -> Build -> Edit: Install command `echo "skip"`, Build command `echo "No build needed"`, Output directory `frontend`. Push again. |
| Live link shows 404 or a blank page | Wrong output folder | Output directory in the console must be `frontend`, and `amplify.yml` must say `baseDirectory: frontend`. Check that `frontend/index.html` is pushed. |
| Live link shows the old page | Still deploying, or cached | Wait for Deployments -> Succeeded, then press Ctrl+F5. |
| Redeploy is greyed out | It only works on succeeded deployments | Push an empty commit: `git commit --allow-empty -m "redeploy"` then `git push`. |
| `git push` rejected (behind) | Your teammate pushed first | `git pull --no-edit` then `git push`. |
| `git pull`: "Need to specify how to reconcile divergent branches" | Git setting missing | `git config --global pull.rebase false`, then pull again. |
| `fatal: not a git repository` | Wrong folder | `cd Hackathon_UET` |
| PowerShell: `Could not resolve host` with curl.exe | PowerShell breaks the JSON quotes | Use `Invoke-RestMethod` with a here-string body (see Prompt 3). |

List the Groq models (set the key first in the same terminal with `$env:GROQ_API_KEY="..."`):

```
python -c "import os,requests; r=requests.get('https://api.groq.com/openai/v1/models',headers={'Authorization':'Bearer '+os.environ['GROQ_API_KEY']}); print([m['id'] for m in r.json()['data']])"
```

---

## 5. Checklists

### Before the day (do once)
- [ ] Both laptops: Git, VS Code and Python installed, repo cloned, `git config --global pull.rebase false` run, one test push each.
- [ ] Teammate is a GitHub collaborator and has accepted the invite.
- [ ] Live link works: https://hackathon-uet.amplify.app (after the `frontend/` move the Amplify output directory must be `frontend`).
- [ ] Lambda timeout is 30 seconds, and `GROQ_API_KEY` holds a key that was never pasted in a chat. If it was: delete it in the Groq console, create a new one, update the Lambda environment variable.
- [ ] Teammate has their own Groq key saved privately as a backup (swap it into the Lambda environment variable if you hit a rate limit).
- [ ] PROMPTS.md saved on both phones (or sent to yourselves on WhatsApp).
- [ ] Phone hotspot ready, chargers packed, everyone logged in to AWS, GitHub and Groq.
- [ ] Re-read the rulebook for: the exact AI credit wording, what the submission needs, and whether pre-built templates are allowed with attribution.
- [ ] One timed dry run with the example CONTRACT.md (Prompts 3 and 4) to check the kit works for you.
- [ ] If you ever create a new Function URL, update it in Prompt 2 and in CONTRACT.md.

### Final checks (last 10 minutes)
- [ ] Live link works on a phone using mobile data.
- [ ] `USE_MOCK = false` in the pushed frontend code.
- [ ] No keys in the repo: `git grep -n "gsk_"` must print nothing.
- [ ] `backend/lambda_function.py` in the repo matches the deployed Lambda.
- [ ] README has: live link, problem, solution, AWS services, AI integration, team, AI tools credits.
- [ ] 3 slides ready. Demo video uploaded to Google Drive or YouTube (unlisted) and the link is in the README. Do not commit the video file to Git.
- [ ] 2-minute pitch practiced once with a timer.
- [ ] Backup: a screen recording of the working app on both phones, in case Wi-Fi or the live link fails.
