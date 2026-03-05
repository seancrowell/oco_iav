# IPython log file

from netCDF4 import Dataset
import numpy as np
dates = []
import datetime as dt
from dateutil import relativedelta
relativedelta
from dateutil.relativedelta import relativedelta as rdt
cdate = dt.datetime(2010,1,1)
while cdate < dt.datetime(2021,4,1):
    dates.append(cdate.timetuple()[:6])
    cdate += rdt(months=1)
    
dates
len(dates)
fid = Dataset('lvod_2010_2021.nc','r')
fid
fid['lvod'][:].shape
fid.createDimension('idate',6)
fid.close()
fid = Dataset('lvod_2010_2021.nc','r+')
fid.createDimension('idate',6)
fid.createVariable('date','i2',('record','idate'))
fid['date'][:] = dates[:-1]
fid.close()
get_ipython().run_line_magic('logstart', 'add_date.py')
exit()
