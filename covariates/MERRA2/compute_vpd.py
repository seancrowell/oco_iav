import sys

import numpy as np
from netCDF4 import Dataset

sys.path.append("/Users/seancrowell/python_mods/utils")
from utils import vpd

fid = Dataset('merra2_tq_1x1_2010_2025_lonshift.nc4','r')
t = fid['T2M'][:][:,0,:,:]
sh = fid['QV2M'][:][:,0,:,:]
p = fid['PS'][:][:,0,:,:]
lat = fid['lat'][:]
lon = fid['lon'][:]

qmr = sh/(1-sh)
qmr[sh < 0.001] = 0.

vpd = vpd(t=t,p=p,q=qmr)

fid_out = Dataset('merra2_1x1_tqvpd_monthly_2010_2025.nc4','w')
fid_out.createDimension('lat',len(lat))
fid_out.createDimension('lon',len(lon))
fid_out.createDimension('time',0)
fid_out.createVariable('temperature_2m','f4',('time','lat','lon'))
fid_out.createVariable('water_vapor_mixing_ratio_2m','f4',('time','lat','lon'))
fid_out.createVariable('specific_humidity_2m','f4',('time','lat','lon'))
fid_out.createVariable('surface_pressure','f4',('time','lat','lon'))
fid_out.createVariable('vapor_pressure_deficit','f4',('time','lat','lon'))

fid_out['temperature_2m'].units = 'K'
fid_out['water_vapor_mixing_ratio_2m'].units = 'g g-1'
fid_out['specific_humidity_2m'].units = ''
fid_out['surface_pressure'].units = 'Pa'
fid_out['vapor_pressure_deficit'].units = 'Pa'

fid_out['temperature_2m'][:] = t[:]
fid_out['water_vapor_mixing_ratio_2m'][:] = qmr[:]
fid_out['specific_humidity_2m'][:] = sh[:]
fid_out['surface_pressure'][:] = p[:]
fid_out['vapor_pressure_deficit'][:] = vpd[:]

fid_out.close()