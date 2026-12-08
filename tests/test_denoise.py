"""denoise.py needs only numpy: no audio devices, no pedalboard, no Flask."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from denoise import SpectralDenoiser  # noqa: E402


def test_output_has_block_length_at_any_strength():
    d = SpectralDenoiser(hop=256)
    for strength in (0.0, 0.5, 1.0):
        d.strength = strength
        for _ in range(4):
            assert d.process(np.zeros(256, dtype=np.float32)).shape == (256,)


def test_wrong_length_input_is_padded_or_cut():
    d = SpectralDenoiser(hop=128)
    d.strength = 0.5
    assert d.process(np.ones(50, dtype=np.float32)).shape == (128,)
    assert d.process(np.ones(500, dtype=np.float32)).shape == (128,)


def test_strength_zero_is_transparent_with_one_hop_delay():
    d = SpectralDenoiser(hop=64)
    rng = np.random.default_rng(0)
    blocks = [rng.standard_normal(64).astype(np.float32) for _ in range(3)]
    outs = [d.process(b) for b in blocks]
    assert np.allclose(outs[0], 0)
    assert np.allclose(outs[1], blocks[0])
    assert np.allclose(outs[2], blocks[1])


def test_noise_is_reduced_and_output_stays_finite():
    d = SpectralDenoiser(hop=512)
    d.strength = 1.0
    rng = np.random.default_rng(1)
    noise = (0.05 * rng.standard_normal(512 * 40)).astype(np.float32)
    out = np.concatenate([d.process(noise[i:i + 512]) for i in range(0, len(noise), 512)])
    assert np.isfinite(out).all()
    assert np.std(out[-512 * 10:]) < np.std(noise[-512 * 10:])
