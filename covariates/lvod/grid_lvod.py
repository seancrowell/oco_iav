from netCDF4 import Dataset
import numpy as np
import matplotlib.pyplot as plt
import glob
import subprocess as sbp
years = ['2014','2015','2016','2017','2018','2019']
months = ['%02d'%i for i in range(1,13)]
#for yr in years:
#    for mo in months:
#        print(yr+mo)
        #sbp.check_call('source ~/.bash_profile; conda activate nco; ncea -O '+yr+'/'+yr+mo+'*.nc '+yr+mo+'.nc4',shell=True)
vod_all = Dataset('gridded_lvod_2015_2018.nc4','r')['VOD'][:]

a = 1
b = 1
c = 1
d = 1

agc = (np.atan(b*(vod_all-c))-atan(-b*c))/(np.atan(b*(10**10-c))-atan(-b*c))+d

lat = Dataset('gridded_lvod_2015_2018.nc4','r')['lat'][:]
lon = Dataset('gridded_lvod_2015_2018.nc4','r')['lon'][:]
lat_e = np.arange(-90,90.1,1)
lon_e = np.arange(-180,180.1,1)
lat_inds = np.digitize(lat,lat_e)-np.ones(lat.shape,int)
lon_inds = np.digitize(lon,lon_e)-np.ones(lon.shape,int)

vod_1x1 = np.zeros((48,len(lat_e)-1,len(lon_e)-1))
agc_1x1 = vod_1x1.copy()
for ilat in range(len(lat_e)-1):
    for ilon in range(len(lon_e)-1):
        #vod_1x1[:,ilat,ilon] = np.array([np.nanmean(np.array([[vod_all[it,jlat,jlon] for jlon in np.where(lon_inds == ilon)[0]] for jlat in np.where(lat_inds == ilat)[0]])) for it in range(48)])
        agc_1x1[:,ilat,ilon] = np.array([np.nansum(np.array([[agc[it,jlat,jlon] for jlon in np.where(lon_inds == ilon)[0]] for jlat in np.where(lat_inds == ilat)[0]])) for it in range(48)])

#fid_out = Dataset('gridded_1x1_lvod_2015_2018.nc4','w')
#fid_out.createDimension('time',0)
#fid_out.createDimension('latitude',180)
#fid_out.createDimension('longitude',360)
#fid_out.createVariable('time','i2','time')
#fid_out['time'][:] = range(48)
#fid_out.createVariable('latitude','f4','latitude')
#fid_out['latitude'][:] = np.arange(-89.5,90,1)
#fid_out['latitude'].axis = 'Y'
#fid_out['latitude'].unis = 'degrees_north'
#fid_out.createVariable("longitude",'f4','longitude')
#fid_out['longitude'][:] = np.arange(-179.5,180,1)
#fid_out['longitude'].axis='X'
#fid_out['longitude'].units='degrees_east'
#fid_out.createVariable('VOD','f4',('time','latitude','longitude'))
#fid_out['VOD'][:] = vod_1x1[:]
#fid_out.close()

fid_out = Dataset('gridded_1x1_agc_2015_2018.nc4','w')
fid_out.createDimension('time',0)
fid_out.createDimension('latitude',180)
fid_out.createDimension('longitude',360)
fid_out.createVariable('time','i2','time')
fid_out['time'][:] = range(48)
fid_out.createVariable('latitude','f4','latitude')
fid_out['latitude'][:] = np.arange(-89.5,90,1)
fid_out['latitude'].axis = 'Y'
fid_out['latitude'].unis = 'degrees_north'
fid_out.createVariable("longitude",'f4','longitude')
fid_out['longitude'][:] = np.arange(-179.5,180,1)
fid_out['longitude'].axis='X'
fid_out['longitude'].units='degrees_east'
fid_out.createVariable('AGC','f4',('time','latitude','longitude'))
fid_out['AGC'][:] = agc_1x1[:]
fid_out.close()
