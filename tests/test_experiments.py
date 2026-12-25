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


@pytest.mark.parametrize('region',[
    [24,24,32,32], [-2,0,16,16], [0,0,0,16], [0,0,16],
    [0,0,16.0,16], [False,0,16,16], [1,0,16,16], [0,0,15,16]])
def test_evaluation_rejects_invalid_or_phase_shifted_regions(region):
    a=np.full((32,32),.2);m=metadata(domain='normalized_bayer')
    m['valid_region']=region
    with pytest.raises(ValueError,match='valid_region'):
        paired_scores(a,a+.001,m,{},include_ssim=False)


def test_no_region_means_the_actual_complete_input_shape():
    a=np.full((40,48),.2);m=metadata(domain='normalized_bayer')
    assert fixed_reference(a,m).shape==(40,48,3)
