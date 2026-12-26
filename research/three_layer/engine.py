"""Year-free source-local constraint engine. Python 3.10+, standard library only."""
from __future__ import annotations
import argparse, json, math
from pathlib import Path
from collections import defaultdict

GRAHAS = ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu")
HERE = Path(__file__).resolve().parent

class Conflict(ValueError):
    pass

def symbolic(model):
    """Equality propagation both ways, with original assertions and link provenance.
    No equality across model boundaries or across distinct fields."""
    events = model["events"]
    nodes = {(e,f) for e in events for f in model["birth_fields"]}
    known, origins, direct, trace = {}, defaultdict(set), defaultdict(list), []
    hypotheses = []
    for fact in model["facts"]:
        e,f,v = fact["event"],fact["field"],fact["value"]
        if e not in events: raise ValueError(f"unknown event {e}")
        key = e,f
        nodes.add(key)
        if fact["grade"] not in ("explicit","identified"):
            hypotheses.append(fact)
            continue
        if key in known and known[key] != v:
            raise Conflict(f"{model['id']}: conflicting facts at {key}")
        known[key] = v
        origins[key].add(fact["id"])
        direct[key].append(fact["id"])
    links = []
    for link in model["equalities"]:
        a,b = link["a"],link["b"]
        if a not in events or b not in events: raise ValueError("foreign event")
        for f in link["fields"]:
            x,y = (a,f),(b,f)
            nodes.update((x,y))
            links.append((x,y,link["id"]))
    rounds = 0
    while True:
        changed = False
        rounds += 1
        for x,y,lid in links:
            for a,b in ((x,y),(y,x)):
                if a not in known: continue
                if b in known and known[b] != known[a]:
                    raise Conflict(f"{model['id']}: {lid}: {a}={known[a]}, {b}={known[b]}")
                new = b not in known
                if new:
                    known[b] = known[a]
                    trace.append({"from":list(a),"to":list(b),"value":known[a],"link":lid})
                sources = origins[a] | {lid}
                extra = sources - origins[b]
                if new or extra:
                    origins[b].update(extra)
                    changed = True
        if not changed: break
    # Validate temporal partial order; never treat sequence as an elapsed interval.
    edges = model["chronology"]
    adj = defaultdict(list)
    for edge in edges:
        a,b = edge["before"],edge["after"]
        if a not in events or b not in events: raise ValueError("foreign chronology event")
        adj[a].append(b)
    visiting, visited = set(), set()
    def visit(a):
        if a in visiting: raise Conflict("chronology cycle")
        if a in visited: return
        visiting.add(a)
        for b in adj[a]: visit(b)
        visiting.remove(a); visited.add(a)
    for e in events: visit(e)
    rows = {}
    for e,f in sorted(nodes):
        if (e,f) in known:
            rows.setdefault(e,{})[f] = {"value":known[e,f],"direct":sorted(direct[e,f]),
                "provenance":sorted(origins[e,f]),"status":"direct" if direct[e,f] else "propagated"}
        elif e == model["birth"]:
            rows.setdefault(e,{})[f] = {"value":None,"status":"unknown","direct":[],"provenance":[]}
    # Compute reachability in both temporal directions; retain path evidence,
    # but never transform a narrative earlier/later edge into a rate.
    reach=[]
    for a in events:
        stack=[(a,[a])]
        seen={a}
        while stack:
            x,path=stack.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y); stack.append((y,path+[y]))
                    reach.append({"before":a,"after":y,"path":path+[y]})
    return {"id":model["id"],"birth":model["birth"],"events":rows,
            "hypotheses":hypotheses,"chronology":edges,"chronology_reachability":reach,"relations":model["relations"],
            "propagation":trace,"rounds":rounds,"new_fields":len(trace)}

def ray(lon,lat):
    if not math.isfinite(lon) or not math.isfinite(lat) or not -90 <= lat <= 90:
        raise ValueError("invalid longitude/latitude")
    a,b = math.radians(lon % 360),math.radians(lat)
    return (math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b))

