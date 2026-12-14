# ResumeMatch | Job Role Recommendations

ResumeMatch text-based PDF ya DOCX se skills aur experience ka text padhta hai. MiniLM embeddings aur neural classifier har job ke liye No Fit, Potential Fit aur Good Fit scores nikaalte hain. App maximum 5 distinct roles dikhaata hai.

## Windows par shuru karo

1. Repository clone karo ya ZIP extract karo. Chhota folder path rakho, jaise `C:\ML\projects`. Ye guide us folder ki hai jisme `app.py` hai.
2. [Python 3.11, 3.12 ya 3.13, 64-bit](https://www.python.org/downloads/windows/) chahiye. Installation ke waqt Python launcher aur PATH options select karo.
3. **START.bat** double-click karo. Pehli baar internet chahiye. Script isi folder mein `.venv` banaati hai, app packages install karti hai aur `pip check` chalaati hai. Agli baar wahi environment reuse hoga.
4. Browser mein [local app](http://127.0.0.1:5006/) dekho. Window na khule to terminal mein printed URL kholo. Server rokne ke liye terminal mein Ctrl+C dabao.

`resume_matcher.keras` aur `job_catalog.pkl` included hain. First launch par `sentence-transformers/all-MiniLM-L6-v2` download hoga. PyTorch aur TensorFlow bade packages hain. Browser khulne ke baad 10 MB se chhoti sample PDF/DOCX upload karo. Scanned images ke liye OCR included nahi hai.

## Environment activate kaise karein

Sirf packages install karne ke liye **SETUP.bat** chalao. START.bat mein activation manually karna zaroori nahi hai. Manual activation ke liye terminal isi folder mein kholo.

**PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Command Prompt**

```bat
.venv\Scripts\activate.bat
```

**macOS ya Linux** par compatible Python 3.12 ke saath terminal se

```bash
python3.12 start.py setup
source .venv/bin/activate
```

**Activation ke baad** pehli command ka path isi project ki `.venv` mein hona chahiye.

```bash
python -c "import sys; print(sys.executable)"
python -m pip check
python start.py
```

App band karne ke baad shell se bahar aane ke liye `deactivate` likho. VS Code mein **Python: Select Interpreter** se isi folder ki `.venv` select karo.

## Notebook aur data

**NOTEBOOK.bat** optional packages aur JupyterLab install karta hai. Original `resume_matcher.ipynb` ke saath ek editable `resume_matcher_local.ipynb` copy banegi. JupyterLab mein is copy ko kholo. Script existing local copy overwrite nahi karti. Training CSV agar chahiye to local notebook ke paas rakho.

Notebook Hugging Face se `cnamuangtoun/resume-job-description-fit` dataset aur `AchrafSoltani/spacy-lg-jobposting-ner-haiku-v1` model download karti hai. Local notebook mein Colab upload ki jagah PDF/DOCX ka full path type karo. `python-docx` install hota hai, Python mein import `docx` hai.

Good Fit score classifier ki estimate hai. Ye hiring probability ya live job listing nahi hai. Catalogue aur model ek hi run ke rakho. Share karne se pehle notebook ke private resume previews clear kar dena.

Training ke save cells chalane se pehle existing model files ki copy rakh lo. Agar sirf app demo chahiye, notebook chalana zaroori nahi hai.

## Agar setup ruk jaaye

| Problem | Kya karo |
|---|---|
| PowerShell activation blocked | `.\.venv\Scripts\python.exe start.py` run karo. Policy badalne ki zaroorat nahi hai. |
| Python command missing | Windows mein `py -3.12 --version` check karo. Python install ke baad terminal dobara kholo. |
| Import missing ya package mismatch | Isi folder se `.\START.bat --repair` run karo. Notebook packages ke liye `.\START.bat notebook --repair` use karo. |
| Old Python path ya folder move kiya | Server stop karo. Purane `.venv` ka naam `.venv-old` rakh kar START.bat dobara chalao. |
| Download timeout | Internet aur package server access check karke retry karo. Model download ke liye bhi network chahiye ho sakta hai. |
| Address already in use | Is project ka pehle se chal raha server Ctrl+C se band karo. |
| Model missing | ZIP poori extract karo aur upar diye model filenames check karo. |

**Manual fallback** agar launcher se pehle installation check karni ho, Windows PowerShell mein ye commands chalao.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe start.py check
```

`check` app load aur home page test karta hai. `requirements-notebook.txt` mein app packages bhi include hain. Share karte waqt generated `.venv` aur private files hata kar original setup scripts bhejo. Sirf trusted source ki saved model files load karo.
