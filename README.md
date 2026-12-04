# Airport Operations Report Prototype

A small Python example that turns an airport incident description into a draft report. The description changes with the input. The four follow-up items are a fixed checklist printed for a person to review.

## Run the example

From the repository root, run the script with Python 3. It uses only the standard library.

```bash
python3 app.py
```

The included example prints a report for `Flight delayed due to weather conditions`. To try another incident, change the `issue` string at the bottom of [app.py](app.py) and run the same command. The issue text changes while the checklist stays the same. This makes the script a simple baseline for comparing future reporting tools.

## Author

Mouza AlDarmaki
