import json
from pathlib import Path


CORPUS = Path(__file__).parent / "scenarios" / "domain_scenarios.json"


def test_scenario_corpus_covers_required_domains_and_minimum_categories():
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    expected_domains = {
        "mechanical", "electrical", "civil_structural", "manufacturing_quality",
        "energy_utilities", "transportation", "environmental", "it_operations",
    }
    assert set(data["domains"]) == expected_domains
    scenarios = data["scenarios"]
    assert len(scenarios) >= 16
    assert len({scenario["id"] for scenario in scenarios}) == len(scenarios)
    assert {scenario["domain"] for scenario in scenarios} == expected_domains
    assert all(scenario["expected"] and scenario["category"] for scenario in scenarios)
    assert "SYNTHETIC" in data["dataset_label"]
    assert len({scenario["category"] for scenario in scenarios}) >= 20


def test_observation_comparison_scenarios_have_explicit_inputs_and_expected_outcomes():
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    for scenario in data["scenarios"]:
        assert len(scenario["inputs"]) >= 1, scenario["id"]
        if len(scenario["inputs"]) == 2:
            assert scenario["inputs"][0] != scenario["inputs"][1] or scenario["category"] in {
                "matching_observations", "duplicate_observation"
            }
