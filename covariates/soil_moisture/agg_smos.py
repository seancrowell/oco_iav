from netCDF4 import Dataset
from numpy import *
import calendar,sys
from scipy.interpolate import RectBivariateSpline


fid = Dataset('smos_1x1_2015_2018.nc4','r')
sm_m = fid['soil_moisture'][:]
vod_m = fid['vod'][:]
lat = fid['lat'][:]
lon = fid['lon'][:]
vod_anom_m = vod_m.copy()
sm_anom_m = sm_m.copy()
for im in range(12):
    vod_anom_m[im::12] -= vod_m[im::12].mean(0)
    sm_anom_m[im::12] -= sm_m[im::12].mean(0)

mask_file = sys.argv[1]#'/Users/sean/dropbox/OCO_MIP/v9/t3_regions.nc4'
msk = Dataset(mask_file,'r')['T3_REGION'][:]
vod_r = zeros((vod_m.shape[0],msk.shape[0]))
vod_anom_r = vod_r.copy()
sm_r = zeros((sm_m.shape[0],msk.shape[0]))
sm_anom_r = sm_r.copy()
for ireg in range(msk.shape[0]):
    for it in range(48):
        vod_m_masked = ma.masked_where(msk[ireg] < 1,vod_m[it])
        vod_r[it,ireg] = vod_m_masked.mean()
        vod_anom_m_masked = ma.masked_where(msk[ireg] < 1,vod_anom_m[it])
        vod_anom_r[it,ireg] = vod_anom_m_masked.mean()
        sm_m_masked = ma.masked_where(msk[ireg] < 1,sm_m[it])
        sm_r[it,ireg] = sm_m_masked.mean()
        sm_anom_m_masked = ma.masked_where(msk[ireg] < 1,sm_anom_m[it])
        sm_anom_r[it,ireg] = sm_anom_m_masked.mean()

fid_out = Dataset(sys.argv[2]+'_2015-2018_monthly_region_merra.nc4','w')
fid_out.createDimension('months',48)
fid_out.createDimension('region',vod_r.shape[1])
fid_out.createVariable('vod','f4',('months','region'))
fid_out['vod'][:] = vod_r[:]
fid_out['vod'].units='unitless'
fid_out.createVariable('vod_anom','f4',('months','region'))
fid_out['vod_anom'][:] = vod_anom_r[:]
fid_out['vod_anom'].units=''
fid_out.createVariable('sm','f4',('months','region'))
fid_out['sm'][:] = sm_r[:]
fid_out['sm'].units='m3/m3'
fid_out.createVariable('sm_anom','f4',('months','region'))
fid_out['sm_anom'][:] = sm_anom_r[:]
fid_out['sm_anom'].units=''
fid_out.region_names=Dataset(mask_file,'r').REGION_NAMES
fid_out.close()
