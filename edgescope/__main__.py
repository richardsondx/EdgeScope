import argparse
import hashlib
import json
import sys
from pathlib import Path
from .core import moments,require
from .band import band
from .bernstein import analyze


def unique(pairs):
    d=dict(pairs)
    require(len(d)==len(pairs),'duplicate JSON key')
    return d


def reject(x):
    raise ValueError('use integers and rational strings')


def verify(raw,mode,width=None):
    d=json.loads(raw,object_pairs_hook=unique,parse_constant=reject,parse_float=reject)
    require(type(d) is dict,'expected object')
    require((mode=='band')==(width is not None),'supply --width only for band')
    if mode=='band':
        result=band(d,width)
    elif mode=='bins':
        result=analyze(d)
    elif mode=='moments':
        result=moments(d)
    else:
        raise ValueError('unknown mode')
    return dict(schema='edgescope/1',mode=mode,sha256=hashlib.sha256(raw).hexdigest(),
                assumptions='External data, selection and provenance unverified. No global gap verdict.',
                result=result)


def main():
    parser=argparse.ArgumentParser(prog='edgescope')
    parser.add_argument('mode',choices=['bins','band','moments'])
    parser.add_argument('input')
    parser.add_argument('--width')
    args=parser.parse_args()
    try:
        raw=Path(args.input).read_bytes()
        print(json.dumps(verify(raw,args.mode,args.width),indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError,OSError,AttributeError,RecursionError) as e:
        print(json.dumps(dict(error=str(e),verdict='INVALID INPUT')),file=sys.stderr)
        return 2
    return 0


if __name__=='__main__':
    sys.exit(main())
