from netCDF4 import Dataset
from numpy import *
import calendar,sys
from scipy.interpolate import RectBivariateSpline


gpp =  Dataset('SMAP_L4GPPdaily_2015_2019.nc','r')['GPP_daily_05deg'][:3*365+366]
re =  Dataset('SMAP_L4Respdaily_2015_2019.nc','r')['Resp_daily_05deg'][:3*365+366]
lat_g = arange(-89.5,90,1)
lon_g = arange(-179.5,180,1)
gpp_m = zeros((48,180,360))
re_m = zeros((48,180,360))
years = range(2015,2019)
months = range(1,13)
mn = 0
idy = 0
for y in years:
    for m in months:
        ndays = calendar.monthrange(y,m)[1]
        gpp_m[mn] = nansum(gpp[idy:idy+ndays],0)*12
        re_m[mn] = nansum(re[idy:idy+ndays],0)*12
        idy += ndays
        mn += 1

fid_out = Dataset('gridded_smap-gpp-resp_2015_2019.nc4','w')
fid_out.createDimension('months',48)
fid_out.createDimension('latitude',180)
fid_out.createDimension('longitude',360)
fid_out.createVariable("latitude",'f4','latitude')
fid_out.createVariable('longitude','f4','longitude')
fid_out['latitude'][:] = lat_g[:]
fid_out['longitude'][:] = lon_g[:]
fid_out.createVariable('gpp','f8',('months','latitude','longitude'))
fid_out['gpp'][:] = gpp_m[:]
fid_out['gpp'].units='gC m-2 y-1'
fid_out.createVariable('resp','f8',('months','latitude','longitude'))
fid_out['resp'][:] = re_m[:]
fid_out['resp'].units='gC m-2 y-1'
fid_out.close()


gpp_m = Dataset('gridded_smap-gpp-resp_2015_2019.nc4')['gpp'][:]
re_m =  Dataset('gridded_smap-gpp-resp_2015_2019.nc4')['resp'][:]
gpp_anom_m = zeros(gpp_m.shape)
re_anom_m = zeros(re_m.shape)
for i in range(12):
    gpp_anom_m[i::12] = gpp_m[i::12]-gpp_m[i::12].mean(0)
    re_anom_m[i::12] = re_m[i::12]-re_m[i::12].mean(0)

mask_file = sys.argv[1]#'/Users/sean/dropbox/OCO_MIP/v9/t3_regions.nc4'

msk = Dataset(mask_file,'r')['T3_REGION'][:]
gpp_r = zeros((gpp_m.shape[0],msk.shape[0]))
re_r = zeros((re_m.shape[0],msk.shape[0]))
gpp_anom_r = zeros((gpp_anom_m.shape[0],msk.shape[0]))
re_anom_r = zeros((re_anom_m.shape[0],msk.shape[0]))
for ireg in range(msk.shape[0]):
    gpp_r[:,ireg] = array([nanmean(gpp_m[it]*msk[ireg,:,:])/nansum(msk[ireg]) for it in range(48)])
    re_r[:,ireg] = array([nanmean(re_m[it]*msk[ireg,:,:])/nansum(msk[ireg]) for it in range(48)])
    gpp_anom_r[:,ireg] = array([nanmean(gpp_anom_m[it]*msk[ireg,:,:])/nansum(msk[ireg]) for it in range(48)])
    re_anom_r[:,ireg] = array([nanmean(re_anom_m[it]*msk[ireg,:,:])/nansum(msk[ireg]) for it in range(48)])

fid_out = Dataset(sys.argv[2]+'_2015-2018_monthly_region_smap.nc4','w')
fid_out.createDimension('months',48)
fid_out.createDimension('region',gpp_r.shape[1])
fid_out.createVariable('gpp','f4',('months','region'))
fid_out['gpp'][:] = gpp_r[:]
fid_out['gpp'].units='gC m-2 y-1'
fid_out.createVariable('resp','f4',('months','region'))
fid_out['resp'][:] = re_r[:]
fid_out['resp'].units='gC m-2 y-1'
fid_out.createVariable('gpp_anom','f4',('months','region'))
fid_out['gpp_anom'][:] = gpp_anom_r[:]
fid_out['gpp_anom'].units='gC m-2 y-1'
fid_out.createVariable('resp_anom','f4',('months','region'))
fid_out['resp_anom'][:] = re_anom_r[:]
fid_out['resp_anom'].units='gC m-2 y-1'
fid_out.region_names=Dataset(mask_file,'r').REGION_NAMES
fid_out.close()

