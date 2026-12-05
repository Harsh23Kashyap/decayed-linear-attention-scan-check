import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import hla  # noqa: E402
import run_extension  # noqa: E402

TEST_SEED = 7


@pytest.fixture
def small():
    return hla.make_inputs(TEST_SEED, 16, 4, 3)


def test_theorem1_undecayed(small):
    q, k, v = small
    assert hla.rel_err(hla.serial(q, k, v, 1.0, "paper"), hla.dense_masked_theorem1(q, k, v)) < 1e-12


def test_dense_reference_matches_theorem1_at_gamma_one(small):
    q, k, v = small
    assert hla.rel_err(hla.dense_decayed_reference(q, k, v, 1.0), hla.dense_masked_theorem1(q, k, v)) < 1e-12


@pytest.mark.parametrize("variant", hla.VARIANTS)
def test_all_variants_agree_without_decay(small, variant):
    q, k, v = small
    ref = hla.serial(q, k, v, 1.0, "paper")
    assert hla.rel_err(hla.blelloch(q, k, v, 1.0, variant), ref) < 1e-12
    assert hla.rel_err(hla.chunked(q, k, v, 1.0, variant, 4), ref) < 1e-12


def test_corrected_serial_matches_dense_reference_with_decay(small):
    q, k, v = small
    ref = hla.dense_decayed_reference(q, k, v, 0.8)
    assert hla.rel_err(hla.serial(q, k, v, 0.8, "corrected"), ref) < 1e-12


def test_left_fold_single_token_equivalences(small):
    q, k, v = small
    g = 0.8
    assert hla.rel_err(hla.left_fold(q, k, v, g, "serial_matched"), hla.serial(q, k, v, g, "paper")) < 1e-12
    assert hla.rel_err(hla.left_fold(q, k, v, g, "corrected"), hla.serial(q, k, v, g, "corrected")) < 1e-12


def test_blelloch_rejects_non_power_of_two():
    q, k, v = hla.make_inputs(TEST_SEED, 6, 4, 3)
    with pytest.raises(ValueError):
        hla.blelloch(q, k, v, 1.0, "paper")


def test_classify_rules():
    def rows(p, c):
        return [{"paper": {"blelloch_vs_serial": p}, "corrected": {"blelloch_vs_serial": c}}]
    assert run_extension.classify(rows(1e-2, 1e-14)) == "H1"
    assert run_extension.classify(rows(1e-14, 1e-14)) == "H0"
    assert run_extension.classify(rows(1e-2, 1e-2)) == "H2"
    assert run_extension.classify(rows(1e-6, 1e-14)) == "inconclusive"


def test_eval_and_dev_seeds_disjoint():
    assert not set(run_extension.EVAL_SEEDS) & {0, 1, 2, TEST_SEED}


def test_runner_refuses_without_valid_seal(tmp_path):
    env = dict(os.environ)
    script = os.path.join(PKG, "scripts", "run_extension.py")
    seal = os.path.join(PKG, "results", "freeze.json")
    if os.path.exists(os.path.join(PKG, "results", "extension")):
        pytest.skip("extension already ran")
    if not os.path.exists(seal):
        proc = subprocess.run([sys.executable, script], capture_output=True, text=True, env=env)
        assert proc.returncode != 0


def test_open_new_refuses_existing(tmp_path):
    sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
    from prt import integrity
    path = tmp_path / "out.json"
    with integrity.open_new(str(path)) as f:
        f.write("1")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(path))
