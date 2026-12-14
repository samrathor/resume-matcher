# ResumeMatch

Compare a text-based PDF or DOCX resume with a saved job catalogue. MiniLM encodes the text and a neural classifier scores each resume–job pair to shortlist up to five distinct roles.

## Run the app

Use 64-bit Python 3.11, 3.12 or 3.13. From this folder, double-click **START.bat** on Windows or run the following command in a terminal.

```bash
python start.py
```

The launcher creates a project-specific `.venv`, installs the requirements on first use and opens [the local app](http://127.0.0.1:5006/). Keep the terminal open while using the app. Press **Ctrl+C** to stop it.

Upload a sample resume under 10 MB. Scanned images require OCR before use. Use fictional details for a public demo.

## Explore the notebook

[Open the commented notebook](resume_matcher.ipynb) for a walkthrough of preprocessing, training and evaluation in Hinglish. To work in JupyterLab, run `python start.py notebook` or double-click **NOTEBOOK.bat**. This creates a separate local copy for experiments.

## Data and model notes

The first launch downloads the MiniLM encoder. Keep `resume_matcher.keras` and `job_catalog.pkl` together. Scores describe predicted fit within this catalogue. They do not estimate the likelihood of hiring. The notebook uses a separate dataset and job-title extraction model from Hugging Face.

See the [Hinglish setup guide](SETUP.md) for activation commands, required files and troubleshooting.
