from netCDF4 import Dataset
#from mpl_toolkits.basemap import Basemap
from scrowell import global_grid_area 
from pylab import *
import pdb,sys,calendar,os,glob
import subprocess as sbp
import numpy.ma as ma
from matplotlib import patches

outdir = 'gridded_fluxes/'
mask_name = sys.argv[1]
savedir = sys.argv[2]
os.makedirs(savedir,exist_ok=True)

files = glob.glob(outdir+'/*gridded_fluxes*.nc4')
if not os.path.exists(savedir):
    os.mkdir(savedir)

n_months = 72 
conv_fac = 1e-15 #PgC per year
lat = arange(-89.5,90,1)
lon = arange(-179.5,180,1)
A = global_grid_area(lat,lon)

#Read in the Mask Regions and Labels
mask_array = Dataset(mask_name)['T3_REGION'][:]
land_water = Dataset(mask_name)['land_water'][:]
names = Dataset(mask_name).REGION_NAMES.split(',')
#areas = Dataset(mask_name)['AREA'][:]
n_reg = mask_array.shape[0]
mask = {}
reg_names = names[:]#[]
#for ireg in range(names.shape[0]):
#    nm = ''
#    for ic in range(names.shape[1]):
#        nm += names[ireg,ic]
#    reg_names.append(nm.strip())

for ireg,reg in enumerate(reg_names):
    mask[reg] = {}
    inds = where(mask_array[ireg] > 0)
    mask[reg]['area'] = A[inds].sum()
    mask[reg]['mask'] = mask_array[ireg] > 0
    mask[reg]['land_water'] = land_water[ireg]

expt_names = ['Prior','LNLG','IS','LNLGIS','OG','LNLGOGIS']
group_names = sorted(array(list(set([os.path.basename(f).split('_gridded_fluxes_')[0] for f in files]))))
fluxes = {}#dict.fromkeys(expt_names)
for expt in expt_names:#fluxes.keys():
    fluxes[expt] = dict.fromkeys(group_names)
    for gp in group_names:
        print( gp+': '+expt)
        fluxes[expt][gp] = {}
        fluxes[expt][gp]['flux'] = nan*ones((n_months,n_reg))
        fluxes[expt][gp]['ocean'] = nan*ones((n_months,n_reg))
        fl = outdir+gp+'_gridded_fluxes_'+expt+'.nc4'
        if(os.path.exists(fl)):
            fluxes[expt][gp]['present'] = True
#            if gp == 'L4':
#                land = Dataset(fl)['Land_Flux'][:]
#                ocn = Dataset(fl)['Ocean_Flux'][:]
#            else:
            if gp == 'EnsStd':
                land = Dataset(fl)['land'][:]**2
                ocn = Dataset(fl)['ocean'][:]**2
            else:
                land = Dataset(fl)['land'][:]
                ocn = Dataset(fl)['ocean'][:]

            if ma.isMaskedArray(land): land[land.mask] = nan
            if ma.isMaskedArray(ocn): ocn[ocn.mask] = nan
            for ireg,reg in enumerate(reg_names):
                fluxes[expt][gp]['flux'][:,ireg] = array([nansum((land[it]*mask[reg]['land_water'][0]+ocn[it]*mask[reg]['land_water'][1])*A*mask[reg]['mask'])*conv_fac for it in range(land.shape[0])])
        else:
            fluxes[expt][gp]['present'] = False

        if(fluxes[expt][gp]['present']):
            fid = Dataset(savedir+'/'+gp+'_region_fluxes_'+expt+'.nc4','w')
            fid.createDimension('n_months',n_months)
            fid.createDimension('n_regions',len(reg_names))
            names = empty(len(reg_names),'O')
            for i,n in enumerate(reg_names):
                names[i] = ''.join(n)
            fid.createVariable('region_names',str,'n_regions')
            fid['region_names'][:] = names[:]
            fid.createVariable('region_area','f8','n_regions')
            fid['region_area'][:] = array([mask[reg]['area'] for reg in reg_names])
            fid['region_area'].units = 'm2'
            #var = fid.createVariable('land','f4',('n_months','n_regions'),fill_value=nan)
            var = fid.createVariable('flux','f4',('n_months','n_regions'),fill_value=nan)
            if gp == 'EnsStd':
                var[:] = sqrt(array(fluxes[expt][gp]['flux'][:]))
            else:
                var[:] = array(fluxes[expt][gp]['flux'][:])
            var.units = 'PgC per year'
            var.start = 'Jan 2015'
            var.time_unit = 'monthly'
            #var = fid.createVariable('ocean','f4',('n_months','n_regions'),fill_value=nan)
            #var[:] = array(fluxes[expt][gp]['ocean'][:])
            #var.units = 'PgC per year'
            #var.start = 'Jan 2015'
            #var.time_unit = 'monthly'
            fid.close()

