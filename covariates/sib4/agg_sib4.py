# IPython log file
import calendar
import datetime as dt
import pdb
import subprocess as sbp
import sys

import numpy as np
from dateutil.relativedelta import relativedelta
from netCDF4 import Dataset

sys.path.append("/Users/seancrowell/python_mods/utils")

from utils import global_grid_area

conv_fac = 1e-15*12*86400 #mol m-2 s-1 to PgC/day 
mask_file = sys.argv[1]

fid = Dataset('/Users/seancrowell/Google Drive/My Drive/oco_iav/covariates/sib4/sib4-1x1-monthly-mean-2015-2023_lonshift.nc4','r')  

lat_1d = np.arange(-89.5,90,1)
lon_1d = np.arange(-179.5,180,1)
A = global_grid_area(lat_1d,lon_1d)

var_names = ['gpp','resp_tot','emis_fire','resp_het','resp_auto']#list(fid.variables.keys())

dates = np.array([dt.datetime(2015,1,1) + relativedelta(months=i) for i in range(0,9*12)])
n_days = np.array([((dates[i] + relativedelta(months=1))-dates[i]).total_seconds()/86400 \
                           for i in range(len(dates))])
print(var_names)

grid_var = {}
for v in var_names:
    grid_var[v] = fid[v][:]  

msk = Dataset(mask_file,'r')['T3_REGION'][:]
lw = Dataset(mask_file,'r')['land_water'][:]
lmask = Dataset('/Users/seancrowell/Google Drive/My Drive/oco_iav/masks/lsmask.nc4')['LSMASK'][:]
for ireg in range(msk.shape[0]):
    msk[ireg] = msk[ireg]*(lw[ireg,0]*(lmask>0) + lw[ireg,1]*(lmask == 0))
    msk[ireg] = np.ma.masked_where(msk[ireg] < 1,msk[ireg])
    
reg_var = {}
for v in list(grid_var.keys()):
    reg_var[v] = np.zeros((grid_var[v].shape[0],msk.shape[0]))
    reg_var[f'{v}_anom'] = reg_var[v].copy()

for v in var_names:
    print(v)
    for ireg in range(msk.shape[0]):
        reg_var[v][:, ireg] = np.array([np.nansum(grid_var[v][it]*msk[ireg]*A[:]) \
                                        for it in range(reg_var[v].shape[0])])
    reg_var[v] *= n_days[:,None]*12*conv_fac  # PgC/day to PgC/yr
    reg_var[f'{v}_anom'] = reg_var[v].copy()
    for it in range(12):
        reg_var[f'{v}_anom'][it::12] -= reg_var[v][it::12].mean(0)


fid_out = Dataset(f'{mask_file.split("/")[-1].split("_regions.nc4")[0]}_2015_2023_monthly_region_sib4.nc4','w')
fid_out.createDimension('months',grid_var[var_names[0]].shape[0])
fid_out.createDimension('region',msk.shape[0])
for v in list(var_names):
    fid_out.createVariable(v,'f4',('months','region'))
    fid_out[v][:] = reg_var[v][:]
    fid_out[v].time=f'Monthly from 1/2015 to 12/2023'
    fid_out.createVariable(f'{v}_anom','f4',('months','region'))
    fid_out[f'{v}_anom'][:] = reg_var[f'{v}_anom'][:]

fid_out.region_names=Dataset(mask_file,'r').REGION_NAMES
fid_out.close()

