import json
import numpy as np
from PIL import Image
from isp_lab.cli import main, render_tiled
from isp_lab.core import process
from isp_lab.data import write_bundle
from test_core import metadata


def test_cli_run_writes_reusable_artifacts(tmp_path):
    source=tmp_path/'source'
    write_bundle(source,np.full((32,32),.25,dtype=np.float32),metadata(domain='normalized_bayer'))
    out=tmp_path/'run'
    assert main(['run',str(source),'--output',str(out)]) == 0
    assert Image.open(out/'output.png').size==(32,32)
    assert json.loads((out/'config.json').read_text())['demosaic']=='mhc'
    assert json.loads((out/'metrics.json').read_text())['stats']['negative_pct']==0
    assert (out/'provenance.json').is_file()
    assert main(['run',str(source),'--output',str(out)]) != 0


def test_tiling_matches_whole_frame_with_filter_context():
    # This deterministic texture is a numerical fixture, not an experiment image.
    a=np.random.default_rng(2).uniform(0,.7,(120,134))
    config={'denoise':'bilateral','noise_spatial':2,'sharpen':1.5}
    expected=process(a,metadata(),config)['rgb']
    actual=render_tiled(a,metadata(),config,tile=48)
    np.testing.assert_array_equal(expected,actual)

    # A full-frame evaluation ROI must not be interpreted in each work tile.
    m=metadata();m['valid_region']=[16,16,88,102]
    np.testing.assert_array_equal(render_tiled(a,m,config,tile=48),expected)
