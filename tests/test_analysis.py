from pathlib import Path
import sys
import unittest
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from analyze import dr_att,design,balance,COVARIATES

class CausalTests(unittest.TestCase):
    def test_correct_outcome_model_recovers_constant_effect_with_wrong_propensity(self):
        t=np.tile([0.,1.],100);m0=np.arange(200,dtype=float);y=m0+7*t
        effect,se=dr_att(y,t,np.full(200,.8),m0)
        self.assertAlmostEqual(effect,7);self.assertAlmostEqual(se,0)
    def test_correct_propensity_cancels_balanced_residuals_with_wrong_outcome_model(self):
        t=np.tile([0.,1.],100);baseline=np.repeat(np.arange(100),2);y=baseline+5*t
        effect,_=dr_att(y,t,np.full(200,.5),np.zeros(200))
        self.assertAlmostEqual(effect,5)
    def test_dollar_scale_equivariance(self):
        t=np.tile([0.,1.],100);y=np.arange(200,dtype=float);e=np.full(200,.4);m=np.zeros(200)
        a,se=dr_att(y,t,e,m);b,se2=dr_att(100*y,t,e,m)
        self.assertAlmostEqual(b,100*a);self.assertAlmostEqual(se2,100*se)
    def test_clipping_avoids_infinite_weights(self):
        effect,se=dr_att(np.arange(20),np.tile([0.,1.],10),np.ones(20),np.zeros(20))
        self.assertTrue(np.isfinite([effect,se]).all())
    def test_design_excludes_outcome_and_treatment(self):
        d=pd.DataFrame({c:[0.,1.,2.] for c in COVARIATES});d['re78']=3;d['treat']=1
        original=design(d);d['re78']=1e9;d['treat']=0
        np.testing.assert_array_equal(original,design(d))
if __name__=='__main__':unittest.main()
