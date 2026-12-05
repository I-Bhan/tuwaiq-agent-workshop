import base64
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import diagnostic_session
import rag
import tools
import visual_diagnostics


def fake_client(result):
    message = SimpleNamespace(content=json.dumps(result))
    response = SimpleNamespace(choices=[SimpleNamespace(message=message)])
    create = SimpleNamespace(create=lambda **kwargs: response)
    return SimpleNamespace(chat=SimpleNamespace(completions=create))


class DiagnosticSessionTests(unittest.TestCase):
    def test_answers_are_reported_as_user_evidence_and_unknown_stays_unverified(self):
        result = diagnostic_session.evaluate({
            "printer": "Creality K1C", "material": "PLA", "issue": "stringing",
            "answers": ["yes", "unknown"], "language": "ar",
        })
        self.assertEqual(result["evidence"][0]["origin"], "إفادة المستخدم")
        self.assertEqual(result["candidates"][0]["status"], "supported")
        self.assertEqual(result["candidates"][1]["status"], "unverified")
        self.assertFalse(result["complete"])
        self.assertIn("عطل مؤكد", result["limitations"])
        self.assertIn("Case 03", result["sources"][1]["title"])
        self.assertIn("صفحة 3", result["sources"][1]["title"])

    def test_all_supported_issue_flows_can_be_completed(self):
        for issue, questions in diagnostic_session.FLOWS.items():
            with self.subTest(issue=issue):
                result = diagnostic_session.evaluate({
                    "printer": "K1C", "material": "PLA", "issue": issue,
                    "answers": ["unknown"] * len(questions), "language": "en",
                })
                self.assertTrue(result["complete"])
                self.assertIsNone(result["next_question"])
                self.assertTrue(all(item["origin"] == "user-reported" for item in result["evidence"]))
                self.assertIn("Visual fault guide", result["sources"][1]["title"])


class VisualDiagnosisTests(unittest.TestCase):
    def analyze(self, result, language="en"):
        payload = {
            "mime": "image/png", "image": base64.b64encode(b"\x89PNG\r\n\x1a\nmock").decode(),
            "printer": "Creality K1C", "language": language,
        }
        with patch.object(visual_diagnostics.llm, "get_client", return_value=fake_client(result)):
            return visual_diagnostics.analyze(payload)

    def test_localized_box_coordinates_are_preserved_and_oversized_boxes_removed(self):
        result = self.analyze({
            "image_relevant": True, "visible_evidence": ["Fine strands span the print."],
            "suspected_issues": [{"issue": "Stringing", "reason": "May indicate retraction issues.", "confidence": "low"}],
            "regions": [
                {"label": "Strands", "x": 0.2, "y": 0.3, "width": 0.1, "height": 0.1},
                {"label": "Most of image", "x": 0, "y": 0, "width": 0.8, "height": 0.8},
            ],
            "recommended_checks": ["Review the material profile."], "uncertainties": ["Settings are unknown."],
            "issue_category": "stringing",
        })
        self.assertEqual(len(result["regions"]), 1)
        region = result["regions"][0]
        self.assertEqual(region["label"], "Strands")
        self.assertAlmostEqual(region["x"], 0.175)
        self.assertAlmostEqual(region["y"], 0.275)
        self.assertAlmostEqual(region["width"], 0.15)
        self.assertAlmostEqual(region["height"], 0.15)
        self.assertEqual(result["sources"][1]["title"], "Visual fault guide, Case 03, page 3")
        self.assertIn("licenses are unverified", result["sources"][1]["scope"])

    def test_unrelated_image_cannot_return_faults_or_regions(self):
        result = self.analyze({
            "image_relevant": False, "visible_evidence": ["A printer is visible."],
            "suspected_issues": [{"issue": "Clog", "reason": "Invented", "confidence": "medium"}],
            "regions": [{"label": "Invented", "x": 0.1, "y": 0.1, "width": 0.1, "height": 0.1}],
            "recommended_checks": ["Do something."], "uncertainties": [], "issue_category": "under-extrusion",
        }, language="ar")
        self.assertEqual(result["visible_evidence"], [])
        self.assertEqual(result["suspected_issues"], [])
        self.assertEqual(result["regions"], [])
        self.assertEqual(result["recommended_checks"], [])
        self.assertEqual(result["sources"], [])
        self.assertEqual(result["language"], "ar")

    def test_hotend_blob_uses_only_curated_cool_power_off_checks(self):
        result = self.analyze({
            "image_relevant": True,
            "visible_evidence": ["كتل خيوط ملتصقة بفوهة الطابعة"],
            "suspected_issues": [
                {"issue": "انسداد فوهة", "reason": "قد يشير التجمع إلى انسداد أو تدفق غير منتظم.", "confidence": "medium"},
                {"issue": "تسريب بلاستيك", "reason": "قد يدل التراكم حول الفوهة على تسرب.", "confidence": "medium"},
            ],
            "regions": [],
            "recommended_checks": [
                "افحص أنبوب التزويد من الحبيبات.",
                "استخدم مسدس حرارة لتليين البلاستيك.",
            ],
            "uncertainties": ["لا يمكن معرفة حالة الفوهة الداخلية."],
            "issue_category": None,
        }, language="ar")
        checks = " ".join(result["recommended_checks"])
        self.assertIn("يبرد", checks)
        self.assertEqual(result["visual_signal"], "hotend_blob")
        self.assertIn("فصل الطاقة", checks)
        self.assertIn("لا تستخدم مسدس حرارة", checks)
        self.assertNotIn("استخدم مسدس حرارة لتليين البلاستيك", checks)
        self.assertNotIn("أنبوب التزويد", checks)
        self.assertIn("Case 04", result["sources"][0]["title"])


class KnowledgeAndCostTests(unittest.TestCase):
    def test_visual_fault_guide_is_loadable_as_text_for_rag(self):
        guide = rag.read_file(Path("Maker_Data") / "visual_fault_guide.md")
        self.assertIn("Case 04, page 4: hotend blob", guide)
        self.assertIn("licenses have not been verified", guide)

    def test_troubleshooting_tool_accepts_visual_guide_citations(self):
        hit = {"id": "visual_fault_guide.md#3", "text": "Case 03 stringing; possible causes include moisture.", "source": "visual_fault_guide.md", "score": 0.8}
        with patch.object(rag, "get_store", return_value={"chunks": [hit]}), patch.object(rag, "search", return_value=[hit]):
            result = tools.diagnose_print_issue("K1C", "PLA", "stringing")
        self.assertEqual(result["status"], "possible_causes")
        self.assertEqual(result["sources"][0]["id"], hit["id"])

    def test_electricity_estimate_requires_user_tariff(self):
        with self.assertRaisesRegex(ValueError, "no tariff is assumed"):
            tools.calculate_print_cost(10, 1000, 100, print_hours=2, average_watts=100)
        result = tools.calculate_print_cost(10, 1000, 100, print_hours=2, average_watts=100,
                                            electricity_price_per_kwh=0.2)
        self.assertIn("total: 1.04", result)

    def test_profit_calculation_remains_available(self):
        self.assertEqual(tools.calculate_profit(2.59, 10), "Profit: 7.41; profit margin: 74.10%. Values use the same currency as the inputs.")


if __name__ == "__main__":
    unittest.main()
