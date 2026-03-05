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

conv_fac = 1e-9 # MgC to PgC

mask_file = sys.argv[1]

fid = Dataset('/Users/seancrowell/Google Drive/My Drive/oco_iav/covariates/lvod/SMOS_IC_AGB_1x1_remap.nc4','r')  

lat_1d = np.arange(-89.5,90,1)
lon_1d = np.arange(-179.5,180,1)
A = global_grid_area(lat_1d,lon_1d)*1e-4 #m2 to ha

var_names = ['AGC','BC']#list(fid.variables.keys())

dates = np.array([dt.datetime(2015,1,1) + relativedelta(years=i) for i in range(0,9)])
print(var_names)

grid_var = {}
for v in var_names:
    grid_var[v] = fid[v][5:-1]
    grid_var[f'delta_{v}'] = fid[v][5:-1] - fid[v][4:-2]

var_names.append('delta_AGC')
var_names.append('delta_BC')

msk = Dataset(mask_file,'r')['T3_REGION'][:]
lw = Dataset(mask_file,'r')['land_water'][:]
lmask = Dataset('/Users/seancrowell/Google Drive/My Drive/oco_iav/masks/lsmask.nc4')['LSMASK'][:]
for ireg in range(msk.shape[0]):
    msk[ireg] = msk[ireg]*(lw[ireg,0]*(lmask>0) + lw[ireg,1]*(lmask == 0))
    msk[ireg] = np.ma.masked_where(msk[ireg] < 1,msk[ireg])
    
reg_var = {}
for v in list(grid_var.keys()):
    reg_var[v] = np.zeros((grid_var[v].shape[0],msk.shape[0]))

for v in var_names:
    print(v)
    for ireg in range(msk.shape[0]):
        reg_var[v][:, ireg] = np.array([np.nansum(grid_var[v][it]*msk[ireg]*A[:]) \
                                        for it in range(reg_var[v].shape[0])])
    reg_var[v] *= conv_fac  # PgC/day to PgC/yr


fid_out = Dataset(f'{mask_file.split("/")[-1].split("_regions.nc4")[0]}_2015_2023_annual_region_smos_agc.nc4','w')
fid_out.createDimension('years',grid_var[var_names[0]].shape[0])
fid_out.createDimension('region',msk.shape[0])
for v in list(var_names):
    fid_out.createVariable(v,'f4',('years','region'))
    fid_out[v][:] = reg_var[v][:]
    fid_out[v].time=f'Annual from 1/2015 to 12/2023'


fid_out.region_names=Dataset(mask_file,'r').REGION_NAMES
fid_out.close()

