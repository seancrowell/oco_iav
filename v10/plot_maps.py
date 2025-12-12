from netCDF4 import Dataset
from mpl_toolkits.basemap import Basemap
import numpy as np
import glob, pdb, os, sys,shutil
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import subprocess as sbp

expts = ['Prior','LG','LN','OG','LN+LG','IS','LN+LG+OG+IS']
flux_save_dir = './gridded_fluxes/'
plot_save_dir = 'gridded_flux_plots/'

files = glob.glob(flux_save_dir+'*_gridded_fluxes*.nc4')
tg = sorted(np.array(list(set([f.split('/')[-1].split('_')[0] for f in files]))))
tg.remove('EnsMean')
tg.remove('EnsStd')
groups = ['EnsMean','EnsStd']
groups.extend(tg)
#groups = ['Baker-mean','Basu','Liu','OU']
#groups.remove('Baker')
#groups.remove('Baker-mean')
#groups.remove('Ames')
#groups.remove('L4')
#groups = ['OU']

plot_list = groups
#plot_list.extend(groups)
groups = plot_list[:]

annual_land_range = 400.
annual_ocean_range = 100.
annual_std_land_range = 250.
annual_std_ocean_range = 100.
monthly_land_range = 1000.
monthly_ocean_range = 100.
seasonal_land_range = 750.
seasonal_ocean_range = 100.

def read_data():
    flux = dict.fromkeys(expts)
    for iex,expt in enumerate(expts):
        flux[expt] = dict.fromkeys(groups)
        for igp,gp in enumerate(groups):
            flux[expt][gp] = dict.fromkeys(['Land','Ocean'])
            fname = os.path.join(flux_save_dir,gp+'_gridded_fluxes_'+expt+'.nc4')
            print(fname)
            if os.path.exists(fname):
                flux[expt][gp]['Land'] = Dataset(fname)['land'][:]
                flux[expt][gp]['Ocean'] = Dataset(fname)['ocean'][:]
                flux[expt][gp]['Land_clim'] = np.zeros((12,flux[expt][gp]['Land'].shape[1],flux[expt][gp]['Land'].shape[2]))
                flux[expt][gp]['Ocean_clim'] = np.zeros((12,flux[expt][gp]['Ocean'].shape[1],flux[expt][gp]['Ocean'].shape[2]))
                for im in range(12):
                    flux[expt][gp]['Land_clim'][im] = np.nanmean(flux[expt][gp]['Land'][im::12],axis=0)
                    flux[expt][gp]['Ocean_clim'][im] = np.nanmean(flux[expt][gp]['Ocean'][im::12],axis=0)

                flux[expt][gp]['present'] = True
                #flux[expt][gp]['Land Uncert'] = Dataset(fname)['land_std'][:]
                #flux[expt][gp]['Ocean Uncert'] = Dataset(fname)['ocean_std'][:]
            else:
                flux[expt][gp]['Land'] = np.nan*np.ones((1,180,360))
                flux[expt][gp]['Ocean'] = np.nan*np.ones((1,180,360))
                flux[expt][gp]['present'] = False
                #flux[expt][gp]['Land Uncert'] = np.nan*np.ones((1,180,360))
                #flux[expt][gp]['Ocean Uncert'] = np.nan*np.ones((1,180,360))
    return flux

