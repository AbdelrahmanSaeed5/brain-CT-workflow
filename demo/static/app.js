import { Niivue } from './vendor/niivue.js';
const $=id=>document.getElementById(id);
let state, imaging, viewer, loaded=false, modality='T1ce', busy=false;
const stages=['encounter','requested','imported','reviewed','reported','closed'];
const names=['Encounter','MRI request','Study imported','Annotation reviewed','Report approved','Doctor review'];
const toast=(message,error=false)=>{const e=$('feedback');e.textContent=message;e.className=error?'error':'';e.style.display='block';setTimeout(()=>e.style.display='none',7000);};
async function api(path,options={}){const response=await fetch(path,{...options,headers:{'Content-Type':'application/json',...(options.headers||{})}});const data=await response.json();if(!response.ok)throw Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail));return data;}
function button(label,action,kind=''){const b=document.createElement('button');b.textContent=label;b.className=kind;b.disabled=busy;b.onclick=()=>perform(action);$('actions').append(b);}
function render(){
  $('encounter-id').textContent=state.id.toUpperCase();$('steps').replaceChildren();
  stages.forEach((s,i)=>{let e=document.createElement('div');e.className='step '+(i===stages.indexOf(state.stage)?'current':i<stages.indexOf(state.stage)?'done':'');e.textContent=`0${i+1}  ${names[i]}`;$('steps').append(e);});
  $('timeline').replaceChildren();for(const item of state.events){const li=document.createElement('li');li.textContent=item.label;const time=document.createElement('time');time.textContent=new Date(item.time).toLocaleString();li.append(time);$('timeline').append(li);}
  $('actions').replaceChildren();
  const texts={encounter:['Doctor workspace','Create the MRI request under this fictional encounter.'],requested:['Radiology import','Link the verified four-sequence research case to this exact request.'],imported:['Review the reference annotation','Inspect all three planes. Accept or reject the supplied annotation for this workflow exercise.'],reviewed:['Complete the report','Write a demonstration review note. An approved report is frozen with its source-mask hash.'],reported:['Doctor workspace','Review the approved report attached to the original encounter.'],closed:['Demonstration complete','The request, imported study, review and report remain linked in one persisted encounter.']};
  [$('action-title').textContent,$('action-description').textContent]=texts[state.stage];
  if(state.stage==='encounter')button('Doctor: request MRI','request');
  if(state.stage==='requested')button('Radiology: import research case','import');
  if(state.stage==='imported'){
    button('Accept reference','accept');
    if(!state.study_available)$('actions').lastElementChild.disabled=true;
    button('Reject reference','reject','reject');
  }
  if(state.stage==='reviewed')button('Approve demonstration report','approve_report');
  if(state.stage==='reported')button('Doctor: mark report reviewed','doctor_review');
  $('report-text').disabled=state.stage!=='reviewed';
  if(state.report){$('report-text').value=state.report.text;$('report-status').textContent=state.stage==='closed'?'Doctor reviewed':'Approved';$('report-meta').textContent=`AI used: no. Reference annotation ${state.report.reference_used?'included':'excluded after rejection'}. Version ${state.report.reference_version}. SHA-256: ${state.report.reference_sha256}. ${state.report.notice}`;}
  else if(state.stage==='reviewed'&&!$('report-text').value)$('report-text').value=`Demonstration review of MSD case BRATS_087. The supplied reference annotation was ${state.decision}. ${state.decision==='accepted'?'Reference-derived volumes are available for inspection.':'Reference-derived measurements are excluded from this report.'} No AI inference was performed. This note demonstrates software workflow and is not a clinical interpretation.`;
  $('metrics').replaceChildren();const descriptions={WT:['Whole tumor','Labels 1, 2, 3'],TC:['Tumor core','Labels 2, 3'],ET:['Enhancing tumor','Label 3']};
  for(const [key,[title,detail]] of Object.entries(descriptions)){const e=document.createElement('div');e.className='metric';const label=document.createElement('span');label.textContent=title;const small=document.createElement('small');small.textContent=detail;label.append(small);const value=document.createElement('strong');value.textContent=state.study?state.study.volumes_ml[key].toFixed(2):'—';const unit=document.createElement('em');unit.textContent=' mL';value.append(unit);e.append(label,value);$('metrics').append(e);}
  const source=state.study || imaging;
  $('provenance').textContent=source?`Source: ${source.dataset}. Study ${source.case_id}. ${source.shape.join(' × ')} voxels; spacing ${source.spacing_mm.join(' × ')} mm; ${source.orientation} orientation. Original reference SHA-256: ${source.reference_sha256}. The fictional patient association is simulated.`:'Research case not configured.';
}
async function perform(action){if(busy)return;busy=true;render();try{state=await api(`/api/sessions/${state.id}/actions`,{method:'POST',body:JSON.stringify({action,expected_version:state.version,report_text:$('report-text').value})});render();if(action==='import')await loadViewer();toast('Case saved. '+state.events.at(-1).label);}catch(error){toast(error.message,true);state=await api('/api/sessions/'+state.id);render();}finally{busy=false;render();}}
async function loadViewer(){
  if(!state.study)return;
  if(!state.study_available){
    loaded=false;
    $('viewer-status').textContent='Saved study unavailable';
    $('viewer-placeholder').style.display='flex';
    $('viewer-placeholder').textContent='Restore the imported files to view this study. Saved measurements and reports remain available.';
    return;
  }
  $('viewer-status').textContent='Loading MRI…';$('viewer-placeholder').style.display='none';
  try{
    if(!viewer){viewer=new Niivue({backColor:[.035,.065,.065,1],show3Dcrosshair:true,isColorbar:false,loadingText:'Loading research MRI…'});await viewer.attachToCanvas($('mri'));viewer.onLocationChange=location=>{$('location').textContent=location.string||'Physical MRI coordinates';};}
    await viewer.loadVolumes([{url:'/api/files/'+modality,name:`BRATS_087_${modality}.nii.gz`,colormap:'gray'},{url:'/api/files/reference-mask',name:'BRATS_087_reference-mask.nii.gz',opacity:$('overlay').checked?.45:0,colormap:'warm',cal_min:0,cal_max:3}]);
    viewer.volumes[1].setColormapLabel({R:[0,242,90,236],G:[0,179,198,110],B:[0,75,184,155],A:[0,210,210,210],labels:['Background','Edema','Non-enhancing tumor','Enhancing tumor']});
    viewer.updateGLVolume();setView();loaded=true;$('viewer-status').textContent='Reference overlay · no AI';
  }catch(error){console.error(error);$('viewer-placeholder').style.display='flex';$('viewer-placeholder').textContent='Viewer unavailable: '+error.message;$('viewer-status').textContent='Viewer error';toast(error.message,true);}
}
function setView(){if(!viewer)return;const types={multi:viewer.sliceTypeMultiplanar,axial:viewer.sliceTypeAxial,coronal:viewer.sliceTypeCoronal,sagittal:viewer.sliceTypeSagittal,render:viewer.sliceTypeRender};viewer.setSliceType(types[$('view').value]);}
$('view').onchange=setView;
$('overlay').onchange=()=>{if(loaded){viewer.setOpacity(1,$('overlay').checked?.45:0);viewer.updateGLVolume();}};
document.querySelectorAll('[data-modality]').forEach(b=>b.onclick=async()=>{if(busy)return;modality=b.dataset.modality;document.querySelectorAll('[data-modality]').forEach(x=>x.classList.toggle('selected',x===b));await loadViewer();});
$('new-session').onclick=async()=>{try{state=await api('/api/sessions',{method:'POST'});localStorage.setItem('mri-demo-session',state.id);$('report-text').value='';$('report-meta').textContent='Approved reports preserve the source-mask hash and review decision.';$('report-status').textContent='Not issued';loaded=false;if(viewer){await viewer.loadVolumes([]);}$('viewer-placeholder').style.display='flex';$('viewer-status').textContent='Waiting for import';render();}catch(error){toast(error.message,true);}};
try{
  const health=await api('/api/health');
  imaging=health.status==='ready'?await api('/api/imaging'):null;
  const id=localStorage.getItem('mri-demo-session');if(id){try{state=await api('/api/sessions/'+id);}catch{state=null;}}if(!state){state=await api('/api/sessions',{method:'POST'});localStorage.setItem('mri-demo-session',state.id);}render();if(state.study)await loadViewer();else if(!imaging)toast(health.data_error,true);}catch(error){$('action-title').textContent='Setup needed';$('action-description').textContent=error.message;toast(error.message,true);}