def project(lon,lat,radii=(1,2,3)):
    """Radii are display units, never astronomical distances."""
    if len(radii)!=3 or not all(math.isfinite(r) and r>0 for r in radii) or not radii[0]<radii[1]<radii[2]:
        raise ValueError("require three increasing positive display radii")
    u=ray(lon,lat)
    return {layer:[r*x for x in u] for layer,r in zip(("earth","graha","stellar"),radii)}

def separation(a,b):
    u,v=ray(a["lon"],a["lat"]),ray(b["lon"],b["lat"])
    cross=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    return math.degrees(math.atan2(math.hypot(*cross),sum(x*y for x,y in zip(u,v))))

def signed_offset(a,b): return (b["lon"]-a["lon"]) % 360

def within(x,lo,hi,cyclic=False):
    if not all(math.isfinite(z) for z in (x,lo,hi)): raise ValueError("nonfinite bound")
    if cyclic and not (0<=lo<=360 and 0<=hi<=360): raise ValueError("invalid arc")
    if cyclic and hi==360: return x>=lo or x==0
    return (lo<=x<=hi) if lo<=hi else (cyclic and (x>=lo or x<=hi))

def align(a,b,rule):
    kind=rule["kind"]
    if kind=="separation":
        if not 0<=rule["min"]<=rule["max"]<=180: raise ValueError("invalid separation range")
        return within(separation(a,b),rule["min"],rule["max"])
    if kind=="elongation": return within(signed_offset(a,b),rule["min"],rule["max"],True)
    if kind=="same_direction":
        if not 0<=rule["tolerance_deg"]<=180: raise ValueError("invalid direction tolerance")
        return separation(a,b)<=rule["tolerance_deg"]
    raise ValueError(f"unsupported angular rule {kind}")

