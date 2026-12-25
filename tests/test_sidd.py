from io import BytesIO
import numpy as np
from scipy.io import savemat
import pytest
from isp_lab.sidd import mat_layout, sidd_metadata


def test_mat_layout_locates_exact_column_major_float_payload():
    a=np.arange(120,dtype=np.float32).reshape(10,12)
    out=BytesIO(); savemat(out,{'data':a})
    data=out.getvalue()
    offset,shape=mat_layout(data)
    np.testing.assert_array_equal(np.frombuffer(data[offset:],dtype='<f4').reshape(shape,order='F'),a)
    with pytest.raises(ValueError): mat_layout(b'not a MAT file')


def test_sidd_adapter_preserves_preprocessed_domain():
    m=sidd_metadata({'BlackLevel':64.,'WhiteLevel':1023.,'AsShotNeutral':[.5,1,.25],
                     'ColorMatrix2':np.eye(3).ravel(),'cfa_str':'bggr'})
    assert m['domain']=='normalized_unclipped_bayer'
    assert m['pattern']=='BGGR'
    assert m['white_balance']==[2,1,4]
    assert 'black_level' not in m


def test_mat_layout_rejects_compression_instead_of_guessing():
    out=BytesIO(); savemat(out,{'data':np.ones((8,8),dtype=np.float32)},do_compression=True)
    with pytest.raises(ValueError): mat_layout(out.getvalue())
