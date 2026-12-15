"""Run the research demonstrator on the loopback interface only."""
from pathlib import Path
import argparse, os, sys, json, urllib.request, webbrowser, threading, time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
parser=argparse.ArgumentParser()
parser.add_argument('--data',default=os.environ.get('MRI_DEMO_DATA','E:/BrainMRI-Data/Viewer-Starter/BRATS_087'))
parser.add_argument('--port',type=int,default=8765)
parser.add_argument('--open-browser',action='store_true',help='Open the local demo, reusing an already running instance')
args=parser.parse_args()
os.environ['MRI_DEMO_DATA']=args.data
url=f'http://127.0.0.1:{args.port}'
def is_running():
    try:
        with urllib.request.urlopen(url+'/api/health',timeout=1) as response:
            status=json.load(response)
        return status.get('ai_executed') is False and 'authentication' in status
    except (OSError,ValueError):return False
if args.open_browser and is_running():
    webbrowser.open(url)
    raise SystemExit(0)
if not (Path(__file__).resolve().parents[1]/'demo/static/vendor/niivue.js').exists():
    raise SystemExit('First run: python scripts/setup_viewer.py')
import uvicorn
if args.open_browser:
    def open_when_ready():
        for _ in range(30):
            if is_running():webbrowser.open(url);return
            time.sleep(.5)
    threading.Thread(target=open_when_ready,daemon=True).start()
print(f'Open http://127.0.0.1:{args.port} - fictional records and dataset references only')
uvicorn.run('demo.app:app',host='127.0.0.1',port=args.port,log_level='warning')
