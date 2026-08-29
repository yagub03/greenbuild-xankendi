from pathlib import Path
import hashlib, json

def sha256(path, chunk=1024*1024):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        while True:
            b=f.read(chunk)
            if not b: break
            h.update(b)
    return h.hexdigest()

def audit_tiff(path):
    try:
        import rasterio
    except ImportError as e:
        raise RuntimeError('Real TIFF audit requires rasterio/GDAL. Install requirements.txt.') from e
    path=Path(path)
    report={'file':path.name,'size_bytes':path.stat().st_size,'sha256':sha256(path)}
    with rasterio.open(path) as ds:
        report.update({
          'driver':ds.driver,'width':ds.width,'height':ds.height,'band_count':ds.count,
          'dtypes':list(ds.dtypes),'crs':str(ds.crs) if ds.crs else None,
          'transform':tuple(ds.transform),'bounds':tuple(ds.bounds),
          'resolution':tuple(abs(x) for x in ds.res),'nodata':ds.nodata,
          'descriptions':list(ds.descriptions),'colorinterp':[str(x) for x in ds.colorinterp],
          'block_shapes':[list(x) for x in ds.block_shapes],
          'overviews':{str(i):ds.overviews(i) for i in range(1,ds.count+1)},
          'tags':ds.tags(),
        })
        stats=[]
        for i in range(1,ds.count+1):
            arr=ds.read(i,out_shape=(1,min(ds.height,1024),min(ds.width,1024)),masked=True)
            vals=arr.compressed()
            if vals.size:
                import numpy as np
                q=np.percentile(vals,[1,2,50,98,99]).tolist()
                stats.append({'band':i,'min':float(vals.min()),'max':float(vals.max()),
                              'mean':float(vals.mean()),'std':float(vals.std()),'percentiles':q})
            else: stats.append({'band':i,'valid_pixels':0})
        report['sampled_statistics']=stats
    return report

def write_audit(path,out_json):
    r=audit_tiff(path)
    Path(out_json).parent.mkdir(parents=True,exist_ok=True)
    Path(out_json).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    return r
