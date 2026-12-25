import json
import numpy as np
import pytest
from isp_lab.data import write_bundle, read_bundle, crop_bayer, camera_to_srgb
from test_core import metadata


@pytest.mark.parametrize("dtype", [np.uint16,np.float32,np.float64])
def test_lossless_bundle_round_trip(tmp_path,dtype):
    a=np.arange(64,dtype=dtype).reshape(8,8); m=metadata()
    write_bundle(tmp_path/"sample",a,m)
    b,n=read_bundle(tmp_path/"sample")
    assert b.dtype==a.dtype
    np.testing.assert_array_equal(a,b)
    assert n["pattern"]=="RGGB"


def test_crop_updates_cfa_and_site_levels():
    a=np.arange(64,dtype=np.uint16).reshape(8,8); m=metadata()
    m["black_level"]=[1,2,3,4]
    b,n=crop_bayer(a,m,1,1,4,4)
    assert n["pattern"]=="BGGR"
    assert n["black_level"]==[4,3,2,1]
    assert b[0,0]==9


def test_corrupt_payload_rejected_before_use(tmp_path):
    write_bundle(tmp_path/"sample",np.ones((8,8),dtype=np.uint16),metadata())
    (tmp_path/"sample"/"raw.bin").write_bytes(b"x")
    with pytest.raises(ValueError): read_bundle(tmp_path/"sample")


def test_bundle_refuses_overwrite(tmp_path):
    write_bundle(tmp_path/"sample",np.ones((8,8)),metadata())
    with pytest.raises(FileExistsError): write_bundle(tmp_path/"sample",np.ones((8,8)),metadata())


def test_color_transform_maps_neutral_to_neutral():
    xyz_to_camera=np.array([[.7,-.2,-.1],[-.3,1.2,.1],[-.1,.2,.6]])
    np.testing.assert_allclose(camera_to_srgb(xyz_to_camera)@np.ones(3),np.ones(3),atol=1e-12)
    with pytest.raises(ValueError): camera_to_srgb(np.zeros((3,3)))


@pytest.mark.parametrize('field',['domain','camera_to_srgb','black_level','white_balance'])
def test_bundle_rejects_missing_critical_metadata(tmp_path,field):
    m=metadata();del m[field]
    with pytest.raises(ValueError):write_bundle(tmp_path/'invalid',np.ones((8,8),dtype=np.uint16),m)


def test_real_camera_bundle_end_to_end():
    from pathlib import Path
    from isp_lab.core import process
    a,m=read_bundle(Path(__file__).resolve().parents[1]/'data/samples/pixls-2249')
    r=process(a,m)
    assert m['source_sha256']=='00c3314f2ccf92aff17644943e6149e8793b517c24bb2c38a15ec41f3af109cb'
    assert r['rgb'].shape==(544,544,3)
    assert r['stages']['output'].mean()==pytest.approx(.43743667531000613,abs=1e-12)


def test_bundles_reject_out_of_bounds_regions_on_write_and_read(tmp_path):
    a=np.ones((8,8),dtype=np.uint16);m=metadata()
    m['valid_region']=[4,4,8,8]
    with pytest.raises(ValueError,match='valid_region'):
        write_bundle(tmp_path/'invalid',a,m)
    m['valid_region']=[2,2,4,4]
    write_bundle(tmp_path/'sample',a,m)
    path=tmp_path/'sample'/'metadata.json'
    changed=json.loads(path.read_text());changed['valid_region']=[4,4,8,8]
    path.write_text(json.dumps(changed))
    with pytest.raises(ValueError,match='valid_region'):
        read_bundle(tmp_path/'sample')