def plot_monthly_fluxes(gp="L4",lat=[-90.,90.],lon=[-180.,180.],reg_name='globe'):
    monthly_save_dir = os.path.join(plot_save_dir,'monthly',gp)
    os.makedirs(seasonal_save_dir+'/land',exist_ok=True)
    os.makedirs(seasonal_save_dir+'/ocean',exist_ok=True)
    month_names = []
    months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    for yr in [' 2015',' 2016']:
        month_names.extend([mn+yr for mn in months])
    m = Basemap(projection='cyl',llcrnrlat=lat[0],llcrnrlon=lon[0],urcrnrlat=lat[1],urcrnrlon=lon[1])
    lon = np.arange(-179.5,180,1)
    lat = np.arange(-89.5,90,1)
    x,y = np.meshgrid(lon,lat)
    x,y = m(x,y)
    for t,rg in zip(['Land','Ocean'],[monthly_land_range,monthly_ocean_range]):
        save_dir = os.path.join(monthly_save_dir,t.lower())
        for im,month in zip(range(24),month_names):
            for expt in expts:
                print(t+': '+gp+' '+expt+' for '+month)
                gp_fname = os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+month+'_'+reg_name+'.png')
                m.drawcoastlines()
                m.contourf(x,y,flux[expt][gp][t][im],np.linspace(-rg,rg,21),extend='both',cmap=cm.RdBu_r)
                m.colorbar(label=r'gC m$^{-2}$ y$^{-1}$')
                plt.title(gp+': '+expt+' '+t+' '+month+' Fluxes')
                plt.savefig(gp_fname,bbox_inches='tight')
                plt.close()

def plot_seasonal_fluxes(gp="L4",lat=[-90.,90.],lon=[-180.,180.],reg_name='globe'):
    seasonal_save_dir = os.path.join(plot_save_dir,'seasonal',gp)
    os.makedirs(seasonal_save_dir+'/land',exist_ok=True)
    os.makedirs(seasonal_save_dir+'/ocean',exist_ok=True)
    seasons = ['MAM 2015','JJA 2015','SON 2015','DJF 2016','MAM 2016','JJA 2016','SON 2016','DJF 2017','MAM 2017','JJA 2017','SON 2017','DJF 2018','MAM 2018','JJA 2018','SON 2018']
    season_inds = [[3*i+2,3*i+3,3*i+4]  for i in range(15)]

    m = Basemap(projection='cyl',llcrnrlat=lat[0],llcrnrlon=lon[0],urcrnrlat=lat[1],urcrnrlon=lon[1])
    lon = np.arange(-179.5,180,1)
    lat = np.arange(-89.5,90,1)
    x,y = np.meshgrid(lon,lat)
    x,y = m(x,y)
    for t,rg in zip(['Land','Ocean'],[seasonal_land_range,seasonal_ocean_range]):
        for isn,ssn in zip(season_inds,seasons):
            for expt in expts:
                if not flux[expt][gp]['present']: continue
                fig = plt.figure()
                print(t+': '+gp+' '+expt+' for '+ssn)
                gp_fname = os.path.join(seasonal_save_dir,gp+'_'+expt+'_'+t+'_'+ssn+'_'+reg_name+'.png')
                m.drawcoastlines()
                m.contourf(x,y,flux[expt][gp][t][isn].mean(0),np.linspace(-rg,rg,11),extend='both',cmap=cm.RdYlBu_r)
                m.colorbar(label=r'gC m$^{-2}$ y$^{-1}$')
                plt.title(gp+': '+expt+' '+t+' '+ssn+' Fluxes')
                plt.savefig(gp_fname,bbox_inches='tight')
                plt.close()

