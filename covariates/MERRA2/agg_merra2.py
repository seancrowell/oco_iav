# IPython log file

import calendar
import subprocess as sbp
import sys

import numpy as np
from netCDF4 import Dataset

mask_file = sys.argv[1]
file_to_agg = sys.argv[2]

fid = Dataset(file_to_agg,'r')
var_names = list(fid.variables.keys())

print(var_names)

grid_var = {}
for v in var_names:
    grid_var[v] = fid[v][60:-22]
    grid_var[f'{v}_anom'] = grid_var[v][:].copy()
    for it in range(12):
        grid_var[f'{v}_anom'][it::12] -= grid_var[v][it::12].mean(0)     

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
        reg_var[v][:, ireg] = np.array([np.nanmean(grid_var[v][it]*msk[ireg]) \
                                        for it in range(reg_var[v].shape[0])])
    reg_var[f'{v}_anom'] = reg_var[v].copy()
    for it in range(12):
        reg_var[f'{v}_anom'][it::12] -= reg_var[v][it::12].mean(0)

fname = f'{mask_file.split("/")[-1].split("_regions.nc4")[0]}_2015_2023_monthly_region_merra2.nc4'
fid_out = Dataset(fname,'w')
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

