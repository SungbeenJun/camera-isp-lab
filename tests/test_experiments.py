import numpy as np
import pytest
from isp_lab.experiments import validate_split, paired_scores, fixed_reference
from test_core import metadata


def test_repeated_physical_scene_cannot_leak_across_split():
    with pytest.raises(ValueError):
        validate_split([{'scene':'001','split':'tune'},{'scene':'001','split':'evaluation'}])
    validate_split([{'scene':'001','split':'tune'},{'scene':'002','split':'evaluation'}])


def test_reference_is_independent_of_candidate_filter_and_sharpen():
    a=np.random.default_rng(0).uniform(0,.5,(32,32));m=metadata(domain='normalized_unclipped_bayer')
    first=fixed_reference(a,m)
    paired_scores(a,a,m,{'denoise':'gaussian','sharpen':2})
    np.testing.assert_array_equal(first,fixed_reference(a,m))
    scores=paired_scores(a,a,m,{'denoise':'none'})
    assert scores['raw_psnr_db'] is None
    assert scores['srgb_ssim']==pytest.approx(1)


def test_scores_refuse_sensor_dn_or_unregistered_pairs():
    a=np.ones((32,32))
    with pytest.raises(ValueError):paired_scores(a,a,metadata(),{})
    with pytest.raises(ValueError):paired_scores(a,a[:16],metadata(domain='normalized_bayer'),{})
