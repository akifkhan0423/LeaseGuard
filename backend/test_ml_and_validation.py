"""
Comprehensive unit & integration tests for LeaseGuard validation,
ML confidence gating, clause verification, risk assessment, and mediator review.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))

import app as backend_app
import db
import ml_support


class TestLeaseGuardMLAndValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = backend_app.app.test_client()
        cls.tenant_token = backend_app.generate_token({
            "user_id": 1,
            "name": "Test Tenant",
            "email": "tenant@leaseguard.demo",
            "role": "Tenant",
        })
        cls.mediator_token = backend_app.generate_token({
            "user_id": 3,
            "name": "Case Mediator",
            "email": "mediator@leaseguard.demo",
            "role": "Mediator",
        })
        cls.sample_agr = {
            "agreement_id": 1,
            "code": "AGR-2026-001",
            "clauses": [
                {
                    "clause_id": 1,
                    "clause_no": 1,
                    "title": "Rent Payment Terms",
                    "clause_text": "Monthly rent of ₹22,000 must be paid on or before the 5th of each month.",
                    "category": "Rent Payment",
                },
                {
                    "clause_id": 2,
                    "clause_no": 2,
                    "title": "Security Deposit & Refund",
                    "clause_text": "Security deposit of ₹66,000 is refundable within 15 days; deductions require itemized repair bills.",
                    "category": "Security Deposit",
                },
                {
                    "clause_id": 3,
                    "clause_no": 3,
                    "title": "Maintenance & Structural Repairs",
                    "clause_text": "Major structural and plumbing repairs are landlord responsibility unless caused by tenant negligence.",
                    "category": "Maintenance",
                },
                {
                    "clause_id": 4,
                    "clause_no": 4,
                    "title": "Notice Period & Termination",
                    "clause_text": "Either party may terminate tenancy with 30 days written notice.",
                    "category": "Termination",
                },
            ],
        }

    # --- 1. Description Validation ---
    def test_rejects_meaningless_descriptions(self):
        for bad_desc in ["", "bcuwiebc", "test test test", "asdfgh qwert zxcvb", "aaaaaaaaaaaaaaa", "bcdfg hjklm npqrs"]:
            res = self.client.post(
                "/api/disputes",
                json={
                    "agreement_id": 1,
                    "title": "Excess water bill dispute",
                    "category": "Maintenance",
                    "amount": 3500,
                    "description": bad_desc,
                },
                headers={"Authorization": f"Bearer {self.tenant_token}"},
            )
            self.assertEqual(res.status_code, 400, f"Expected 400 for bad description: {bad_desc!r}")

    # --- 2. Amount Validation ---
    def test_rejects_negative_amount(self):
        res = self.client.post(
            "/api/disputes",
            json={
                "agreement_id": 1,
                "title": "Security deposit deduction",
                "category": "Security Deposit",
                "amount": -500,
                "description": "Landlord withheld part of the security deposit after handover without bills.",
            },
            headers={"Authorization": f"Bearer {self.tenant_token}"},
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn("negative", res.get_json()["message"].lower())

    def test_rejects_unexplained_zero_monetary_amount(self):
        res = self.client.post(
            "/api/disputes",
            json={
                "agreement_id": 1,
                "title": "Excess water bill charged",
                "category": "Maintenance",
                "amount": 0,
                "description": "Landlord charged an unusually high water bill without sharing meter readings.",
            },
            headers={"Authorization": f"Bearer {self.tenant_token}"},
        )
        self.assertEqual(res.status_code, 400)

    def test_accepts_non_monetary_zero_and_explained_zero(self):
        err1, clean1 = ml_support.validate_dispute_input(
            title="Illegal lockout threat",
            category="Termination",
            description="Landlord threatened to change apartment locks without serving 30 days written notice.",
            amount_raw=0,
            is_non_monetary=True,
        )
        self.assertIsNone(err1)
        self.assertEqual(clean1["amount"], 0.0)

        err2, clean2 = ml_support.validate_dispute_input(
            title="Pending water utility bill",
            category="Maintenance",
            description="Water meter reading shows excessive billing but final municipal receipt is awaited.",
            amount_raw=0,
            is_non_monetary=False,
            zero_amount_reason="Final municipal water bill amount not yet issued by landlord",
        )
        self.assertIsNone(err2)
        self.assertEqual(clean2["amount"], 0.0)

    # --- 3, 5, 6, 8. Low-Confidence / Invalid Existing Dispute Behavior ---
    def test_low_confidence_invalid_dispute_gating(self):
        bad_disp = {
            "dispute_id": 999,
            "code": "DSP-999",
            "agreement_id": 1,
            "title": "excess bill of water",
            "category": "Maintenance",
            "amount": 0.0,
            "description": "bcuwiebc",
        }
        out = ml_support.analyze_dispute(bad_disp, self.sample_agr, [])
        self.assertFalse(out["is_reliable"])
        self.assertEqual(out["confidence_band"], "low")
        self.assertLess(out["confidence"], 50.0)
        self.assertEqual(out["status_label"], "Insufficient Confidence – Manual Review Required")
        self.assertEqual(out["risk_level"], "Undetermined")
        self.assertIsNone(out["matched_clause"])
        self.assertNotIn("Standard Rental Clause", out["recommendation"])
        self.assertNotIn("1,000", out["recommendation"])

        # Verify backend /review-ml refuses accepting an unreliable ML result
        saved = db.record_ml_analysis(
            dispute_id=999,
            clause_id=None,
            label=out["category"],
            score=out["confidence"] / 100.0,
            matched_clause_title="No Matching Clause",
            recommendation=out["recommendation"],
            risk_level=out["risk_level"],
            confidence=out["confidence"],
            extra_meta={"is_reliable": out["is_reliable"]},
        )
        rev_res = self.client.put(
            "/api/disputes/999/review-ml",
            json={"result_id": saved["result_id"], "status": "Accepted"},
            headers={"Authorization": f"Bearer {self.mediator_token}"},
        )
        self.assertEqual(rev_res.status_code, 400)
        # Clean up temporary in-memory result
        db.MEM_ML_RESULTS[:] = [r for r in db.MEM_ML_RESULTS if r["result_id"] != saved["result_id"]]

    # --- 4, 6, 9. Context-Aware, Clause-Grounded, Evidence-Aware Analysis Across Categories ---
    def test_water_bill_dispute_uses_utility_context_not_structural_repair(self):
        disp = {
            "dispute_id": 998,
            "agreement_id": 1,
            "title": "Excessive water utility bill charged",
            "category": "Maintenance",
            "amount": 4200.0,
            "description": "Landlord billed ₹4,200 for water utility charges without meter reading or society bill proof.",
        }
        out = ml_support.analyze_dispute(disp, self.sample_agr, [])
        self.assertIn("utility/meter bills", out["recommendation"].lower())
        self.assertNotIn("exceeds ₹1,000", out["recommendation"])
        self.assertNotIn("Standard Rental Clause", out["recommendation"])
        self.assertIn("Financial", out["missing_evidence"])

    def test_all_five_categories_and_evidence_presence(self):
        scenarios = [
            (
                "Security Deposit",
                "Security deposit withheld after vacating apartment",
                "Landlord withheld ₹20,000 from my security deposit after handover without sharing any itemized repair invoice.",
                20000.0,
                [{"type": "Agreement"}, {"type": "Financial"}, {"type": "Visual"}, {"type": "Temporal"}],
                "Security Deposit & Refund",
            ),
            (
                "Rent Payment",
                "Rent receipt missing and unauthorized rent hike",
                "Landlord increased monthly rent without written notice and refused rent receipt after NEFT bank transfer.",
                8000.0,
                [{"type": "Financial"}],
                "Rent Payment Terms",
            ),
            (
                "Maintenance",
                "Bathroom plumbing leakage left unrepaired",
                "Bathroom pipe joint leakage caused severe water seepage and landlord ignored repair requests for two weeks.",
                4500.0,
                [{"type": "Visual"}],
                "Maintenance & Structural Repairs",
            ),
            (
                "Property Damage",
                "Broken wooden flooring and kitchen cabinet damage",
                "Tenant broke kitchen cabinets and caused deep scratches on wooden bedroom flooring beyond normal wear.",
                35000.0,
                [],
                None,
            ),
            (
                "Termination",
                "Eviction without 30 days written notice",
                "Landlord asked tenant to vacate immediately and threatened lockout before lease expiry without 30 days written notice.",
                0.0,
                [],
                "Notice Period & Termination",
            ),
        ]

        for expected_cat, title, desc, amt, evs, expected_clause in scenarios:
            disp = {
                "dispute_id": 997,
                "agreement_id": 1,
                "title": title,
                "category": expected_cat,
                "amount": amt,
                "is_non_monetary": amt == 0.0,
                "description": desc,
            }
            out = ml_support.analyze_dispute(disp, self.sample_agr, evs)
            self.assertEqual(out["category"], expected_cat, f"Category mismatch for {title}: got {out['category']}")
            self.assertTrue(out["is_reliable"], f"Expected reliable analysis for {title}, got {out}")
            if expected_clause:
                self.assertIsNotNone(out["matched_clause"], f"Expected matched clause for {title}")
                self.assertEqual(out["matched_clause"]["title"], expected_clause)
            if not evs:
                self.assertIn("Insufficient evidence", out["recommendation"])
            if expected_cat == "Property Damage":
                self.assertNotIn("notice date", out["recommendation"].lower())
                self.assertEqual(out["risk_level"], "High")
            if expected_cat == "Termination":
                # Non-monetary ₹0 eviction/lockout with 0 evidence is NOT Low Risk
                self.assertIn(out["risk_level"], ("Medium", "High"))

    def test_existing_dsp001_api_analysis_endpoint(self):
        res = self.client.post(
            "/api/disputes/1/analyze",
            headers={"Authorization": f"Bearer {self.mediator_token}"},
        )
        self.assertEqual(res.status_code, 200)
        body = res.get_json()
        self.assertIn(body["confidence_band"], ("low", "moderate", "high"))
        self.assertIn("risk_factors", body)
        self.assertIn("missing_evidence", body)
        self.assertTrue(body["is_reliable"])
        self.assertIsNotNone(body["matched_clause"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
