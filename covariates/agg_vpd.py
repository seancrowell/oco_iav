from netCDF4 import Dataset
from numpy import *
import calendar,sys
from scipy.interpolate import RectBivariateSpline


fid = Dataset('MERRA2_VPD.x360_y180.t12.1980_2019.nc','r')
vpd_m = fid['VPD'][420:420+48]
t_m = fid['TEMP'][420:420+48]
lat = fid['lat'][:]
lon = fid['lon'][:]
vpd_anom_m = vpd_m.copy()
t_anom_m = t_m.copy()
for im in range(12):
    vpd_anom_m[im::12] -= vpd_m[im::12].mean(0)
    t_anom_m[im::12] -= t_m[im::12].mean(0)

mask_file = sys.argv[1]#'/Users/sean/dropbox/OCO_MIP/v9/t3_regions.nc4'
msk = Dataset(mask_file,'r')['T3_REGION'][:]
vpd_r = zeros((vpd_m.shape[0],msk.shape[0]))
vpd_anom_r = vpd_r.copy()
t_r = zeros((t_m.shape[0],msk.shape[0]))
t_anom_r = t_r.copy()
for ireg in range(msk.shape[0]):
    for it in range(48):
        vpd_m_masked = ma.masked_where(msk[ireg] < 1,vpd_m[it])
        vpd_r[it,ireg] = vpd_m_masked.mean()
        vpd_anom_m_masked = ma.masked_where(msk[ireg] < 1,vpd_anom_m[it])
        vpd_anom_r[it,ireg] = vpd_anom_m_masked.mean()
        t_m_masked = ma.masked_where(msk[ireg] < 1,t_m[it])
        t_r[it,ireg] = t_m_masked.mean()
        t_anom_m_masked = ma.masked_where(msk[ireg] < 1,t_anom_m[it])
        t_anom_r[it,ireg] = t_anom_m_masked.mean()

fid_out = Dataset(sys.argv[2]+'_2015-2018_monthly_region_merra.nc4','w')
fid_out.createDimension('months',48)
fid_out.createDimension('region',vpd_r.shape[1])
fid_out.createVariable('vpd','f4',('months','region'))
fid_out['vpd'][:] = vpd_r[:]
fid_out['vpd'].units='kPa'
fid_out.createVariable('vpd_anom','f4',('months','region'))
fid_out['vpd_anom'][:] = vpd_anom_r[:]
fid_out['vpd_anom'].units=''
fid_out.createVariable('t','f4',('months','region'))
fid_out['t'][:] = t_r[:]
fid_out['t'].units='kPa'
fid_out.createVariable('t_anom','f4',('months','region'))
fid_out['t_anom'][:] = t_anom_r[:]
fid_out['t_anom'].units=''
fid_out.region_names=Dataset(mask_file,'r').REGION_NAMES
fid_out.close()
