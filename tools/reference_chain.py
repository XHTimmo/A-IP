"""Exercise both references simultaneously, including shutdown and load steps."""
import argparse
import csv
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from sim import run

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'ics55_ecos_bgr/build/chain'


def table(ip):
    with (ROOT/f'ics55_ecos_{ip}/reports/pvt.csv').open() as f:
        return {r.get('model',r.get('corner')):int(r['code']) for r in csv.DictReader(f)}


def netlist(ip,view):
    root=ROOT/f'ics55_ecos_{ip}'
    if view=='schematic': return (root/f'views/ics55_{ip}.sp').read_text()
    return (root/'build/physical'/f'{view}.reduced.spice').read_text().replace('\\$','zz').replace('$','zz')


def check(args):
    view,model,supply,temp=args
    name=f'{view}_{model}_{supply}_{temp}'
    deck='\n'.join(netlist(ip,view) for ip in ['bgr','vref','iref'])
    pins=' '.join('rail' if it[model] & (1<<i) else '0' for i in range(5))
    extra=f'''Ven en 0 pwl(0 0 110u 0 112u {supply} 175u {supply} 177u 0)
Xbuf rail 0 ref en vo ics55_vref
Xi rail 0 ref en io {pins} ics55_iref
Cbuf vo 0 10p
Iloadbuf vo 0 pwl(0 0 130u 0 131u 50u 145u 50u 146u 0)
Vclamp io 0 pwl(0 0 10u 1.2 140u 1.2 141u 0.6 155u 0.6 156u 1.8 166u 1.8 167u 1.2)'''
    parts=model.split('_')
    rows=run(OUT/name,cmd='tran .05u 210u 0 .1u',code=bt[model],corner=(*parts,parts[2]),
             temp=temp,ramp=f'pwl(0 0 10u {supply})',deck=deck,extra=extra,
             probes='v(ref) v(vo) i(vclamp) i(vd)')
    if rows[-1][0]<209.99e-6: raise ValueError(name)
    def levels(a,b): return [r for r in rows if a<=r[0]*1e6<=b]
    steady=[r for a,b in [(125,129),(136,139),(151,154),(162,165),(172,174)] for r in levels(a,b)]
    off=levels(90,109)+levels(200,209)
    active=levels(110,174)
    voltage=[r[2] for r in steady]
    current=[r[3]*1e6 for r in steady]
    tests=dict(bgr=all(1.176<=r[1]<=1.224 for r in steady),
               vref=1.176<=min(voltage)<=max(voltage)<=1.224,
               iref=9.5<=min(current)<=max(current)<=10.5,
               disabled=all(abs(r[2])<.02 and abs(r[3])<50e-9 for r in off))
    return dict(view=view,model=model,vdd=supply,temp_C=temp,bgr_code=bt[model],iref_code=it[model],
                bgr_peak_V=max(r[1] for r in rows),vref_min_V=min(voltage),vref_max_V=max(voltage),
                iref_min_uA=min(current),iref_max_uA=max(current),vref_peak_V=max(r[2] for r in active),
                iref_peak_uA=max(r[3]*1e6 for r in active),max_steady_supply_uA=max(-r[4]*1e6 for r in steady),
                failures=' '.join(k for k,v in tests.items() if not v))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pex',action='store_true')
    args=parser.parse_args()
    bt=table('bgr');it=table('iref')
    views=['schematic']+(['typ','cbest','cworst','rcbest','rcworst'] if args.pex else [])
    points=[('tt_tt_tt',3.3,27),('ss_ss_ss',3,-40),('ff_ff_ff',3.6,125),
            ('snfp_ss_ff',3.6,-40),('fnsp_ff_ss',3,125)]
    OUT.mkdir(parents=True,exist_ok=True)
    output=OUT/'chain.csv'
    output.unlink(missing_ok=True)
    with ThreadPoolExecutor(int(os.getenv('JOBS','6'))) as pool:
        rows=list(pool.map(check,[(view,*point) for view in views for point in points]))
    with output.open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
    print(output,len(rows),'cases',sum(bool(r['failures']) for r in rows),'failed')
    if any(r['failures'] for r in rows): raise SystemExit(1)
