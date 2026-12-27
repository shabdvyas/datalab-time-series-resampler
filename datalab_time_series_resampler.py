"""DataLab Time-Series Resampler - stdlib only."""
from datetime import datetime, timedelta
import statistics
RAW=[("2026-12-26T00:15:00",21.0),("2026-12-26T01:05:00",20.5),("2026-12-26T02:40:00",20.0),
     ("2026-12-26T05:10:00",19.5),("2026-12-26T06:20:00",22.0),("2026-12-26T07:55:00",24.5),
     ("2026-12-26T12:30:00",30.0),("2026-12-26T13:45:00",31.5),("2026-12-26T18:05:00",27.0),
     ("2026-12-26T19:50:00",25.5),("2026-12-26T23:10:00",22.5)]

def bucket_start(ts,hours):
    return ts.replace(hour=(ts.hour//hours)*hours,minute=0,second=0,microsecond=0)

def resample(raw,hours=6):
    buckets={}
    for iso,val in raw:
        ts=datetime.fromisoformat(iso); buckets.setdefault(bucket_start(ts,hours),[]).append(val)
    start=min(buckets); end=max(buckets); out=[]; cur=start
    while cur<=end:
        vals=buckets.get(cur,[])
        out.append({"start":cur,"count":len(vals),
                    "mean":round(statistics.mean(vals),2) if vals else None,
                    "sum":round(sum(vals),2) if vals else None,
                    "min":min(vals) if vals else None,"max":max(vals) if vals else None})
        cur+=timedelta(hours=hours)
    return out

def fill(rows,method="ffill"):
    vals=[r["mean"] for r in rows]
    if method=="ffill":
        last=None
        for i,v in enumerate(vals):
            if v is None: vals[i]=last
            else: last=v
    else:  # linear interpolation
        known=[i for i,v in enumerate(vals) if v is not None]
        for i,v in enumerate(vals):
            if v is None and known:
                prev=max([k for k in known if k<i],default=known[0])
                nxt=min([k for k in known if k>i],default=known[-1])
                vals[i]=vals[prev] if prev==nxt else round(vals[prev]+(vals[nxt]-vals[prev])*(i-prev)/(nxt-prev),2)
    return vals

def main():
    rows=resample(RAW,6)
    print("DataLab Time-Series Resampler (6-hour buckets)")
    for r in rows: print(f"  {r['start']:%H:%M} count={r['count']} mean={r['mean']} min={r['min']} max={r['max']} sum={r['sum']}")
    hourly=resample(RAW,3)
    print("3-hour means:",[r["mean"] for r in hourly])
    print("forward-filled:",fill(hourly,"ffill"))
    print("interpolated:  ",fill(hourly,"linear"))

if __name__=="__main__": main()
