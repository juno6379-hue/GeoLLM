"""Master supervisor CLI for the separate frozen RQ1 appendix collector."""
import argparse
import json
from .run_rq1_appendix import run

def main():
    p=argparse.ArgumentParser()
    for name in ('profile','benchmark','inputs','output'):
        p.add_argument('--'+name,required=True)
    p.add_argument('--execute',action='store_true')
    a=p.parse_args()
    result=run(a.profile,a.benchmark,a.output,execute=a.execute,inputs=a.inputs)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
