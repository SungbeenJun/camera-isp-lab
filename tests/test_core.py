import json
import numpy as np
import pytest

from isp_lab.core import default_config, process, demosaic, srgb_encode, spatial_filter


def metadata(pattern="RGGB", domain="sensor_dn"):
    return dict(pattern=pattern, domain=domain, black_level=[64]*4,
                white_level=[1088]*4, white_balance=[1,1,1],
                camera_to_srgb=np.eye(3).tolist())


@pytest.mark.parametrize("pattern", ["RGGB", "BGGR", "GRBG", "GBRG"])
@pytest.mark.parametrize("method", ["bilinear", "mhc"])
def test_each_cfa_reconstructs_constant_channels_and_preserves_samples(pattern, method):
    raw = np.empty((12, 14))
    for i, color in enumerate(pattern):
        raw[i//2::2, i%2::2] = {"R": .2, "G": .4, "B": .8}[color]
    rgb = demosaic(raw, pattern, method)
    np.testing.assert_allclose(rgb, np.broadcast_to([.2,.4,.8], rgb.shape), atol=1e-12)
    raw = np.arange(168, dtype=float).reshape(12,14)/168
    rgb = demosaic(raw, pattern, method)
    for i, color in enumerate(pattern):
        np.testing.assert_array_equal(rgb[i//2::2,i%2::2,"RGB".index(color)], raw[i//2::2,i%2::2])


def test_bilinear_interpolation_known_neighborhood():
    raw = np.zeros((6,6)); raw[2,2] = 1
    rgb = demosaic(raw, "RGGB", "bilinear")
    assert rgb[2,3,0] == .5
    assert rgb[3,3,0] == .25
    assert rgb[2,2,0] == 1


def test_mhc_green_correction_known_impulse():
    raw = np.zeros((8,8)); raw[4,4] = 1
    rgb = demosaic(raw, "RGGB", "mhc")
    assert rgb[4,4,1] == .5
    assert rgb[4,4,2] == .75


def test_black_subtraction_preserves_negative_and_normalized_input_bypasses_it():
    raw = np.full((8,8), 32.)
    result = process(raw, metadata())
    np.testing.assert_allclose(result["stages"]["normalized"], -.03125)
    result = process(np.full((8,8), -.01), metadata(domain="normalized_bayer"))
    np.testing.assert_allclose(result["stages"]["normalized"], -.01)
    assert np.all(result["rgb"] == 0)


def test_exposure_and_white_balance_are_applied_in_linear_domain():
    cfg = default_config(); cfg.update(exposure_ev=1, wb_r=2)
    result = process(np.full((8,8), .1), metadata(domain="normalized_bayer"), cfg)
    np.testing.assert_allclose(result["stages"]["exposed"][3,3], [.4,.2,.2], atol=1e-12)
    assert result["rgb"].dtype == np.uint8
    json.dumps(result["stats"], allow_nan=False)


def test_srgb_piecewise_values_and_signed_safety():
    np.testing.assert_allclose(srgb_encode(np.array([-1.,0.,.0031308,1.])),
                               [0.,0.,.040449936,1.], atol=1e-8)


@pytest.mark.parametrize("method", ["gaussian", "bilateral"])
def test_filter_preserves_signed_constant_and_does_not_mutate(method):
    a = np.full((10,12), -.1); copy = a.copy()
    np.testing.assert_allclose(spatial_filter(a, method, 1, .05), a, atol=1e-12)
    np.testing.assert_array_equal(a, copy)


@pytest.mark.parametrize("config", [{"exposure_ev":float("nan")}, {"wb_r":0},
    {"demosaic":"bad"}, {"noise_sigma":-1}, {"extra":1}, {"denoise_position":"unknown"}])
def test_invalid_configs_are_rejected(config):
    with pytest.raises(ValueError): process(np.ones((8,8)), metadata(), config)


def test_bad_layout_and_white_levels_rejected():
    with pytest.raises(ValueError): process(np.ones((7,8)), metadata())
    with pytest.raises(ValueError): process(np.ones((8,8)), metadata("RGBE"))
    m=metadata(); m["white_level"]=[64]*4
    with pytest.raises(ValueError): process(np.ones((8,8)), m)


def test_no_wrapped_edge_contamination():
    raw=np.zeros((12,12)); raw[-2,-2]=100
    assert not np.any(demosaic(raw,"RGGB","mhc")[:3,:3])


def test_missing_as_shot_gains_are_not_silently_assumed_neutral():
    m=metadata(); del m['white_balance']
    with pytest.raises(ValueError,match='white_balance'):
        process(np.ones((8,8)),m)
