# Parcel Desk

A local Python customer support prototype for shipping teams. Search nine sample help articles, troubleshoot a failed label print, or hand off a case with the full conversation to a reviewer.

**How it works** — Keyword search ranks Markdown articles. Optional Ollama selection chooses among up to four candidates. The app quotes the selected article and links to its source. A missing match, model error or explicit request for a person opens a local case. SQLite stores the chat and the current troubleshooting step.

**Testing** — Run `python -m unittest -v` for ten automated checks, including simulated model selection and failure. These tests measure application behavior. The separate benchmark below exercises the local model. The GitHub Actions and GitLab CI configurations run the same command on Python 3.12.

## Evaluation on 100 fictional support scenarios

Keyword mode passed **78/100** and the local Qwen2.5 3B configuration passed **76/100** in one run. Both selected the expected article in 33 of 50 cases. The largest gap was in unsupported requests, where the model-enabled configuration returned more incorrect answers. Both missed one sensitive handoff. This prototype still needs stronger risk routing before customer use.

[Evaluation guide and methodology](evaluation/README.md) · [Test questions](evaluation/questions.csv) · [Keyword results](evaluation/baseline/keyword.csv) · [Ollama results](evaluation/baseline/ollama.csv)

## Start on Windows
Extract the entire ZIP into a writable folder. Double-click Start.bat with Python 3.10+ on PATH. Or open PowerShell in the folder containing app.py and run python app.py. No pip installs. Keep that window open. Visit http://127.0.0.1:8765/ if a browser does not open. Stop with Ctrl+C. If python is unavailable try py app.py. If the address is in use close the previous instance.

## Five-minute walkthrough
1. Ask "How do I reset my password and where is my invoice?" Open the source buttons. Search the Knowledge base for "billing".
2. Choose New chat. Try "My label won’t print". Choose Yes, Yes, Yes to resolve, or No at any step to escalate.
3. In Agent queue open the transcript, write a reply and click Reply. Switch to Chat to see the response. Close the case in Agent queue when finished. Refresh the queue to see new messages. Starting a new chat resets the customer view.
4. Try "I was charged twice" or "Do you sell boats?" in separate chats. Check the case reasons. No external agent is notified and no transactions are performed.

## Add content
Use fictional or approved public content. Put UTF-8 .md files under docs, one unique top-level heading per article followed by plain text. Restart after editing. Example:

    # Export order history
    Open Orders, select a date range and choose Export CSV.

Search ranks title and body words with a small synonym list. Keyword mode checks overlap before quoting an article. It can miss paraphrases or select unrelated content. The print flow uses three exact titles in shipping.md. Edit answer() when adapting the workflow. Add examples to test_app.py and run python -m unittest -v before changing content or routing. Tests use a temporary database, simulated HTTP connections and mock model replies.

## Optional AI article selection
If you have Ollama running locally with an installed local model, open PowerShell here. Run ollama list and use the exact installed model name in place of MODEL_NAME.

    $env:SUPPORT_MODEL = "MODEL_NAME"
    python app.py

The app sends the question and up to four matching articles to the local Ollama endpoint on port 11434. Use a local model only. The model selects an article or abstains. The app quotes the article directly. No matches, invalid selections or connection failures route to review. A slow model may block other requests. To return to keyword mode, stop the app and run it from a fresh terminal.

## Before a real pilot
This single-user demo exposes both views to anyone with local access. Chats persist in plain text in support.db. Keep that file out of Git and shared folders. To reset all demo data, stop the app and delete support.db only if you intend to discard all chats.
For a team deployment, separate staff and customer access, enforce document permissions, add authentication, retention and redaction controls, and connect a ticketing sandbox with duplicate prevention and delivery checks. Test a labeled set of routine, ambiguous and sensitive cases. Measure correct article selection, missed escalations and unnecessary transfers before enabling customer traffic.


