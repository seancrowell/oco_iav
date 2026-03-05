from netCDF4 import Dataset
from numpy import *
import matplotlib.pyplot as plt
from mpl_toolkits.basemap import Basemap

fid = Dataset('gridded_precip_2015_2019.nc4','r')
p = fid['precip'][:]
p_clim = nansum(p,axis=0)/4
m = Basemap(projection='cyl',resolution='c')
lat = arange(-89.5,90,1)
lon = arange(-179.5,180,1)
x,y = meshgrid(lon,lat)
x,y = m(x,y)

m.contourf(x,y,p_clim/10,cmap=plt.cm.Blues)
m.drawcoastlines()
m.colorbar(label='Annual Precip (cm)')
plt.title('Annual Precipitation (cm)',fontsize=16)
plt.savefig('precip_clim.png',bbox_inches='tight')
plt.close()

for iyr,yr in enumerate(range(2015,2019)):
    fig,ax = plt.subplots()
    m.drawcoastlines()
    m.contourf(x,y,nansum(p[12*iyr:12*(iyr+1)],axis=0)/10-p_clim/10,linspace(-10,10,11),extend='both',cmap=plt.cm.RdBu)
    m.colorbar(label='Precip Anom (cm)')
    plt.title(str(yr)+' Precipitation Anomaly (cm)')
    plt.savefig('precip_anom_'+str(yr)+'.png',bbox_inches='tight')
