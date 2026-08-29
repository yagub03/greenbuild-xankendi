import argparse,json
from pathlib import Path
from .raster_audit import write_audit

def main():
    p=argparse.ArgumentParser(prog='greenbuild-xankendi')
    s=p.add_subparsers(dest='command',required=True)
    a=s.add_parser('inspect-raster'); a.add_argument('tiff'); a.add_argument('--out',default='reports/tiff_audit.json')
    ns=p.parse_args()
    if ns.command=='inspect-raster':
        report=write_audit(ns.tiff,ns.out); print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