def plot_seasonal_flux_anomalies(gp="L4",lat=[-90.,90.],lon=[-180.,180.],reg_name='globe'):
    seasonal_save_dir = os.path.join(plot_save_dir,'seasonal',gp)
    os.makedirs(seasonal_save_dir+'/land',exist_ok=True)
    os.makedirs(seasonal_save_dir+'/ocean',exist_ok=True)
    seasons = ['MAM','JJA','SON','DJF']
    years = ['2015','2016','2017','2018']
    season_inds = [[3*i+2,3*i+3,3*i+4]  for i in range(3)]
    season_inds.append([0,1,11])

    for expt in expts:
        if not flux[expt][gp]['present']: continue
        for isn,ssn in enumerate(seasons):
            nyears = 4
            if ssn == 'DJF': nyears = 3
            for iyr in range(nyears):
                sinds = [si + 12*iyr for si in season_inds[isn]]
                if ssn == 'DJF': sinds = [si + 12*iyr for si in [11,12,13]]
                for t,rg in zip(['Land','Ocean'],[seasonal_land_range,seasonal_ocean_range]):
                    fig = plt.figure()
                    m = Basemap(projection='cyl',llcrnrlat=lat[0],llcrnrlon=lon[0],urcrnrlat=lat[1],urcrnrlon=lon[1])
                    xlon = np.arange(-179.5,180,1)
                    xlat = np.arange(-89.5,90,1)
                    x,y = np.meshgrid(xlon,xlat)
                    x,y = m(x,y)
                    print(t+': '+gp+' '+expt+' for '+ssn+' '+years[iyr])
                    gp_fname = os.path.join(seasonal_save_dir+'/'+t.lower(),gp+'_'+expt+'_'+t+'_'+ssn+years[iyr]+'_'+reg_name+'_anom.png')
                    m.drawcoastlines()
                    m.contourf(x,y,(flux[expt][gp][t][sinds]-flux[expt][gp][t+'_clim'][season_inds[isn]]).mean(0),np.linspace(-rg,rg,11),extend='both',cmap=cm.RdYlBu_r)
                    m.colorbar(label=r'gC m$^{-2}$ y$^{-1}$')
                    plt.title(gp+': '+expt+' '+t+' '+ssn+' '+years[iyr]+' Flux Anomaly')
                    plt.savefig(gp_fname,bbox_inches='tight')
                    plt.close()

def plot_annual_fluxes(gp="L4",lat=[-90.,90.],lon=[-180.,180.],reg_name='globe'):
    annual_save_dir = os.path.join(plot_save_dir,'annual',gp)
    os.makedirs(annual_save_dir+'/land',exist_ok=True)
    os.makedirs(annual_save_dir+'/ocean',exist_ok=True)

    years = ['2015','2016','2017','2018']
    year_inds = [range(12*i,12*(i+1))  for i in range(4)]

    m = Basemap(projection='cyl',llcrnrlat=lat[0],llcrnrlon=lon[0],urcrnrlat=lat[1],urcrnrlon=lon[1])
    lon = np.arange(-179.5,180,1)
    lat = np.arange(-89.5,90,1)
    x,y = np.meshgrid(lon,lat)
    x,y = m(x,y)
    for t,rg in zip(['Land','Ocean'],[annual_land_range,annual_ocean_range]):
        im_cmd = 'convert -append'
        for iyr,yr in zip(year_inds,years):
            im_cmd_yr = 'convert +append'
            for expt in expts:
                if flux[expt][gp]['present'] == False: continue
                print(t+': '+gp+' '+expt+' for '+yr)
                gp_fname = os.path.join(annual_save_dir,t.lower(),gp+'_'+expt+'_'+t+'_'+yr+'_'+reg_name+'.png')
                m.drawcoastlines()
                m.contourf(x,y,flux[expt][gp][t][iyr].mean(0),np.linspace(-rg,rg,11),extend='both',cmap=cm.RdYlBu_r)
                m.colorbar(label=r'gC m$^{-2}$ y$^{-1}$')
                plt.title(gp+': '+expt+' '+t+' '+yr+' Annual Flux')
                plt.savefig(gp_fname,bbox_inches='tight')
                plt.close()

