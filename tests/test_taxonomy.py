import unittest
from dataclasses import FrozenInstanceError

from scripts.taxonomy import Classification, TOPIC_PHRASES, classify_question


CANONICAL_TOPICS = (
    "Introduction, demand and supply",
    "Elasticities",
    "Government intervention",
    "Market failure and externalities",
    "Public goods and common-access resources",
    "GDP, circular flow and business cycle",
    "Aggregate demand and aggregate supply",
    "Economic growth",
    "Income inequality, Lorenz and Gini",
    "Tax systems and Laffer curve",
)


class TaxonomyTests(unittest.TestCase):
    def test_uses_exact_canonical_topics(self):
        self.assertEqual(tuple(TOPIC_PHRASES), CANONICAL_TOPICS)

    def test_classification_is_frozen(self):
        result = classify_question("Explain demand.", marks=2)

        with self.assertRaises(FrozenInstanceError):
            result.in_scope = False
        self.assertIsInstance(result, Classification)
        self.assertIsInstance(result.topics, tuple)
        self.assertIsInstance(result.teacher_focus, tuple)

    def test_laffer_two_marker_gets_teacher_focus(self):
        result = classify_question(
            "With reference to a Laffer curve, explain why tax revenue may fall.",
            marks=2,
        )

        self.assertIn("Tax systems and Laffer curve", result.topics)
        self.assertIn("Laffer curve 2-marker", result.teacher_focus)

    def test_laffer_questions_below_five_marks_get_teacher_focus(self):
        for marks in (1, 2, 3, 4):
            with self.subTest(marks=marks):
                result = classify_question(
                    "Explain one implication of the Laffer curve.",
                    marks=marks,
                )

                self.assertIn("Laffer curve 2-marker", result.teacher_focus)

        result = classify_question(
            "Explain how the Laffer curve may guide tax policy.",
            marks=5,
        )
        self.assertNotIn("Laffer curve 2-marker", result.teacher_focus)

    def test_growth_ten_marker_gets_teacher_focus(self):
        result = classify_question(
            "Discuss the consequences of long-run economic growth.",
            marks=10,
        )

        self.assertIn("Economic growth", result.topics)
        self.assertIn("Economic growth 10-marker", result.teacher_focus)

    def test_lorenz_or_gini_gets_calculation_focus(self):
        result = classify_question(
            "Using the Lorenz curve, calculate the Gini coefficient.",
            marks=4,
        )

        self.assertIn("Income inequality, Lorenz and Gini", result.topics)
        self.assertIn("Lorenz curve and calculation", result.teacher_focus)

    def test_micro_diagram_command_gets_teacher_focus(self):
        result = classify_question(
            "Using a diagram, explain the effect of a subsidy on supply.",
            marks=4,
        )

        self.assertIn("Introduction, demand and supply", result.topics)
        self.assertIn("Government intervention", result.topics)
        self.assertIn("Microeconomics diagram", result.teacher_focus)

    def test_micro_diagram_command_accepts_normal_variants(self):
        commands = (
            "Use a diagram to explain a subsidy.",
            "Using diagrams, explain a subsidy.",
            "With aid of a diagram, explain a subsidy.",
            "With the aid of diagrams, explain a subsidy.",
        )

        for text in commands:
            with self.subTest(text=text):
                result = classify_question(text, marks=4)
                self.assertIn("Government intervention", result.topics)
                self.assertIn("Microeconomics diagram", result.teacher_focus)

    def test_aggregate_demand_supply_does_not_trigger_micro_topic_or_focus(self):
        result = classify_question(
            "Using a diagram, explain changes in aggregate demand and aggregate supply.",
            marks=4,
        )

        self.assertEqual(
            result.topics,
            ("Aggregate demand and aggregate supply",),
        )
        self.assertNotIn("Microeconomics diagram", result.teacher_focus)

    def test_aggregate_diagrams_do_not_get_micro_focus(self):
        result = classify_question(
            "Use diagrams to explain aggregate demand and aggregate supply.",
            marks=4,
        )

        self.assertEqual(
            result.topics,
            ("Aggregate demand and aggregate supply",),
        )
        self.assertNotIn("Microeconomics diagram", result.teacher_focus)

    def test_explicit_product_micro_signal_survives_aggregate_context(self):
        result = classify_question(
            "Using a diagram, explain how subsidies affect the equilibrium price "
            "of coffee and aggregate demand.",
            marks=4,
        )

        self.assertEqual(
            result.topics,
            (
                "Introduction, demand and supply",
                "Government intervention",
                "Aggregate demand and aggregate supply",
            ),
        )
        self.assertIn("Microeconomics diagram", result.teacher_focus)

    def test_micro_policy_equilibrium_survives_aggregate_context(self):
        result = classify_question(
            "Using a diagram, explain how a subsidy affects equilibrium price "
            "and aggregate demand.",
            marks=4,
        )

        self.assertEqual(
            result.topics,
            (
                "Introduction, demand and supply",
                "Government intervention",
                "Aggregate demand and aggregate supply",
            ),
        )
        self.assertIn("Microeconomics diagram", result.teacher_focus)

    def test_appropriate_demand_supply_diagram_gets_micro_focus(self):
        for text in (
            "Using an appropriate diagram, explain a price ceiling.",
            "Using a demand and supply diagram, explain an indirect tax.",
        ):
            with self.subTest(text=text):
                result = classify_question(text, marks=4)
                self.assertIn("Microeconomics diagram", result.teacher_focus)

    def test_common_access_hyphenation_is_supported(self):
        result = classify_question(
            "Explain why common-access resources may be overused.",
            marks=4,
        )

        self.assertIn("Public goods and common-access resources", result.topics)

    def test_aggregate_demand_price_level_is_macro_only(self):
        result = classify_question(
            "Using a diagram, explain how aggregate demand determines the equilibrium price level.",
            marks=4,
        )

        self.assertEqual(
            result.topics,
            ("Aggregate demand and aggregate supply",),
        )
        self.assertNotIn("Microeconomics diagram", result.teacher_focus)

    def test_foreign_exchange_demand_supply_is_out_of_scope(self):
        result = classify_question(
            "Explain the demand for and supply of foreign currency in the foreign exchange market.",
            marks=4,
        )

        self.assertFalse(result.in_scope)
        self.assertEqual(result.topics, ())
        self.assertEqual(result.teacher_focus, ())

    def test_foreign_currency_equilibrium_price_is_out_of_scope(self):
        result = classify_question(
            "Explain the equilibrium price of foreign currency in the foreign exchange market.",
            marks=4,
        )

        self.assertFalse(result.in_scope)
        self.assertEqual(result.topics, ())
        self.assertEqual(result.teacher_focus, ())

    def test_ordinary_market_demand_supply_remains_in_scope(self):
        result = classify_question(
            "Using a diagram, explain how an increase in demand affects market equilibrium.",
            marks=4,
        )

        self.assertEqual(result.topics, ("Introduction, demand and supply",))
        self.assertIn("Microeconomics diagram", result.teacher_focus)

    def test_product_market_equilibrium_price_remains_micro(self):
        result = classify_question(
            "Explain how demand and supply determine the equilibrium price of coffee.",
            marks=4,
        )

        self.assertEqual(result.topics, ("Introduction, demand and supply",))
        self.assertTrue(result.in_scope)

    def test_tax_topic_gets_tax_focus(self):
        result = classify_question(
            "Explain how an indirect tax affects equilibrium price.",
            marks=4,
        )

        self.assertIn("Tax systems and Laffer curve", result.topics)
        self.assertIn("Tax-focused", result.teacher_focus)

    def test_normal_noun_phrase_plurals_match_topics(self):
        cases = (
            (
                "Compare public goods and common access resources.",
                "Public goods and common-access resources",
            ),
            (
                "Explain how indirect taxes affect negative externalities.",
                "Market failure and externalities",
            ),
            (
                "Explain how indirect taxes affect negative externalities.",
                "Tax systems and Laffer curve",
            ),
            (
                "Evaluate subsidies and price ceilings.",
                "Government intervention",
            ),
            (
                "Compare price floors, direct provisions, and regulations.",
                "Government intervention",
            ),
            (
                "Compare consumer surpluses and producer surpluses.",
                "Introduction, demand and supply",
            ),
            (
                "Calculate price elasticities of demand and supply.",
                "Elasticities",
            ),
            (
                "Discuss market failures, external costs, and social benefits.",
                "Market failure and externalities",
            ),
            (
                "Explain free riders in public goods.",
                "Public goods and common-access resources",
            ),
            (
                "Compare Lorenz curves and Gini coefficients.",
                "Income inequality, Lorenz and Gini",
            ),
            (
                "Compare income inequalities between countries.",
                "Income inequality, Lorenz and Gini",
            ),
            (
                "Explain business cycles using gross domestic products.",
                "GDP, circular flow and business cycle",
            ),
        )

        for text, topic in cases:
            with self.subTest(text=text, topic=topic):
                self.assertIn(topic, classify_question(text, marks=4).topics)

    def test_plural_support_preserves_phrase_boundaries(self):
        result = classify_question(
            "Discuss subsidization, public goodness, ceilinged prices, and taxing.",
            marks=4,
        )

        self.assertEqual(result.topics, ())
        self.assertFalse(result.in_scope)

    def test_monetary_policy_economic_activity_is_out_of_scope(self):
        result = classify_question(
            "Explain how monetary policy may affect economic activity.",
            marks=4,
        )

        self.assertEqual(result.topics, ())
        self.assertFalse(result.in_scope)

    def test_economic_activity_with_business_cycle_context_is_in_scope(self):
        result = classify_question(
            "Explain changes in economic activity during business cycles.",
            marks=4,
        )

        self.assertEqual(
            result.topics,
            ("GDP, circular flow and business cycle",),
        )

    def test_question_can_receive_multiple_topic_labels(self):
        result = classify_question(
            "Explain how a Pigouvian tax can correct a negative externality.",
            marks=4,
        )

        self.assertEqual(
            result.topics,
            (
                "Market failure and externalities",
                "Tax systems and Laffer curve",
            ),
        )

    def test_tax_does_not_match_unrelated_substring(self):
        result = classify_question(
            "State two characteristics of a public good.",
            marks=2,
        )

        self.assertNotIn("Tax systems and Laffer curve", result.topics)
        self.assertNotIn("Tax-focused", result.teacher_focus)

    def test_state_and_identify_do_not_match_tax_or_ad(self):
        result = classify_question(
            "State and identify two features shown in the trade data.",
            marks=2,
        )

        self.assertNotIn("Tax systems and Laffer curve", result.topics)
        self.assertNotIn("Aggregate demand and aggregate supply", result.topics)

    def test_elasticity_acronyms_require_phrase_boundaries(self):
        result = classify_question(
            "A pedestrian yielded after pesticide use.",
            marks=2,
        )

        self.assertNotIn("Elasticities", result.topics)

    def test_out_of_scope_question_is_rejected(self):
        result = classify_question(
            "Explain how a central bank may change the exchange rate.",
            marks=4,
        )

        self.assertFalse(result.in_scope)
        self.assertEqual(result.topics, ())
        self.assertEqual(result.teacher_focus, ())


if __name__ == "__main__":
    unittest.main()
