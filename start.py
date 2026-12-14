"""Create only this project's local environment and launch the chosen task."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PY = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
CONFIG = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
KIND = CONFIG["id"]

def run(*args):
    subprocess.run([str(PY), *args], cwd=ROOT, check=True)

def prepare():
    if sys.version_info[:2] not in ((3, 11), (3, 12), (3, 13)) or sys.maxsize <= 2**32:
        raise RuntimeError("Use 64-bit Python 3.11, 3.12 or 3.13. See README.md.")
    if ENV.is_symlink() or getattr(ENV, "is_junction", lambda: False)():
        raise RuntimeError("Expected a local .venv directory.")
    if not PY.is_file():
        if ENV.exists() and any(ENV.iterdir()):
            raise RuntimeError("Incomplete .venv found. Rename it to .venv-old and try again.")
        print("Creating a private environment in", ENV, flush=True)
        venv.create(ENV, with_pip=True)
    if not (ENV / "pyvenv.cfg").is_file():
        raise RuntimeError("Invalid .venv. Rename it and try again.")
    run("-c", "from pathlib import Path; import sys; "
        "assert Path(sys.prefix).resolve()==Path('.venv').resolve() and sys.prefix!=sys.base_prefix; "
        "assert sys.version_info[:2] in ((3,11),(3,12),(3,13)) and sys.maxsize>2**32; "
        "print('Environment OK:',sys.executable)")
    run("-m", "pip", "--version")

def install(extras, force):
    base = ROOT / "requirements.txt"
    req = ROOT / "requirements-notebook.txt" if extras else base
    stamp = ENV / (".notebook-ok" if extras else ".app-ok")
    def digest(path):
        return hashlib.sha256(base.read_bytes()+path.read_bytes()+str(ENV).encode()).hexdigest()
    if force or not stamp.exists() or stamp.read_text() != digest(req):
        print("Installing", req.name, "for", CONFIG["title"], flush=True)
        run("-m", "pip", "install", "--disable-pip-version-check", "--timeout", "90",
            "--prefer-binary", "-r", req.name)
        run("-m", "pip", "check")
        stamp.write_text(digest(req))
        (ENV / ".app-ok").write_text(digest(base))

def notebook_copy():
    # Keep the original Colab notebook and its outputs unchanged.
    name = CONFIG["notebook"]
    src = ROOT / name
    dest = ROOT / (src.stem + "_local.ipynb")
    if dest.exists():
        print("Keeping your existing file:", dest.name)
        return
    book = json.loads(src.read_text(encoding="utf-8"))
    for cell in book["cells"]:
        if cell["cell_type"] != "code":
            continue
        s = "".join(cell["source"])
        s = s.replace('"/content/', '"./').replace("'/content/", "'./")
        if KIND == "resume":
            s = s.replace("from google.colab import files", "# Local resume upload via path input")
            s = s.replace("uploaded = files.upload()", "local_file = Path(input('PDF/DOCX file path: ').strip().strip(chr(34))).expanduser()\nuploaded = {local_file.name: local_file.read_bytes()}")
            s = s.replace("from sentence_transformers import SentenceTransformer",
                          'import os\nos.environ["USE_TF"] = "0"\nfrom sentence_transformers import SentenceTransformer')
            s = "".join(("# Installed by setup\n" if line.startswith("%pip ") else line)
                        for line in s.splitlines(keepends=True))
        cell["source"] = s.splitlines(keepends=True)
        cell["outputs"] = []
        cell["execution_count"] = None
    book["metadata"]["kernelspec"] = dict(display_name="Python 3 (ipykernel)",language="python",name="python3")
    dest.write_text(json.dumps(book, ensure_ascii=False, indent=1),encoding="utf-8")
    print("Local notebook:", dest.name)

def serve(check_only):
    # This path is only used inside the project environment.
    if Path(sys.prefix).resolve() != ENV.resolve():
        raise RuntimeError("Start with START.bat or python start.py.")
    if KIND == "mnist" and not (ROOT / "mnist_fnn.keras").is_file():
        print("First run: downloading MNIST and training the missing model.", flush=True)
        run("train_model.py")
    if KIND == "resume":
        os.environ["USE_TF"] = "0"  # Use PyTorch for the text encoder only.
        from matcher import load_matcher
        print("Checking resume model and loading the MiniLM encoder...",flush=True)
        load_matcher()
    from app import app
    app.config["TESTING"] = True
    with app.test_client() as client:
        if client.get("/").status_code != 200:
            raise RuntimeError("Home page failed. Check the templates folder.")
        if KIND == "movie":
            response = client.post("/api/recommend",json={"query":"Toy Story","n":3})
            if response.status_code != 200 or not response.get_json()["results"]:
                raise RuntimeError("Movie search test failed.")
    app.config["TESTING"] = False
    print("Model loaded and home page OK.",flush=True)
    if check_only:
        return
    import webbrowser
    from werkzeug.serving import make_server
    host = "127.0.0.1"
    server = make_server(host, CONFIG["port"], app, threaded=True)
    url = f"http://{host}:{server.server_port}/"
    print("Open", url, " | Ctrl+C to stop",flush=True)
    try:
        webbrowser.open(url)
    except (OSError, webbrowser.Error):
        pass
    try:
        server.serve_forever()
    finally:
        server.server_close()

def main():
    os.chdir(ROOT)
    os.environ.pop("PYTHONHOME",None)
    os.environ.pop("PYTHONPATH",None)
    os.environ["PYTHONNOUSERSITE"] = "1"
    os.environ["KERAS_BACKEND"] = "tensorflow"
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
    if KIND == "resume":
        os.environ["USE_TF"] = "0"
    parser = argparse.ArgumentParser()
    parser.add_argument("--repair",action="store_true")
    parser.add_argument("action",nargs="?",default="run",choices=["run","setup","env","check","notebook","_check","_serve"])
    args = parser.parse_args()
    if args.action in ("_check","_serve"):
        serve(args.action == "_check")
        return
    print(CONFIG["title"],flush=True)
    prepare()
    if args.action == "env":
        return
    install(args.action=="notebook",args.repair)
    if args.action=="setup":
        print("Setup complete. Use START.bat to run the app.")
    elif args.action=="notebook":
        notebook_copy()
        print("Starting JupyterLab. Select the _local.ipynb copy.",flush=True)
        run("-m","jupyterlab",Path(CONFIG["notebook"]).stem+"_local.ipynb")
    else:
        run("start.py","_check" if args.action=="check" else "_serve")

if __name__=="__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print("\nSetup or launch stopped:",exc,file=sys.stderr)
        print("See README.md. Check the first error above, Python version and internet connection.", file=sys.stderr)
        sys.exit(1)
