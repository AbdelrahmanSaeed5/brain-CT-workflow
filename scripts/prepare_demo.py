"""Split a real MSD case into four geometry-preserving viewer sequences."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import argparse, json, hashlib
import nibabel as nib
import numpy as np
from demo.imaging import validate_case

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--dataset',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    image=nib.load(args.dataset/'imagesTr/BRATS_087.nii.gz')
    mask=nib.load(args.dataset/'labelsTr/BRATS_087.nii.gz')
    if len(image.shape)!=4 or image.shape[-1]!=4 or mask.shape!=image.shape[:3] or not np.allclose(image.affine,mask.affine):
        raise ValueError('Expected aligned MSD four-sequence MRI and reference mask')
    data=np.asanyarray(image.dataobj);args.output.mkdir(parents=True,exist_ok=True)
    outputs={f'BRATS_087_{role}.nii.gz':nib.Nifti1Image(data[...,i],image.affine,image.header.copy())
             for i,role in enumerate(['FLAIR','T1w','T1ce','T2w'])}
    outputs['BRATS_087_reference-mask.nii.gz']=mask
    if any((args.output/name).exists() for name in outputs):
        raise ValueError('Output files already exist; preserving them. Choose a new output folder.')
    for name,volume in outputs.items():nib.save(volume,args.output/name)
    _,report=validate_case(args.output)
    report['files']=[]
    for path in sorted(args.output.glob('*.nii.gz')):
        with path.open('rb') as source:digest=hashlib.file_digest(source,'sha256').hexdigest()
        report['files'].append({'name':path.name,'sha256':digest})
    (args.output/'case.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(f'Prepared and validated {args.output}')

if __name__=='__main__':
    main()
