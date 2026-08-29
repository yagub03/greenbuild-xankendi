import unittest
import numpy as np
from greenbuild_xankendi.core import norm_diff,indices,suitability

class TestCore(unittest.TestCase):
    def test_ndvi_math(self): self.assertAlmostEqual(float(norm_diff([.6],[.2])[0]),.5,5)
    def test_dense_green_is_unsuitable(self):
        a=np.ones((2,2),np.float32); f=indices(a*.1,a*.2,a*.1,a*.7,a*.15)
        self.assertTrue(np.all(suitability(f,official_layers_complete=True)['decision']==1))
    def test_missing_official_layers_forces_review(self):
        a=np.ones((1,1),np.float32)*.2; f=indices(a,a,a,a,a)
        self.assertEqual(int(suitability(f,official_layers_complete=False)['decision'][0,0]),4)
    def test_legal_override(self):
        a=np.ones((1,1),np.float32)*.2; f=indices(a,a,a,a,a)
        r=suitability(f,np.ones((1,1),bool),official_layers_complete=True)
        self.assertEqual(int(r['decision'][0,0]),1)

if __name__=='__main__': unittest.main()
