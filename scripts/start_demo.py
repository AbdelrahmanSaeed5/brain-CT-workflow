"""Run the research demonstrator on the loopback interface only."""
from pathlib import Path
import argparse, os, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
parser=argparse.ArgumentParser()
parser.add_argument('--data',default=os.environ.get('MRI_DEMO_DATA','E:/BrainMRI-Data/Viewer-Starter/BRATS_087'))
parser.add_argument('--port',type=int,default=8765)
args=parser.parse_args()
os.environ['MRI_DEMO_DATA']=args.data
if not (Path(__file__).resolve().parents[1]/'demo/static/vendor/niivue.js').exists():
    raise SystemExit('First run: python scripts/setup_viewer.py')
import uvicorn
print(f'Open http://127.0.0.1:{args.port} - fictional records and dataset references only')
uvicorn.run('demo.app:app',host='127.0.0.1',port=args.port,log_level='warning')
