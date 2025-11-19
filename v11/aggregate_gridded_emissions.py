import datetime as dt
import glob
import os
import pdb
import sys

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from dateutil.relativedelta import relativedelta
from netCDF4 import Dataset
from scipy.interpolate import interp1d
from shapely.geometry import Point, Polygon

sys.path.append("/Users/seancrowell/python_mods/utils")
from utils import global_grid_area, run_function_in_parallel

conv_fac = 1e-15*365
lat = np.arange(-89.5,90,1)
lon = np.arange(-179.5,180,1)
A = global_grid_area(lat,lon)

def aggregate_flux(ID=None, gridded_flux_filename='', mask_filename='', region_flux_dir='', start_date=dt.datetime(2015,1,1), end_date=dt.datetime(2024,1,1)):

    with Dataset(mask_filename,'r') as mask_fid:
        mask_array = mask_fid['T3_REGION'][:]
        land_water = mask_fid['land_water'][:]
        reg_names = mask_fid.REGION_NAMES.split(',')
        n_reg = mask_array.shape[0]
        mask = {}
        for ireg,reg in enumerate(reg_names):
            mask[reg] = {}
            inds = np.where(mask_array[ireg] > 0)
            mask[reg]['area'] = A[inds].sum()
            mask[reg]['mask'] = mask_array[ireg] > 0
            mask[reg]['land_water'] = land_water[ireg]
    
    with Dataset(gridded_flux_filename, 'r') as gflux_fid:
        dates = np.array([dt.datetime(*c) for c in gflux_fid['calendar_components'][:]])
        date_ind_start = np.where([d >= start_date for d in dates])[0][0]
        date_ind_end = np.where([d < end_date for d in dates])[0][-1]+1
        land = gflux_fid['land_flux'][:][date_ind_start:date_ind_end]
        ocn = gflux_fid['ocean_flux'][:][date_ind_start:date_ind_end]
        n_days = np.array([((dates[i] + relativedelta(months=1))-dates[i]).total_seconds()/86400 \
                           for i in range(date_ind_start, date_ind_end)])

    regional_fluxes = np.nan*np.ones((land.shape[0],n_reg))
    for ireg, reg in enumerate(reg_names):
        regional_fluxes[:, ireg] = np.array([np.nansum((land[it]*mask[reg]['land_water'][0]+ocn[it]*mask[reg]['land_water'][1])*A*mask[reg]['mask'])*conv_fac for it in range(land.shape[0])])
    regional_fluxes *= n_days[:, None]

    gp = gridded_flux_filename.split('/')[-1].split('_gridded_fluxes_')[0]
    expt = gridded_flux_filename.split('/')[-1].split('_gridded_fluxes_')[-1].split('.nc4')[0]
    region_flux_filename = f'{region_flux_dir}/{gp}_region_fluxes_{expt}.nc4'
    
    if os.path.exists(region_flux_filename): 
        os.remove(region_flux_filename)

    rflux_fid = Dataset(region_flux_filename, 'w')
    rflux_fid.createDimension('n_months', regional_fluxes.shape[0])
    rflux_fid.createDimension('n_regions', len(reg_names))
    names = np.array([''.join(n) for n in reg_names])
    rflux_fid.createVariable('region_names', str, 'n_regions')
    rflux_fid['region_names'][:] = names[:]
    rflux_fid.createVariable('region_area','f8','n_regions')
    rflux_fid['region_area'][:] = np.array([mask[reg]['area'] for reg in reg_names])
    rflux_fid['region_area'].units = 'm2'
    var = rflux_fid.createVariable('flux','f4',('n_months','n_regions'),fill_value=np.nan)
    var[:] = regional_fluxes[:]
    var.units = 'PgC per year'
    var.start = 'Jan 2015'
    var.time_unit = 'monthly'
    rflux_fid.close()

    return



# fluxes = {}#dict.fromkeys(expt_names)
# for expt in expt_names:#fluxes.keys():
#     fluxes[expt] = dict.fromkeys(group_names)
#     for gp in group_names:
#         print( gp+': '+expt)
#         fluxes[expt][gp] = {}
        
