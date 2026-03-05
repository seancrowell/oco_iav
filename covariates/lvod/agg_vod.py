# IPython log file

from netCDF4 import Dataset
from numpy import *
import calendar,sys

mask_file = sys.argv[1]#'/Users/sean/dropbox/OCO_MIP/v9/oco2_regions_all_l4.nc'

prec_m =  Dataset('gridded_1x1_lvod_2015_2018_new.nc4','r')['VOD'][:]
prec_anom_m = prec_m.copy()
for im in range(12):
    prec_anom_m[im::12] -= prec_m[im::12].mean(0)

msk = Dataset(mask_file,'r')['T3_REGION'][:]
prec_r = zeros((prec_m.shape[0],msk.shape[0]))
prec_anom_r = prec_r.copy()
for ireg in range(msk.shape[0]):
    for it in range(48):
        prec_m_masked = ma.masked_where(msk[ireg] < 1,prec_m[it])
        prec_r[it,ireg] = nanmean(prec_m_masked)
        prec_anom_m_masked = ma.masked_where(msk[ireg] < 1,prec_anom_m[it])
        prec_anom_r[it,ireg] = nanmean(prec_anom_m_masked)

fid_out = Dataset(sys.argv[2]+'_2015-2018_monthly_region_vod.nc4','w')
fid_out.createDimension('months',48)
fid_out.createDimension('region',prec_r.shape[1])
fid_out.createVariable('VOD','f4',('months','region'))
fid_out.createVariable('VOD_anom','f4',('months','region'))
fid_out['VOD'][:] = prec_r[:]
fid_out['VOD'].units='unitless'
fid_out['VOD_anom'][:] = prec_anom_r[:]
fid_out.region_names=Dataset(mask_file,'r').REGION_NAMES
fid_out.close()

