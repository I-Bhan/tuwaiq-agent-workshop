"""The map must expose possibilities without inventing component failures."""

import unittest
from unittest.mock import patch

import printer_map


def by_id(result):
    return {item["id"]: item for item in result["components"]}


class PrinterMapTests(unittest.TestCase):
    def test_empty_map_has_ten_unique_unassessed_components(self):
        result = printer_map.build_map({"language": "ar"})
        components = result["components"]
        self.assertEqual(len(components), 10)
        self.assertEqual(len({item["id"] for item in components}), 10)
        self.assertTrue(all(item["status"] == "not_assessed" for item in components))
        self.assertFalse(result["live_telemetry"])
        self.assertTrue(result["schematic"])
        self.assertEqual([source["title"] for source in by_id(result)["mainboard"]["sources"]],
                         ["دعم Creality لطابعة K1C"])

    def test_guided_answers_only_raise_supported_components(self):
        result = by_id(printer_map.build_map({"language": "en", "issue": "under-extrusion", "answers": ["yes", "yes"]}))
        self.assertEqual(result["nozzle"]["status"], "needs_inspection")  # gaps do not prove a clog
        self.assertEqual(result["extruder"]["status"], "suspected")
        self.assertEqual(result["extruder"]["origin"], "user_reported_symptom")
        self.assertEqual(result["hotend"]["status"], "needs_inspection")
        self.assertEqual(result["thermistor"]["status"], "not_assessed")
        self.assertEqual(result["mainboard"]["status"], "not_assessed")

    def test_layer_shift_belt_answer_and_visual_blob_are_bounded(self):
        guided = by_id(printer_map.build_map({"issue": "layer shifting", "answers": ["no", "yes"]}))
        self.assertEqual(guided["belts"]["status"], "suspected")
        self.assertEqual(guided["mainboard"]["status"], "not_assessed")
        visual = by_id(printer_map.build_map({"visual_signal": "hotend_blob"}))
        self.assertEqual(visual["hotend"]["status"], "needs_inspection")
        self.assertEqual(visual["nozzle"]["status"], "needs_inspection")
        self.assertEqual(visual["extruder"]["status"], "not_assessed")

    def test_user_checked_is_explicit_and_does_not_confirm_health(self):
        result = by_id(printer_map.build_map({"issue": "under-extrusion", "answers": ["unknown", "yes"], "checked_ids": ["extruder"]}))
        self.assertEqual(result["extruder"]["status"], "user_checked")
        self.assertEqual(result["extruder"]["origin"], "user_reported_check")
        self.assertNotIn("confirmed", result["extruder"]["safe_check"].lower())

    def test_unknown_ids_and_categories_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown component ID"):
            printer_map.build_map({"checked_ids": ["fake_board"]})
        with self.assertRaisesRegex(ValueError, "Unknown component ID"):
            printer_map.source_excerpt("fake_board")
        with self.assertRaisesRegex(ValueError, "Unknown visual signal"):
            printer_map.build_map({"visual_signal": "broken_mainboard"})
        with self.assertRaisesRegex(ValueError, "Unknown issue category"):
            printer_map.build_map({"issue": "electrical fault"})

    def test_rag_results_are_limited_to_k1c_references(self):
        import rag
        hits = [
            {"id": "bambu.md#0", "source": "bambu.md", "text": "Bambu nozzle", "score": 0.95},
            {"id": "k1c_component_reference.md#0", "source": "k1c_component_reference.md", "text": "Nozzle: visible buildup does not prove a clog.", "score": 0.8},
        ]
        with patch.object(rag, "_index", {"chunks": hits}), patch.object(rag, "search", return_value=hits):
            result = printer_map.source_excerpt("nozzle")
        self.assertEqual(len(result["excerpts"]), 1)
        self.assertEqual(result["excerpts"][0]["source"], "k1c_component_reference.md")
        self.assertEqual(result["retrieval"], "semantic_rag")


if __name__ == "__main__":
    unittest.main()
