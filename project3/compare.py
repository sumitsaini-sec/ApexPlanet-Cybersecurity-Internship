"""Compare an offline header fixture to the observed application response."""
import json
from pathlib import Path

def missing(headers):
    required = {'X-Content-Type-Options':'nosniff', 'X-Frame-Options':'DENY',
                'Referrer-Policy':'no-referrer', 'Cache-Control':'no-store'}
    return [k for k,v in required.items() if headers.get(k)!=v]

if __name__=='__main__':
    fixture={'X-Frame-Options':'DENY','Cache-Control':'no-store'}
    observed=json.loads((Path(__file__).parent/'evidence/headers.json').read_text())
    print('Before | offline example, never served')
    for key in missing(fixture):
        print('Missing |',key)
    print('After  | local HTTP response')
    for key in missing(fixture):
        print(key,'=',observed.get(key,'absent'))
    if missing(observed):
        raise SystemExit('Header regression')
    print('PASS | 4 of 4 exact header values verified')
