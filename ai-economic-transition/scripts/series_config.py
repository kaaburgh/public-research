"""One source of truth for harmonized comparator series and quality policies."""
from datetime import date, timedelta

PAIRS = {"DE_J":("DE","J"),"DE_C":("DE","C"),"DE_G-I":("DE","G-I"),
         "DE_M-N":("DE","M_N"),"FR_J":("FR","J"),"EU27_J":("EU27_2020","J")}
# M_N is Eurostat’s NACE A10 code; keep the DE_M-N key for snapshot compatibility.
# Main German ICT series retain existing names for historical snapshot compatibility.
def pair_names(key):
    return ("employment","output") if key=="DE_J" else ("employment_"+key,"output_"+key)

def euro_specs():
    out={"unemployment":("une_rt_m",dict(freq="M",s_adj="SA",age="TOTAL",sex="T",unit="PC_ACT",geo="DE",sinceTimePeriod="2015-01"))}
    for key,(geo,sector) in PAIRS.items():
        e,o=pair_names(key)
        base=dict(freq="Q",s_adj="NSA",geo=geo,nace_r2=sector,sinceTimePeriod="2015")
        out[e]=("namq_10_a10_e",dict(base,unit="THS_PER",na_item="EMP_DC"))
        out[o]=("namq_10_a10",dict(base,unit="CLV_PCH_SM",na_item="B1G"))
    return out

EURO_SPECS=euro_specs()
INDEED=("DE_total","DE_software","US_total","US_software")
FEEDS=INDEED+tuple(EURO_SPECS)
CORE=INDEED+("unemployment","employment","output")

def period_end(t):
    import calendar
    if "-Q" in t:
        y,q=t.split("-Q"); m=int(q)*3
        return date(int(y),m,calendar.monthrange(int(y),m)[1])
    if len(t)==7:
        y,m=map(int,t.split("-")); return date(y,m,calendar.monthrange(y,m)[1])
    return date.fromisoformat(t)

def expected_next(t):
    if "-Q" in t:
        y,q=map(int,t.split("-Q")); return f"{y+(q==4)}-Q{q%4+1}"
    if len(t)==7:
        y,m=map(int,t.split("-")); return f"{y+(m==12):04d}-{m%12+1:02d}"
    return (date.fromisoformat(t)+timedelta(days=1)).isoformat()

def quality(series, as_of):
    """Conservative lag budgets, not exact source release-calendar guarantees."""
    out={}
    for name in FEEDS:
        s=series.get(name,{})
        if not s:
            out[name]={"state":"missing","core":name in CORE};continue
        periods=sorted(s)
        budget=21 if name in INDEED else 75 if name=="unemployment" else 155
        age=(as_of-period_end(periods[-1])).days
        gaps=[]
        for a,b in zip(periods,periods[1:]):
            if expected_next(a)!=b: gaps.append({"after":a,"before":b})
        invalid=[]
        for t,r in s.items():
            v=r["value"]
            if (name in INDEED and v<0) or (name=="unemployment" and not 0<=v<=100) or (name.startswith("employment") and v<=0) or (name.startswith("output") and v<=-100):
                invalid.append(t)
        # In a quarterly release a current, not-yet-ended quarter should not be present.
        state="invalid" if invalid or age<0 else "stale" if age>budget else "gaps" if gaps else "ok"
        out[name]={"state":state,"core":name in CORE,"latest":periods[-1],"earliest":periods[0],
                   "count":len(periods),"age_days":age,"max_lag_days":budget,
                   "gaps":gaps,"invalid_periods":invalid}
    return out