#         fl = f'{gridded_flux_dir}/{gp}_gridded_fluxes_{expt}.nc4'
#         if(os.path.exists(fl)):
#             fluxes[expt][gp]['present'] = True
#             with Dataset(fl,'r') as fid:
#                 if gp == 'EnsStd':
#                     land = fid['land_flux'][:]**2
#                     ocn = fid['ocean_flux'][:]**2
#                 else:
#                     land = fid['land_flux'][:]
#                     ocn = fid['ocean_flux'][:]
#                 dates = np.array([dt.datetime(*c) for c in fid['calendar_components'][:]])
#                 date_ind_start = np.where([(d >= dt.datetime(2015,1,1)) for d in dates])[0][0]
#                 date_ind_end = np.where([(d < dt.datetime(2024,1,1)) for d in dates])[0][-1]
#                 fluxes[expt][gp]['flux'] = np.nan*np.ones((date_ind_end-date_ind_start+1,n_reg))
#             #if np.ma.isMaskedArray(land): land[land.mask] = np.nan
#             #if np.ma.isMaskedArray(ocn): ocn[ocn.mask] = np.nan
#             for ireg,reg in enumerate(reg_names):
#                 fluxes[expt][gp]['flux'][:,ireg] = np.array([np.nansum((land[it]*mask[reg]['land_water'][0]+ocn[it]*mask[reg]['land_water'][1])*A*mask[reg]['mask'])*conv_fac for it in range(date_ind_start,date_ind_end+1)])
#             fluxes[expt][gp]['flux'] *= n_days[:date_ind_end-date_ind_start+1,None]
#         else:
#             fluxes[expt][gp]['present'] = False

#         if(fluxes[expt][gp]['present']):
#             fid = Dataset(f'{region_flux_dir}/{gp}_region_fluxes_{expt}.nc4','w')
#             fid.createDimension('n_months',fluxes[expt][gp]['flux'].shape[0])
#             fid.createDimension('n_regions',len(reg_names))
#             names = np.empty(len(reg_names),'O')
#             for i,n in enumerate(reg_names):
#                 names[i] = ''.join(n)
#             fid.createVariable('region_names',str,'n_regions')
#             fid['region_names'][:] = names[:]
#             fid.createVariable('region_area','f8','n_regions')
#             fid['region_area'][:] = np.array([mask[reg]['area'] for reg in reg_names])
#             fid['region_area'].units = 'm2'
#             #var = fid.createVariable('land','f4',('n_months','n_regions'),fill_value=nan)
#             var = fid.createVariable('flux','f4',('n_months','n_regions'),fill_value=np.nan)
#             if gp == 'EnsStd':
#                 var[:] = np.sqrt(np.array(fluxes[expt][gp]['flux'][:]))
#             else:
#                 var[:] = np.array(fluxes[expt][gp]['flux'][:])
#             var.units = 'PgC per year'
#             var.start = 'Jan 2015'
#             var.time_unit = 'monthly'
#             fid.close()

if __name__ == '__main__':

    gridded_flux_dir = '/Users/seancrowell/Google Drive/My Drive/oco_iav/v11/OCO2_v11MIP_gridded_fluxes_all_20251113/'
    mask_name = '/Users/seancrowell/Google Drive/My Drive/oco_iav/masks/t3_igbp_regions.nc4'
    region_flux_dir = f'/Users/seancrowell/Google Drive/My Drive/oco_iav/v11/{mask_name.split("/")[-1].split(".nc4")[0]}'
    os.makedirs(region_flux_dir, exist_ok=True)

    files = glob.glob(f'{gridded_flux_dir}/*gridded_fluxes*.nc4')
    start_date = dt.datetime(2015, 1, 1)
    end_date = dt.datetime(2024, 1, 1)
    
    args_list = [
        {'ID': fi.split('/')[-1], 'gridded_flux_filename': fi,'mask_filename': mask_name, \
        'region_flux_dir': region_flux_dir, 'start_date': start_date, 'end_date': end_date} \
        for fi in files
        ]
    # print(args_list[0])
    results_dict = run_function_in_parallel(aggregate_flux, args_list)
    #aggregate_flux(**{'ID':'JHU_Prior', 'gridded_flux_filename': './OCO2_v11MIP_gridded_fluxes_all_20251113/JHU_gridded_fluxes_Prior.nc4', 
    #                  'mask_filename': mask_name, 'region_flux_dir': region_flux_dir})

#Read in the Mask Regions and Labels


    
#expt_names = ['Prior','LNLG','IS','LNLGIS','OG','LNLGOGIS']
#group_names = sorted(np.array(list(set([os.path.basename(f).split('_gridded_fluxes_')[0] for f in files]))))

