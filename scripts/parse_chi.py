"""Strict reader for the observed CHI binary layout; not a universal CHI decoder."""
import argparse,csv,hashlib,json,math,struct
from pathlib import Path

def parse(path):
 b=path.read_bytes()
 def i(o):return struct.unpack_from('<i',b,o)[0]
 n=i(4)
 if not 1<=n<=64:raise ValueError('Invalid technique length')
 tag=b[8:8+n].decode('ascii');m=i(8+n)
 if not 1<=m<=256:raise ValueError('Invalid title length')
 e=12+n+m
 if tag not in ('CV','LSV','OCPT'):raise ValueError('Unsupported technique '+tag)
 count=i(e+577);off=e+1653
 if count<=0 or count!=i(e+585):raise ValueError('Point counts disagree or are invalid')
 if len(b)!=off+4*count:raise ValueError('Length mismatch: header points=%s, payload bytes=%s'%(count,len(b)-off))
 vals=struct.unpack_from('<%df'%count,b,off)
 if not all(math.isfinite(v) for v in vals):raise ValueError('Nonfinite values')
 def f(k):return round(struct.unpack_from('<f',b,e+k)[0],7)
 meta=dict(file=path.name,sha256=hashlib.sha256(b).hexdigest(),technique=tag,points=count,data_offset=off,axis_validation='header reconstruction; not vendor TXT verified',first_sample='initial potential / t=0 convention')
 if tag=='OCPT':
  dt=f(1085);duration=f(1109)
  if dt<=0 or duration<=0 or count>round(duration/dt):raise ValueError('Invalid time parameters')
  meta.update(dt_s=dt,planned_duration_s=duration)
  return ['time_s','E_reference_V'],[(k*dt,v) for k,v in enumerate(vals)],meta
 start,end,high,low,rate,step=f(1053),f(1057),f(1061),f(1065),f(1069),f(1085)
 if step<=0 or rate<=0 or not all(math.isfinite(v) for v in (start,end,high,low,rate,step)):raise ValueError('Invalid sweep parameters')
 meta.update(start_V=start,end_V=end,high_V=high,low_V=low,scan_rate_V_s=rate,step_V=step)
 if tag=='LSV':
  if count!=round(abs(end-start)/step):raise ValueError('LSV count/span mismatch')
  x=[start+k*step*(1 if end>start else -1) for k in range(count)]
 else:
  if not high>low or abs(start-low)>1e-6 or f(1077)!=1:raise ValueError('CV start/direction not supported by this profile')
  half=round((high-low)/step)
  if half<1 or abs(half*step-(high-low))>2e-6:raise ValueError('CV span/step mismatch')
  if count>round(f(1081))*half:raise ValueError('CV exceeds planned segments')
  x=[low+(q if q<=half else 2*half-q)*step for k in range(count) for q in [k%(2*half)]]
  meta.update(complete_cycles=count//(half*2),remaining_points=count%(half*2),planned_segments=f(1081))
 return ['E_reference_V','current_A'],list(zip(x,vals)),meta

def main():
 a=argparse.ArgumentParser();a.add_argument('input',type=Path);a.add_argument('output',type=Path);args=a.parse_args()
 files=sorted(args.input.glob('*.bin')) if args.input.is_dir() else [args.input]
 if not files:a.error('No BIN files found')
 args.output.mkdir(parents=True,exist_ok=False);report=[]
 for p in files:
  try:
   header,rows,meta=parse(p)
   with (args.output/(p.stem+'.csv')).open('w',newline='',encoding='utf-8-sig') as h:
    w=csv.writer(h);w.writerow(header);w.writerows(rows)
   meta['status']='validated_observed_layout';report.append(meta)
  except (ValueError,struct.error,UnicodeError,OSError) as ex:report.append(dict(file=p.name,status='rejected',error=str(ex)))
 (args.output/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'exported':sum(r['status']!='rejected' for r in report),'rejected':sum(r['status']=='rejected' for r in report)}))
 return 2 if any(r['status']=='rejected' for r in report) else 0
if __name__=='__main__':raise SystemExit(main())