def geometry(result, profile=None):
    """Optional finite candidate solver. No implicit zodiac, stars, or ephemeris.
    Candidate sets must be declared complete WITHIN the caller's supplied scenario,
    never assumed exhaustive for the historical sky. Unknown domains remain None.
    Arc consistency prunes both ways; enumeration proves global consistency only
    for supplied candidate sets, including all active geometric constraints."""
    profile=profile or {}
    if profile and profile.get("witness")!=result["id"]: raise ValueError("wrong witness profile")
    if any(k in profile for k in ("year","epoch","ephemeris","constants","ayanamsa","obliquity")):
        raise ValueError("epoch/model parameters not accepted")
    birth=result["events"][result["birth"]]
    domains={g:None for g in GRAHAS}
    reject=[]
    for body,spec in profile.get("candidates",{}).items():
        if body not in GRAHAS: raise ValueError("invalid graha")
        if not spec.get("complete_within_scenario"): raise ValueError("declare candidate scope")
        vals=[]
        for c in spec["points"]:
            ray(c["lon"],c["lat"])
            # Only supplied semantic labels may be compared; no invented sign/stellar map.
            for field,label in ((body+".rasi","rasi"),(body+".nakshatra","nakshatra")):
                wanted=birth.get(field,{}).get("value")
                if wanted is not None and label in c and c[label]!=wanted:
                    reject.append({"body":body,"id":c["id"],"reason":field}); break
            else: vals.append(c)
        if not vals: raise Conflict(f"empty candidate domain: {body}")
        if len({c["id"] for c in vals})!=len(vals): raise ValueError("duplicate candidate id")
        domains[body]=vals
    # Outer-layer directions can be explicit endpoints of caller-supplied
    # angular relations. Merely naming a nakshatra in the text does not
    # create a numeric star point or a Moon-on-yogatara constraint.
    stars=profile.get("stars",[])
    if len({s["id"] for s in stars})!=len(stars): raise ValueError("duplicate stellar id")
    for star in stars:
        ray(star["lon"],star["lat"])
        domains["star:"+star["id"]]=[star]
    pending=[]; active=[]
    for rule in profile.get("angular_rules",[]):
        a,b=rule["a"],rule["b"]
        if a not in domains or b not in domains or a==b: raise ValueError("invalid endpoints")
        if domains[a] is None or domains[b] is None: pending.append(rule)
        else: active.append(rule)
    changed=True; rounds=0
    while changed:
        changed=False; rounds+=1
        for r in active:
            a,b=r["a"],r["b"]
            for x,y,rev in ((a,b,False),(b,a,True)):
                keep=[]
                for p in domains[x]:
                    if any(align(q,p,r) if rev else align(p,q,r) for q in domains[y]): keep.append(p)
                    else: reject.append({"body":x,"id":p["id"],"reason":r["id"]})
                if not keep: raise Conflict(f"empty domain under {r['id']}: {x}")
                if len(keep)!=len(domains[x]): changed=True; domains[x]=keep
    # Deterministic DFS verifies cycles, records supported values, never fills unknown bodies.
    keys=sorted((g for g in domains if domains[g] is not None),key=lambda g:(len(domains[g]),g))
    support=defaultdict(set); solutions=0; searched=0
    cap=profile.get("max_nodes",100000)
    if not isinstance(cap,int) or cap<1: raise ValueError("bad search cap")
    limited=False
    def dfs(i,assignment):
        nonlocal solutions,searched,limited
        if searched>=cap: limited=True; return
        searched+=1
        if i==len(keys):
            solutions+=1
            for g,p in assignment.items(): support[g].add(p["id"])
            return
        g=keys[i]
        for p in domains[g]:
            assignment[g]=p
            if all(r["a"] not in assignment or r["b"] not in assignment or
                   align(assignment[r["a"]],assignment[r["b"]],r) for r in active):
                dfs(i+1,assignment)
            del assignment[g]
            if limited: return
    if keys:
        dfs(0,{})
        if not limited and not solutions: raise Conflict("no globally consistent scenario")
        if not limited:
            for g in keys:
                domains[g]=[p for p in domains[g] if p["id"] in support[g]]
    fixed={g:domains[g][0] for g in GRAHAS if domains[g] is not None and len(domains[g])==1}
    unresolved=[g for g in GRAHAS if g not in fixed]
    neighbors={}
    for g,p in fixed.items():
        other=[(h,q) for h,q in fixed.items() if h!=g]
        # Poles have no unique longitude; co-longitude bodies are ties, not predecessors.
        other_lon=[(h,q) for h,q in other if abs(q["lat"])!=90] if abs(p["lat"])!=90 else []
        prev=[((p["lon"]-q["lon"])%360,h) for h,q in other_lon if (p["lon"]-q["lon"])%360!=0]
        nex=[(signed_offset(p,q),h) for h,q in other_lon if signed_offset(p,q)!=0]
        def tied(items):
            if not items: return []
            best=min(x[0] for x in items)
            return sorted(h for d,h in items if math.isclose(d,best,abs_tol=1e-10))
        near=[(separation(p,q),h) for h,q in other]
        stellar=[(separation(p,s),s["id"]) for s in stars]
        neighbors[g]={"previous_known":tied(prev),"next_known":tied(nex),
                      "same_longitude_known":sorted(h for h,q in other_lon if signed_offset(p,q)==0),
                      "nearest_known_angular":tied(near),"unresolved_other_bodies":unresolved,
                      "nearest_supplied_stars":tied(stellar),
                      "stellar_catalog_complete":bool(profile.get("stellar_catalog_complete",False)),
                      "globally_verified":not limited,
                      "ray":project(p["lon"],p["lat"])}
    return {"domains":{g:domains[g] for g in GRAHAS},"stellar_directions":stars,"fixed":fixed,"unresolved":unresolved,"adjacency":neighbors,
            "pending_rules":pending,"pruning":reject,"arc_rounds":rounds,
            "scenario_solutions":solutions if keys and not limited else None,
            "search_limited":limited,"search_nodes":searched,
            "scope":"caller-supplied scenario only" if keys else "symbolic only; no numerical directions"}

