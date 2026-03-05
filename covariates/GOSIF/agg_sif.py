# IPython log file

import calendar
import subprocess as sbp
import sys

import numpy as np
from netCDF4 import Dataset

mask_file = sys.argv[1]
files_to_agg = sorted(sys.argv[2:])
date_str = [int(fi.split('/')[-1].split('_')[1].split('.')[0]) for fi in files_to_agg]
sdate = min(date_str)
edate = max(date_str)

sif = np.zeros((len(files_to_agg),180,360))
sif_m = sif.copy()
for ifi,fi in enumerate(files_to_agg):
    with Dataset(fi,'r') as fid:
        sif[ifi] = fid['Band1'][:]
        
sif_m = np.ma.masked_where(sif > 10000,sif)*0.0001
sif_anom_m = sif_m.copy()
for im in range(12):
    sif_anom_m[im::12] -= sif_m[im::12].mean(0)

msk = Dataset(mask_file,'r')['T3_REGION'][:]
sif_r = np.zeros((sif_m.shape[0],msk.shape[0]))
sif_anom_r = sif_r.copy()
for ireg in range(msk.shape[0]):
    for it in range(len(files_to_agg)):
        sif_m_masked = np.ma.masked_where(msk[ireg] < 1,sif_m[it])
        sif_r[it,ireg] = sif_m_masked.mean()
        sif_anom_m_masked = np.ma.masked_where(msk[ireg] < 1,sif_anom_m[it])
        sif_anom_r[it,ireg] = sif_anom_m_masked.mean()

print(f'{mask_file.split("/")[-1].split("_regions.nc4")[0]}_{sdate}-{edate}_monthly_region_gosif.nc4')
#with Dataset(f'{mask_file.split("/")[-1].split("_regions.nc4")[0]}_{sdate}-{edate}_monthly_region_gosif.nc4','w') as fid_out:

fid_out = Dataset(f'{mask_file.split("/")[-1].split("_regions.nc4")[0]}_{sdate}-{edate}_monthly_region_gosif.nc4','w')
fid_out.createDimension('months',sif.shape[0])
fid_out.createDimension('region',sif_r.shape[1])
fid_out.createVariable('gosif','f4',('months','region'))
fid_out['gosif'][:] = sif_r[:]
fid_out['gosif'].units=''
fid_out['gosif'].time=f'Monthly from {sdate} to {edate}'
fid_out.createVariable('gosif_anom','f4',('months','region'))
fid_out['gosif_anom'][:] = sif_anom_r[:]
fid_out['gosif_anom'].units=''

fid_out.region_names=Dataset(mask_file,'r').REGION_NAMES
fid_out.close()

