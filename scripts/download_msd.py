"""Verified Windows acquisition script. Default destination E:/BrainMRI-Data/MSD.
Review the destination and free-space policy before running on another machine.
Existing recognized files are compared, never silently replaced.
"""
from pathlib import Path, PurePosixPath
import hashlib
import json
import shutil
import tarfile
import time
import urllib.request
import concurrent.futures

URL='https://msd-for-monai.s3-us-west-2.amazonaws.com/Task01_BrainTumour.tar'
EXPECTED_MD5='240a19d752f0d9e9101544901065d872'
DEST=Path('E:/BrainMRI-Data/MSD')
ROOT=DEST/'Task01_BrainTumour'
CHUNK=1024*1024

class ParallelStream:
    """Bounded-memory ordered HTTP ranges; no second archive on disk."""
    def __init__(self,total):
        self.total=total; self.count=0; self.md5=hashlib.md5()
        self.started=time.monotonic(); self.last=0; self.block_size=8*CHUNK
        self.pool=concurrent.futures.ThreadPoolExecutor(max_workers=6)
        self.pending={}; self.next_block=0; self.buffer=b''; self.offset=0
        for index in range(min(6,(total+self.block_size-1)//self.block_size)):
            self.pending[index]=self.pool.submit(self.fetch,index)
    def fetch(self,index):
        start=index*self.block_size; end=min(self.total,start+self.block_size)-1
        for attempt in range(6):
            try:
                request=urllib.request.Request(URL,headers={'Range':f'bytes={start}-{end}'})
                with urllib.request.urlopen(request,timeout=60) as response:
                    if response.status!=206 or response.headers.get('Content-Range')!=f'bytes {start}-{end}/{self.total}':
                        raise RuntimeError('Unexpected range response')
                    data=response.read()
                if len(data)!=end-start+1:raise OSError('Incomplete range')
                return data
            except (OSError,ConnectionError):
                if attempt==5:raise
                time.sleep(min(2**attempt,16))
    def read(self,size=-1):
        if self.count==self.total:return b''
        if self.offset==len(self.buffer):
            index=self.next_block
            self.buffer=self.pending.pop(index).result();self.offset=0;self.next_block+=1
            upcoming=index+6
            if upcoming*self.block_size<self.total:
                self.pending[upcoming]=self.pool.submit(self.fetch,upcoming)
        length=min(size if size>=0 else CHUNK,len(self.buffer)-self.offset)
        data=self.buffer[self.offset:self.offset+length]; self.offset+=length
        self.md5.update(data);self.count+=length
        now=time.monotonic()
        if now-self.last>=15:
            rate=self.count/max(now-self.started,.01)/1e6
            print(f'Download {self.count/1e9:.2f}/{self.total/1e9:.2f} GB ({self.count/self.total:.1%}); {rate:.2f} MB/s',flush=True)
            self.last=now
        return data

class DownloadStream:
    def __init__(self,response,total):
        self.response=response;self.total=total;self.count=0
        self.md5=hashlib.md5();self.started=time.monotonic();self.last=0
    def read(self,size=-1):
        for attempt in range(6):
            try:
                data=self.response.read1(size if size>=0 else CHUNK)
                if not data and self.count < self.total:
                    raise ConnectionError('Connection ended before the full archive arrived')
                break
            except (OSError, ConnectionError) as error:
                if attempt==5:raise
                print(f'Reconnecting at byte {self.count}: {error}',flush=True)
                self.response.close()
                time.sleep(min(2**attempt,16))
                request=urllib.request.Request(URL,headers={'Range':f'bytes={self.count}-'})
                self.response=urllib.request.urlopen(request,timeout=60)
                if self.response.status!=206 or not self.response.headers.get('Content-Range','').startswith(f'bytes {self.count}-'):
                    raise RuntimeError('Server did not honor safe download continuation')
        self.md5.update(data);self.count+=len(data)
        now=time.monotonic()
        if now-self.last>=15:
            elapsed=max(now-self.started,.01)
            print(f'Download {self.count/1e9:.2f}/{self.total/1e9:.2f} GB ({self.count/self.total:.1%}); {self.count/elapsed/1e6:.2f} MB/s',flush=True)
            self.last=now
        return data

def main():
    with urllib.request.urlopen(urllib.request.Request(URL,method='HEAD'),timeout=30) as head:
        total=int(head.headers['Content-Length'])
    free=shutil.disk_usage(DEST.anchor).free
    existing_size=sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file()) if ROOT.exists() else 0
    if free+existing_size<total+1024**3:
        raise RuntimeError(f'Insufficient space for safe direct extraction: free={free}, archive={total}')
    if ROOT.exists():
        previous=json.loads((DEST/'download-manifest.json').read_text())
        if previous.get('source')!=URL or previous.get('expected_archive_md5')!=EXPECTED_MD5:
            raise RuntimeError('Existing dataset is not a recognized download; stopped to preserve it.')
    DEST.mkdir(parents=True,exist_ok=True)
    report={'source':URL,'license':'CC-BY-SA 4.0','archive_bytes':total,'expected_archive_md5':EXPECTED_MD5,'status':'downloading','files':[]}
    report_path=DEST/'download-manifest.json'
    report_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(f'Destination: {ROOT}; free space: {free/1e9:.2f} GB; archive: {total/1e9:.2f} GB',flush=True)
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1):
            stream=ParallelStream(total)
            with tarfile.open(fileobj=stream,mode='r|',bufsize=CHUNK) as archive:
                for member in archive:
                    parts=PurePosixPath(member.name).parts
                    if not parts or parts[0]!='Task01_BrainTumour' or any(p in ('..','') for p in parts):
                        raise RuntimeError('Unexpected archive path; extraction stopped.')
                    if any(p.startswith('._') or p=='__MACOSX' for p in parts):continue
                    target=DEST.joinpath(*parts)
                    if not target.resolve().is_relative_to(ROOT.resolve()):raise RuntimeError('Unsafe archive path.')
                    if member.isdir():target.mkdir(parents=True,exist_ok=True);continue
                    if not member.isfile():raise RuntimeError('Unexpected non-file archive entry.')
                    if not (target.name.endswith('.nii.gz') or target.name=='dataset.json'):
                        raise RuntimeError(f'Unexpected file type: {target.name}')
                    target.parent.mkdir(parents=True,exist_ok=True)
                    partial=target.with_name(target.name+'.partial')
                    digest=hashlib.sha256();written=0
                    source=archive.extractfile(member)
                    exists=target.exists()
                    with source,partial.open('wb') as output:
                        while block:=source.read(CHUNK):
                            output.write(block);digest.update(block);written+=len(block)
                    if written!=member.size:raise RuntimeError('Extracted member length mismatch.')
                    if exists:
                        old_digest=hashlib.file_digest(target.open('rb'),'sha256').hexdigest()
                        if old_digest!=digest.hexdigest():raise RuntimeError(f'Existing file differs: {target.name}')
                        partial.unlink()
                    else:
                        partial.replace(target)
                    report['files'].append({'path':str(target.relative_to(DEST)).replace('\\','/'),'bytes':written,'sha256':digest.hexdigest()})
                    if len(report['files'])%25==0:
                        report_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
            while stream.read(CHUNK):pass
            stream.pool.shutdown()
            actual_md5=stream.md5.hexdigest()
            if actual_md5!=EXPECTED_MD5:raise RuntimeError(f'Archive checksum mismatch: {actual_md5}')
            if stream.count!=total:raise RuntimeError('Archive byte count mismatch.')
        metadata=json.loads((ROOT/'dataset.json').read_text())
        counts={folder:len(list((ROOT/folder).glob('*.nii.gz'))) for folder in ('imagesTr','labelsTr','imagesTs')}
        if counts!={'imagesTr':484,'labelsTr':484,'imagesTs':266}:raise RuntimeError(f'Unexpected dataset counts: {counts}')
        image_names={p.name for p in (ROOT/'imagesTr').glob('*.nii.gz')}
        mask_names={p.name for p in (ROOT/'labelsTr').glob('*.nii.gz')}
        if image_names!=mask_names:raise RuntimeError('Training image/mask filenames do not pair.')
        report.update(status='verified',archive_md5=actual_md5,downloaded_bytes=stream.count,counts=counts,
          metadata={key:metadata.get(key) for key in ('name','licence','modality','labels','numTraining','numTest')},free_bytes_after=shutil.disk_usage(DEST.anchor).free)
        report_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
        readme='''# Medical Segmentation Decathlon — Task01 BrainTumour

Downloaded from the public MONAI-managed AWS bucket. No account or approval required.
Source: https://registry.opendata.aws/msd/
Archive: https://msd-for-monai.s3-us-west-2.amazonaws.com/Task01_BrainTumour.tar
License: CC BY-SA 4.0; credit the dataset authors and follow the license when sharing derived data.
Paper: Antonelli et al., The Medical Segmentation Decathlon (2022), https://doi.org/10.1038/s41467-022-30695-9

The full archive was streamed and checksum-verified; a duplicate TAR was not retained.
See download-manifest.json for archive integrity and per-file SHA-256 hashes.

## Contents
- Task01_BrainTumour/imagesTr: 484 training MRI files.
- Task01_BrainTumour/labelsTr: 484 matching reference masks.
- Task01_BrainTumour/imagesTs: 266 test MRI files, without reference masks.
- Task01_BrainTumour/dataset.json: original dataset metadata and file mapping.

## For the viewer
Pair imagesTr/<case>.nii.gz with labelsTr/<case>.nii.gz using the same filename.
MRI files are 4D: the last axis contains FLAIR, T1w, T1gd (post-contrast T1), T2w.
For a simple 3D viewer, extract one modality while preserving spatial metadata.
Reference masks are provided annotations, not AI predictions.

Mask values: 0 background; 1 edema; 2 non-enhancing tumor; 3 enhancing tumor.
WT = {1,2,3}; TC = {2,3}; ET = {3}. These overlap; do not sum their volumes.
This differs from label conventions in other BraTS releases.

Keep these research files outside the Git repository. A pretrained model may have seen
some of these subjects; viewer demonstrations are not independent clinical validation.
'''
        (DEST/'START-HERE.md').write_text(readme,encoding='utf-8')
        print('COMPLETE: '+json.dumps({'destination':str(ROOT),'counts':counts,'md5':actual_md5,'free_GB':report['free_bytes_after']/1e9}),flush=True)
    except Exception as error:
        report.update(status='incomplete',error=str(error))
        report_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
        raise

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination',type=Path,default=DEST)
    args=parser.parse_args()
    DEST=args.destination.resolve();ROOT=DEST/'Task01_BrainTumour'
    main()
