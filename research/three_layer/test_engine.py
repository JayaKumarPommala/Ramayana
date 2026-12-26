import json, math, unittest
from pathlib import Path
from engine import run, symbolic, geometry, ray, project, separation, Conflict, within
D=json.loads(Path(__file__).with_name("constraints.json").read_text())
def p(id,lon,lat=0,**kw): return dict(id=id,lon=lon,lat=lat,**kw)
def domain(*points): return dict(complete_within_scenario=True,points=points)
def rule(id,a,b,lo,hi,kind="elongation"): return dict(id=id,a=a,b=b,min=lo,max=hi,kind=kind)

class Tests(unittest.TestCase):
    def setUp(self):
        self.r=run(D)
        self.by={x["id"]:x for x in self.r["models"]}
    def test_known_counts(self):
        self.assertEqual([x["new_fields"] for x in self.r["models"]],[6,0,6,24])
        self.assertTrue(all(not x["geometry"]["fixed"] for x in self.r["models"]))
    def test_independence(self):
        for witness in ("VAL_REC","VAL_CE"):
            self.assertIsNone(self.by[witness]["events"]["birth"]["Sun.rasi"]["value"])
        self.assertEqual(self.by["ADH"]["events"]["birth"]["Sun.rasi"]["value"],"Meṣa")
        self.assertIsNone(self.by["ADH"]["events"]["birth"]["lagna"]["value"])
        self.assertIsNone(self.by["VAL_CE"]["events"]["birth"]["lagna"]["value"])
        self.assertIsNone(self.by["VAL_REC"]["events"]["birth"]["paksha"]["value"])
    def test_coronation_backlink_no_star_leak(self):
        v=self.by["VAL_REC"]
        self.assertEqual(v["events"]["birth"]["lagna"]["value"],"Karkaṭa")
        self.assertIn("VAL_REC.E02",v["events"]["birth"]["lagna"]["provenance"])
        self.assertEqual(v["events"]["birth"]["birth_star"]["value"],"Punarvasu")
        self.assertEqual(v["events"]["coronation"]["event_star"]["value"],"Puṣya")
        self.assertIsNone(v["events"]["birth"]["time"]["value"])
    def test_ananda_bidirectional_derived(self):
        v=self.by["AN"]["events"]
        self.assertEqual(v["birth"]["time"]["value"],"Madhyāhna")
        self.assertEqual(v["sara_2"]["Sun.rasi"]["status"],"propagated")
        self.assertEqual(v["manohara_12"]["lagna"]["status"],"propagated")
        self.assertNotIn("month_convention",v["birth"])
    def test_timeline(self):
        a=self.by["VAL_REC"]["chronology_reachability"]
        self.assertTrue(any(x["before"]=="birth" and x["after"]=="march_tomorrow" for x in a))
    def test_equal_conflict(self):
        import copy
        m=copy.deepcopy(D["models"][0])
        m["facts"].append(dict(id="bad",event="coronation",field="lagna",value="Meṣa",grade="explicit"))
        with self.assertRaises(Conflict): symbolic(m)
    def test_invalid_cross_witness(self):
        with self.assertRaises(ValueError): geometry(self.by["ADH"],{"witness":"AN"})
    def test_projection(self):
        a=project(25,41)
        for r,v in zip((1,2,3),a.values()): self.assertAlmostEqual(math.hypot(*v),r)
        self.assertAlmostEqual(separation(p("A",0,89),p("B",180,89)),2)
        self.assertAlmostEqual(separation(p("A",359),p("B",1)),2)
    def test_reverse_star_and_forward_planet(self):
        # Synthetic scenario only, not astronomical evidence.
        profile={"witness":"VAL_REC","candidates":{
            "Sun":domain(p("s1",350),p("s2",80)),
            "Moon":domain(p("m1",90),p("m2",180)),
            "Mars":domain(p("a1",110),p("a2",250))},
            "stars":[p("X",90)],
            "angular_rules":[rule("phase","Sun","Moon",95,105),
                             rule("follow","Moon","Mars",15,25),
                             rule("star","Moon","star:X",0,0,"separation")]}
        x=geometry(self.by["VAL_REC"],profile)
        self.assertEqual({k:v["id"] for k,v in x["fixed"].items()},{"Sun":"s1","Moon":"m1","Mars":"a1"})
        self.assertEqual(x["scenario_solutions"],1)
        self.assertEqual(x["adjacency"]["Sun"]["next_known"],["Moon"])
        self.assertEqual(x["adjacency"]["Moon"]["nearest_supplied_stars"],["X"])
        self.assertEqual(len(x["unresolved"]),6)
    def test_arc_wrap(self):
        self.assertTrue(within(0,350,10,True))
        self.assertFalse(within(180,350,10,True))
        self.assertTrue(within(0,350,360,True))
    def test_pending_not_guess(self):
        x=geometry(self.by["VAL_REC"],{"witness":"VAL_REC","angular_rules":[rule("x","Sun","Moon",90,100)]})
        self.assertEqual(len(x["pending_rules"]),1)
        self.assertEqual(x["fixed"],{})
    def test_global_cycle_backtrack(self):
        # 3 two-point domains with pairwise inequality: arc-consistent but no global solution.
        profile={"witness":"VAL_REC","candidates":{g:domain(p(g+"0",0),p(g+"1",180)) for g in ("Sun","Moon","Mars")},
                 "angular_rules":[rule(str(i),a,b,179,180,"separation") for i,(a,b) in enumerate([("Sun","Moon"),("Moon","Mars"),("Mars","Sun")])]}
        with self.assertRaises(Conflict): geometry(self.by["VAL_REC"],profile)
    def test_explicit_label_filter(self):
        x=geometry(self.by["ADH"],{"witness":"ADH","candidates":{"Sun":domain(p("a",12,rasi="Meṣa"),p("b",100,rasi="Karkaṭa"))}})
        self.assertEqual(x["fixed"]["Sun"]["id"],"a")
    def test_no_assumed_mapping(self):
        x=geometry(self.by["ADH"],{"witness":"ADH","candidates":{"Sun":domain(p("a",12),p("b",100))}})
        self.assertEqual(len(x["domains"]["Sun"]),2)
    def test_truncated_search(self):
        x=geometry(self.by["VAL_REC"],{"witness":"VAL_REC","max_nodes":1,"candidates":{"Sun":domain(p("a",12),p("b",100))}})
        self.assertTrue(x["search_limited"]); self.assertIsNone(x["scenario_solutions"])
        self.assertEqual(len(x["domains"]["Sun"]),2)
    def test_no_epoch(self):
        with self.assertRaises(ValueError): geometry(self.by["VAL_REC"],{"witness":"VAL_REC","year":1})
if __name__=="__main__": unittest.main()
