"""Paired metrics; data range and image domain must be set by the caller."""
import numpy as np
from .core import convolve


def _pair(a,b,data_range):
    a=np.asarray(a,dtype=float); b=np.asarray(b,dtype=float)
    if a.shape!=b.shape or a.ndim not in (2,3) or not a.size:
        raise ValueError("Metrics require paired arrays of identical nonempty shape")
    if not np.isfinite(a).all() or not np.isfinite(b).all() or not np.isfinite(data_range) or data_range<=0:
        raise ValueError("Metric inputs and positive data range must be finite")
    return a,b


def psnr(candidate,reference,data_range=1.):
    a,b=_pair(candidate,reference,data_range); mse=float(np.mean((a-b)**2))
    return None if mse==0 else float(10*np.log10(data_range**2/mse))


def ssim(candidate,reference,data_range=1.):
    """Wang-style SSIM: Gaussian 11x11, sigma 1.5, population covariance.

    Returns mean over the valid interior and then channels, with K1=.01,
    K2=.03. Inputs must be at least 11x11. No automatic range inference.
    """
    a,b=_pair(candidate,reference,data_range)
    if min(a.shape[:2])<11: raise ValueError("SSIM needs at least 11x11 pixels")
    x=np.arange(-5,6); g=np.exp(-x*x/(2*1.5**2)); g/=g.sum(); k=np.outer(g,g)
    ma=convolve(a,k); mb=convolve(b,k)
    va=np.maximum(0,convolve(a*a,k)-ma*ma); vb=np.maximum(0,convolve(b*b,k)-mb*mb)
    cov=convolve(a*b,k)-ma*mb; c1=(.01*data_range)**2; c2=(.03*data_range)**2
    score=((2*ma*mb+c1)*(2*cov+c2))/((ma*ma+mb*mb+c1)*(va+vb+c2))
    return float(score[5:-5,5:-5].mean())
