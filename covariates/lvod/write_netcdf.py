# IPython log file

get_ipython().run_line_magic('run', 'grid_lvod.py')
get_ipython().run_line_magic('run', 'grid_lvod.py')
vod_1x1
contourf(vod_1x1[0],cmap=plt.cm.jet)
plt.contourf(vod_1x1[0],20,cmap=plt.cm.jet)
plt.colorbar()
plt.show()
get_ipython().run_line_magic('run', 'grid_lvod.py')
get_ipython().run_line_magic('run', 'grid_lvod.py')
get_ipython().run_line_magic('run', 'grid_lvod.py')
plt.contourf(vod_1x1[0],20,cmap=plt.cm.jet); plt.colorbar()
plt.show()
get_ipython().run_line_magic('run', 'grid_lvod.py')
vod_1x1
plt.contourf(vod_1x1[24],20,cmap=plt.cm.jet)
plt.colorbar()
plt.show()
fid_out = Dataset('gridded_1x1_lvod_2014_2018.nc4','w')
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
fid_out.createVariable('VOD','f4',('time','latitude','longitude'))
fid_out['VOD'][:] = vod_1x1[:]
fid_out.close()
get_ipython().run_line_magic('logstart', 'write_netcdf.py')
exit()
