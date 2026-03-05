# IPython log file

from netCDF4 import Dataset
from numpy import *
import calendar,sys
import subprocess as sbp

mask_file = sys.argv[1]#'/Users/sean/dropbox/OCO_MIP/v9/oco2_regions_all_l4.nc'

prec_m =  Dataset('gridded_precip_2015_2018.nc4','r')['precip'][:]
prec_anom_m = prec_m.copy()
for im in range(12):
    prec_anom_m[im::12] -= prec_m[im::12].mean(0)

msk = Dataset(mask_file,'r')['T3_REGION'][:]
prec_r = zeros((prec_m.shape[0],msk.shape[0]))
prec_anom_r = prec_r.copy()
for ireg in range(msk.shape[0]):
    prec_r[:,ireg] = array([nansum(prec_m[it]*msk[ireg,:,:]) for it in range(48)])
    for it in range(48):
        prec_anom_m_masked = ma.masked_where(msk[ireg] < 1,prec_anom_m[it])
        prec_anom_r[it,ireg] = prec_anom_m_masked.mean()
fid_out = Dataset(sys.argv[2]+'_2015-2018_monthly_region_precip.nc4','w')
fid_out.createDimension('months',48)
fid_out.createDimension('region',prec_r.shape[1])
fid_out.createVariable('precip','f4',('months','region'))
fid_out['precip'][:] = prec_r[:]
fid_out['precip'].units='mm/day'
fid_out.createVariable('precip_anom','f4',('months','region'))
fid_out['precip_anom'][:] = prec_anom_r[:]
fid_out['precip_anom'].units='mm/day'

fid_out.region_names=Dataset(mask_file,'r').REGION_NAMES
fid_out.close()
