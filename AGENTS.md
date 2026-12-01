# Project Instructions

## About this project
A simple Python chatbot for Daily Brew customer support. It uses a knowledge base (KB), the Gemini API, a baseline test, and keyword-based retrieval to cut cost.

## Coding style
- Keep the code simple, so a beginner can read it.
- Explain each important change in plain words.
- Don't add libraries or complex tricks without asking me.
- Follow the file names and structure already in the project.

## Rules
- Don't edit `baseline.py` unless I ask.
- Only edit the files I name.
- Don't refactor the whole project for a small change.
- Don't invent facts that aren't in the KB.
- If the KB has no answer, say so honestly and point the customer to support.

## Keys and safety
- Read API keys from `.env` only.
- Never hardcode, print or commit a key.
- Keep `.env` out of Git, and use placeholders in `.env.example`.

## Testing
- Don't make API calls unless I ask, because they cost money.
- If you spot a problem, tell me instead of quietly fixing unrelated things.
- Keep the baseline and improved versions separate, so the comparison stays fair.