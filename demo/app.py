"""Loopback-only documentation demonstrator; no authentication or AI inference."""
from contextlib import asynccontextmanager, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
import json, os, sqlite3, uuid
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware
from demo.imaging import validate_case

HERE = Path(__file__).parent
DATA = Path(os.environ.get('MRI_DEMO_DATA', 'E:/BrainMRI-Data/Viewer-Starter/BRATS_087')).resolve()
DATABASE = Path(os.environ.get('MRI_DEMO_DB', str(HERE.parent/'storage/demo.sqlite3')))

@contextmanager
def connect():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE, timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()

@asynccontextmanager
async def lifespan(app):
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, payload TEXT NOT NULL)')
    try:
        app.state.files, app.state.imaging = validate_case(DATA)
        app.state.data_error = None
    except Exception as error:
        app.state.files, app.state.imaging = {}, None
        app.state.data_error = str(error)
    yield

app = FastAPI(title='Brain MRI Workflow - local feasibility demo', lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=['127.0.0.1', 'localhost', 'testserver'])

@app.middleware('http')
async def same_origin(request: Request, call_next):
    origin = request.headers.get('origin')
    if request.method not in {'GET', 'HEAD', 'OPTIONS'} and origin and origin.rstrip('/') != str(request.base_url).rstrip('/'):
        from fastapi.responses import JSONResponse
        return JSONResponse({'detail': 'Cross-origin writes are not allowed'}, status_code=403)
    return await call_next(request)

def read_session(db, identifier):
    row = db.execute('SELECT payload FROM sessions WHERE id=?', (identifier,)).fetchone()
    if not row: raise HTTPException(404, 'Demonstration encounter not found')
    return json.loads(row['payload'])

def event(state, label):
    state['events'].append({'label': label, 'time': datetime.now(timezone.utc).isoformat()})

def study_available(study):
    current = app.state.imaging
    if not study or not current or study['reference_sha256'] != current['reference_sha256']:
        return False
    # Encounters saved by the original demo recorded only the mask digest.
    return 'file_sha256' not in study or study['file_sha256'] == current.get('file_sha256')

def session_view(state):
    return {**state, 'study_available': study_available(state['study'])}

@app.get('/api/health')
def health():
    return {'status': 'ready' if app.state.imaging else 'data_missing', 'data_error': app.state.data_error,
            'ai_executed': False, 'authentication': 'not implemented; local demonstration only'}

@app.get('/api/imaging')
def imaging():
    if not app.state.imaging: raise HTTPException(503, app.state.data_error)
    return app.state.imaging

@app.get('/api/files/{key}')
def file(key: str):
    if key not in app.state.files: raise HTTPException(404, 'Unknown imaging artifact')
    return FileResponse(app.state.files[key], media_type='application/gzip')

@app.post('/api/sessions', status_code=201)
def create_session():
    state = {'id': uuid.uuid4().hex[:12], 'version': 0, 'patient': 'Demo patient 001',
        'clinical_record': 'Clearly fictional encounter; not the research subject medical history.',
        'stage': 'encounter', 'decision': None, 'report': None, 'study': None, 'events': []}
    event(state, 'Fictional encounter created')
    with connect() as db: db.execute('INSERT INTO sessions VALUES (?,?)', (state['id'], json.dumps(state)))
    return session_view(state)

@app.get('/api/sessions/{identifier}')
def get_session(identifier: str):
    with connect() as db: return session_view(read_session(db, identifier))

class Action(BaseModel):
    action: Literal['request', 'import', 'accept', 'reject', 'approve_report', 'doctor_review']
    expected_version: int = Field(ge=0)
    report_text: str = Field(default='', max_length=3000)

@app.post('/api/sessions/{identifier}/actions')
def act(identifier: str, body: Action):
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        state = read_session(db, identifier)
        if body.expected_version != state['version']: raise HTTPException(409, 'Stale version. Refresh and retry.')
        stage = state['stage']; action = body.action
        allowed = {'request': ['encounter'], 'import': ['requested'], 'accept': ['imported'],
            'reject': ['imported'], 'approve_report': ['reviewed'], 'doctor_review': ['reported']}
        if stage not in allowed[action]: raise HTTPException(409, 'Action not allowed at this stage')
        if action == 'request':
            state['stage'] = 'requested'; label = 'Doctor requested a supported brain MRI'
        elif action == 'import':
            if not app.state.imaging: raise HTTPException(503, app.state.data_error)
            state['study'] = {**app.state.imaging, 'reference_version': 1}
            state['stage'] = 'imported'; label = 'Validated MSD research study linked to this request'
        elif action in {'accept', 'reject'}:
            if action == 'accept' and not study_available(state['study']):
                raise HTTPException(409, 'Restore the imported study files before accepting the reference.')
            state['decision'] = 'accepted' if action == 'accept' else 'rejected'
            state['stage'] = 'reviewed'; label = 'Reference annotation ' + state['decision'] + ' for demonstration'
        elif action == 'approve_report':
            if not body.report_text.strip(): raise HTTPException(422, 'Report text is required')
            state['report'] = {'text': body.report_text.strip(), 'ai_used': False,
                'reference_used': state['decision'] == 'accepted', 'reference_version': 1,
                'reference_sha256': state['study']['reference_sha256'],
                'notice': 'Student workflow demonstration. Dataset reference annotation; no AI inference or clinical diagnosis.'}
            state['stage'] = 'reported'; label = 'Demonstration report approved and frozen'
        else:
            state['stage'] = 'closed'; label = 'Doctor reviewed the report in the same encounter'
        state['version'] += 1; event(state, label)
        db.execute('UPDATE sessions SET payload=? WHERE id=?', (json.dumps(state), identifier))
    return session_view(state)

app.mount('/static', StaticFiles(directory=HERE/'static'), name='static')
@app.get('/')
def index(): return FileResponse(HERE/'static/index.html')
