# Keep keys out of your code (and out of git): read them from the environment.
import os

try:
    from dotenv import load_dotenv    # pip install python-dotenv
    load_dotenv()                     # .env lines -> os.environ
except ImportError:
    pass

key = os.environ.get("SCORES_API_KEY")
if key is None:
    raise SystemExit("Set SCORES_API_KEY (in .env)")
print("key loaded:", key[:4] + "…", len(key), "characters")
