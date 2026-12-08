import json
import unittest
from pathlib import Path

from src.knowledge_base import load_registry


ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "data" / "knowledge" / "subject_catalog.json"


class SubjectCatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        cls.registry = load_registry()
        cls.source_ids = {row["source_id"] for row in cls.registry.get("sources", [])}

    def test_catalogue_has_supported_schema_and_records(self):
        self.assertEqual(self.catalogue.get("schema_version"), "1.0")
        self.assertTrue(self.catalogue.get("catalogues"))

    def test_each_record_has_subjects_and_a_known_status(self):
        allowed_statuses = {"catalogue_verified", "historical_reference"}
        for record in self.catalogue["catalogues"]:
            with self.subTest(system=record.get("system")):
                self.assertTrue(record.get("jurisdiction"))
                self.assertTrue(record.get("system"))
                self.assertTrue(record.get("qualification"))
                self.assertTrue(record.get("subjects"))
                self.assertIn(record.get("status"), allowed_statuses)

    def test_subject_entries_are_unique_within_each_record(self):
        for record in self.catalogue["catalogues"]:
            with self.subTest(system=record.get("system"), qualification=record.get("qualification")):
                subjects = [subject.casefold().strip() for subject in record["subjects"]]
                self.assertEqual(len(subjects), len(set(subjects)))

    def test_all_source_ids_resolve_to_registry_records(self):
        for record in self.catalogue["catalogues"]:
            for source_id in record.get("source_ids", []):
                with self.subTest(system=record.get("system"), source_id=source_id):
                    self.assertIn(source_id, self.source_ids)

    def test_catalogue_policy_avoids_grade_and_completeness_assumptions(self):
        policy = self.catalogue.get("policy", {})
        self.assertIn("Do not infer a grade", policy.get("marks", ""))
        self.assertIn("not universal guarantees", policy.get("completeness", ""))


if __name__ == "__main__":
    unittest.main()
