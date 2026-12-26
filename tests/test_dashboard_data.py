"""UI data transformation tests, independent of live API."""
import unittest
import pandas as pd
from dashboard.data import DEFAULT, normalize_payload, csv_payloads, batch_table, scenarios, csv_bytes

class DashboardDataTests(unittest.TestCase):
    def test_exact_api_shape(self):
        result = normalize_payload(DEFAULT)
        self.assertEqual(result["year"], 2014)
        self.assertIsInstance(result["odometer"], float)
        self.assertIsNone(result["size"])
    def test_reject_noninteger_year(self):
        with self.assertRaises(ValueError): normalize_payload({**DEFAULT,"year":2014.5})
    def test_reject_out_of_scope(self):
        with self.assertRaises(ValueError): normalize_payload({**DEFAULT,"odometer":300001})
    def test_reject_size(self):
        with self.assertRaises(ValueError): normalize_payload({**DEFAULT,"size":"full-size"})
    def test_reject_bad_state(self):
        with self.assertRaises(ValueError): normalize_payload({**DEFAULT,"state":"uk"})
    def test_csv_partial_validation(self):
        rows,errors,positions=csv_payloads(pd.DataFrame([DEFAULT,{**DEFAULT,"year":2023},DEFAULT]))
        self.assertEqual(len(rows),2)
        self.assertEqual(positions,[1,3])
        self.assertEqual(errors[0]["row"],2)
    def test_scenarios_one_feature(self):
        rows=scenarios(DEFAULT,"year",[2000,2020])
        self.assertEqual([p["year"] for p in rows],[2000,2020])
        self.assertTrue(all(p["manufacturer"]==DEFAULT["manufacturer"] for p in rows))
    def test_batch_errors_mapping(self):
        result={"results":[{"index":1,"prediction":None,"error":"Invalid estimate"},
                 {"index":0,"prediction":{"predicted_price_usd":1000,"warnings":["scope"]},"error":None}]}
        report=batch_table(result,[DEFAULT,DEFAULT],[2,4])
        self.assertEqual(report["row"].tolist(),[4,2])
        self.assertEqual(report.iloc[0]["error"],"Invalid estimate")
        self.assertEqual(report.iloc[1]["estimated_usd"],1000)
    def test_csv_formula_safety(self):
        self.assertIn("'=1+1",csv_bytes(pd.DataFrame({"model":["=1+1"]})).decode("utf-8-sig"))

if __name__=="__main__":
    unittest.main()
