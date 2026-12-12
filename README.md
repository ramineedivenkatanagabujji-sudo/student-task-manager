# Evidence

## Verified integration evidence
`test-results.txt` is the actual output of `python -m unittest discover -s tests -v`, run against temporary SQLite databases and a real local HTTP server. All eight tests passed, covering creation/listing, completion/reopening, deletion, invalid data, missing records, static file serving, SQL-like input and persistence after restart. The request timestamps come from the test environment.

## Browser evidence limitation
`browser-results.txt` records an actual attempt to run the optional browser smoke test. The execution environment's Chromium navigation policy blocked access to localhost (`ERR_BLOCKED_BY_ADMINISTRATOR`). The attempt did not verify browser interactions and did not produce a screenshot. The HTTP integration tests independently verified the static assets and API. 

To obtain a real screenshot on your own computer, run `python app.py`, open `http://127.0.0.1:8000`, add example tasks, mark one completed and take a screenshot. Save it as `evidence/dashboard.png` if desired. Do not upload private information.

To reproduce the optional automated browser test on a computer with Python, a supported browser and Playwright installed:

```bash
python -m pip install playwright
python -m playwright install chromium
python evidence/browser-check.py
```

Alternatively set `CHROMIUM_PATH` to a supported local Chromium executable before running the script. A successful run creates a dashboard screenshot and prints the browser check outcomes. The application and the eight HTTP integration tests do not require Playwright.
