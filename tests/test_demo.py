import os, tempfile, unittest
from pathlib import Path
import numpy as np
from fastapi.testclient import TestClient
from demo.imaging import region_volumes
import demo.app as module

class Measurements(unittest.TestCase):
    def test_analytical_volume_and_overlapping_regions(self):
        labels=np.ones((10,10,100),dtype=np.uint8)
        self.assertEqual(region_volumes(labels,np.eye(4)),{'WT':10.0,'TC':0.0,'ET':0.0})
        labels[0]=3
        self.assertEqual(region_volumes(labels,np.diag([2,3,4,1])),{'WT':240.0,'TC':24.0,'ET':24.0})
    def test_affine_determinant_and_units(self):
        affine=np.array([[-2,1,0,0],[0,3,0,0],[0,0,4,0],[0,0,0,1]],float)
        self.assertEqual(region_volumes(np.full((1,1,1),2),affine)['TC'],.024)
        with self.assertRaises(ValueError):region_volumes(np.zeros((2,2,2)),np.eye(4),'unknown')
        with self.assertRaises(ValueError):region_volumes(np.full((2,2,2),4),np.eye(4))

class Workflow(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory();module.DATABASE=Path(self.folder.name)/'test.sqlite3'
        self.context=TestClient(module.app);self.client=self.context.__enter__()
        module.app.state.imaging={'case_id':'TEST','reference_sha256':'test-reference-hash','ai_executed':False}
        self.state=self.client.post('/api/sessions').json()
    def tearDown(self):
        self.context.__exit__(None,None,None);self.folder.cleanup()
    def action(self,action,**kwargs):
        response=self.client.post('/api/sessions/'+self.state['id']+'/actions',json={'action':action,'expected_version':self.state['version'],**kwargs})
        if response.status_code==200:self.state=response.json()
        return response
    def test_reject_then_manual_report_and_persistence(self):
        self.assertEqual(self.action('import').status_code,409)
        for action in ['request','import','reject']:self.assertEqual(self.action(action).status_code,200)
        self.assertEqual(self.action('approve_report',report_text=' ').status_code,422)
        self.assertEqual(self.action('approve_report',report_text='Manual demonstration report').status_code,200)
        self.assertFalse(self.state['report']['reference_used']);self.assertFalse(self.state['report']['ai_used'])
        self.assertEqual(self.action('accept').status_code,409)
        self.assertEqual(self.action('doctor_review').status_code,200)
        saved=self.client.get('/api/sessions/'+self.state['id']).json()
        self.assertEqual(saved,self.state)
    def test_stale_version_and_encounter_isolation(self):
        original=self.state.copy();self.action('request')
        response=self.client.post('/api/sessions/'+self.state['id']+'/actions',json={'action':'import','expected_version':original['version']})
        self.assertEqual(response.status_code,409)
        second=self.client.post('/api/sessions').json();self.assertNotEqual(second['id'],self.state['id'])
        self.assertEqual(second['stage'],'encounter')
        self.assertEqual(self.client.get('/api/files/secret').status_code,404)
    def test_cross_origin_writes_rejected(self):
        self.assertEqual(self.client.post('/api/sessions',headers={'Origin':'https://unrelated.example'}).status_code,403)

if __name__=='__main__':unittest.main()
