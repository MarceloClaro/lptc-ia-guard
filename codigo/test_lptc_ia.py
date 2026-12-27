import copy
import json
import unittest
from pathlib import Path
from lptc_ia import select, run
DATA=json.loads((Path(__file__).parent/"corpus.json").read_text(encoding="utf-8"))
CASES={c["id"]:c for c in DATA["cases"]}

class PrototypeTests(unittest.TestCase):
    def test_aggregates(self):
        r=run(DATA)
        self.assertEqual((r["O"],r["H"],r["C_sem_filtro"],r["I"]),(165,144,129,136))
        self.assertEqual(r["selecao"],{"H":5,"C":4,"O":3})
        self.assertEqual(r["status"],{"compactado":9,"preservado":2,"esclarecer":1})
    def test_never_expands(self):
        for c in DATA["cases"]:
            self.assertLessEqual(select(c)["tokens"],c["original"]["tokens"])
    def test_rejects_negative_inversion(self):
        self.assertEqual(select(CASES["B04"])["selected"],"O")
    def test_condition_scope(self):
        self.assertEqual(select(CASES["B05"])["selected"],"H")
    def test_numeric_relation(self):
        self.assertEqual(select(CASES["B12"])["selected"],"O")
    def test_ambiguity(self):
        self.assertEqual(select(CASES["B11"])["status"],"esclarecer")
    def test_rare_term_loses(self):
        for x in ("B08","B09"): self.assertEqual(select(CASES[x])["selected"],"H")
    def test_missing_review_fails_closed(self):
        c=copy.deepcopy(CASES["B01"]); c["human"].pop("review"); c["candidate"].pop("review")
        self.assertEqual(select(c)["selected"],"O")
    def test_literal_guard(self):
        c=copy.deepcopy(CASES["B06"]); c["candidate"]["text"]="Salve o arquivo em PDF."
        self.assertNotEqual(select(c)["selected"],"C")
    def test_tie_preference(self):
        self.assertEqual(select(CASES["B01"])["selected"],"H")
    def test_unknown_ambiguity_fails_closed(self):
        c=copy.deepcopy(CASES["B03"]); del c["ambiguous"]
        self.assertEqual(select(c)["status"],"esclarecer")
    def test_confusion(self):
        self.assertEqual(run(DATA)["confusao_ingenua"],{"VP":8,"FP":3,"FN":0,"VN":1})

if __name__ == "__main__": unittest.main()
