import numpy as np

EPS=1e-6
DECISION={0:'NO_DATA',1:'UNSUITABLE',2:'CONDITIONAL',3:'SUITABLE',4:'REVIEW'}

def norm_diff(a,b):
    a=np.asarray(a,dtype=np.float32); b=np.asarray(b,dtype=np.float32)
    return np.divide(a-b,a+b,out=np.zeros_like(a),where=np.abs(a+b)>EPS)

def indices(blue,green,red,nir,swir=None):
    out={'ndvi':norm_diff(nir,red),'ndwi':norm_diff(green,nir)}
    out['evi']=2.5*(nir-red)/(nir+6*red-7.5*blue+1+EPS)
    if swir is not None:
        out['mndwi']=norm_diff(green,swir); out['ndbi']=norm_diff(swir,nir)
    return out

def suitability(features, legal_exclusion=None, official_layers_complete=False,
                dense_ndvi=.45, vegetation_ndvi=.25, water_ndwi=.20,
                steep_slope_deg=12.0):
    ndvi=features['ndvi']; shape=ndvi.shape
    valid=np.isfinite(ndvi); legal=np.zeros(shape,bool) if legal_exclusion is None else legal_exclusion.astype(bool)
    water=features.get('ndwi',np.zeros(shape))>water_ndwi
    dense=ndvi>dense_ndvi; green=ndvi>vegetation_ndvi
    slope=features.get('slope_deg',np.zeros(shape)); steep=slope>steep_slope_deg
    score=np.full(shape,100,dtype=np.float32)
    score-=dense*45; score-=(green&~dense)*25; score-=water*60; score-=steep*25; score-=legal*100
    score=np.clip(score,0,100)
    d=np.zeros(shape,np.uint8); d[valid&(score<50)]=1; d[valid&(score>=50)&(score<75)]=2; d[valid&(score>=75)]=3
    if not official_layers_complete: d[valid&(d==3)]=4
    d[valid&(legal|water|dense)]=1
    return {'score':score,'decision':d,'dense_green':dense,'water':water,'steep':steep}