def run(data,profiles=None):
    profiles=profiles or {}
    ids=[m["id"] for m in data["models"]]
    if len(set(ids))!=len(ids) or not set(profiles)<=set(ids): raise ValueError("invalid witness set")
    out=[]
    for m in data["models"]:
        s=symbolic(m)
        s["geometry"]=geometry(s,profiles.get(m["id"]))
        out.append(s)
    return {"schema":"ramayana-three-layer-v1","models":out,
            "policy":"No birth year, no orbital constants, no inferred star grid, no cross-work transfer."}

def charts(data,result):
    lines=["# Independent birth charts — three-layer constraint engine",
           "", "No birth year or angular calibration. Blank signs are unknown, not empty sky.",
           "Sign boxes are a named layout only; they do not establish degree boundaries.",""]
    for m,s in zip(data["models"],result["models"]):
        b=s["events"][s["birth"]]
        def val(f): return b.get(f,{}).get("value")
        def show(f):
            v=val(f)
            if v is None: return "Unknown"
            return str(v)+(" (propagated)" if b[f]["status"]=="propagated" else "")
        sign_labels=defaultdict(list)
        for g in GRAHAS:
            if val(g+".rasi"): sign_labels[val(g+".rasi")].append(g)
        if val("lagna"): sign_labels[val("lagna")].append("Lagna")
        else:
            for hint in s["hypotheses"]:
                if hint["event"]==m["birth"] and hint["field"]=="lagna" and "display_rasi" in hint:
                    sign_labels[hint["display_rasi"]].append("Lagna?") # display only
        def cell(sign): return sign+(" — "+", ".join(sign_labels[sign]) if sign_labels[sign] else " —")
        lines += [f"## {m['title']}", "", "| | | | |","|---|---|---|---|",
                  "| "+" | ".join(cell(x) for x in ("Mīna","Meṣa","Vṛṣabha","Mithuna"))+" |",
                  f"| {cell('Kumbha')} | Earth |  | {cell('Karkaṭa')} |",
                  f"| {cell('Makara')} |  |  | {cell('Siṃha')} |",
                  "| "+" | ".join(cell(x) for x in ("Dhanu","Vṛścika","Tulā","Kanyā"))+" |","",
                  "| Field | Value |","|---|---|"]
        for f in ("month","paksha","tithi","birth_star","lagna","time","daylight","ucca_count","own_ucca"):
            lines.append(f"| {f} | {show(f)} |")
        for g in GRAHAS: lines.append(f"| {g} rāśi | {show(g+'.rasi')} |")
        lines += ["","Natal relation(s): "+("; ".join(r["description"] for r in m["relations"] if r.get("natal")) or "None stated"),
                  "", "Provisional clues: "+("; ".join(f"{h['field']}: {h['value']} ({h['source']})" for h in s["hypotheses"] if h["event"]==m["birth"] or h.get("natal")) or "None"),
                  "", "Non-natal contextual clues: "+("; ".join(f"{h['field']}: {h['value']} ({h['source']})" for h in s["hypotheses"] if h["event"]=="ritual_calendar") or "None"),
                  "", f"Derived event/field fills: {s['new_fields']}. Numerical directions: {len(s['geometry']['fixed'])}/9. Named ucca membership: 0 authenticated.",
                  "", "Unknown directions cannot yield actual stellar or planetary adjacency.",""]
    return "\n".join(lines)+"\n"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=HERE/"constraints.json")
    p.add_argument("--profiles",type=Path)
    p.add_argument("--out",type=Path,default=HERE/"results.json")
    p.add_argument("--charts",type=Path,default=HERE/"charts.md")
    a=p.parse_args()
    data=json.loads(a.data.read_text())
    prof=json.loads(a.profiles.read_text()) if a.profiles else None
    result=run(data,prof)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    a.charts.write_text(charts(data,result))
    for s in result["models"]:
        print(s["id"],"propagated",s["new_fields"],"fixed directions",len(s["geometry"]["fixed"]))
if __name__=="__main__": main()