def plot_annual_flux_anomalies(gp="EnsMean",lat=[-90.,90.],lon=[-180.,180.],reg_name='globe'):
    annual_save_dir = os.path.join(plot_save_dir,'annual',gp)
    os.makedirs(annual_save_dir+'/land',exist_ok=True)
    os.makedirs(annual_save_dir+'/ocean',exist_ok=True)
    years = ['2015','2016','2017','2018']
    year_inds = [range(12*i,12*(i+1))  for i in range(4)]

    m = Basemap(projection='cyl',llcrnrlat=lat[0],llcrnrlon=lon[0],urcrnrlat=lat[1],urcrnrlon=lon[1])
    lon = np.arange(-179.5,180,1)
    lat = np.arange(-89.5,90,1)
    x,y = np.meshgrid(lon,lat)
    x,y = m(x,y)
    for t,rg in zip(['Land','Ocean'],[annual_land_range,annual_ocean_range]):
        im_cmd = 'convert -append'
        for iyr,yr in zip(year_inds,years):
            im_cmd_yr = 'convert +append'
            for expt in expts:
                if flux[expt][gp]['present'] == False: continue
                print(t+': '+gp+' '+expt+' for '+yr)
                gp_fname = os.path.join(annual_save_dir,t.lower(),gp+'_'+expt+'_'+t+'_'+yr+'_'+reg_name+'_anom.png')
                m.drawcoastlines()
                m.contourf(x,y,flux[expt][gp][t][iyr].mean(0)-flux[expt][gp][t+'_clim'].mean(0),np.linspace(-rg,rg,11),extend='both',cmap=cm.RdYlBu_r)
                m.colorbar(label=r'gC m$^{-2}$ y$^{-1}$')
                plt.title(gp+': '+expt+' '+t+' '+yr+' Annual Flux Anomaly')
                plt.savefig(gp_fname,bbox_inches='tight')
                plt.close()

def batch_season_plot():
    for gp in groups:
        plot_seasonal_fluxes(gp=gp,reg_name="global",lat=[-90,90],lon=[-180,180])
        plot_seasonal_fluxes(gp=gp,reg_name="sam",lat=[-58,22],lon=[-96,-6])
        plot_seasonal_fluxes(gp=gp,reg_name="afr",lat=[-46,46],lon=[-30,60])
        plot_seasonal_fluxes(gp=gp,reg_name="nam",lat=[2,82],lon=[-168,-54])

def batch_annual_plot():
    for gp in groups:
        plot_annual_flux_anomalies(gp=gp,reg_name="globe",lat=[-90,90],lon=[-180,180])
        #plot_annual_flux_anomalies(gp=gp,reg_name="sam",lat=[-58,22],lon=[-96,-6])
        #plot_annual_flux_anomalies(gp=gp,reg_name="afr",lat=[-46,46],lon=[-30,60])
        #plot_annual_flux_anomalies(gp=gp,reg_name="nam",lat=[2,82],lon=[-168,-54])
        plot_annual_fluxes(gp=gp,reg_name="globe",lat=[-90,90],lon=[-180,180])
        #plot_annual_fluxes(gp=gp,reg_name="sam",lat=[-58,22],lon=[-96,-6])
        #plot_annual_fluxes(gp=gp,reg_name="afr",lat=[-46,46],lon=[-30,60])
        #plot_annual_fluxes(gp=gp,reg_name="nam",lat=[2,82],lon=[-168,-54])

    concat_plots(plot_type='annual',anom=True,reg_name='globe')
    #concat_plots(plot_type='annual',anom=True,reg_name='nam')
    #concat_plots(plot_type='annual',anom=True,reg_name='sam')
    #concat_plots(plot_type='annual',anom=True,reg_name='afr')
    concat_plots(plot_type='annual',anom=False,reg_name='globe')
    #concat_plots(plot_type='annual',anom=False,reg_name='nam')
    #concat_plots(plot_type='annual',anom=False,reg_name='sam')
    #concat_plots(plot_type='annual',anom=False,reg_name='afr')

