from netCDF4 import Dataset
import glob
import numpy as np
files = sorted(glob.glob('3B-MO.MS.MRG.3IMERG.201*'))
p = np.zeros((len(files),180,360))
for i,f in enumerate(files):
    pm = Dataset(f,'r')['Grid']['precipitation'][:]
    pm_m = pm.data
    pm_m[pm.mask] = 0
    p[i] = np.array([[pm_m[0,10*ilon:10*(ilon+1),10*ilat:10*(ilat+1)].sum()*1e-3*24 for ilon in range(360)] for ilat in range(180)])  

fid_out = Dataset('imerg_gridded_precip_2015_2018.nc4','w')
fid_out.createDimension('month',0)
fid_out.createDimension('latitude',180)
fid_out.createDimension('longitude',360)
fid_out.createVariable('precip','f4',('month','latitude','longitude'))
fid_out.createVariable('longitude','f4','longitude')
fid_out.createVariable('latitude','f4','latitude')
fid_out['precip'][:] = p[:]
fid_out['latitude'][:] = np.arange(-89.5,90,1)
fid_out['longitude'][:] = np.arange(-179.5,180,1)
fid_out['precip'].units='mm/d'
fid_out.close()
exit()
