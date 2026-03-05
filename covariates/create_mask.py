from netCDF4 import Dataset
import numpy as np

fid = Dataset('/Users/sean/dropbox/OCO_MIP/v9/oco2_regions_l4.nc','r')
msk = fid['T3_REGION'][:]
lsmsk = fid['LSMASK'][:]
lw = lsmsk > 0
region_names = open('/Users/sean/dropbox/OCO_MIP/v9/t3_region_names.txt').readlines()
reg_names = [r.strip('\n') for r in region_names]
ext_msk = np.zeros((38+8+3+3+3+3,180,360))
ext_msk[:38] = msk[:]
ext_msk[38] = msk[5:7].sum(0)
reg_names.append('No Africa')
ext_msk[39] = msk[7:9].sum(0)
reg_names.append('So Africa')
ext_msk[40] = msk[6:8].sum(0)
reg_names.append('Tr Africa')
ext_msk[41] = msk[2:4].sum(0)
reg_names.append('Tr America')
ext_msk[42] = msk[11:13].sum(0)
reg_names.append('Tr Asia')
ext_msk[43] = msk[13:15].sum(0)
reg_names.append('Australia')
ext_msk[44] = msk[0:2].sum(0)
reg_names.append('No America')
ext_msk[45] = msk[9:11].sum(0)
reg_names.append('No Asia')
ext_msk[46] = np.ones((180,360))
ext_msk[47] = np.ones((180,360))*lw
ext_msk[48] = np.ones((180,360))*(1-lw)
ext_msk[49] = msk[28:30].sum(0)
ext_msk[51] = msk[32:34].sum(0)
ext_msk[50] = msk[30:32].sum(0)
ext_msk[52:55] = ext_msk[49:52].copy()*lw[None]
ext_msk[55:58] = ext_msk[49:52].copy()*(1-lw)[None]
reg_names.extend(['Global','Global Land','Global Ocean','NH Ext','Tropics','SH Ext','NH Ext Land','Tr Land','SH Ext Land','NH Ext Ocean','Tr Ocean','SH Ext Ocean'])

land_ocean = np.zeros((len(reg_names),2))
#T3 Land Regions
land_ocean[:16,0] = 1
#T3 Ocean Regions
land_ocean[16:27,1] = 1
#T3 Unoptimized & Zonal Bands
land_ocean[27:34,0] = 1
land_ocean[27:34,1] = 1
#Nino3.4
land_ocean[34,1] = 1
#Amazon, Ea Asia, So Asia
land_ocean[35:38,0] = 1
#N Africa, S Africa, Tr Africa, Tr America, Tr Asia, N. America, N. Asia
land_ocean[38:46,0] = 1
# Globe
land_ocean[46,:] = 1
# Global Land
land_ocean[47,0] = 1
# Global Ocean
land_ocean[48,1] = 1
# NH Ext, Tr, SH Ext (net)
land_ocean[49:52,0] = 1
land_ocean[49:52,1] = 1
# NH Ext, Tr, SH Ext (land)
land_ocean[52:55,0] = 1
# NH Ext, Tr, SH Ext (ocean)
land_ocean[55:58,1] = 1

fid_out = Dataset('oco2_regions.nc','w')
fid_out.createDimension('nregions',ext_msk.shape[0])
fid_out.createDimension('latitude',180)
fid_out.createDimension('longitude',360)
fid_out.createVariable('latitude','f4','latitude')
fid_out.createVariable('longitude','f4','longitude')
fid_out['latitude'][:] = np.arange(-89.5,90,1)
fid_out['longitude'][:] = np.arange(-179.5,180,1)
fid_out.createVariable("T3_REGION",'i2',('nregions','latitude','longitude'))
fid_out['T3_REGION'][:] = ext_msk[:]
reg_name_str = reg_names[0]
for i in range(1,len(reg_names)):
    reg_name_str += ','+reg_names[i]
fid_out.REGION_NAMES = reg_name_str
fid_out.createDimension('land_water_dim',2)
fid_out.createVariable('land_water','i2',('nregions','land_water_dim'))
fid_out['land_water'][:] = land_ocean[:]
fid_out['land_water'].description = '(land,water) where 1 = True and 0 = False'
fid_out.close()
