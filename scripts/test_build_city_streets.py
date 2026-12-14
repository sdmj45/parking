import unittest, sys, os, json, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_city_streets as c

def feat(props, geom): return {"type": "Feature", "properties": props, "geometry": geom}
LINE = {"type": "MultiLineString", "coordinates": [[[7.7500, 48.5800], [7.7510, 48.5805], [7.7520, 48.5810]]]}
POLY = {"type": "Polygon", "coordinates": [[[7.75, 48.58], [7.76, 48.58], [7.76, 48.59], [7.75, 48.59], [7.75, 48.58]]]}

class T(unittest.TestCase):
    def test_street_name(self):
        self.assertEqual(c.street_name("4175 - RUE DE LA REPUBLIQUE"), "Rue De La Republique")
        self.assertIsNone(c.street_name(None))
    def test_lines_only_when_make_returns(self):
        fs = [feat({"occupation": "gratuit", "rue": "1 - RUE A"}, LINE), feat({"occupation": "velo-moto"}, LINE)]
        out = c.line_recs("str", fs, lambda p: {"f": "free", "a": c.street_name(p.get("rue"))} if p["occupation"] == "gratuit" else None)
        self.assertEqual(len(out), 1); self.assertEqual(out[0]["f"], "free"); self.assertEqual(out[0]["o"], "str"); self.assertGreater(out[0]["l"], 50)
    def test_polygons(self):
        out = c.poly_recs("nan", [feat({"secteur": "Rouge"}, POLY), feat({"secteur": "Bleue"}, POLY)], lambda p: {"f": "paid", "z": "zone rouge"} if p["secteur"] == "Rouge" else None)
        self.assertEqual(len(out), 1); self.assertIn("pg", out[0])
    def test_restore_keeps_only_city_records(self):
        with tempfile.TemporaryDirectory() as d:
            json.dump([{"id": "a", "o": "tls"}, {"id": "b", "o": "saemes"}], open(f"{d}/1_2.json", "w"))
            r = c.load_prev(d)
        self.assertEqual(list(r), ["tls"])
    def test_sources_registered(self):
        self.assertEqual(set(c.EV), set(c.SRC_IDS))

if __name__ == "__main__": unittest.main()