def concat_months(plot_type='experiment',reg_name='globe'):
    monthly_save_dir = os.path.join(plot_save_dir,'monthly')
    month_names = []
    months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    for yr in [' 2015',' 2016']:
        month_names.extend([mn+yr for mn in months])
    if plot_type == 'experiment':
        for expt in expts:
            for t,rg in zip(['Land','Ocean'],[annual_land_range,annual_ocean_range]):
                expt_panel = ['convert','-append']
                save_dir = os.path.join(monthly_save_dir,t.lower())
                for gp in groups:
                    gp_panel = ['convert','+append']
                    for im,month in zip(range(12),month_names[:12]):
                        gp_fname = os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+month+'_'+reg_name+'.png')
                        gp_panel.append(gp_fname)
                    gp_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+reg_name+'_by_month_2015.png'))
                    sbp.check_call(gp_panel)
                    expt_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+reg_name+'_by_month_2015.png'))
                    gp_panel = ['convert','+append']
                    for im,month in zip(range(12,24,1),month_names[12:24]):
                        gp_fname = os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+month+'_'+reg_name+'.png')
                        gp_panel.append(gp_fname)
                    gp_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+reg_name+'_by_month_2016.png'))
                    sbp.check_call(gp_panel)
                    expt_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+reg_name+'_by_month_2016.png'))

                    gp_panel = ['convert','+append']
                    for im,month in zip(range(12),months):
                        gp_fname = os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+month+'_'+reg_name+'_2015-2016_diff.png')
                        gp_panel.append(gp_fname)
                    gp_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+reg_name+'_2015-2016_diff.png'))
                    sbp.check_call(gp_panel)

                expt_panel.append(os.path.join(monthly_save_dir,expt+'_'+t+'_'+reg_name+'_by_month.png'))
                sbp.check_call(expt_panel)
    elif plot_type == 'year':
        for t,rg in zip(['Land','Ocean'],[annual_land_range,annual_ocean_range]):
            save_dir = os.path.join(monthly_save_dir,t.lower())
            for gp in groups:
                gp_panel = ['convert','-append']
                for expt in expts:
                    gp_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+reg_name+'_by_month_2015.png'))
                gp_panel.append(os.path.join(save_dir,gp+'_'+t+'_'+reg_name+'_by_month_2015.png'))
                sbp.check_call(gp_panel)
                gp_panel = ['convert','-append']
                for expt in expts:
                    gp_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+reg_name+'_by_month_2016.png'))
                gp_panel.append(os.path.join(save_dir,gp+'_'+t+'_'+reg_name+'_by_month_2016.png'))
                sbp.check_call(gp_panel)
    elif plot_type == 'year_diff':
        for t,rg in zip(['Land','Ocean'],[annual_land_range,annual_ocean_range]):
            save_dir = os.path.join(monthly_save_dir,t.lower())
            for gp in groups:
                gp_panel = ['convert','-append']
                for expt in expts:
                    gp_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+reg_name+'_2015-2016_diff.png'))
                gp_panel.append(os.path.join(save_dir,gp+'_'+t+'_'+reg_name+'_2015-2016_diff.png'))
                sbp.check_call(gp_panel)

def concat_plots(plot_type='annual',anom=False,reg_name='globe'):

    folder = plot_save_dir+plot_type
    sfx = '.png'
    if anom: sfx = '_anom.png'
    if plot_type == 'annual':
        for expt in expts:
            for t,rg in zip(['Land','Ocean'],[annual_land_range,annual_ocean_range]):
                expt_panel = ['convert','-append']
                for gp in groups:
                    save_dir = os.path.join(folder,gp,t.lower())
                    gp_panel = ['convert','+append']
                    for yr in range(2015,2019):
                        gp_fname = os.path.join(save_dir,gp+'_'+expt+'_'+t+'_'+str(yr)+'_'+reg_name+sfx)
                        if not os.path.exists(gp_fname): continue
                        gp_panel.append(gp_fname)
                    if len(gp_panel) == 2: continue
                    gp_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+reg_name+sfx))
                    sbp.check_call(gp_panel)
                    if not os.path.exists(os.path.join(save_dir,gp+'_'+expt+'_'+reg_name+sfx)): continue
                    expt_panel.append(os.path.join(save_dir,gp+'_'+expt+'_'+reg_name+sfx))
                if len(expt_panel) == 2: continue
                expt_panel.append(os.path.join(folder,expt+'_'+t+'_'+reg_name+sfx))
                sbp.check_call(expt_panel)

flux = read_data()
for r in sys.argv[1:]:
    eval(r+'()')
