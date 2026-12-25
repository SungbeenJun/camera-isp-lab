import numpy as np
import pytest
from isp_lab.metrics import psnr, ssim


def test_psnr_known_error_and_perfect_match_json_safe():
    assert psnr(np.ones((8,8))*.1, np.zeros((8,8))) == pytest.approx(20)
    assert psnr(np.zeros((8,8)), np.zeros((8,8))) is None


def test_metrics_reject_misaligned_or_invalid_inputs():
    with pytest.raises(ValueError): psnr(np.zeros((8,8)), np.zeros((9,8)))
    with pytest.raises(ValueError): psnr(np.full((8,8),np.nan), np.zeros((8,8)))
    with pytest.raises(ValueError): psnr(np.zeros((8,8)), np.zeros((8,8)), 0)


def test_ssim_identity_and_nonidentity():
    a=np.arange(256,dtype=float).reshape(16,16)/255
    assert ssim(a,a) == pytest.approx(1)
    assert ssim(a,a*.5) < .9
