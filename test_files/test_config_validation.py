import copy
import math
import unittest

import helper_funcs as hf


def minimal_config():
    return {
        "nervous_system": {
            "cell_names": {"value": ["A_0"]},
            "cells": {
                "A_0": {
                    "bias": {"value": 0.0},
                    "tau": {"value": 1.0},
                    "gain": {"value": 1.0},
                    "state": {"value": 0.0},
                }
            },
            "chemical_conns": {"value": []},
            "electrical_conns": {"value": []},
        },
        "evolvable_ranges": {},
    }


class ConfigurationValidationTests(unittest.TestCase):
    def assert_validation_error(self, config, expected_text):
        with self.assertRaisesRegex(ValueError, expected_text):
            hf.validate_w2dsr_json(config)

    def test_minimal_configuration_is_valid(self):
        self.assertTrue(hf.validate_w2dsr_json(minimal_config()))

    def test_nonfinite_cell_parameter_is_rejected(self):
        config = minimal_config()
        config["nervous_system"]["cells"]["A_0"]["bias"]["value"] = math.inf
        self.assert_validation_error(config, "must be finite")

    def test_unknown_nervous_system_endpoint_is_rejected(self):
        config = minimal_config()
        config["nervous_system"]["chemical_conns"]["value"].append(
            {
                "from": "A_0",
                "to": "missing_cell",
                "weight": {"value": 1.0},
            }
        )
        self.assert_validation_error(config, "unknown cell 'missing_cell'")

    def test_invalid_sensor_references_are_rejected(self):
        config = minimal_config()
        config["sensors"] = {
            "sensor": {
                "environment": {"value": "missing_environment"},
                "sensor_m": {"value": 1.0},
                "sensor_n": {"value": 1.0},
                "outputs": {"value": [{"name": "output_1"}]},
                "weights": {
                    "value": [
                        {
                            "from_output": 2,
                            "to_cell": "A_0",
                            "weight": {"value": 1.0},
                        }
                    ]
                },
            }
        }
        self.assert_validation_error(config, "unknown environment")
        self.assert_validation_error(config, "existing sensor output")

    def test_unknown_scheduled_input_pattern_is_rejected(self):
        config = minimal_config()
        config["driving_inputs"] = {
            "inputs": {"value": [{"input_num": "drive", "strength": {"value": 0.0}}]},
            "weights": {"value": []},
        }
        config["input_switcher"] = {
            "inputs": {
                "value": [
                    {
                        "input_index": "pattern_1",
                        "value": [{"input_num": "drive", "value": 1.0}],
                    }
                ]
            },
            "size": {"value": 1},
            "time_periods": {"value": [1.0]},
            "input_indices": {"value": ["missing_pattern"]},
        }
        self.assert_validation_error(config, "unknown input pattern")

    def test_named_input_switcher_patterns_are_valid(self):
        config = minimal_config()
        config["driving_inputs"] = {
            "inputs": {"value": [{"input_num": "drive", "strength": {"value": 0.0}}]},
            "weights": {"value": []},
        }
        config["input_switcher"] = {
            "patterns": {"active": {"drive": 1.0}},
            "pattern_order": {"value": ["active"]},
            "time_periods": {"value": [1.0]},
            "input_indices": {"value": ["active"]},
            "time_offset": {"value": 0.0},
            "doEvolution": {"value": False},
        }
        self.assertTrue(hf.validate_w2dsr_json(config))

    def test_named_input_switcher_pattern_rejects_unknown_input(self):
        config = minimal_config()
        config["driving_inputs"] = {"inputs": {"value": []}, "weights": {"value": []}}
        config["input_switcher"] = {
            "patterns": {"active": {"missing": 1.0}},
            "pattern_order": {"value": ["active"]},
        }
        self.assert_validation_error(config, "unknown driving input 'missing'")

    def test_out_of_range_muscle_index_is_rejected(self):
        config = minimal_config()
        config["worm"] = {"N_muscles": {"value": 1}}
        config["dorsal_nmj"] = {
            "weights": {
                "value": [
                    {
                        "from_cell": "A_0",
                        "to_musc": 2,
                        "weight": {"value": 1.0},
                    }
                ]
            }
        }
        self.assert_validation_error(config, "exceeds the configured muscle count")

    def test_unknown_stretch_receptor_target_is_rejected(self):
        config = minimal_config()
        config["stretch_receptor"] = {
            "type": {"value": "SR18"},
            "set_direct": {"value": False},
            "ns_d_weights": {
                "value": [
                    {
                        "from_sr": 1,
                        "to_ns": "missing_cell",
                        "weight": {"value": 1.0},
                    }
                ]
            },
        }
        self.assert_validation_error(config, "unknown cell 'missing_cell'")

    def test_prescribed_connectivity_requires_explicit_activation_flag(self):
        config = minimal_config()
        config["vnc_nmj"] = {
            "dorsal_conns": {
                "A": {"cell_ind": 1, "weight": {"value": 1.0}}
            },
            "ventral_conns": {
                "A": {"cell_ind": 1, "weight": {"value": 1.0}}
            },
        }
        self.assert_validation_error(config, "set_from_this.*is required")

    def test_prescribed_connectivity_cell_index_must_match_stem(self):
        config = minimal_config()
        config["nervous_system"]["cell_names"]["value"].append("B_0")
        config["nervous_system"]["cells"]["B_0"] = copy.deepcopy(
            config["nervous_system"]["cells"]["A_0"]
        )
        config["vnc_nmj"] = {
            "set_from_this": {"value": True},
            "dorsal_conns": {
                "A": {"cell_ind": 2, "weight": {"value": 1.0}}
            },
            "ventral_conns": {
                "A": {"cell_ind": 1, "weight": {"value": 1.0}}
            },
        }
        self.assert_validation_error(config, "points to cell 'B_0', not stem 'A'")

    def test_invalid_mfunc_is_rejected(self):
        config = minimal_config()
        parameter = config["nervous_system"]["cells"]["A_0"]["bias"]
        parameter["mfunc"] = {"f_ind": "mult_func", "fact": 0.0}
        self.assert_validation_error(config, "fact.*must be non-zero")

    def test_evotag_and_range_must_correspond(self):
        config = minimal_config()
        config["nervous_system"]["cells"]["A_0"]["bias"]["evotag"] = "bias"
        self.assert_validation_error(config, "missing from 'evolvable_ranges'")

        config = copy.deepcopy(config)
        config["evolvable_ranges"]["bias"] = {
            "active": True,
            "lower_limit": -1.0,
            "upper_limit": 1.0,
            "name": "bias",
        }
        self.assertTrue(hf.validate_w2dsr_json(config))


if __name__ == "__main__":
    unittest.main()
