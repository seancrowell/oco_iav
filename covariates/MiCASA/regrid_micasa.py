import numpy as np
from dateutil.relativedelta import relativedelta
from netCDF4 import Dataset

sys.path.append("/Users/seancrowell/python_mods/utils")

from utils import global_grid_area

fid = Dataset('/Users/seancrowell/Google Drive/My Drive/oco_iav/covariates/MiCASA/MiCASA_V1_flux_x720_y360_2015_2024.nc4','r')
lat = fid['lat'][:]
lon = fid['lon'][:]
lat_1d = np.array([lat[i:i+2].mean() for i in range(0,len(lat),2)])
lon_1d = np.array([lon[i:i+2].mean() for i in range(0,len(lon),2)])

A = global_grid_area(lat,lon)
A_out = global_grid_area(lat_1d,lon_1d)

var_names = ['FIRE','FUEL','NEE','NPP','Rh']#list(fid.variables.keys())

dates = np.array([dt.datetime(2015,1,1) + relativedelta(months=i) for i in range(0,120)])
n_days = np.array([((dates[i] + relativedelta(months=1))-dates[i]).total_seconds()/86400 \
                           for i in range(len(dates))])

print(var_names)

grid_var = {}
for v in var_names:
    va = fid[v][:-12]*A[None,:,:]  # Convert to PgC/month
    grid_var[v] = np.array([[[va[it,iy:iy+2,ix:ix+2].sum() for ix in range(0,va.shape[2],2)]
                             for iy in range(0,va.shape[1],2)] for it in range(va.shape[0])])/A_out[None,:,:] 

fid_out = Dataset('./MiCASA_V1_flux_x720_y360_2015_2024.nc4','r')
fid_out.createDimension('time',va.shape[0])
fid_out.createDimension('lat',va.shape[1])
fid_out.createDimension('lon',va.shape[2])
for v in var_names:
    fid_out.createVariable(v,'f8',('time','lon','lat'))
    fid_out[v][:] = grid_var[:]
fid_out.createVariable('lat','f4','lat')
fid_out['lat'][:] = lat_1d[:]
fid_out.createVariable('lon','f4','lon')
fid_out['lon'][:] = lon_1d[:]
fid_out.createVariable(
