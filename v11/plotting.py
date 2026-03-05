# Version 2.0
# 30-03-2020: Updated to use a simplified and extended region mask - SC

import datetime as dt
import glob
import os
import pdb
import sys

import cartopy.crs as ccrs

#from mpl_toolkits.basemap import Basemap
import matplotlib.colors as clrs
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.optimize as opt
from dateutil.rrule import MONTHLY, rrule
from IPython import get_ipython
from netCDF4 import Dataset

# debug = False
# interactive = get_ipython()
# if interactive:
#     mask_name = 't3_igbp_trop'
#     mask_file = mask_name+'_regions.nc4'
#     region_names = Dataset(mask_file,'r').REGION_NAMES.split(',')
#     region_plot_inds = range(len(region_names))
# else:
#     if len(sys.argv) < 4:
#         sys.exit('Usage: python plot_region_fluxes.py mask_file region_inds plot_function_to_call')
#     mask_file = sys.argv[1]
#     region_plot_inds = eval(sys.argv[2])
#     mask_name = mask_file.split('/')[-1].split('_regions.nc4')[0]
#     region_names = Dataset(mask_file,'r').REGION_NAMES.split(',')

# flux_save_dir = './%s_region_fluxes/'%mask_name
# plot_save_dir = './region_flux_plots/%s/'%mask_name
# gridded_flux_dir = './OCO2_v11MIP_gridded_fluxes_all_20251113/'

# os.makedirs(f'{plot_save_dir}/individual_models',exist_ok=True)

# covs = {}
# covs['sif'] = Dataset('/Users/sean/dropbox/el_nino_response/sif/SIF005/'+mask_name+'_2015-2018_monthly_region_sif.nc4')['sif'][:]
# covs['t'] = Dataset('/Users/sean/dropbox/el_nino_response/MERRA2_VPD/'+mask_name+'_2015-2018_monthly_region_merra.nc4')['t'][:]
# covs['precip'] = Dataset('/Users/sean/dropbox/el_nino_response/gpcp_precip/'+mask_name+'_2015-2018_monthly_region_precip.nc4')['precip'][:]
# covs['vpd'] = Dataset('/Users/sean/dropbox/el_nino_response/MERRA2_VPD/'+mask_name+'_2015-2018_monthly_region_merra.nc4','r')['vpd'][:]*10 #hPa
# resp = Dataset('/Users/sean/dropbox/el_nino_response/SMAP Datasets/'+mask_name+'_2015-2018_monthly_region_smap.nc4','r')['resp'][:]
# gpp = Dataset('/Users/sean/dropbox/el_nino_response/SMAP Datasets/'+mask_name+'_2015-2018_monthly_region_smap.nc4','r')['resp'][:]
# covs['vod'] = Dataset('/Users/sean/dropbox/el_nino_response/soil_moisture/'+mask_name+'_2015-2018_monthly_region_smos.nc4')['vod'][:]
# covs['sm'] =  Dataset('/Users/sean/dropbox/el_nino_response/soil_moisture/'+mask_name+'_2015-2018_monthly_region_smos.nc4')['sm'][:]
# covs['fire'] = Dataset('/Users/sean/dropbox/el_nino_response/CO_emissions/'+mask_name+'_2015-2018_monthly_region_co.nc4')['gfed'][:]

# acovs = {}
# acovs['precip'] = Dataset('/Users/sean/dropbox/el_nino_response/gpcp_precip/'+mask_name+'_2015-2018_monthly_region_precip.nc4')['precip_anom'][:]
# acovs['sif'] = Dataset('/Users/sean/dropbox/el_nino_response/sif/SIF005/'+mask_name+'_2015-2018_monthly_region_sif.nc4')['sif_anom'][:]
# acovs['t'] = Dataset('/Users/sean/dropbox/el_nino_response/MERRA2_VPD/'+mask_name+'_2015-2018_monthly_region_merra.nc4')['t_anom'][:]
# gpp = Dataset('/Users/sean/dropbox/el_nino_response/VPM_2015_2018_OD/'+mask_name+'_2015-2018_monthly_region_gpp.nc4','r')['gpp'][:]
# acovs['vpd'] = Dataset('/Users/sean/dropbox/el_nino_response/MERRA2_VPD/'+mask_name+'_2015-2018_monthly_region_merra.nc4','r')['vpd_anom'][:]*10 #hPa
# acovs['vod'] = Dataset('/Users/sean/dropbox/el_nino_response/soil_moisture/'+mask_name+'_2015-2018_monthly_region_smos.nc4')['vod'][:]
# acovs['sm'] =  Dataset('/Users/sean/dropbox/el_nino_response/soil_moisture/'+mask_name+'_2015-2018_monthly_region_smos.nc4')['sm'][:]
# acovs['fire'] = Dataset('/Users/sean/dropbox/el_nino_response/CO_emissions/'+mask_name+'_2015-2018_monthly_region_co.nc4')['gfed_anom'][:]


months = ['','','3/15','','','','','','9/15','','','',
          '','','3/16','','','','','','9/16','','','',
          '','','3/17','','','','','','9/17','','','',
          '','','3/18','','','','','','9/18','','','',
          '','','3/19','','','','','','9/19','','','',
          '','','3/20','','','','','','9/20','','','',
          '','','3/21','','','','','','9/21','','','',
          '','','3/22','','','','','','9/22','','','',
          '','','3/23','','','','','','9/23','','','']

#if debug:
#    transcom_regions = False
#    global_regions = False
#    lat_band_land = False
#    lat_band_ocean = False
#    lat_band = False


#groups = sorted(list(set([s.split('/')[-1].split('_region_fluxes_')[0] for s in glob.glob(f'{flux_save_dir}/*.nc4')])))
#print(flux_save_dir)
#ob_sets = ['Prior','LNLGIS','LNLG']
styles = {}
styles['CMS-Flux']=['deepskyblue','blue','-',2]
styles['CMS-MFlux']=['tab:blue','blue','-',2]
styles['CT']=['orange','red','-',2]
styles['PCTM']=['mediumblue','blue','-',1]
styles['CAMS']=['gold','red','-',2]
styles['GCAS']=['darkred','red','-',2]
styles['GONGGA']=['pink','pink','-',2]
styles['TM5-4DVAR']=['orangered','red','-',1]
styles['JHU']=['lightblue','blue','-',2]
styles['NISMON-CO2']=['purple','blue','-',2]
styles['Ames'] = ['c','blue','-',2] 
styles['NTFVAR'] = ['g','blue','-',2]
styles['EnsMean'] = ['black','black','-',5]
styles['WOMBAT-GC'] = ['cornflowerblue','blue','-',2]
styles['CTE-FMI'] = ['dodgerblue','blue','-',2]
styles['CT-MP'] = ['tab:orange','red','-',2]

#Styles by Ob Type
styles['Prior'] = ['lightgrey','-',2]
styles['IS'] = ['tab:orange','-',2]
styles['LNLG'] = ['tab:blue','-',2]
styles['LNLGIS'] = ['tab:purple','-',2]
styles['LNLGOGIS'] = ['blue','-',2]

bounds = {}
bounds['Global Land'] = [-3.3,1.05]
bounds['Global Ocean'] = bounds['Global Land']
bounds['NH Ext'] = [-4,2]
bounds['NH Ext Land'] = bounds['Global Land']
bounds['NH Ext Ocean'] = bounds['Global Land']
bounds['Tropics'] = [-1.05,5.05]
bounds['Tropical Land'] = bounds['Tropics']
bounds['Tropical Ocean'] = bounds['Tropics']
bounds['SH Ext'] = [-6.05,-0.05]
bounds['SH Ext Land'] = bounds['SH Ext']
bounds['SH Ext Ocean'] = bounds['SH Ext']

x,y = np.meshgrid(np.arange(-179.5,180,1),np.arange(-89.5,90,1))

def make_patch_spines_invisible(ax):
    ax.set_frame_on(True)
    ax.patch.set_visible(False)
    for sp in ax.spines.values():
        sp.set_visible(False)

def detrend(x,y):
    b = np.polyfit(x,y,3)
    y_det = y-np.polynomial()
    return y_det

def thoning(x,*params):
    '''Thoning function for detrending and deseasonalizing time series - assumes degree 3 and x in months'''
    fout = 0.
    pn = params[:4]
    for ip,p in enumerate(pn):
        fout += p*x**ip
    cn = params[4:]
    nh = len(cn)//2
    for i in range(nh):
        fout += cn[i]*np.sin(2*np.pi*(i+1)*x + cn[i+nh])
    return fout


def plot_mask_regions(mask_file=str,plot_save_dir=str):
    os.makedirs(f'{plot_save_dir}/region_masks',exist_ok=True)
    msk = Dataset(mask_file,'r')['T3_REGION'][:]
    region_names = Dataset(mask_file,'r').REGION_NAMES.split(',')
    lw = Dataset(mask_file,'r')['land_water'][:]
    lmask = Dataset('../masks/lsmask.nc4')['LSMASK'][:]
    for ireg in range(msk.shape[0]):
        msk[ireg] = msk[ireg]*(lw[ireg,0]*(lmask>0) + lw[ireg,1]*(lmask == 0))
        msk[ireg] = np.ma.masked_where(msk[ireg] < 1,msk[ireg])
        fig = plt.figure(figsize=(10,5))
        ax = plt.subplot(1,1,1,projection=ccrs.PlateCarree())
        ax.coastlines()
        im = ax.pcolormesh(x,y,msk[ireg],transform=ccrs.PlateCarree(),cmap='tab20')
        plt.title(region_names[ireg])
        #plt.colorbar(im,ax=ax,orientation='vertical',label='Region Mask')
        plt.savefig(f'{plot_save_dir}/region_masks/{region_names[ireg].replace(" ","_")}_mask.png',bbox_inches='tight')
        plt.close()

def read_fluxes(ob_sets=list,groups=list,flux_save_dir=str,mask_path=str): 
    conv_fac = 1.
    sdate = dt.datetime(2015,1,1)
    edate = dt.datetime(2024,1,1)
    fluxes={}
    mask_file = Dataset(f'{mask_path}','r')
    region_names = mask_file.REGION_NAMES.split(',')
    for iob,ob in enumerate(ob_sets):
        fluxes[ob] = {}
        for igp,gp in enumerate(groups):
            fluxes[ob][gp] = {}
            #print(gp+': '+ob)
            fname = flux_save_dir+gp+'_region_fluxes_'+ob+'.nc4'
            if os.path.exists(fname):
                print(f'{fname.split("/")[-1]} Found!')
                fid = Dataset(fname)
                start = 0#len(months)-1
                fx = fid['flux'][:]*conv_fac
                end = fx.shape[0]
            else:
                print(f'{fname.split("/")[-1]} Not Found')
                fx = np.nan*np.ones((1,len(region_names)))
                start = 0
            fluxes[ob][gp]['start_month'] = start
            fluxes[ob][gp]['flux'] = fx[:]
            fx_f = fx.copy()

            for i in range(12):
                fx_f[i::12] = fx[i::12]-fx[i::12].mean(0)
            fluxes[ob][gp]['anom'] = fx_f[:]
    flux_df = {}
    anom_df = {}
    th = {}
    for iob,ob in enumerate(ob_sets):
        flux_df[ob] = {}
        anom_df[ob] = {}
        th[ob] = {}
        for ireg,reg in enumerate(region_names):
            flux_df[ob][reg] = pd.DataFrame({})
            th[ob][reg] = {}
            anom_df[ob][reg] = pd.DataFrame({})    
            for igp,gp in enumerate(groups):
                flux_df[ob][reg][gp] = np.zeros(12*((edate.year - sdate.year)))+np.nan
                flux_df[ob][reg].iloc[:fluxes[ob][gp]['flux'].shape[0],flux_df[ob][reg].columns.get_loc(gp)] = fluxes[ob][gp]['flux'][:,ireg]

                anom_df[ob][reg][gp] = np.zeros(12*((edate.year - sdate.year)))+np.nan
                anom_df[ob][reg].iloc[:fluxes[ob][gp]['flux'].shape[0],flux_df[ob][reg].columns.get_loc(gp)] = fluxes[ob][gp]['anom'][:,ireg]
            flux_df[ob][reg].index = pd.date_range(start=sdate,end=edate-dt.timedelta(days=1),freq='MS')
            anom_df[ob][reg].index = pd.date_range(start=sdate,end=edate-dt.timedelta(days=1),freq='MS')
            
    return flux_df,anom_df

def plot_annual_cycle(region=str,groups=list,fluxes=dict,ob_sets=list,plot_save_dir=str,tp='flux_det'):

        os.makedirs(plot_save_dir,exist_ok=True)

        for iob,ob in enumerate(ob_sets):
            fig,ax = plt.subplots(figsize=(10,5))
            fl_det_mean = np.zeros(12)
            for gp in groups:
                if gp in fluxes[ob][region]:
                    pst = np.polyfit(np.arange(12*9),fluxes[ob][region][gp].values,3)  
                    y_tr = np.polyval(pst,np.arange(12*9))  
                    fl_det = fluxes[ob][region][gp]
                    fl_det.groupby(fl_det.index.month).mean().plot(ax=ax,label=gp,color=styles[gp][0],linestyle=styles[gp][2],linewidth=styles[gp][3])
                    fl_det_mean += fl_det.groupby(fl_det.index.month).mean().values
                else:
                    print(f'Group {gp} not in {ob} for region {region}')
            ax.plot(np.arange(1,13),fl_det_mean/len(groups),color=styles[ob][0],lw=4,label='Ensemble Mean')
            ax.legend(loc='upper right')
            ax.plot(np.arange(1,13),np.zeros(12),color='k',linestyle='--',linewidth=2)

            ax.set_title(f'{region} Annual Cycle: {ob}',fontsize=18)
            ax.set_ylabel(f'{region} Annual Cycle')
            ax.set_xticks(range(1,13))
            ax.set_xticklabels([str(s) for s in fluxes[ob][region].index.strftime('%b').unique()])
            ax.set_xlabel('Month')
            ax.grid(axis='both')
            plt.savefig(plot_save_dir+region.replace(' ','_')+'_'+tp+'_'+ob+'annual_cycle.png',bbox_inches='tight')
            plt.close()


def plot_monthly_by_model(region_names=[],region_plot_inds=[],fluxes={},ob_sets=[],groups=[],plot_save_dir='',tp='flux'): 
    for ir in region_plot_inds:
        reg = region_names[ir]
        fig = plt.figure(figsize=(10,6*len(ob_sets)))
        fig.suptitle(reg,fontsize=22)
        gs = plt.GridSpec(len(ob_sets),1)
        reg_min = 99999
        reg_max = -99999
        for iob,ob in enumerate(ob_sets):
            for igp,gp in enumerate(groups):
                reg_min = np.nanmin((np.nanmin(fluxes[ob][gp][tp][:,ir]),reg_min))
                reg_max = np.nanmax((np.nanmax(fluxes[ob][gp][tp][:,ir]),reg_max))
        for iob,ob in enumerate(ob_sets):
            ax = plt.subplot(gs[iob,0])#plt.subplot(gs[iob//2,iob%2])
            lb = []
            for igp,gp in enumerate(groups):
                ax.plot(fluxes[ob][gp][tp][:,ir],color=styles[gp][0])
                if fluxes[ob][gp][tp].shape[0] > 1: lb.append(gp)
            ax.set_ylim([reg_min,reg_max])
            [x0,x1] = ax.get_xlim()
            [y0,y1] = ax.get_ylim()
            ax.set_aspect(0.5*(x1-x0)/(y1-y0))
            plt.xticks(np.arange(len(months)),months,fontsize=12)
            ax.set_ylabel('Fluxes (PgC per y)',fontsize=16)
            labels = ax.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
            plt.grid(axis='y')
            ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
            if iob == 0: ax.legend(lb,loc='lower left',ncol=3)
        fig.tight_layout(rect=[0, 0.08, 1, 0.96])
        os.makedirs(plot_save_dir+'/by_model/monthly/',exist_ok=True)
        plt.savefig(plot_save_dir+'/by_model/monthly/'+reg+' monthly_all_obs.png',bbox_inches='tight')
        plt.close()

def plot_panel_across_models(region_names=[],region_plot_inds=[],fluxes={},ob_sets=[],groups=[],plot_save_dir='',tp='flux'): 

    for ir in region_plot_inds:
        reg = region_names[ir]
        m_reg_min = 99999
        m_reg_max = -99999
        a_reg_min = 99999
        a_reg_max = -99999
        n_years = 0
        for iob,ob in enumerate(ob_sets):
            if ob == 'Prior': continue
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][reg][gp][:]
                fx_a = np.zeros(fx.shape[0]//12)
                for iyr in range(fx_a.shape[0]):
                    fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
                #print(gp+ob+': %10.2f'%m_reg_max)
                m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
                m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
                a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
                a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
                n_years = max((n_years,fx.shape[0]//12))

        for iob,ob in enumerate(ob_sets):
            fig = plt.figure(figsize=(10,12))
            #fig.suptitle(reg,fontsize=22)
            gs = plt.GridSpec(2,1,wspace=0.05,hspace=0.05)
            ax = plt.subplot(gs[1,0])
            ax2 = plt.subplot(gs[0,0])
            lb = []
            for igp,gp in enumerate(groups):
                ax.plot(fluxes[ob][reg][gp][:],color=styles[gp][0])
                if fluxes[ob][reg][gp].shape[0] > 1: lb.append(gp)
            ax.set_ylim([m_reg_min,m_reg_max])
            [x0,x1] = ax.get_xlim()
            [y0,y1] = ax.get_ylim()
            #ax.set_aspect(0.5*(x1-x0)/(y1-y0))
            #ax.set_xticks(range(len(months)))
            #ax.set_xticklabels(months,fontsize=12,rotation=45)
            ax.set_ylabel(f'Monthly {tp.capitalize()} (PgC y$^{-1}$)',fontsize=24)
            labels = ax.get_yticklabels()
            for l in labels:
                l.set_fontsize(24)
            labels = ax.get_xticklabels()
            for l in labels:
                l.set_fontsize(18)
            plt.grid(axis='y')
            #ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
            ax.legend(lb,bbox_to_anchor=(1., 1.5), loc='upper left', borderaxespad=0.,ncol=1,fontsize=18)#loc='lower left',ncol=3)
            ax.plot(np.arange(x0,x1+1),np.zeros(len(np.arange(x0,x1+1))),'--k',lw=3)
            ax.grid(axis='y')
            ax.set_xlim([fluxes[ob][reg].index[0],fluxes[ob][reg].index[-1]])
            for igp,gp in enumerate(groups):
                if fluxes[ob][reg][gp].shape[0] == 1: continue
                fx = fluxes[ob][reg][gp][:]
                for iyr in range(fx.shape[0]//12):
                    ax2.bar(iyr*len(groups)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][0],zorder=2)
            for iyr in range(0,n_years,2):
                ax2.axvspan(iyr*len(groups),(iyr+1)*len(groups),alpha=0.1,color='grey')
            for isn in range(0,n_years*4,2):
                ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

            ax2.set_ylim([a_reg_min,a_reg_max])
            [x0,x1] = ax2.get_xlim()
            [y0,y1] = ax2.get_ylim()
            ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax2.set_ylabel(f'Annual {tp.capitalize()} (PgC y$^{-1}$)',fontsize=24)
            ax2.grid(axis='y',zorder=3)
            ax2.set_title(reg,fontsize=22)
            ax2.set_xticks(range(len(groups)//2,n_years*len(groups),len(groups)))#np.arange(len(groups)//2,4*len(groups),len(groups)))
            ax2.set_xticklabels([str(yr) for yr in range(2015,2015+n_years,1)],fontsize=18)#['2015','2016','2017','2018'],fontsize=16)
            ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})


            labels = ax2.get_yticklabels()
            for l in labels:
                l.set_fontsize(24)

            #fig.tight_layout(rect=[0, 0.08, 1, 0.96])
            os.makedirs(plot_save_dir,exist_ok=True)
            plt.savefig(plot_save_dir+reg.replace(' ','_')+'_'+ob+'_'+tp+'_panel.pdf',bbox_inches='tight')
            plt.close()

def plot_annual_nbe_agc(region=str,title=str,cov_df=pd.DataFrame,plot_save_dir=str,ftp='flux',ctp=''):

    fire_1 = cov_df[f'micasa_fire{ctp}']+cov_df[f'micasa_fuel{ctp}']
    fire_2 = cov_df[f'gfed4_fire{ctp}']
    nee_1 = cov_df[f'micasa_nee{ctp}']
    mip_mean = cov_df[f'MIP_mean_{ftp}']
    mip_std = cov_df[f'MIP_std_{ftp}']
    nee_2 = -cov_df[f'sib_gpp{ctp}']+cov_df[f'sib_rtot{ctp}']
    dagc = cov_df['lvod_dagc']

    #plt.plot(cov_df['micasa_rh']-cov_df['micasa_npp'])
    fig,axs = plt.subplots(2,1,figsize=(10,10))

    ax = axs[0]
    #ax.fill_between(cov_df.index,np.zeros(len(cov_df.index)),fire_1,color='tab:red',alpha=0.3)
    g1 = ax.plot(cov_df.index,fire_1,color='tab:red',lw=3,alpha=0.7,label='MiCASA Fire Emissions')

    #ax.fill_between(cov_df.index,0,fire_2,color='red',alpha=0.3)
    g2 = ax.plot(cov_df.index,fire_2,color='red',lw=3,alpha=0.7,label='GFED4 Fire Emissions')

    #ax.fill_between(cov_df.index,0,nee_1,color='blue',alpha=0.3)
    g3 = ax.plot(cov_df.index,nee_1,color='tab:blue',linewidth=3,alpha=0.7,label='MiCASA NEE')
    g4 = ax.plot(cov_df.index,nee_1+fire_1,color='xkcd:dark brown',linewidth=4,alpha=0.7,label='MCNEE+MCFire',ls=':')
    g5 = ax.plot(cov_df.index,nee_1+fire_2,color='tab:brown',linewidth=4,alpha=0.7,label='MCNEE+GFEDFire',ls=':')

    g6 = ax.plot(cov_df.index,dagc,color='darkgreen',linewidth=4,linestyle='--')
#    g6 = ax.bar(cov_df.index+dt.timedelta(days=182.5),cov_df['lvod_dagc'],facecolor='darkgreen',alpha=0.3,zorder=5,width=180)
 
    ax.fill_between(cov_df.index,mip_mean-mip_std,mip_mean+mip_std,color='tab:purple',alpha=0.2,label='MIP Ensemble')
    g7 = ax.plot(cov_df.index,mip_mean,color='tab:purple',linewidth=4,label='MIP Mean',ls='--')
    #ax.legend(handles=[g1[0],g2[0],g3[0],g4[0],g5[0],g6[0],g7[0]],loc='center left',bbox_to_anchor=(1.,0.5),fontsize=16)

    ax.plot(cov_df.index,np.zeros(len(cov_df.index)),'--k',lw=3,alpha=0.3)
    ax.set_ylabel('PgC per year',fontsize=16)
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(16)
    labels = ax.get_xticklabels()
    for l in labels:
        l.set_fontsize(16)  
    ax.set_xlim([cov_df.index[0],cov_df.index[-1]])
    #axt=ax.twinx()

    ax2 = axs[1]
    g1, = ax2.plot(cov_df['t2_anom'],'r',lw=3,label='MERRA2 Temp Anomaly')
    [y0,y1] = ax2.get_ylim()
    ax2.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    ax2.set_ylabel(r'Temperature Anomaly ($^\circ$C)',fontsize=18,color='r')
    ax2.grid(axis='y',zorder=3)
    ax2.set_title('Temp/VPD/Precip Anomalies',fontsize=18)
    labels = ax2.get_xticklabels()
    for l in labels:
        l.set_fontsize(16)  
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
        l.set_color('r')
    ax2.plot(cov_df.index,np.zeros(len(cov_df.index)),'--k')

    pr = cov_df['precip_anom'].sum()*24*365
    ax2_right1 = ax2.twinx()
    g2, = ax2_right1.plot(cov_df.index,cov_df['precip_anom']*24*365,'b',lw=3,label='IMERG Precip Anomaly')
    [y0,y1] = ax2_right1.get_ylim()
    ax2_right1.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    ax2_right1.set_ylabel(r'Precip Anomaly (mm)',fontsize=18,color='b')
    labels = ax2_right1.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
        l.set_color('b')

    ax2_right2 = ax2.twinx()
    ax2_right2.spines["right"].set_position(("axes",1.2))
    ax2_right2.spines["right"].set_visible(True)
    g3, = ax2_right2.plot(cov_df['vpd_anom'],'m',lw=3,label='MERRA-2 VPD Anomaly')
    [y0,y1] = ax2_right2.get_ylim()
    ax2_right2.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    ax2_right2.set_ylabel('VPD Anomaly (hPa)',fontsize=18,color='m')
    labels = ax2_right2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
        l.set_color('m')
    ax2.set_xlim([cov_df.index[0],cov_df.index[-1]])

    ax2.legend(handles=[g1,g2,g3],fontsize=14,ncol=2)
    ax.set_title(f'{title}',fontsize=22)
    os.makedirs(plot_save_dir,exist_ok=True)
    fig.savefig(plot_save_dir+f'/annual_nbe_agc_{region.replace(" ","_")}_{ftp}.pdf',bbox_inches='tight')
    return

def plot_annual_nee_fire_agc(region=str,title=str,cov_df=pd.DataFrame,plot_save_dir=str,ftp='flux',ctp=''):

    fire_1 = cov_df[f'micasa_fire{ctp}']+cov_df[f'micasa_fuel{ctp}']
    fire_2 = cov_df[f'gfed4_fire{ctp}']
    nee_1 = cov_df[f'micasa_nee{ctp}']
    mip_mean = cov_df[f'MIP_mean_{ftp}']
    mip_std = cov_df[f'MIP_std_{ftp}']
    #nee_2 = -cov_df['sib_gpp']+cov_df['sib_rtot']

    #plt.plot(cov_df['micasa_rh']-cov_df['micasa_npp'])
    fig,axs = plt.subplots(2,1,figsize=(10,10))

    ax = axs[0]
    #ax.fill_between(cov_df.index,np.zeros(len(cov_df.index)),fire_1,color='tab:red',alpha=0.3)
    g1 = ax.plot(cov_df.index,fire_1,color='tab:red',lw=3,alpha=0.7,label='MiCASA Fire Emissions')

    #ax.fill_between(cov_df.index,0,fire_2,color='red',alpha=0.3)
    g2 = ax.plot(cov_df.index,fire_2,color='red',lw=3,alpha=0.7,label='GFED4 Fire Emissions')

    #ax.fill_between(cov_df.index,0,nee_1,color='blue',alpha=0.3)
    g3 = ax.plot(cov_df.index,nee_1,color='tab:blue',linewidth=3,alpha=0.7,label='MiCASA NEE')
    #g4 = ax.plot(cov_df.index,nee_1+fire_1,color='xkcd:dark brown',linewidth=4,alpha=0.7,label='MCNEE+MCFire',ls=':')
    #g5 = ax.plot(cov_df.index,nee_1+fire_2,color='tab:brown',linewidth=4,alpha=0.7,label='MCNEE+GFEDFire',ls=':')

    g6 = ax.plot(cov_df.index,cov_df['lvod_dagc'],color='darkgreen',linewidth=4,linestyle='--',label=r'$\Delta$ Biomass')
#    g6 = ax.bar(cov_df.index+dt.timedelta(days=182.5),cov_df['lvod_dagc'],facecolor='darkgreen',alpha=0.3,zorder=5,width=180)
 
    ax.fill_between(cov_df.index,-fire_1+mip_mean-mip_std,-fire_1+mip_mean+mip_std,color='tab:purple',alpha=0.2,label='MIP Ensemble')
    g7 = ax.plot(cov_df.index,-fire_1+mip_mean,color='tab:purple',linewidth=4,label='MIP-MiCASA Fire',ls='--')
    ax.legend(handles=[g1[0],g2[0],g3[0],g6[0],g7[0]],loc='center left',bbox_to_anchor=(1.,0.5),fontsize=16)

    ax.plot(cov_df.index,np.zeros(len(cov_df.index)),'--k',lw=3,alpha=0.3)
    ax.set_ylabel('PgC per year',fontsize=16)
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(16)
    labels = ax.get_xticklabels()
    for l in labels:
        l.set_fontsize(16)  
    ax.set_xlim([cov_df.index[0],cov_df.index[-1]])
    #axt=ax.twinx()

    ax2 = axs[1]
    g1, = ax2.plot(cov_df['t2_anom'],'r',lw=3,label='MERRA2 Temp Anomaly')
    [y0,y1] = ax2.get_ylim()
    ax2.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    ax2.set_ylabel(r'Temperature Anomaly ($^\circ$C)',fontsize=18,color='r')
    ax2.grid(axis='y',zorder=3)
    ax2.set_title('Temp/VPD/Precip Anomalies',fontsize=18)
    labels = ax2.get_xticklabels()
    for l in labels:
        l.set_fontsize(16)  
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
        l.set_color('r')
    ax2.plot(cov_df.index,np.zeros(len(cov_df.index)),'--k')

    pr = cov_df['precip_anom'].sum()*24*365
    ax2_right1 = ax2.twinx()
    g2, = ax2_right1.plot(cov_df.index,cov_df['precip_anom']*24*365,'b',lw=3,label='IMERG Precip Anomaly')
    [y0,y1] = ax2_right1.get_ylim()
    ax2_right1.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    ax2_right1.set_ylabel(r'Precip Anomaly (mm)',fontsize=18,color='b')
    labels = ax2_right1.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
        l.set_color('b')

    ax2_right2 = ax2.twinx()
    ax2_right2.spines["right"].set_position(("axes",1.2))
    ax2_right2.spines["right"].set_visible(True)
    g3, = ax2_right2.plot(cov_df['vpd_anom'],'m',lw=3,label='MERRA-2 VPD Anomaly')
    [y0,y1] = ax2_right2.get_ylim()
    ax2_right2.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    ax2_right2.set_ylabel('VPD Anomaly (hPa)',fontsize=18,color='m')
    labels = ax2_right2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
        l.set_color('m')
    ax2.set_xlim([cov_df.index[0],cov_df.index[-1]])

    ax2.legend(handles=[g1,g2,g3],fontsize=14,ncol=2)
    ax.set_title(f'{title}',fontsize=22)
    os.makedirs(plot_save_dir,exist_ok=True)
    fig.savefig(plot_save_dir+f'/annual_nee_fire_agc_{region.replace(" ","_")}_{ftp}.pdf',bbox_inches='tight')
    return

def plot_annual_ensemble_bars(region=str,fluxes=dict,ob_sets=list,plot_save_dir=str,tp='flux',plot_enso=None,yl=None):

    os.makedirs(plot_save_dir,exist_ok=True)
    fig,ax = plt.subplots(figsize=(10,5))

    ax.plot(np.arange(-1,10*len(ob_sets)+1),np.zeros(10*len(ob_sets)+2),'--k',lw=2)

    colors = {'Prior':'tab:grey','IS':'tab:red','LNLG':'tab:blue','LNLGIS':'tab:purple'}
    g = []
    for i_ob,ob in enumerate(ob_sets):
        positions = [len(ob_sets)*x+i_ob*0.75+0.625 for x in range(fluxes[ob][region].resample('YE').mean().shape[0])]  
        gi = ax.boxplot(fluxes[ob][region].resample('YE').mean().T,
        showfliers=False,
        positions=positions,
        medianprops={'color':'black','linewidth':2},
        boxprops={'facecolor':colors[ob]},
        patch_artist=True,
        widths=0.7 
        )
        g.append(gi['boxes'][0])
        position = len(ob_sets)*fluxes[ob][region].resample('YE').mean().shape[0]+i_ob*0.75+0.625
        ax.boxplot(fluxes[ob][region].mean(axis=0),
        positions=[position],
        showfliers=False,
        medianprops={'color':'black','linewidth':2},
        boxprops={'facecolor':colors[ob],'linewidth':3,'edgecolor':'black'},
        patch_artist=True,
        widths=0.7  
        )
    if yl is not None:
        ax.set_ylim(yl) 
    else:
        [y0,y1] = ax.get_ylim()
        ax.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    for iyr in range(0,11,2):
        gi = ax.axvspan(iyr*len(ob_sets),(iyr+1)*len(ob_sets),alpha=0.1,color='grey')

    ax.set_xticks([len(ob_sets)*x+len(ob_sets)/2 for x in range(fluxes[ob_sets[0]][region].resample('YE').mean().shape[0]+1)])
    tlabels = [f'{i+2015}' for i in range(fluxes[ob_sets[0]][region].resample('YE').mean().shape[0])]
    tlabels.append('Mean')
    ax.set_xticklabels(tlabels,fontsize=16)
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(16)
    ax.set_title(f'{region} Annual Fluxes',fontsize=22)
    ax.set_ylabel('Flux (PgC/yr)',fontsize=18)
    ax.grid(axis='y')
    ax.legend(g,ob_sets,loc='upper right')
    ax.set_xlim([0,10*len(ob_sets)])
    ax.patch.set_visible(False)
    ax.set_zorder(2)
    
    if plot_enso is not None:
        red_inds = [i for i in range(1,len(fluxes[plot_enso])) if fluxes[plot_enso][i:i+1].mean() > 0.5]
        blue_inds = [i for i in range(1,len(fluxes[plot_enso])) if fluxes[plot_enso][i:i+1].mean() < -0.5]
        line_colors =np.array(['tab:grey']*len(fluxes[plot_enso]))
        line_colors[red_inds] = 'tab:red'
        line_colors[blue_inds] = 'tab:blue'    
        #line_colors[fluxes[plot_enso] > 0.5] = 'tab:red'
        #line_colors[fluxes[plot_enso] < -0.5] = 'tab:blue'

        ax2 = ax.twinx()
        x = np.linspace(0,9*len(ob_sets),12*9)
        for i,val in enumerate(fluxes[plot_enso]):
            ax2.plot(x[i:i+2],fluxes[plot_enso][i:i+2],color=line_colors[i],alpha=0.5,lw=3,zorder=1)
        ax2.set_ylim([-3,3])
        ax2.set_ylabel(f'{plot_enso} Index',fontsize=18)
        ax2.set_yticks([-2,-1,0,1,2])
        ax2.set_yticklabels(['-2','-1','0','1','2'],fontsize=16)

        ax2.set_zorder(1)
        ax2.patch.set_visible(True)

    plt.savefig(plot_save_dir+f"/annual_ensemble_{region.replace(' ','_')}_{tp.capitalize()}.pdf",bbox_inches='tight')
    plt.close()
    return

def plot_monthly_ensemble(region=str,fluxes=dict,ob_sets=list,plot_save_dir=str,tp='flux'):

    os.makedirs(plot_save_dir,exist_ok=True)
    fig,ax = plt.subplots(figsize=(30,15))
    
    fx_mean = fluxes['Prior'][region].rolling(3).mean().mean(axis=1)
    fx_std = fluxes['Prior'][region].rolling(3).mean().std(axis=1)
    g1 = ax.plot(fx_mean.index,fx_mean,color='tab:grey',label='Prior')
    ax.fill_between(fx_mean.index,fx_mean-fx_std,fx_mean+fx_std,color='tab:grey',alpha=0.3)

    fx_mean = fluxes['IS'][region].rolling(3).mean().mean(axis=1)
    fx_std = fluxes['IS'][region].rolling(3).mean().std(axis=1)
    g2 = ax.plot(fx_mean.index,fx_mean,color='tab:red',label='IS')
    ax.fill_between(fx_mean.index,fx_mean-fx_std,fx_mean+fx_std,color='tab:red',alpha=0.3)

    fx_mean = fluxes['LNLG'][region].rolling(3).mean().mean(axis=1)
    fx_std = fluxes['LNLG'][region].rolling(3).mean().std(axis=1)
    g3 = ax.plot(fx_mean.index,fx_mean,color='tab:blue',label='LNLG')
    ax.fill_between(fx_mean.index,fx_mean-fx_std,fx_mean+fx_std,color='tab:blue',alpha=0.3)

    fx_mean = fluxes['LNLGIS'][region].rolling(3).mean().mean(axis=1)
    fx_std = fluxes['LNLGIS'][region].rolling(3).mean().std(axis=1)
    g4 = ax.plot(fx_mean.index,fx_mean,color='tab:purple',label='LNLGIS')
    ax.fill_between(fx_mean.index,fx_mean-fx_std,fx_mean+fx_std,color='tab:purple',alpha=0.3)   
 
    ax.legend([g1[0],g2[0],g3[0],g4[0]],['Prior','IS','LNLG','LNLGIS'],loc='upper right',fontsize=18)
    xl = ax.get_xticklabels()
    for l in xl:
        l.set_fontsize(20)

    ax.set_title(f'{region} Monthly Fluxes',fontsize=24)
    ax.set_ylabel('Flux (PgC/yr)',fontsize=18)
    ax.set_xlabel('Month',fontsize=18)
    ax.grid(axis='both')
    ax.plot(fx_mean.index,np.zeros(fx_mean.shape[0]),'--k',lw=2)

    fig.savefig(plot_save_dir+'/monthly_ensemble_'+region.replace(' ','_')+'.png',bbox_inches='tight')
    plt.close()
    return

def read_covariates(precip_filename=None,micasa_filename=None,
                    merra2_filename=None,gosif_filename=None,
                    lvod_filename=None,sib4_filename=None):
    cov = {}
    if precip_filename is not None:
        cov = read_imerg(cov=cov,filename=precip_filename)
    if micasa_filename is not None:
        cov = read_micasa(cov=cov,filename=micasa_filename)
    if merra2_filename is not None:
        cov = read_merra2(cov=cov,filename=merra2_filename)
    if gosif_filename is not None:
        cov = read_gosif(cov=cov,filename=gosif_filename)
    if lvod_filename is not None:
        cov = read_smos(cov=cov,filename=lvod_filename)
    if sib4_filename is not None:
        cov = read_sib4(cov=cov,filename=sib4_filename) 
    return cov

def annual_covariate_dataframe(cov=dict,flux=pd.DataFrame,anom=pd.DataFrame,region_ind=int):
    cov_df = pd.DataFrame({},index=pd.date_range(start='2015-01-01',periods=len(flux)//12,freq='YS'))
    #cov_df.index -= dt.timedelta(days=365)
    for ky in list(cov.keys()):
        fx = cov[ky][:,region_ind]
        if len(fx) > 10:
            fx_a = np.zeros(fx.shape[0]//12)
            for iyr in range(fx_a.shape[0]):
                fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
            cov_df[ky] = fx_a.copy()
        else:
            cov_df[ky] = fx.copy()
    fx = flux.resample('YE').mean()
    fx_a_mean = np.nanmean(fx,axis=1)
    fx_a_std = np.nanstd(fx,axis=1)
    cov_df['MIP_mean_flux'] = fx_a_mean[:]
    cov_df['MIP_std_flux'] = fx_a_std[:]

    fx = anom.resample('YE').mean()
    fx_a_mean = np.nanmean(fx,axis=1)
    fx_a_std = np.nanstd(fx,axis=1)
    cov_df['MIP_mean_anom'] = fx_a_mean[:]
    cov_df['MIP_std_anom'] = fx_a_std[:]
    return cov_df

def read_imerg(cov={},filename=None):
    fid = Dataset(filename,'r')
    cov['precip'] = fid['precipitation'][:]
    cov['precip_anom'] = fid['precipitation_anom'][:]
    return cov

def read_micasa(cov={},filename=None):
    fid = Dataset(filename,'r')
    cov['micasa_nee'] = fid['NEE'][:]
    cov['micasa_rh'] = fid['Rh'][:]
    cov['micasa_npp'] = fid['NPP'][:]
    cov['micasa_fire'] = fid['FIRE'][:]
    cov['micasa_fuel'] = fid['FUEL'][:]

    mkeys = np.array(list(cov.keys()))[np.where(['micasa' in nm for nm in list(cov.keys())])[0]]
    for ky in mkeys:
        fx = cov[ky][:]
        fx_a = fx.copy()
        for i in range(12):
            fx_a[i::12] -= np.nanmean(fx[i::12],axis=0)
        cov[f'{ky}_anom'] = fx_a[:]
    return cov

def read_sib4(cov={},filename=None):
    fid = Dataset(filename,'r')
    cov['sib_gpp'] = fid['gpp'][:]
    cov['sib_rh'] = fid['resp_het'][:]
    cov['sib_rtot'] = fid['resp_tot'][:]
    cov['gfed4_fire'] = fid['emis_fire'][:]

    mkeys = np.array(list(cov.keys()))[np.where(['sib' in nm for nm in list(cov.keys())])[0]]
    for ky in mkeys:
        fx = cov[ky][:]
        fx_a = fx.copy()
        for i in range(12):
            fx_a[i::12] -= np.nanmean(fx[i::12],axis=0)
        cov[f'{ky}_anom'] = fx_a[:]

    ky = 'gfed4_fire'
    fx = cov[ky][:]
    fx_a = fx.copy()
    for i in range(12):
        fx_a[i::12] -= np.nanmean(fx[i::12],axis=0)
    cov[f'{ky}_anom'] = fx_a[:]
    return cov

def read_smos(cov={},filename=None):
    fid = Dataset(filename,'r')
    cov['lvod_agc'] = fid['AGC'][:]
    cov['lvod_bc'] = fid['BC'][:]
    cov['lvod_dagc'] = fid['delta_AGC'][:]
    cov['lvod_dbc'] = fid['delta_BC'][:]
    return cov

def read_merra2(cov={},filename=None):
    fid = Dataset(filename,'r')
    t2 = fid['temperature_2m'][:]
    t2a = fid['temperature_2m_anom'][:]
    q2 = fid['water_vapor_mixing_ratio_2m'][:]
    q2a = fid['water_vapor_mixing_ratio_2m_anom'][:]
    vpd = fid['vapor_pressure_deficit'][:]
    vpda = fid['vapor_pressure_deficit_anom'][:]
    cov['t2'] = t2[:]
    cov['t2_anom'] = t2a[:]

    cov['q2'] = q2[:]
    cov['q2_anom'] = q2a[:]

    cov['vpd'] = vpd[:]
    cov['vpd_anom'] = vpda[:]
    return cov

def read_gosif(cov={},filename=None):
    fid = Dataset(filename,'r')
    gosif = fid['gosif'][:]
    cov['gosif'] = gosif[:]
    return cov

# Still need updated

def read_models(fluxes={}):

    lofi = {}
    fid = Dataset('lofi_region_fluxes_2000_2019.nc4','r')
    lofi['bio'] = fid['emco2nep'][120:-12]
    lofi['ocean'] = fid['emco2ocn'][120:-12]
    lofi['fossil'] = fid['emco2ff'][120:-12]
    lofi['fire'] = fid['emco2bb'][120:-12]
    lofi['net'] = lofi['bio']+lofi['ocean']+lofi['fire']
    lofi['land'] = lofi['bio']+lofi['fire']
    fluxes['LoFi'] = lofi

    ct = {}
    fid = Dataset('ct_regional_monthly_fluxes.nc4','r')
    ct['bio'] = fid['bio_flux_opt'][120:]
    ct['ocean'] = fid['ocn_flux_opt'][120:]
    ct['fossil'] = fid['fossil_flux_imp'][120:]
    ct['fire'] = fid['fire_flux_imp'][120:]
    ct['net'] = ct['bio']+ct['ocean']+ct['fire']
    ct['land'] = ct['bio']+ct['fire']
    fluxes['CT2019'] = ct

    sib4 = {}
    fid = Dataset('sib4_regional_monthly_fluxes.nc4','r')
    sib4['bio'] = fid['nee'][120:]
    sib4['gpp'] = fid['gpp'][120:]
    sib4['re'] = fid['re'][120:]
    sib4['fire'] = np.zeros(sib4['bio'].shape)
    sib4['ocean'] = np.zeros(sib4['bio'].shape)
    sib4['fossil'] = np.zeros(sib4['bio'].shape)
    sib4['net'] = sib4['bio']+sib4['ocean']+sib4['fire']
    sib4['land'] = sib4['bio']+sib4['fire']
    fluxes['SiB4'] = sib4

    lnds = {}
    fid = Dataset('landschutzer_regional_monthly_fluxes.nc4','r')
    lnds['ocean'] = fid['fgco2_smoothed'][:][120:-12]
    lnds['bio'] = np.zeros(lnds['ocean'].shape)
    lnds['fossil'] = lnds['bio'].copy()
    lnds['fire'] = lnds['bio'].copy()
    lnds['net'] = lnds['ocean']
    lnds['land'] = lnds['fire']+lnds['bio']
    fluxes['Landschutzer'] = lnds

    fid = Dataset('long_term_fire_monthly_fluxes.nc4','r')
    cms = {}
    cms['bio'] = fid['NEEre3'][:]
    cms['fire'] = fid['FIRE3'][:]
    cms['fossil'] = np.zeros(cms['bio'].shape)
    cms['ocean'] = cms['fossil'].copy()
    cms['land'] = cms['fire']+cms['bio']
    cms['net'] = cms['land'].copy()
    fluxes['CMSGFED3re'] = cms

    lmdz = {}
    lmdz['bio'] = fid['NEEreLMDz'][:]
    lmdz['fire'] = fid['FIRE4LMDz'][:]
    lmdz['fossil'] = np.zeros(lmdz['bio'].shape)
    lmdz['ocean'] = lmdz['fossil'].copy()
    lmdz['land'] = lmdz['fire']+lmdz['bio']
    lmdz['net'] = lmdz['land'].copy()
    fluxes['LMDz'] = lmdz

    gchem = {}
    gchem['bio'] = fid['NEEreGEOS'][:]
    gchem['fire'] = fid['FIRE4GEOS'][:]
    gchem['fossil'] = np.zeros(gchem['bio'].shape)
    gchem['ocean'] = gchem['fossil'].copy()
    gchem['land'] = gchem['fire']+gchem['bio']
    gchem['net'] = gchem['land'].copy()
    fluxes['GChem'] = gchem

        #pdb.set_trace()
    return fluxes

def calc_amplitudes():
    
    f = open('seas_amp.txt','w')
    for ir in region_plot_inds:
        reg = region_names[ir]
        outline = reg
        fx = dict.fromkeys(ob_sets)
        amp = dict.fromkeys(ob_sets)
        fx_recon = dict.fromkeys(ob_sets)
        for iob,ob in enumerate(ob_sets):
            fx[ob] = np.nan*np.zeros((len(months),len(groups)))
            amp[ob] = np.nan*np.zeros(len(groups))
            fx_recon[ob] = np.nan*np.zeros((len(months),len(groups)))
            #pdb.set_trace()
            for igp,gp in enumerate(groups):
                raw_fx = fluxes[ob][gp][tp][:,ir]
                fx[ob][:,igp] = detrend(np.arange(24),raw_fx)
                fx_fft = np.fft.fft(fx[ob][:,igp])
                inds = np.argsort(np.abs(fx_fft)**2)[-6:]
                fx_fft_clean = np.zeros(fx_fft.shape,np.complex128)
                fx_fft_clean[inds] = fx_fft[inds]
                fx_recon[ob][:,igp] = np.real(np.fft.ifft(fx_fft_clean))
                amp[ob][igp] = 2.*(2*np.abs(fx_fft_clean)/24.).max()#fx_recon[ob][:,igp].max()-fx_recon[ob][:,igp].min()
            #monthly medians with time series on a single plot


        fig = plt.figure(figsize=(13,8))
        ax = fig.add_plt.subplot(111)
        #fig.suptitle(reg,fontsize=22)
        reg_min = 99999
        reg_max = -99999
        p = []
        for iob,ob in enumerate(ob_sets):
            mean_fx = np.zeros(len(months))
            rng_fx = np.zeros((len(months),2))
            for imon,mon in enumerate(months):
                sort_fx = sort(fx_recon[ob][imon,:])
                mean_fx[imon] = np.nanmean(fx_recon[ob][imon])
                rng_fx[imon,0] = np.nanmean(fx_recon[ob][imon])+np.nanstd(fx_recon[ob][imon])#sort_fx[~isnp.nan(sort_fx)][1]
                rng_fx[imon,1] = np.nanmean(fx_recon[ob][imon])-np.nanstd(fx_recon[ob][imon])#sort_fx[~isnp.nan(sort_fx)][-2]
            g = ax.plot(np.arange(24),mean_fx[:24],color=styles[ob][0])
            p.append(g[0])
            if ob == 'Prior':
                ax.plot(np.arange(24),rng_fx[:24,0],'--',color='k')
                ax.plot(np.arange(24),rng_fx[:24,1],'--',color='k')
            else:
                ax.fill_between(np.arange(24),rng_fx[:24,0],rng_fx[:24,1],color=styles[ob][0],alpha=0.3)
        [y0,y1] = ax.get_ylim()
        [x0,x1] = ax.get_xlim()
        ax.set_aspect(0.3*(x1-x0)/(y1-y0))
        ax.set_xticks(range(len(months)))
        ax.set_xticklabels(months[:24],fontsize=16)
        ax.set_xlim([0,24])
        labels = ax.get_yticklabels()
        for l in labels:
            l.set_fontsize(18)
        ax.plt.grid(axis='y')
        ax.set_title(reg+': Monthly Fluxes (PgC per y) Fourier Reconstruction',fontsize=18)
        ax.set_ylabel('Flux (PgC per y)',fontsize=18)
        ax.legend(p,ob_sets,loc='best',fontsize=16,ncol=len(ob_sets)/2)
        fig.tight_layout(rect=[0, 0.5, 1, 0.9])
        plt.savefig('ensemble_statistics/'+reg+' monthly median fourier recon.png',bbox_inches='tight')
        plt.close()

        fig = plt.figure(figsize=(8,6))
        ax = fig.add_plt.subplot(111)
        #fig.suptitle(reg,fontsize=22)
        reg_min = 99999
        reg_max = -99999
        p = []
        ob_amps = np.zeros((len(ob_sets),len(groups)))
        for iob,ob in enumerate(ob_sets):
            sort_fx = sort(amp[ob][:])
            ob_amps[iob,:] = sort_fx[:]
#        g = ax.boxplot(ob_amps.T,positions=range(len(ob_sets)))
        p = []
        for iob,ob in enumerate(ob_sets):
            ax.bar(iob,2*np.nanstd(ob_amps[iob,:]),bottom=np.nanmean(ob_amps[iob])-np.nanstd(ob_amps[iob]),color=styles[ob][0],zorder=2,alpha=0.2,edgecolor='k')
            g = ax.plot([iob-0.4,iob+0.4],(ob_amps[iob].mean())*np.ones(2),color=styles[ob][0],lw=2)
            p.append(g[0])
            outline += ' & '+('%4.2f%s%4.2f%s')%(ob_amps[iob].mean(),'(',ob_amps[iob].std(),')')

            if reg == 'Global':
                ax.plot((iob)*np.ones(len(ob_amps[0])),ob_amps[iob,:],'.',color=styles[ob][0])#styles[ob][0])
        reg_min = np.nanmin((np.nanmin(ob_amps[:,1:-1]),reg_min))
        reg_max = np.nanmax((np.nanmax(ob_amps[:,1:-1]),reg_max))
        outline += '\n'
        f.write(outline)

        [y0,y1] = ax.get_ylim()
        [x0,x1] = ax.get_xlim()
#        ax.set_aspect(1.0*(x1-x0)/(y1-y0))
        ax.set_xticks(range(len(ob_sets)))
        ax.set_xticklabels(ob_sets,fontsize=14)
        labels = ax.get_yticklabels()
        for l in labels:
            l.set_fontsize(14)
        ax.plt.grid(axis='y')
        ax.set_ylim([reg_min-0.1*abs(reg_min),reg_max+0.1*abs(reg_max)])
        ax.set_title(reg+': Seasonal Cycle Amplitude (PgC per y)')
        ax.set_ylabel('Seasonal Cycle Amplitude (PgC per y)',fontsize=12)
        #ax.legend(p,ob_sets,loc='best',fontsize=16,ncol=len(ob_sets)/2)
        #fig.tight_layout(rect=[0, 0.5, 1, 0.9])
        plt.savefig('ensemble_statistics/'+reg+' seasonal amplitude.png',bbox_inches='tight')
        plt.close()





def plot_flux_panel_across_models_all_regions():
    plot_save_dir = plot_save_dir+'/model_comparisons/flux_panels/'
    os.makedirs(plot_save_dir,exist_ok=True)
    for ir in region_plot_inds:
        reg = region_names[ir]
        m_reg_min = 99999
        m_reg_max = -99999
        a_reg_min = 99999
        a_reg_max = -99999
        pr = precip[:,ir]
        sif_r = sif[:,ir]
        for im in range(12):
            pr[im::12] -= pr[im::12].mean()
            sif_r[im::12] -= sif_r[im::12].mean()
        sif_f = sif_r.copy()
        pr_f = pr.copy()
        for i in range(1,47):
            pr_f[i] = pr[i-1:i+2].mean()
            sif_f[i] = sif_r[i-1:i+2].mean()
        pr = pr_f[:]
        sif_r = sif_f[:]
        for iob,ob in enumerate(ob_sets):
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][gp][tp][:,ir]
                if len(fx) == 1: continue
                fx_a = np.zeros(4)
                for iyr in range(4):
                    fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
                fx_f = fx.copy()
                for i in range(1,47):
                    fx_f[i] = fx[i-1:i+2].mean()
                fx = fx_f[:]
                m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
                m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
                a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
                a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))

        for iob,ob in enumerate(ob_sets):
            fig = plt.figure(figsize=(8,10))
            #fig.suptitle(reg,fontsize=22)
            gs = plt.GridSpec(3,1,wspace=0.05,hspace=0.05)
            ax = plt.subplot(gs[1,0])
            ax2 = plt.subplot(gs[0,0])
            #ax3 = plt.subplot(gs[2,0])
            #ax4 = ax3.twinx()#plt.subplot(gs[2,0])
            for iyr in [0,2]:
                ax2.axvspan(iyr*len(groups),(iyr+1)*len(groups),alpha=0.1,color='grey')
            for isn in range(0,16,2):
                ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

            lb = []
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][gp][tp][:,ir]
                if fluxes[ob][gp][tp].shape[0] == 1: continue
                lb.append(gp)
                fx_f = fx.copy()
                for i in range(1,47):
                    fx_f[i] = fx[i-1:i+2].mean()
                fx = fx_f[:]

                for iyr in range(4):
                    ax2.bar(iyr*len(groups)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][0],zorder=2)
                lw = 1
                if gp == 'EnsMean': lw = 3
                ax.plot(fx,color=styles[gp][0],lw=lw)
            ylim = max((abs(m_reg_min),abs(m_reg_max)))
            ax.set_ylim([-ylim,ylim])
            [x0,x1] = ax.get_xlim()
            [y0,y1] = ax.get_ylim()
            ax.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax.set_xticks(range(len(months)))
            ax.set_xticklabels(months,fontsize=12,rotation=45)
            ax.set_ylabel(r'Monthly Flux (PgC y${-1}$)',fontsize=14)
            
            labels = ax.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
            plt.grid(axis='y')
            #ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
            ax.legend(lb,loc='lower left',ncol=3)

#            for igp,gp in enumerate(groups):
#                if fluxes[ob][gp][tp].shape[0] == 1: continue
#                fx = fluxes[ob][gp][tp][:,ir]
            ax2.set_ylim([a_reg_min,a_reg_max])
            [x0,x1] = ax2.get_xlim()
            [y0,y1] = ax2.get_ylim()
            ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax2.set_ylabel(r'Annual Flux (PgC y$^{-1}$)',fontsize=14)
            ax2.plt.grid(axis='y',zorder=3)
            ax2.set_title(reg,fontsize=22)
            ax2.set_xticks([])#np.arange(len(groups)//2,4*len(groups),len(groups)))
            ax2.set_xticklabels([])#['2015','2016','2017','2018'],fontsize=16)
            ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
            labels = ax2.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)

            #ax3.plot(pr,'blue',ls=':',lw=3)
            #ax3.set_ylim([-abs(pr).max(),abs(pr).max()])
            #[x0,x1] = ax3.get_xlim()
            #[y0,y1] = ax3.get_ylim()
            #ax3.set_aspect(0.5*(x1-x0)/(y1-y0))
            #ax3.set_xticks(range(len(months)))
            #ax3.set_xticklabels(months,fontsize=12,rotation=45)
            #ax3.set_ylabel(r'Prec Anomaly (m d$^{-1}$)',fontsize=14,color='blue')
            #labels = ax3.get_yticklabels()
            #for l in labels:
            #    l.set_fontsize(18)
            #    l.set_color('blue')
            #ax3.plt.grid(axis='y')

            #ax4.plot(sif_r,'green',ls='--',lw=3)
            #ax4.set_ylim([-np.nanmax(abs(sif_r)),np.nanmax(abs(sif_r))])
            #ax.set_ylabel(r'SIF Anomaly',fontsize=14,color='green')
            #labels = ax4.get_yticklabels()
            #for l in labels:
            #    l.set_fontsize(18)
            #    l.set_color('green')
            plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_panel.png',bbox_inches='tight')
            plt.close()

def plot_flux_panel_across_models(ir=0,annual_flux_bnds=[],monthly_flux_bnds=[],ob='LNLG'):

    plot_save_dir = plot_save_dir+'/model_comparisons/flux_panels/'
    os.makedirs(plot_save_dir,exist_ok=True)
    reg = region_names[ir]
    print(reg)
    if (len(annual_flux_bnds)==0)*(len(monthly_flux_bnds)==0):
        a_reg_min = 99999
        a_reg_max = -99999
        m_reg_min = 99999
        m_reg_max = -99999
        for igp,gp in enumerate(groups):
            fx = fluxes[ob][gp][tp][:,ir]
            if len(fx) == 1: continue
            fx_a = np.zeros(nyears)
            for iyr in range(nyears):
                fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
            fx_f = fx.copy()
            for i in range(1,nyears-1):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]
            m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
            m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
            a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
            a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
    if len(annual_flux_bnds) > 0: [a_reg_min,a_reg_max] = [annual_flux_bnds[0],annual_flux_bnds[1]]
    if len(monthly_flux_bnds) > 0: [m_reg_min,m_reg_max] = [monthly_flux_bnds[0],monthly_flux_bnds[1]]

    fig = plt.figure(figsize=(8,10))
    gs = plt.GridSpec(2,1,wspace=0.001,hspace=0.002)
    ax = plt.subplot(gs[1,0])
    ax2 = plt.subplot(gs[0,0])
    ax3 = ax.twinx()
    for iyr in range(0,nyears,2):
        ax2.axvspan(iyr*len(groups),(iyr+1)*len(groups),alpha=0.1,color='grey')
    for isn in range(0,nyears*12//3,2):
        ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

    lb = []
    for igp,gp in enumerate(groups):
        fx = fluxes[ob][gp][tp][:,ir]
        if fluxes[ob][gp][tp].shape[0] == 1: continue
        lb.append(gp)
        fx_f = fx.copy()
        for i in range(1,47):
            fx_f[i] = fx[i-1:i+2].mean()
        fx = fx_f[:]

        for iyr in range(nyears):
            ax2.bar(iyr*len(groups)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][0],zorder=2)
        lw = 1
        if gp == 'EnsMean': lw = 3
        ax.plot(fx,color=styles[gp][0],lw=lw)
    ax.set_ylim([m_reg_min,m_reg_max])
    [x0,x1] = ax.get_xlim()
    [y0,y1] = ax.get_ylim()
    ax.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax.set_xticks(range(len(months)))
    ax.set_xticklabels(months,fontsize=12,rotation=45)
    ax.set_ylabel(r'Monthly Flux (PgC y${-1}$)',fontsize=14)
    
    ax3.set_yticks([])
    ax3.set_yticklabels([])
    
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    ax.plt.grid(axis='y')
    #ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
    ax.legend(lb,loc='lower left',ncol=3)

    ax2.set_ylim([a_reg_min,a_reg_max])
    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax2.set_ylabel(r'Annual Flux (PgC y$^{-1}$)',fontsize=14)
    ax2.plt.grid(axis='y',zorder=3)
    ax2.set_title(reg,fontsize=22)
    ax2.set_xticks([])#np.arange(len(groups)//2,4*len(groups),len(groups)))
    ax2.set_xticklabels([])#['2015','2016','2017','2018'],fontsize=16)
    ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    fig.tight_layout()
    plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_flux_panel.png',bbox_inches='tight')
    plt.close()

def plot_flux_panel_across_transport(ir=0,annual_flux_bnds=[],monthly_flux_bnds=[],ob='LNLG'):

    plot_save_dir = plot_save_dir+'/transport_comparisons/flux_panels/'
    os.makedirs(plot_save_dir,exist_ok=True)
    reg = region_names[ir]
    print(reg)
    if (len(annual_flux_bnds)==0)*(len(monthly_flux_bnds)==0):
        a_reg_min = 99999
        a_reg_max = -99999
        m_reg_min = 99999
        m_reg_max = -99999
        for igp,gp in enumerate(groups):
            fx = fluxes[ob][gp][tp][:,ir]
            if len(fx) == 1: continue
            fx_a = np.zeros(4)
            for iyr in range(4):
                fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
            fx_f = fx.copy()
            for i in range(1,47):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]
            m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
            m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
            a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
            a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
    if len(annual_flux_bnds) > 0: [a_reg_min,a_reg_max] = [annual_flux_bnds[0],annual_flux_bnds[1]]
    if len(monthly_flux_bnds) > 0: [m_reg_min,m_reg_max] = [monthly_flux_bnds[0],monthly_flux_bnds[1]]

    fig = plt.figure(figsize=(8,10))
    gs = plt.GridSpec(2,1,wspace=0.001,hspace=0.002)
    ax = plt.subplot(gs[1,0])
    ax2 = plt.subplot(gs[0,0])
    ax3 = ax.twinx()
    for iyr in [0,2]:
        ax2.axvspan(iyr*len(groups),(iyr+1)*len(groups),alpha=0.1,color='grey')
    for isn in range(0,16,2):
        ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

    lb = []
    for igp,gp in enumerate(groups):
        if gp == 'EnsMean': continue
        fx = fluxes[ob][gp][tp][:,ir]
        if fluxes[ob][gp][tp].shape[0] == 1: continue
        lb.append(gp)
        fx_f = fx.copy()
        for i in range(1,47):
            fx_f[i] = fx[i-1:i+2].mean()
        fx = fx_f[:]

        for iyr in range(4):
            ax2.bar(iyr*len(groups)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][1],zorder=2)
        lw = 1
        ax.plot(fx,color=styles[gp][1],lw=lw)
    ax.set_ylim([m_reg_min,m_reg_max])
    [x0,x1] = ax.get_xlim()
    [y0,y1] = ax.get_ylim()
    ax.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax.set_xticks(range(len(months)))
    ax.set_xticklabels(months,fontsize=12,rotation=45)
    ax.set_ylabel(r'Monthly Flux (PgC y${-1}$)',fontsize=14)
    
    ax3.set_yticks([])
    ax3.set_yticklabels([])
    
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    ax.plt.grid(axis='y')
    #ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
    #ax.ax.legend(lb,loc='lower left',ncol=3)

    ax2.set_ylim([a_reg_min,a_reg_max])
    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax2.set_ylabel(r'Annual Flux (PgC y$^{-1}$)',fontsize=14)
    ax2.plt.grid(axis='y',zorder=3)
    ax2.set_title(reg,fontsize=22)
    ax2.set_xticks([])#np.arange(len(groups)//2,4*len(groups),len(groups)))
    ax2.set_xticklabels([])#['2015','2016','2017','2018'],fontsize=16)
    ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    fig.tight_layout()
    plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_flux_panel.png',bbox_inches='tight')
    plt.close()

def plot_ensemble_flux_panel_individual_models(ir=0,annual_flux_bnds=[],monthly_flux_bnds=[],ob='LN+LG'):
    #NOT FINISHED YET
    plot_save_dir = plot_save_dir+'/ensemble_stats/flux_panels/'
    os.makedirs(plot_save_dir,exist_ok=True)
    reg = region_names[ir]
    print(reg)
    if (len(annual_flux_bnds)==0)*(len(monthly_flux_bnds)==0):
        a_reg_min = 99999
        a_reg_max = -99999
        m_reg_min = 99999
        m_reg_max = -99999
        for igp,gp in enumerate(groups):
            fx = fluxes[ob][gp][tp][:,ir]
            if len(fx) == 1: continue
            fx_a = np.zeros(4)
            for iyr in range(4):
                fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
            fx_f = fx.copy()
            for i in range(1,47):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]
            m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
            m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
            a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
            a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
    if len(annual_flux_bnds) > 0: [a_reg_min,a_reg_max] = [annual_flux_bnds[0],annual_flux_bnds[1]]
    if len(monthly_flux_bnds) > 0: [m_reg_min,m_reg_max] = [monthly_flux_bnds[0],monthly_flux_bnds[1]]

    fx = np.zeros((len(groups),48))
    for igp,gp in enumerate(groups):
        if len(fluxes[ob][gp][tp][:,ir]) == 1:
            fx[igp] = np.nan*np.ones(48)
        else:
            fx[igp] = fluxes[ob][gp][tp][:,ir]

    fig = plt.figure(figsize=(8,10))
    gs = plt.GridSpec(2,1,wspace=0.001,hspace=0.002)
    ax = plt.subplot(gs[1,0])
    ax2 = plt.subplot(gs[0,0])
    for iyr in [0,2]:
        ax2.axvspan(iyr*len(groups),(iyr+1)*len(groups),alpha=0.1,color='grey')
    for isn in range(0,16,2):
        ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

    lb = []
    fx_f = fx.copy()
    for igp,gp in enumerate(groups):
        for i in range(1,47):
            fx_f[igp,i] = fx[igp,i-1:i+2].mean()
        fx_f[igp,0] = fx[igp,0:2].mean()
        fx_f[igp,-1] = fx[igp,-2:].mean()

    for igp,gp in enumerate(groups):
        if isnp.nan(fx[igp,0]): continue

        for iyr in range(4):
            ax2.bar(iyr*len(groups)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][0],zorder=2)
        lw = 1
        if gp == 'EnsMean': lw = 3
        ax.plot(fx,color=styles[gp][0],lw=lw)
    ax.set_ylim([m_reg_min,m_reg_max])
    [x0,x1] = ax.get_xlim()
    [y0,y1] = ax.get_ylim()
    ax.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax.set_xticks(range(len(months)))
    ax.set_xticklabels(months,fontsize=12,rotation=45)
    ax.set_ylabel(r'Monthly Flux (PgC y${-1}$)',fontsize=14)
    
    ax3.set_yticks([])
    ax3.set_yticklabels([])
    
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    ax.plt.grid(axis='y')
    #ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
    ax.legend(lb,loc='lower left',ncol=3)

    ax2.set_ylim([a_reg_min,a_reg_max])
    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax2.set_ylabel(r'Annual Flux (PgC y$^{-1}$)',fontsize=14)
    ax2.plt.grid(axis='y',zorder=3)
    ax2.set_title(reg,fontsize=22)
    ax2.set_xticks([])#np.arange(len(groups)//2,4*len(groups),len(groups)))
    ax2.set_xticklabels([])#['2015','2016','2017','2018'],fontsize=16)
    ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    fig.tight_layout()
    plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_flux_panel.png',bbox_inches='tight')
    plt.close()

def plot_ensemble_annual_stats_panel_across_pft(reg_nums=[0],plot_type='flux',annual_flux_bnds=[],plot_name='',ob='LNLG',title=''):
    plot_save_dir = plot_save_dir+'/ensemble_stats/%s_plots/'%plot_type
    os.makedirs(plot_save_dir,exist_ok=True)
    ens_group = groups[:]
    if 'EnsMean' in ens_group: ens_group.remove('EnsMean')

    x = np.arange(len(reg_nums))
    reg_plot_title = ''
    fig = plt.figure(figsize=(10,10))
    ax2 = fig.add_plt.subplot(111) 
    lb = []
    p = []
    for jr,ir in enumerate(reg_nums):
        reg = region_names[ir]
        lb.append(reg.split('(')[1].strip(')'))
        reg_plot_title += reg.replace(' ','_')
        print(reg)

        fx = np.zeros((len(groups),nyears*12))
        for igp,gp in enumerate(groups):
            if len(fluxes[ob][gp][tp][:,ir]) == 1:
                fx[igp] = np.nan*np.ones(nyears)
            else:
                fx[igp] = fluxes[ob][gp][plot_type][:,ir]

        for iyr in range(0,nyears,2):
            ax2.axvspan(iyr*len(reg_nums),(iyr+1)*len(reg_nums),alpha=0.1,color='grey')

        fx_f = fx.copy()
        reg_fx = np.array([np.nanmean(fx[:,12*iyr:12*(iyr+1)]) for iyr in range(nyears)])
        reg_fx_std = np.array([np.nanstd(np.nanmean(fx[:,12*iyr:12*(iyr+1)],axis=1)) for iyr in range(nyears)])
        g = ax2.bar(np.arange(jr,nyears*len(reg_nums),len(reg_nums))+0.5,reg_fx,yerr=reg_fx_std,zorder=10)
        p.append(g)

    ax2.legend(p,lb)
    ax2.set_xlim([-0.1,nyears*len(reg_nums)+0.1])
    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    if len(annual_flux_bnds) > 0:
        a_reg_min = annual_flux_bnds[0]
        a_reg_max = annual_flux_bnds[1]
    else:
        a_reg_min = min((-abs(y0),-abs(y1)))
        a_reg_max = max((abs(y0),abs(y1)))
    ax2.set_ylim([a_reg_min,a_reg_max])
    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax2.set_ylabel(r'Annual %s (PgC y$^{-1}$)'%plot_type.capitalize(),fontsize=14)
    ax2.plt.grid(axis='y',zorder=3)
    ax2.set_title(title,fontsize=18)
    ax2.set_xticks(np.arange(len(reg_nums)//2,nyears*len(reg_nums),len(reg_nums)))
    ax2.set_xticklabels(['2015','2016','2017','2018','2019','2020'],fontsize=16)
    #ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    fig.tight_layout()
    if plot_name == '': plot_name = reg_plot_title
    plt.savefig(plot_save_dir+'/'+plot_name+'_'+ob+'_annual_%s.png'%plot_type,bbox_inches='tight')
    plt.close()

def plot_ensemble_flux_climate_correlation_across_pft(reg_nums=[0],flux='',clim='',plot_name='',ob='LNLG',title=''):
    flux_str = 'flux'
    flux_suf = '_flux'
    if flux == 'anom':
        flux_str = 'anom'
        flux_suf = 'flux_anom_'

    corrl = covs
    clim_suf = '_climate'
    if clim == 'anom':
        corrl = acovs
        clim_suf = '_climate_anom'


    plot_save_dir = plot_save_dir+'/ensemble_stats/%s_plots/'%flux_str
    os.makedirs(plot_save_dir,exist_ok=True)
    ens_group = groups[:]
    if 'EnsMean' in ens_group: ens_group.remove('EnsMean')

    x = np.arange(len(reg_nums))
    reg_plot_title = ''
    fig = plt.figure()
    ax2 = fig.add_plt.subplot(111)
    for i in range(0,6*len(reg_nums),12):
        ax2.axvspan(i,i+6,alpha=0.1,color='grey')

    lb = []
    pts = []
    corrs = {}
    lags = {'t':0,'precip':2,'sm':1,'vpd':0,'sif':0,'fire':0,'vod':0}
    for v in lags.keys():
        corrs[v] =  np.nan*np.zeros((len(reg_nums),len(groups)))

    for jr,ir in enumerate(reg_nums):
        reg = region_names[ir]
        lb.append(reg.split('(')[1].rstrip(')'))
        reg_plot_title += reg.replace(' ','_')
        print(reg)
        #anoms['t'] = t_anom[:,ir]
        #anoms['p'] = precip_anom[:,ir]
        #anoms['vpd'] = vpd_anom[:,ir]
        #anoms['sif'] = sif_anom[:,ir]
        #anoms['fire'] = fire_anom[:,ir]
        #anoms['vod'] = vod_anom[:,ir]

        for igp,gp in enumerate(groups):
            if len(fluxes[ob][gp][tp][:,ir]) == 1: continue
            for v in list(corrl.keys()):
                corrs[v][jr,igp] = np.corrcoef(fluxes[ob][gp][flux_str][lags[v]:,ir],corrl[v][:48-lags[v],ir])[0,1]

    plot_order = ['t','vpd','precip','sm','fire','sif','vod']
    colors = ['orange','m','dodgerblue','purple','r','lightgreen','g']
    for iv,v in enumerate(plot_order):
        #anom_corrs[v+'_m'] = np.nanmean(anom_corrs[v],axis=1)
        #anom_corrs[v+'_s'] = np.nanstd(anom_corrs[v],axis=1)
        #for iyr in [0,2]:
        #    ax2.axvspan(iyr*len(reg_nums),(iyr+1)*len(reg_nums),alpha=0.1,color='grey')
        g = ax2.bar(np.arange(iv,len(list(corrl.keys()))*len(reg_nums),len(list(corrl.keys())))+0.5,np.nanmean(corrs[v],axis=1),yerr=np.nanstd(corrs[v],axis=1),facecolor=colors[iv],zorder=10)
        pts.append(g)

    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    a_reg_min = min((-abs(y0),-abs(y1)))
    a_reg_max = max((abs(y0),abs(y1)))
    ax2.set_ylim([a_reg_min,a_reg_max])

    ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax2.set_ylabel(r'Correlation',fontsize=14)
    ax2.plt.grid(axis='y',zorder=3)
    ax2.legend(pts,[k.upper() for k in plot_order],ncol=3,loc='lower center')

    ax2.set_title(title,fontsize=22)
    ax2.set_xticks(np.arange(3,len(reg_nums)*len(list(corrl.keys())),len(list(corrl.keys()))))#np.arange(len(groups)//2,4*len(groups),len(groups)))
    ax2.set_xticklabels([region_names[j].split('Tropical ')[1] for j in reg_nums],rotation=60)#['2015','2016','2017','2018'],fontsize=16)
    #ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    fig.tight_layout()
    if plot_name == '': plot_name = reg_plot_title
    plt.savefig(plot_save_dir+'/'+plot_name+'_'+ob+flux_suf+clim_suf+'_corr.png',bbox_inches='tight')

def plot_monthly_anomaly_panel_climate_vars():

    outdir = plot_save_dir+'/el_nino/climate_anoms/'
    os.makedirs(outdir,exist_ok=True)
    #precip = Dataset('/Users/sean/dropbox/el_nino_response/gpcp_precip/t3_2015-2018_monthly_region_precip.nc4')['precip'][:]/1000
    #sif = Dataset('/Users/sean/dropbox/oco_sif/t3_2015-2018_monthly_region_sif.nc4')['sif'][:]
    #t = Dataset('/Users/sean/dropbox/el_nino_response/20c_reanalysis_temp/t3_2015-2018_monthly_region_temp.nc4')['temp'][:]
    
    #vod = Dataset('/Users/sean/dropbox/el_nino_response/lvod/t3_2015-2018_monthly_region_vod.nc4')['VOD'][:]
    for ir in region_plot_inds:
        reg = region_names[ir]
        m_reg_min = 99999
        m_reg_max = -99999
        a_reg_min = 99999
        a_reg_max = -99999
        pr = precip_anom[:,ir]
        sif_r = sif_anom[:,ir]
        t_r = t_anom[:,ir]
        gpp_r = gpp[:,ir]
        vod_r = vod_anom[:,ir]
        vpd_r = vpd_anom[:,ir]
        resp_r = resp[:,ir]
        for im in range(12):
            pr[im::12] -= pr[im::12].mean()
            sif_r[im::12] -= sif_r[im::12].mean()
            t_r[im::12] -= t_r[im::12].mean()
            gpp_r[im::12] -= gpp_r[im::12].mean()
            vod_r[im::12] -= vod_r[im::12].mean()
            vpd_r[im::12] -= vpd_r[im::12].mean()
            resp_r[im::12] -= resp_r[im::12].mean()

        sif_f = sif_r.copy()
        pr_f = pr.copy()
        temp_f = t_r.copy()
        gpp_f = gpp_r.copy()
        vod_f = vod_r.copy()
        vpd_f = vpd_r.copy()
        resp_f = resp_r.copy()
        for i in range(1,47):
            pr_f[i] = pr[i-1:i+2].mean()
            sif_f[i] = sif_r[i-1:i+2].mean()
            temp_f[i] = t_r[i-1:i+2].mean()
            gpp_f[i] = gpp_r[i-1:i+2].mean()
            vod_f[i] = vod_r[i-1:i+2].mean()
            vpd_f[i] = vpd_r[i-1:i+2].mean()
            resp_f[i] = resp_r[i-1:i+2].mean()
        pr_f[0] = pr[:2].mean()
        pr_f[-1] = pr[-2:].mean()
        sif_f[0] = sif_r[:2].mean()
        sif_f[-1] = sif_r[-2:].mean()
        gpp_f[0] = gpp_f[:2].mean()
        gpp_f[-1] = gpp_f[-2:].mean()
        vod_f[0] = vod_f[:2].mean()
        vod_f[-1] = vod_f[-2:].mean()
        temp_f[0] = temp_f[:2].mean()
        temp_f[-1] = temp_f[-2:].mean()
        resp_f[0] = resp_f[:2].mean()
        resp_f[-1] = resp_f[-2:].mean()
        vpd_f[0] = vpd_f[:2].mean()
        vpd_f[-1] = vpd_f[-2:].mean()

        pr = pr_f[:]
        sif_r = sif_f[:]
        t_r = temp_f[:]
        gpp_r = gpp_f[:]
        vod_r = vod_f[:]
        vpd_r = vpd_f[:]
        resp_r = resp_f[:]
        for iob,ob in enumerate(ob_sets):
            for igp,gp in enumerate(groups):
                if fluxes[ob][gp][tp].shape[0] == 1: continue
                fx = fluxes[ob][gp][tp][:,ir]
                fx_a = np.zeros(4)
                for im in range(12):
                    fx[im::12] -= fx[im::12].mean()
                for iyr in range(4):
                    fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
                fx_f = fx.copy()
                for i in range(1,47):
                    fx_f[i] = fx[i-1:i+2].mean()
                fx[0] = fx[:2].mean()
                fx[-1] = fx[-2:].mean()
                fx = fx_f[:]
                m_reg_min = np.nanmin((np.nanmin(fx_f),m_reg_min))
                m_reg_max = np.nanmax((np.nanmax(fx_f),m_reg_max))
                a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
                a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))

        for iob,ob in enumerate(ob_sets):
            fig = plt.figure(figsize=(10,24))
            gs = plt.GridSpec(3,1,wspace=0.1,hspace=0.15)
            ax_a = plt.subplot(gs[0,0])
            ax_m = plt.subplot(gs[1,0])
            ax_m2 = ax_m.twinx()
            ax_cv = plt.subplot(gs[2,0])
            ax_cv2 = ax_cv.twinx()
            #ax4 = plt.subplot(gs[2,0])
            #ax5 = ax2.twinx()
            ax_m.axvspan(0,12,alpha=0.1,color='grey')
            ax_m.axvspan(24,36,alpha=0.1,color='grey')
            ax_cv.axvspan(0,12,alpha=0.1,color='grey')
            ax_cv.axvspan(24,36,alpha=0.1,color='grey')
            #ax4.axvspan(0,12,alpha=0.1,color='grey')
            #ax4.axvspan(24,36,alpha=0.1,color='grey')
            for iyr in [0,2]:
                ax_a.axvspan(iyr*len(groups),(iyr+1)*len(groups),alpha=0.1,color='grey')

            lb = []
            bpts = []
            for igp,gp in enumerate(groups):
                if fluxes[ob][gp][tp].shape[0] == 1: continue
                fx = fluxes[ob][gp][tp][:,ir]
                lb.append(gp)
                fx_a = np.zeros(4)
                for im in range(12):
                    fx[im::12] -= fx[im::12].mean()
                for iyr in range(4):
                    fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
                fx_f = fx.copy()
                for i in range(1,47):
                    fx_f[i] = fx[i-1:i+2].mean()
                fx_f[0] = fx_f[:2].mean()
                fx_f[-1] = fx_f[-2:].mean()
                fx = fx_f[:]
                for iyr in range(4):
                    g = ax_a.bar(iyr*len(groups)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][0],zorder=2)
                bpts.append(g)
                lw = 1
                if gp == 'EnsMean': lw = 3
                ax_m.plot(fx,color=styles[gp][0],lw=lw)
            ylim = max((abs(m_reg_min),abs(m_reg_max)))
            ylim = np.ceil(ylim*10)/10
            #print(ylim)
            #ax.set_ylim([-ylim,ylim])

            #Annual Flux Anomalies
            ylim = max((abs(a_reg_min),abs(a_reg_max)))
            ax_a.set_ylim([-ylim,ylim])
            [x0,x1] = ax_a.get_xlim()
            [y0,y1] = ax_a.get_ylim()
            ax_a.set_xlim([0,4*len(groups)])
            [x0,x1] = ax_a.get_xlim()
            #ax_a.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax_a.set_ylabel(r'Annual Flux Anomaly (PgC y$^{-1}$)',fontsize=18)
            ax_a.plt.grid(axis='y',zorder=3)
            ax_a.set_title(r'Annual Flux Anomalies (PgC y$^{-1}$)' ,fontsize=22)
            ax_a.set_xticks(np.arange(len(groups)//2,4*len(groups),len(groups)))
            ax_a.set_xticklabels(['2015','2016','2017','2018'],fontsize=16)
            ax_a.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
            ax_a.ax.legend(bpts,lb,loc='best',ncol=3)
            labels = ax_a.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)

            #Monthly Flux Anomalies
            ax_m.set_xlim([0,len(months)])
            [x0,x1] = ax_m.get_xlim()
            [y0,y1] = ax_m.get_ylim()
            #ax_m.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax_m.set_xticks(range(len(months)))
            ax_m.set_xticklabels(months,fontsize=12,rotation=45)
            ax_m.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
            ax_m.plot(range(len(months)),np.zeros(len(months)),'--k')
            labels = ax_m.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
            ax_m.plt.grid(axis='y')
            ax_m.set_title('Monthly Flux Anomalies (PgC y$^{-1}$)',fontsize=22)
            ax_m.set_ylabel('Monthly Flux Anomaly (PgC y$^{-1}$)',fontsize=18)            
            ax_m.ax.legend(lb,loc='lower right',ncol=3)

            #TwinX of Monthly Flux Anomaly Plot - currently SIF
            ax_m2.plot(sif_r,'green',ls=':',lw=3)
            ax_m2.set_xlim([0,len(months)])
            ax_m2.set_ylim([-np.nanmax(abs(sif_r)),np.nanmax(abs(sif_r))])
            ax_m2.set_ylabel(r'SIF Anomaly',fontsize=18,color='green')
            labels = ax_m2.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
                l.set_color('green')

            #ax_m3 = ax_m.twinx()
            #ax_m3.spines["right"].set_position(("axes",1.2))
            #make_patch_spines_invisible(ax_m3)
            #ax_m3.spines["right"].set_visible(True)
            #ax_m3.plot(vod_r,'darkgreen',lw=3)
            #[y0,y1] = ax_m3.get_ylim()
            #ax_m3.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
            #ax_m3.set_ylabel('L-VOD Anomaly',fontsize=18,color='darkgreen')
            #labels = ax_m3.get_yticklabels()
            #for l in labels:
            #    l.set_fontsize(18)
            #    l.set_color('darkgreen')

            #Climate Covariates - currently T, P, VPD
            ax_cv.plot(t_r,'r',lw=3)
            #ax_cv.plot(vpd_r,'m',ls=':',lw=3)
            [y0,y1] = ax_cv.get_ylim()
            ax_cv.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
            ax_cv.set_xlim([0,len(months)])
            [x0,x1] = ax_cv.get_xlim()
            [y0,y1] = ax_cv.get_ylim()
            ax_cv.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax_cv.set_ylabel(r'Temperature Anomaly ($^\circ$C)',fontsize=18,color='r')
            #ax_cv.plt.grid(axis='y',zorder=3)
            ax_cv.set_title('Temp/VPD/Precip Anomalies',fontsize=18)
            ax_cv.set_xticks(range(len(months)))
            ax_cv.set_xticklabels([])#months,fontsize=12,rotation=45)
            ax_cv.plt.grid(axis='y',zorder=3)
            labels = ax_cv.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
                l.set_color('r')
            ax_cv.plot(range(len(months)),np.zeros(len(months)),'--k')

            ax_cv2.plot(pr,'b',lw=3)
            ax_cv2.set_ylim([-np.nanmax(abs(pr)),np.nanmax(abs(pr))])
            ax_cv2.set_xlim([0,len(months)])
            #[x0,x1] = ax2.get_xlim()
            #[y0,y1] = ax2.get_ylim()
            #ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax_cv2.set_ylabel(r'Precip Anomaly (mm/d)',fontsize=18,color='b')
            ax_cv2.set_xticks(range(len(months)))
            ax_cv2.set_xticklabels([])#months,fontsize=12,rotation=45)
            labels = ax_cv2.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
                l.set_color('b')
            ax_cv2.plot(range(len(months)),np.zeros(len(months)),'--k')
            #ax3.plt.grid(axis='y')
            
            ax_cv3 = ax_cv.twinx()
            ax_cv3.spines["right"].set_position(("axes",1.2))
            make_patch_spines_invisible(ax_cv3)
            ax_cv3.spines["right"].set_visible(True)
            ax_cv3.plot(vpd_r,'m',lw=3)
            [y0,y1] = ax_cv3.get_ylim()
            ax_cv3.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
            ax_cv3.set_ylabel('VPD Anomaly (kPa)',fontsize=18,color='m')
            labels = ax_cv3.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
                l.set_color('m')

            #ax4.plot(gpp_r,'green',ls='--',lw=3)
#            ax4.set_ylim([-np.nanmax(abs(gpp_r)),np.nanmax(abs(gpp_r))])
#            ax4.set_xlim([0,len(months)])
#            ax4.set_ylabel(r'GPP Anomaly',fontsize=14,color='green')
#
#            ax4.set_title('GPP Anomaly',fontsize=22)
#            labels = ax4.get_yticklabels()
#            for l in labels:
#                l.set_fontsize(18)
#                l.set_color('green')
#            ax4.set_xticks(range(len(months)))
#            ax4.set_xticklabels(months,fontsize=12,rotation=45)
#            ax4.plt.grid(axis='x')
#            ax4.plot(range(len(months)),np.zeros(len(months)),'--k')
#
#            ax5.plot(resp_r,'r',lw=3)
#            ax5.set_ylim([-np.nanmax(abs(resp_r)),np.nanmax(abs(resp_r))])
#            ax5.set_xlim([0,len(months)])
#            ax5.set_ylabel(r'Resp Anomaly',fontsize=14,color='r')
#            [x0,x1] = ax5.get_xlim()
#            [y0,y1] = ax5.get_ylim()
#            ax5.set_aspect(0.5*(x1-x0)/(y1-y0))
#            labels = ax5.get_yticklabels()
#            for l in labels:
#                l.set_fontsize(18)
#                l.set_color('r')
            fig.text(0.5,0.91,reg,horizontalalignment="center",fontsize=30)
            plt.savefig(outdir+reg.replace(' ','_')+'_'+ob+'_anom_panel.png',bbox_inches='tight')
            plt.close()

def plot_lagged_correlation_climate_vars(ob='LNLG',clim='anom',flux='anom'):

    corrl = covs
    clim_suf = '_climate'
    if clim == 'anom':
        corrl = acovs
        clim_suf = '_climate_anom'

    flux_str = 'flux'
    flux_suf = '_flux'
    if flux == 'anom':
        flux_str = 'anom'
        flux_suf = 'flux_anom_'


    outdir = plot_save_dir+'/el_nino/climate_anoms/'
    os.makedirs(outdir,exist_ok=True)
    for ir in region_plot_inds:
        reg = region_names[ir]

        fig = plt.plt.figure()
        ax = fig.add_plt.subplot(111)
        coefs = np.zeros((12,len(groups)))
        colors = ['orange','m','dodgerblue','purple']
        for iv,v in enumerate(['t','vpd','precip','sm']):
            for lag in range(12):
                for igp,gp in enumerate(groups):
                    coefs[lag,igp] = np.corrcoef(corrl[v][:48-lag,ir],fluxes[ob][gp][flux_str][lag:,ir])[0,1]
            ax.errorbar(np.arange(12)+0.1*iv,coefs.mean(1),yerr=coefs.std(1),color=colors[iv])

        ax.legend(['T','VPD','P','SM'])
        ax.set_title(reg+' Lagged Correlation')
        ax.set_ylabel('Correlation')
        ax.set_xlabel('Lag (months)')
        ax.set_ylim([-0.8,0.8])
        [x0,x1] = ax.get_xlim()
        [y0,y1] = ax.get_ylim()
        ax.plot(np.array([x0,x1]),np.zeros(2),'k')
        ax.set_xlim([x0,x1])
        ax.set_aspect(0.5*(x1-x0)/(y1-y0))
        plt.savefig(outdir+reg+'_lagged_ens_'+flux_suf+clim_suf+'_corr.png',bbox_inches='tight')
        plt.close()

def plot_anomaly_panel_across_models(ir=0,annual_flux_bnds=-1e10,monthly_flux_bnds=-1e10,ob='LN+LG'):

    plot_save_dir = plot_save_dir+'/model_comparisons/anomaly_panels/'
    os.makedirs(plot_save_dir,exist_ok=True)
    reg = region_names[ir]
    print(reg)
    if (annual_flux_bnds==-1e10)*(monthly_flux_bnds==-1e10):
        a_reg_min = 99999
        a_reg_max = -99999
        m_reg_min = 99999
        m_reg_max = -99999
        for igp,gp in enumerate(groups):
            fx = fluxes[ob][gp][tp][:,ir]
            if len(fx) == 1: continue
            fx_a = np.zeros(4)
            for im in range(12):
                fx[im::12] -= fx[im::12].mean()
            for iyr in range(4):
                fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
            fx_f = fx.copy()
            for i in range(1,47):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]
            m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
            m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
            a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
            a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
    if annual_flux_bnds > -1e10: [a_reg_min,a_reg_max] = [-annual_flux_bnds,annual_flux_bnds]
    if monthly_flux_bnds > -1e10: [m_reg_min,m_reg_max] = [-monthly_flux_bnds,monthly_flux_bnds]

    pr = precip_anom[:,ir]
    t_r = t_anom[:,ir]
    vpd_r = vpd_anom[:,ir]
    pr_f = pr.copy()
    temp_f = t_r.copy()
    vpd_f = vpd_r.copy()
    for i in range(1,47):
        pr_f[i] = pr[i-1:i+2].mean()
        temp_f[i] = t_r[i-1:i+2].mean()
        vpd_f[i] = vpd_r[i-1:i+2].mean()
    pr = pr_f[:]
    t_r = temp_f[:]
    vpd_r = vpd_f[:]

    fig = plt.figure(figsize=(8,10))
    gs = plt.GridSpec(2,1,wspace=0.001,hspace=0.002)
    ax = plt.subplot(gs[1,0])
    ax2 = plt.subplot(gs[0,0])
    ax3 = ax.twinx()#plt.subplot(gs[2,0])
    for iyr in [0,2]:
        ax2.axvspan(iyr*len(groups),(iyr+1)*len(groups),alpha=0.1,color='grey')
    for isn in range(0,16,2):
        ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

    lb = []
    for igp,gp in enumerate(groups):
        fx = fluxes[ob][gp][tp][:,ir]
        if fluxes[ob][gp][tp].shape[0] == 1: continue
        lb.append(gp)
        for im in range(12):
            fx[im::12] -= fx[im::12].mean()
        fx_f = fx.copy()
        for i in range(1,47):
            fx_f[i] = fx[i-1:i+2].mean()
        fx = fx_f[:]

        for iyr in range(4):
            ax2.bar(iyr*len(groups)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][0],zorder=2)
        lw = 1
        if gp == 'EnsMean': lw = 3
        ax.plot(fx,color=styles[gp][0],lw=lw)
    ylim = max((abs(m_reg_min),abs(m_reg_max)))
    ax.set_ylim([-ylim,ylim])
    [x0,x1] = ax.get_xlim()
    [y0,y1] = ax.get_ylim()
    ax.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax.set_xticks(range(len(months)))
    ax.set_xticklabels(months,fontsize=12,rotation=45)
    ax.set_ylabel(r'Monthly Flux Anomaly (PgC y${-1}$)',fontsize=14)
    
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    ax.plt.grid(axis='y')
    #ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
    ax.legend(lb,loc='lower left',ncol=3)

    ylim = max((abs(a_reg_min),abs(a_reg_max)))
    ax2.set_ylim([-ylim,ylim])
    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax2.set_ylabel(r'Annual Flux Anomaly (PgC y$^{-1}$)',fontsize=14)
    ax2.plt.grid(axis='y',zorder=3)
    ax2.set_title(reg,fontsize=22)
    ax2.set_xticks([])#np.arange(len(groups)//2,4*len(groups),len(groups)))
    ax2.set_xticklabels([])#['2015','2016','2017','2018'],fontsize=16)
    ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)

    ax3.plot(t_r,'red',ls=':',lw=3)
    ax3.set_ylim([-abs(t_r).max(),abs(t_r).max()])
    ax3.set_ylabel(r'T Anomaly ($^{\circ}$C)',fontsize=14,color='red')
    labels = ax3.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
        l.set_color('red')

    ax_cv3 = ax.twinx()
    ax_cv3.spines["right"].set_position(("axes",1.15))
    make_patch_spines_invisible(ax_cv3)
    ax_cv3.spines["right"].set_visible(True)
    ax_cv3.plot(vpd_r,'m',lw=3)
    [y0,y1] = ax_cv3.get_ylim()
    ax_cv3.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    ax_cv3.set_ylabel('VPD Anomaly (kPa)',fontsize=18,color='m')
    labels = ax_cv3.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
        l.set_color('m')

    fig.tight_layout()
    plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_anom_panel.png',bbox_inches='tight')
    plt.close()

def plot_monthly_flux_anomaly_across_models(ir=0,annual_flux_bnds=-1e10,monthly_flux_bnds=-1e10,ob='LN+LG'):

    plot_save_dir = plot_save_dir+'/model_comparisons/anomaly_panels/'
    os.makedirs(plot_save_dir,exist_ok=True)
    reg = region_names[ir]
    print(reg)
    if (annual_flux_bnds==-1e10)*(monthly_flux_bnds==-1e10):
        a_reg_min = 99999
        a_reg_max = -99999
        m_reg_min = 99999
        m_reg_max = -99999
        for igp,gp in enumerate(groups):
            fx = fluxes[ob][gp][tp][:,ir]
            if len(fx) == 1: continue
            fx_a = np.zeros(nyears)
            for im in range(12):
                fx[im::12] -= fx[im::12].mean()
            for iyr in range(nyears):
                fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
            fx_f = fx.copy()
            for i in range(1,12*nyears-1):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]
            m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
            m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
            a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
            a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
    if annual_flux_bnds > -1e10: [a_reg_min,a_reg_max] = [-annual_flux_bnds,annual_flux_bnds]
    if monthly_flux_bnds > -1e10: [m_reg_min,m_reg_max] = [-monthly_flux_bnds,monthly_flux_bnds]

    pr = acovs['precip'][:,ir]
    t_r = acovs['t'][:,ir]
    vpd_r = acovs['vpd'][:,ir]
    pr_f = pr.copy()
    temp_f = t_r.copy()
    vpd_f = vpd_r.copy()
    for i in range(1,47):
        pr_f[i] = pr[i-1:i+2].mean()
        temp_f[i] = t_r[i-1:i+2].mean()
        vpd_f[i] = vpd_r[i-1:i+2].mean()
    pr = pr_f[:]
    t_r = temp_f[:]
    vpd_r = vpd_f[:]

    fig = plt.figure(figsize=(8,6))
    ax = fig.add_plt.subplot(111)
    ax3 = ax.twinx()#plt.subplot(gs[2,0])
    for isn in range(0,72//3,2):
        ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

    lb = []
    for igp,gp in enumerate(groups):
        fx = fluxes[ob][gp][tp][:,ir]
        if fluxes[ob][gp][tp].shape[0] == 1: continue
        lb.append(gp)
        for im in range(12):
            fx[im::12] -= fx[im::12].mean()
        fx_f = fx.copy()
        for i in range(1,47):
            fx_f[i] = fx[i-1:i+2].mean()
        fx = fx_f[:]

        lw = 1
        c = 'grey'
        if gp == 'EnsMean': 
            lw =3 
            c = 'k'
        ax.plot(fx,color=c,lw=lw)
    ylim = max((abs(m_reg_min),abs(m_reg_max)))
    ax.set_ylim([-ylim,ylim])
    [x0,x1] = ax.get_xlim()
    [y0,y1] = ax.get_ylim()
    ax.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax.set_xticks(range(len(months)))
    ax.set_xticklabels(months,fontsize=12,rotation=45)
    ax.set_ylabel(r'Monthly Flux Anomaly (PgC y$^{-1}$)',fontsize=12)
    ax.set_title(reg,fontsize=18)
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(14)
    ax.plt.grid(axis='y')
    #ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
    #ax.legend(lb,loc='lower left',ncol=3)

    ax3.plot(t_r,'red',ls=':',lw=3)
    ax3.set_ylim([-abs(t_r).max(),abs(t_r).max()])
    ax3.set_ylabel(r'T Anomaly ($^{\circ}$C)',fontsize=12,color='red')
    labels = ax3.get_yticklabels()
    for l in labels:
        l.set_fontsize(14)
        l.set_color('red')

    ax_cv3 = ax.twinx()
    ax_cv3.spines["right"].set_position(("axes",1.15))
    make_patch_spines_invisible(ax_cv3)
    ax_cv3.spines["right"].set_visible(True)
    ax_cv3.plot(pr,'b',ls=':',lw=3)
    [y0,y1] = ax_cv3.get_ylim()
    ax_cv3.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    ax_cv3.set_ylabel('Precip Anomaly (mm/d)',fontsize=12,color='b')
    labels = ax_cv3.get_yticklabels()
    for l in labels:
        l.set_fontsize(14)
        l.set_color('b')

    ax_cv3 = ax.twinx()
    ax_cv3.spines["right"].set_position(("axes",1.3))
    make_patch_spines_invisible(ax_cv3)
    ax_cv3.spines["right"].set_visible(True)
    ax_cv3.plot(vpd_r,'m',ls=':',lw=3)
    [y0,y1] = ax_cv3.get_ylim()
    ax_cv3.set_ylim([-max((abs(y0),abs(y1))),max((abs(y0),abs(y1)))])
    ax_cv3.set_ylabel('VPD Anomaly (kPa)',fontsize=12,color='m')
    labels = ax_cv3.get_yticklabels()
    for l in labels:
        l.set_fontsize(14)
        l.set_color('m')

    plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_month_anom.png',bbox_inches='tight')
    plt.close()

def plot_annual_anomaly_across_models_all_regions():

    plot_save_dir = plot_save_dir+'/model_comparisons/anomaly_panels/'
    os.makedirs(plot_save_dir,exist_ok=True)
    for ir in region_plot_inds:
        reg = region_names[ir]
        print(reg)
        m_reg_min = 99999
        m_reg_max = -99999
        a_reg_min = 99999
        a_reg_max = -99999
        pr = acovs['precip'][:,ir]
        sif_r = acovs['sif'][:,ir]
        for im in range(12):
            pr[im::12] -= pr[im::12].mean()
            sif_r[im::12] -= sif_r[im::12].mean()
        sif_f = sif_r.copy()
        pr_f = pr.copy()
        for i in range(1,47):
            pr_f[i] = pr[i-1:i+2].mean()
            sif_f[i] = sif_r[i-1:i+2].mean()
        pr = pr_f[:]
        sif_r = sif_f[:]
        for iob,ob in enumerate(ob_sets):
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][gp][tp][:,ir]
                if len(fx) == 1: continue
                fx_a = np.zeros(nyears)
                for iyr in range(nyears):
                    fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
                fx_f = fx.copy()
                for i in range(1,nyears*12-1):
                    fx_f[i] = fx[i-1:i+2].mean()
                fx = fx_f[:]
                m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
                m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
                a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
                a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))

        for iob,ob in enumerate(ob_sets):
            fig = plt.figure(figsize=(8,10))
            #fig.suptitle(reg,fontsize=22)
            ax2 = fig.add_plt.subplot(111)
            for iyr in range(0,nyears,2):
                ax2.axvspan(iyr*len(groups),(iyr+1)*len(groups),alpha=0.1,color='grey')
            lb = []
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][gp][tp][:,ir]
                if fluxes[ob][gp][tp].shape[0] == 1: continue
                lb.append(gp)
                for iyr in range(nyears):
                    ax2.bar(iyr*len(groups)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][0],zorder=2)
            ax2.set_ylim([a_reg_min,a_reg_max])
            [x0,x1] = ax2.get_xlim()
            [y0,y1] = ax2.get_ylim()
            ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax2.set_ylabel(r'Annual Flux Anomaly (PgC y$^{-1}$)',fontsize=14)
            ax2.plt.grid(axis='y',zorder=3)
            ax2.set_title(reg,fontsize=22)
            ax2.set_xticks(np.arange(len(groups)//2,nyears*len(groups),len(groups)))
            ax2.set_xticklabels(['2015','2016','2017','2018','2019','2020'],fontsize=16)
            ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
            labels = ax2.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)

            plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_annual_anom.png',bbox_inches='tight')
            plt.close()

def plot_anomaly_panel_across_models_all_regions():

    plot_save_dir = plot_save_dir+'/model_comparisons/anomaly_panels/'
    os.makedirs(plot_save_dir,exist_ok=True)
    for ir in region_plot_inds:
        reg = region_names[ir]
        print(reg)
        m_reg_min = 99999
        m_reg_max = -99999
        a_reg_min = 99999
        a_reg_max = -99999
        pr = acovs['precip'][:,ir]
        sif_r = acovs['sif'][:,ir]
        for im in range(12):
            pr[im::12] -= pr[im::12].mean()
            sif_r[im::12] -= sif_r[im::12].mean()
        sif_f = sif_r.copy()
        pr_f = pr.copy()
        for i in range(1,47):
            pr_f[i] = pr[i-1:i+2].mean()
            sif_f[i] = sif_r[i-1:i+2].mean()
        pr = pr_f[:]
        sif_r = sif_f[:]
        for iob,ob in enumerate(ob_sets):
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][gp][tp][:,ir]
                if len(fx) == 1: continue
                fx_a = np.zeros(nyears)
                for im in range(12):
                    fx[im::12] -= fx[im::12].mean()
                for iyr in range(nyears):
                    fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
                fx_f = fx.copy()
                for i in range(1,nyears*12-1):
                    fx_f[i] = fx[i-1:i+2].mean()
                fx = fx_f[:]
                m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
                m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
                a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
                a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))

        for iob,ob in enumerate(ob_sets):
            fig = plt.figure(figsize=(8,10))
            #fig.suptitle(reg,fontsize=22)
            gs = plt.GridSpec(2,1,wspace=0.05,hspace=0.05)
            ax = plt.subplot(gs[1,0])
            ax2 = plt.subplot(gs[0,0])
            ax3 = ax.twinx()#plt.subplot(gs[2,0])
            for iyr in range(0,nyears,2):
                ax2.axvspan(iyr*len(groups),(iyr+1)*len(groups),alpha=0.1,color='grey')
            for isn in range(0,12*nyears//3,2):
                ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

            lb = []
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][gp][tp][:,ir]
                if fluxes[ob][gp][tp].shape[0] == 1: continue
                lb.append(gp)
                for im in range(12):
                    fx[im::12] -= fx[im::12].mean()
                fx_f = fx.copy()
                for i in range(1,nyears*12-1):
                    fx_f[i] = fx[i-1:i+2].mean()
                fx = fx_f[:]

                for iyr in range(nyears):
                    ax2.bar(iyr*len(groups)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][0],zorder=2)
                lw = 1
                if gp == 'EnsMean': lw = 3
                ax.plot(fx_f,color=styles[gp][0],lw=lw)
            ylim = max((abs(m_reg_min),abs(m_reg_max)))
            ax.set_ylim([-ylim,ylim])
            [x0,x1] = ax.get_xlim()
            [y0,y1] = ax.get_ylim()
            ax.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax.set_xticks(range(len(months)))
            ax.set_xticklabels(months,fontsize=12,rotation=45)
            ax.set_ylabel(r'Monthly Flux Anomaly (PgC y${-1}$)',fontsize=14)
            
            labels = ax.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
            ax.plt.grid(axis='y')
            #ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
            ax.legend(lb,loc='lower left',ncol=3)

#            for igp,gp in enumerate(groups):
#                if fluxes[ob][gp][tp].shape[0] == 1: continue
#                fx = fluxes[ob][gp][tp][:,ir]
            ax2.set_ylim([a_reg_min,a_reg_max])
            [x0,x1] = ax2.get_xlim()
            [y0,y1] = ax2.get_ylim()
            ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax2.set_ylabel(r'Annual Flux Anomaly (PgC y$^{-1}$)',fontsize=14)
            ax2.plt.grid(axis='y',zorder=3)
            ax2.set_title(reg,fontsize=22)
            ax2.set_xticks(np.arange(len(groups)//2,nyears*len(groups),len(groups)))
            ax2.set_xticklabels(['2015','2016','2017','2018','2019','2020'],fontsize=16)
            ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
            labels = ax2.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)

            ax3.plot(pr,'blue',ls=':',lw=3)
            ax3.set_ylim([-abs(pr).max(),abs(pr).max()])
            #[x0,x1] = ax3.get_xlim()
            #[y0,y1] = ax3.get_ylim()
            #ax3.set_aspect(0.5*(x1-x0)/(y1-y0))
            #ax3.set_xticks(range(len(months)))
            #ax3.set_xticklabels(months,fontsize=12,rotation=45)
            ax3.set_ylabel(r'Prec Anomaly (m d$^{-1}$)',fontsize=14,color='blue')
            labels = ax3.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
                l.set_color('blue')
            #ax3.plt.grid(axis='y')

            #ax4.plot(sif_r,'green',ls='--',lw=3)
            #ax4.set_ylim([-abs(sif_r).max(),abs(sif_r).max()])
            #ax4.set_ylabel(r'SIF Anomaly',fontsize=14,color='green')
            #labels = ax4.get_yticklabels()
            #for l in labels:
            #    l.set_fontsize(18)
            #    l.set_color('green')
            
            plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_anom_panel.png',bbox_inches='tight')
            plt.close()

def plot_monthly_oco2_minus_is_by_model(): 
    for ir in region_plot_inds:
        reg = region_names[ir]
        fig = plt.figure(figsize=(13,12))
        fig.suptitle(reg,fontsize=22)
        gs = plt.GridSpec(3,2)
        reg_min = 99999
        reg_max = -99999
        for iob,ob in enumerate(['LN','LG']):
            for igp,gp in enumerate(groups):
                reg_min = np.nanmin((np.nanmin((fluxes[ob][gp][tp][:,ir]-fluxes['IS'][gp][tp][:,ir])),reg_min))
                reg_max = np.nanmax((np.nanmax((fluxes[ob][gp][tp][:,ir]-fluxes['IS'][gp][tp][:,ir])),reg_max))
        for iob,ob in enumerate(['LN','LG']):
            ax = plt.subplot(gs[iob//2,iob%2])
            for igp,gp in enumerate(groups):
                ax.plot(fluxes[ob][gp][tp][:,ir]-fluxes['IS'][gp][tp][:,ir],color=styles[gp][0])
            ax.set_ylim([reg_min,reg_max])
            [x0,x1] = ax.get_xlim()
            [y0,y1] = ax.get_ylim()
            ax.set_aspect(0.5*(x1-x0)/(y1-y0))
            xticks(np.arange(len(months)),months,fontsize=12)
            ax.set_ylabel('Flux Differences (PgC per y)',fontsize=16)
            labels = ax.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
            plt.grid(axis='y')
            title(ob+' Monthly Flux Difference vs. IS (PgC per y)',fontsize=18)
            #if iob == 0: ax.legend(groups,loc='lower left',ncol=3)
        #fig.tight_layout(rect=[0, 0.08, 1, 0.96])
        plt.savefig(plot_save_dir+'individual_models/'+reg+' monthly_vs_is.png',bbox_inches='tight')
        plt.close()

def plot_annual_by_model(): 
    for ir in region_plot_inds:
        reg = region_names[ir]
        fig = plt.figure(figsize=(13,12))
        fig.suptitle(reg,fontsize=22)
        gs = plt.GridSpec(3,2)
        reg_min = 99999
        reg_max = -99999
        for iob,ob in enumerate(ob_sets):
            for igp,gp in enumerate(groups):
                reg_min = np.nanmin((np.nanmin(np.nanmean(fluxes[ob][gp][tp][:12,ir])),reg_min))
                reg_max = np.nanmax((np.nanmax(np.nanmean(fluxes[ob][gp][tp][:12,ir])),reg_max))
                reg_min = np.nanmin((np.nanmin(np.nanmean(fluxes[ob][gp][tp][12:,ir])),reg_min))
                reg_max = np.nanmax((np.nanmax(np.nanmean(fluxes[ob][gp][tp][12:,ir])),reg_max))

        for iob,ob in enumerate(ob_sets):
            fx_2015 = dict.fromkeys(groups)
            fx_2016 = dict.fromkeys(groups)
            for gp in groups:
                fx_2015[gp] = np.nanmean(fluxes[ob][gp][tp][:12,ir])
                fx_2016[gp] = np.nanmean(fluxes[ob][gp][tp][12:,ir])
            #pdb.set_trace()
            ax = plt.subplot(gs[iob//2,iob%2])
            for j in np.arange(1.5,2*len(groups)-1,4):
                ax.axvspan(j,j+2,alpha=0.1,color='grey')

            p = []
            for igp,gp in enumerate(groups):
                g = ax.bar(2*igp,fx_2015[gp],color=styles[gp][0],zorder=2)
                p.append(g[0])
                ax.bar(2*igp+1,fx_2016[gp],color=styles[gp][0],zorder=2)

            ax.set_ylim([reg_min,reg_max])
            [x0,x1] = ax.get_xlim()
            [y0,y1] = ax.get_ylim()
            #ax.set_aspect(0.5*(x1-x0)/(y1-y0))
            #xticks(np.arange(0.5,2*len(groups)+1,2),groups,fontsize=12)
            xticks([],[])
            ax.set_ylabel('Fluxes (PgC per y)',fontsize=16)
            labels = ax.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
            plt.grid(axis='y',zorder=-1)
            title('2015 (left) and 2016 (right) Annual Flux: '+ob,fontsize=14)
            if iob == 0: ax.legend(p,groups,loc='lower left',ncol=3)
        fig.tight_layout(rect=[0, 0.08, 1, 0.96])
        plt.savefig(plot_save_dir+'individual_models/'+reg+' annual.png',bbox_inches='tight')
        plt.close()

        fig = plt.figure(figsize=(13,12))
        fig.suptitle(reg,fontsize=22)
        gs = plt.GridSpec(3,2)
        reg_min = 99999
        reg_max = -99999
        del_flux = {}
        for iob,ob in enumerate(ob_sets):
            del_flux[ob] = {}
            for igp,gp in enumerate(groups):
                fx_2015[gp] = np.nanmean(fluxes[ob][gp][tp][:12,ir])
                fx_2016[gp] = np.nanmean(fluxes[ob][gp][tp][12:,ir])
                del_flux[ob][gp] = fx_2016[gp]-fx_2015[gp]
                reg_min = np.nanmin((del_flux[ob][gp],reg_min))
                reg_max = np.nanmax((del_flux[ob][gp],reg_max))
        for iob,ob in enumerate(ob_sets):
            ax = plt.subplot(gs[iob//2,iob%2])
            for j in np.arange(0.5,len(groups)-1,2):
                ax.axvspan(j,j+1,alpha=0.1,color='grey')
            p = []
            for igp,gp in enumerate(groups):
                g = ax.bar(igp,del_flux[ob][gp],color=styles[gp][0],zorder=2)
                p.append(g[0])
            ax.set_ylim([reg_min,reg_max])
            [x0,x1] = ax.get_xlim()
            [y0,y1] = ax.get_ylim()
            #ax.set_aspect(0.5*(x1-x0)/(y1-y0))
            #xticks(np.arange(0.5,2*len(groups)+1,2),groups,fontsize=12)
            xticks([],[])
            ax.set_ylabel('Fluxes (PgC per y)',fontsize=16)
            labels = ax.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
            plt.grid(axis='y',zorder=-1)
            title('Change in Annual Flux (2015-2016): '+ob,fontsize=14)
            if iob == 0: ax.legend(p,groups,loc='lower left',ncol=3)
        fig.tight_layout(rect=[0, 0.08, 1, 0.96])
        plt.savefig(plot_save_dir+'individual_models/'+reg+' annual change.png',bbox_inches='tight')
        plt.close()

def plot_monthly_mean():
    for ir in region_plot_inds:
        reg = region_names[ir]
        fx = dict.fromkeys(ob_sets)
        for iob,ob in enumerate(ob_sets):
            fx[ob] = np.nan*np.zeros((len(months),len(groups)))
            for igp,gp in enumerate(groups):
                fx[ob][:,igp] = fluxes[ob][gp][tp][:,ir]/12.
                if np.nanmax(fx[ob][:,igp] > 100): pdb.set_trace()
            #monthly medians with time series on a single plot
        fig = plt.figure(figsize=(13,8))
        ax = fig.add_plt.subplot(111)
        #fig.suptitle(reg,fontsize=22)
        reg_min = 99999
        reg_max = -99999
        p = []
        for iob,ob in enumerate(ob_sets):
            mean_fx = np.zeros(len(months))
            rng_fx = np.zeros((len(months),2))
            for imon,mon in enumerate(months):
                sort_fx = sort(fx[ob][imon,:])
                mean_fx[imon] = np.nanmean(fx[ob][imon])
                rng_fx[imon,0] = np.nanmean(fx[ob][imon])+np.nanstd(fx[ob][imon])
                rng_fx[imon,1] = np.nanmean(fx[ob][imon])-np.nanstd(fx[ob][imon])
            g = ax.plot(np.arange(24),mean_fx[:],color=styles[ob][0])
            p.append(g[0])
            if ob == 'Prior':
                ax.plot(np.arange(24),rng_fx[:,0],'--',color='k')
                ax.plot(np.arange(24),rng_fx[:,1],'--',color='k')
            else:
                ax.fill_between(np.arange(24),rng_fx[:,0],rng_fx[:,1],color=styles[ob][0],alpha=0.3)
        [y0,y1] = ax.get_ylim()
        [x0,x1] = ax.get_xlim()
        ax.set_aspect(0.3*(x1-x0)/(y1-y0))
        ax.set_xticks(range(len(months)))
        ax.set_xticklabels(months[:],fontsize=16)
        ax.set_xlim([0,24])
        lb = ax.get_yticks()
        ax.set_yticklabels([('%4.2f')%(l) for l in lb],fontsize=18)
#        labels = ax.get_yticklabels()
#        for l in labels:
#            l.set_fontsize(18)
        ax.plt.grid(axis='y')
        ax.set_title(reg+': Monthly Fluxes',fontsize=18)
        ax.set_ylabel('Flux (PgC per month)',fontsize=18)
        ax.legend(p,ob_sets,loc='best',fontsize=16,ncol=len(ob_sets)/2)
        fig.tight_layout(rect=[0, 0.5, 1, 0.9])
        plt.savefig(plot_save_dir+'ensemble_statistics/'+reg+' monthly mean.png',bbox_inches='tight')
        plt.close()

def plot_monthly_median():
    for ir in region_plot_inds:
        reg = region_names[ir]
        fx = dict.fromkeys(ob_sets)
        for iob,ob in enumerate(ob_sets):
            fx[ob] = np.nan*np.zeros((len(months),len(groups)))
            for igp,gp in enumerate(groups):
                fx[ob][:,igp] = fluxes[ob][gp][tp][:,ir]
                if np.nanmax(fx[ob][:,igp] > 100): pdb.set_trace()
            #monthly medians with time series on a single plot
        fig = plt.figure(figsize=(13,8))
        ax = fig.add_plt.subplot(111)
        #fig.suptitle(reg,fontsize=22)
        reg_min = 99999
        reg_max = -99999
        p = []
        for iob,ob in enumerate(ob_sets):
            med_fx = np.zeros(len(months))
            rng_fx = np.zeros((len(months),2))
            for imon,mon in enumerate(months):
                sort_fx = sort(fx[ob][imon,:])
                med_fx[imon] = np.nanmedian(fx[ob][imon])
                rng_fx[imon,0] = sort_fx[~isnp.nan(sort_fx)][1]
                rng_fx[imon,1] = sort_fx[~isnp.nan(sort_fx)][-2]
            g = ax.plot(np.arange(24),med_fx[:],color=styles[ob][0])
            p.append(g[0])
            if ob == 'Prior':
                ax.plot(np.arange(24),rng_fx[:,0],'--',color='k')
                ax.plot(np.arange(24),rng_fx[:,1],'--',color='k')
            else:
                ax.fill_between(np.arange(24),rng_fx[:,0],rng_fx[:,1],color=styles[ob][0],alpha=0.3)
        [y0,y1] = ax.get_ylim()
        [x0,x1] = ax.get_xlim()
        ax.set_aspect(0.3*(x1-x0)/(y1-y0))
        ax.set_xticks(range(len(months)))
        ax.set_xticklabels(months[:],fontsize=16)
        ax.set_xlim([0,24])
        labels = ax.get_yticklabels()
        for l in labels:
            l.set_fontsize(18)
        ax.plt.grid(axis='y')
        ax.set_title(reg+': Monthly Fluxes (PgC per y)',fontsize=18)
        ax.set_ylabel('Flux (PgC per y)',fontsize=18)
        ax.legend(p,ob_sets,loc='best',fontsize=16,ncol=len(ob_sets)/2)
        fig.tight_layout(rect=[0, 0.5, 1, 0.9])
        plt.savefig(plot_save_dir+'ensemble_statistics/'+reg+' monthly median.png',bbox_inches='tight')
        plt.close()

def plot_monthly_median_pixel(): 
    fx = dict.fromkeys(ob_sets)
    for iob,ob in enumerate(ob_sets):
        fx[ob] = np.nan*np.zeros((len(pixel_ordering),len(months),len(groups)))
        for jr in range(len(pixel_ordering)):
            ir = pixel_ordering[jr]
            reg = region_names[ir]
            #monthly medians with time series on a single plot
            for igp,gp in enumerate(groups):
                fx[ob][jr,:,igp] = fluxes[ob][gp][tp][:,ir]
                if np.nanmax(fx[ob][:,igp] > 100): pdb.set_trace()

    for iob,ob in enumerate(ob_sets):
        fig = plt.figure()
        ax = fig.add_plt.subplot(111)
        med_fx = np.nanmedian(fx[ob],2)
        rng_fx = np.zeros((len(pixel_ordering),len(months),2))
        for jr in range(len(pixel_ordering)):
            for imon,mon in enumerate(months):
                sort_fx = sort(fx[ob][jr,imon,:])
                med_fx[ir,imon] = np.nanmedian(fx[ob][ir,imon])
                rng_fx[ir,imon,0] = sort_fx[~isnp.nan(sort_fx)][1]
                rng_fx[ir,imon,1] = sort_fx[~isnp.nan(sort_fx)][-2]
            g = ax.imshow(med_fx[:,4:28],cmap=cm.RdBu_r,vmin=-10,vmax=4)
        ax.set_title(ob+': Monthly Fluxes (PgC per y)',fontsize=18)
        ax.set_xticks(range(24))
        ax.set_xticklabels(months[4:28])
        ax.set_yticks(np.arange(16))
        ax.set_yticklabels([pixel_names[ir] for ir in range(len(pixel_ordering))])
        colorbar(g,ax=ax)
        plt.savefig(plot_save_dir+'ensemble_statistics/'+ob+' monthly median pixel.pdf',bbox_inches='tight')
        plt.close()

    for iob,ob in enumerate(['LN','LG']):
        fig = plt.figure()
        ax = fig.add_plt.subplot(111)
        med_fx = np.nanmedian(fx[ob]-fx['IS'],2)
        rng_fx = np.zeros((len(pixel_ordering),len(months),2))
        for jr in range(len(pixel_ordering)):
            for imon,mon in enumerate(months):
                sort_fx = sort(fx[ob][jr,imon,:]-fx['IS'][jr,imon,:])
                rng_fx[ir,imon,0] = sort_fx[~isnp.nan(sort_fx)][1]
                rng_fx[ir,imon,1] = sort_fx[~isnp.nan(sort_fx)][-2]
            g = ax.imshow(med_fx[:,4:28],cmap=cm.seismic,vmin=-3,vmax=3)
        ax.set_title(ob+' - IS: Monthly Flux Diffs (PgC per y)',fontsize=16)
        ax.set_xticks(range(24))
        ax.set_xticklabels(months[4:28])
        ax.set_yticks(np.arange(16))
        ax.set_yticklabels([pixel_names[ir] for ir in range(len(pixel_ordering))])
        colorbar(g,ax=ax)
        plt.savefig(plot_save_dir+'ensemble_statistics/'+ob+'-IS difference monthly median pixel.pdf',bbox_inches='tight')
        plt.close()

def plot_monthly_median_panel_by_ob():
    for ir in region_plot_inds:
        reg = region_names[ir]
        fx = dict.fromkeys(ob_sets)
        for iob,ob in enumerate(ob_sets):
            fx[ob] = np.nan*np.zeros((len(months),len(groups)))
            for igp,gp in enumerate(groups):
                fx[ob][:,igp] = fluxes[ob][gp][tp][:,ir]
                if np.nanmax(fx[ob][:,igp] > 100): pdb.set_trace()

        #monthly medians with time series from different obs in separate panels
        fig = plt.figure(figsize=(13,12))
        fig.suptitle(reg,fontsize=22)
        gs = plt.GridSpec(3,2)
        ax = fig.add_plt.subplot(111)
        reg_min = 99999
        reg_max = -99999
        p = []
        for iob,ob in enumerate(ob_sets):
            med_fx = np.zeros(len(months))
            rng_fx = np.zeros((len(months),2))
            for imon,mon in enumerate(months):
                sort_fx = sort(fx[ob][imon,:])
                med_fx[imon] = np.nanmedian(fx[ob][imon])
                rng_fx[imon,0] = sort_fx[~isnp.nan(sort_fx)][1]
                rng_fx[imon,1] = sort_fx[~isnp.nan(sort_fx)][-2]
            reg_min = np.nanmin((np.nanmin(rng_fx[:,0]),reg_min))
            reg_max = np.nanmax((np.nanmax(rng_fx[:,1]),reg_max))
        for iob,ob in enumerate(ob_sets):
            ax = plt.subplot(gs[iob//2,iob%2])
            med_fx = np.zeros(len(months))
            rng_fx = np.zeros((len(months),2))
            for imon,mon in enumerate(months):
                sort_fx = sort(fx[ob][imon,:])
                med_fx[imon] = np.nanmedian(fx[ob][imon])
                rng_fx[imon,0] = sort_fx[~isnp.nan(sort_fx)][1]
                rng_fx[imon,1] = sort_fx[~isnp.nan(sort_fx)][-2]
            ax.plot(np.arange(24),med_fx[:],color=styles[ob][0])
            if ob == 'Prior':
                ax.plot(np.arange(24),rng_fx[:,0],'--k')
                ax.plot(np.arange(24),rng_fx[:,1],'--k')
            else:
                ax.fill_between(np.arange(24),rng_fx[:,0],rng_fx[:,1],color=styles[ob][0],alpha=0.3)
                ax.set_ylim([reg_min,reg_max])
        #Monthly labels
            [y0,y1] = ax.get_ylim()
            [x0,x1] = ax.get_xlim()
            ax.set_aspect(0.5*(x1-x0)/(y1-y0))
            ax.set_xticks(range(len(months)))
            ax.set_xticklabels(months[:],fontsize=16)
            ax.set_xlim([0,24])
            labels = ax.get_yticklabels()
            for l in labels:
                l.set_fontsize(18)
            ax.plt.grid(axis='y')
            ax.set_title(ob+': Monthly Fluxes (PgC per y)',fontsize=18)
            ax.set_ylabel('Flux (PgC per y)',fontsize=18)
            #ax.text(21,monthly_reg_min+0.1*(monthly_reg_max-monthly_reg_min),ob_names[iob],fontsize=32,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})

            fig.tight_layout(rect=[0, 0.08, 1, 0.96])
        plt.savefig(plot_save_dir+'ensemble_statistics/'+reg+' monthly median by ob.png',bbox_inches='tight')
        plt.close()

def plot_mean_panel(): 
    for ir in region_plot_inds: 

        reg = region_names[ir]
        fig = plt.figure(figsize=(16,6))
        fig.suptitle(reg,fontsize=22)
#        gs = plt.GridSpec(2,3)
        gs = plt.GridSpec(1,4)
        gs.update(wspace=0.1, hspace=0.01)
        ax = plt.subplot(gs[0,0])
        ax2 = plt.subplot(gs[0,1:])
        #m.drawcoastlines()
        #m.contourf(x,y,masks[ir].sum(0)>0,array([0.5,1.5]),cmap=cm.Blues)
        #ax2 = plt.subplot(gs[0,1:])
        #ax3 = plt.subplot(gs[0,2])
        fx = dict.fromkeys(ob_sets)
        for iob,ob in enumerate(ob_sets):
            fx[ob] = np.nan*np.zeros((len(months),len(groups)))
            for igp,gp in enumerate(groups):
                fx[ob][:,igp] = fluxes[ob][gp][tp][:,ir]/12.
                if np.nanmax(fx[ob][:,igp] > 100): pdb.set_trace()

#        reg_min = 99999
#        reg_max = -99999
#        for j in np.arange(1.5,2*len(ob_sets)-1,4):
#            ax.axvspan(j,j+2,alpha=0.1,color='grey')

        p = []
        for iob,ob in enumerate(ob_sets):
            mean_fx = np.zeros(len(months))
            med_fx = np.zeros(len(months))
            rng_fx = np.zeros((len(months),2))
            for imon,mon in enumerate(months):
                sort_fx = sort(fx[ob][imon,:])
                mean_fx[imon] = np.nanmean(fx[ob][imon])
                med_fx[imon] = np.nanmedian(fx[ob][imon])
                rng_fx[imon,0] = np.nanmean(fx[ob][imon])-np.nanstd(fx[ob][imon])
                rng_fx[imon,1] = np.nanmean(fx[ob][imon])+np.nanstd(fx[ob][imon])
            ax2.plot(np.arange(len(months)),mean_fx,color=styles[ob][0])
            ax2.fill_between(np.arange(len(months)),rng_fx[:,0],rng_fx[:,1],color=styles[ob][0],alpha=0.3)
            ax.bar(iob,2*np.nanstd(np.nanmean(fx[ob],axis=0)*12),bottom=np.nanmean(fx[ob]*12)-np.nanstd(np.nanmean(fx[ob]*12,axis=0)),color=styles[ob][0],zorder=2,alpha=0.2,edgecolor='k')
            ax.plot([iob-0.4,iob+0.4],np.nanmean(mean_fx*12)*np.ones(2),':',color=styles[ob][0])
            g = ax.plot([iob-0.4,iob+0.4],np.nanmedian(np.nanmean(fx[ob]*12,axis=0))*np.ones(2),color=styles[ob][0])
            p.append(g[0])

        #Monthly labels
        [x0,x1] = ax2.get_xlim()
        [y0,y1] = ax2.get_ylim()
        ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
        ax2.set_xticks(range(len(months)))
        ax2.set_xticklabels(months,fontsize=14)
        ax2.set_xlim([0,len(months)-1])
        ax2.yaxis.tick_right()
        lb = ax2.get_yticks()
        ax2.set_yticklabels([('%4.2f')%(l) for l in lb],fontsize=18)

        labels = ax2.get_yticklabels()
        for l in labels:
            l.set_fontsize(14)

        ax2.plt.grid(axis='y')
        ax2.set_title('Monthly Mean Fluxes (PgC per month)')
        ax2.set_ylabel('Flux (PgC per month)',fontsize=14)
        ax2.yaxis.set_label_position('right')
        ax2.legend(ob_sets,loc='lower left',ncol=4)
        #Annual Bar Labels
        [x0,x1] = ax.get_xlim()
        [y0,y1] = ax.get_ylim()
        #ax.set_aspect(1.0*(x1-x0)/(y1-y0))
        ax.set_xticks(np.arange(0,len(ob_sets),1))
        ax.set_xticklabels(ob_sets,fontsize=14)
        ax.set_title('Annual Flux (PgC per y)')
        lb = ax.get_yticks()
        ax.set_yticklabels([('%4.2f')%(l) for l in lb],fontsize=14)

        labels = ax.get_yticklabels()
        for l in labels:
            l.set_fontsize(14)

        ax.legend(p,ob_sets,loc='best',ncol=2)
        #ax.set_ylim([reg_min-0.1*abs(reg_min),reg_max+0.1*abs(reg_max)])
        ax.set_ylabel('Flux (PgC per y)',fontsize=14)
        ax.plt.grid(axis='y',zorder=-100)
        #fig.tight_layout(rect=[0, 0.03, 1, 0.96])
        plt.savefig(plot_save_dir+'ensemble_statistics/'+reg+' mean panel.png',bbox_inches='tight')
        plt.close()

def plot_median_panel(): 
    for ir in region_plot_inds:

        reg = region_names[ir]
        fig = plt.figure(figsize=(20,6))
        fig.suptitle(reg,fontsize=22)
#        gs = plt.GridSpec(2,3)
        gs = plt.GridSpec(1,4)
        ax = plt.subplot(gs[0,0])
        ax2 = plt.subplot(gs[0,1:])
        #m.drawcoastlines()
        #m.contourf(x,y,masks[ir].sum(0)>0,array([0.5,1.5]),cmap=cm.Blues)
        #ax2 = plt.subplot(gs[0,1:])
        #ax3 = plt.subplot(gs[0,2])
        fx = dict.fromkeys(ob_sets)
        for iob,ob in enumerate(ob_sets):
            fx[ob] = np.nan*np.zeros((len(months),len(groups)))
            for igp,gp in enumerate(groups):
                fx[ob][:,igp] = fluxes[ob][gp][tp][:,ir]
                if np.nanmax(fx[ob][:,igp] > 100): pdb.set_trace()

        reg_min = 99999
        reg_max = -99999
        for j in np.arange(1.5,2*len(ob_sets)-1,4):
            ax.axvspan(j,j+2,alpha=0.1,color='grey')

        p = []
        for iob,ob in enumerate(ob_sets):
            med_fx = np.zeros(len(months))
            rng_fx = np.zeros((len(months),2))
            for imon,mon in enumerate(months):
                sort_fx = sort(fx[ob][imon,:])
                med_fx[imon] = np.nanmedian(fx[ob][imon])
                rng_fx[imon,0] = sort_fx[~isnp.nan(sort_fx)][1]
                rng_fx[imon,1] = sort_fx[~isnp.nan(sort_fx)][-2]
                fx_2015 = sort(np.nanmean(fx[ob][:12],axis=0))
                fx_2016 = sort(np.nanmean(fx[ob][12:24],axis=0))
            min_2015 = fx_2015[~isnp.nan(fx_2015)][1]
            max_2015 = fx_2015[~isnp.nan(fx_2015)][-2]
            min_2016 = fx_2016[~isnp.nan(fx_2015)][1]
            max_2016 = fx_2016[~isnp.nan(fx_2015)][-2]
            med_2015 = np.nanmedian(fx_2015)
            med_2016 = np.nanmedian(fx_2016)
            ax2.plot(np.arange(len(months)),med_fx,color=styles[ob][0])
            ax2.fill_between(np.arange(len(months)),rng_fx[:,0],rng_fx[:,1],color=styles[ob][0],alpha=0.3)
            ax.bar(2*iob,max_2015-min_2015,bottom=min_2015,color=styles[ob][0],zorder=2,alpha=0.2,edgecolor='k')
            g = ax.plot([2*iob-0.4,2*iob+0.4],med_2015*np.ones(2),color=styles[ob][0])
            p.append(g[0])
            ax.plot(2*iob*np.ones(len(fx_2016)),fx_2015,'.',color=styles[ob][0])
            ax.bar(2*iob+1,max_2016-min_2016,bottom=min_2016,color=styles[ob][0],zorder=2,alpha=0.2,edgecolor='k')
            ax.plot([2*iob+1-0.4,2*iob+1+0.4],med_2016*np.ones(2),color=styles[ob][0])
            ax.plot((2*iob+1)*np.ones(len(fx_2016)),fx_2016,'.',color=styles[ob][0])

            reg_min = np.nanmin((np.nanmin((np.nanmin(fx_2015),np.nanmin(fx_2016))),reg_min))
            reg_max = np.nanmax((np.nanmax((np.nanmax(fx_2015),np.nanmax(fx_2016))),reg_max))
        #Monthly labels
        [x0,x1] = ax2.get_xlim()
        [y0,y1] = ax2.get_ylim()
        ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
        ax2.set_xticks(range(len(months)))
        ax2.set_xticklabels(months)
        ax2.set_xlim([0,len(months)-1])
        ax2.plt.grid(axis='y')
        ax2.set_title('Monthly Median Fluxes (PgC per y)')
        ax2.set_ylabel('Flux (PgC per y)')
        ax2.legend(ob_sets,loc='lower left')
        #Annual Bar Labels
        [x0,x1] = ax.get_xlim()
        [y0,y1] = ax.get_ylim()
        ax.set_aspect(1.0*(x1-x0)/(y1-y0))
        ax.set_xticks(np.arange(0.5,2*len(ob_sets),2))
        ax.set_xticklabels(ob_sets)
        ax.set_title('2015 (left) and 2016 (right) Annual Flux (PgC per y)')
        ax.legend(p,ob_sets,loc='best')
        ax.set_ylim([reg_min-0.1*abs(reg_min),reg_max+0.1*abs(reg_max)])
        ax.set_ylabel('Flux (PgC per y)')
        ax.plt.grid(axis='y',zorder=-100)
        fig.tight_layout(rect=[0, 0.03, 1, 0.96])
        plt.savefig(plot_save_dir+'ensemble_statistics/'+reg+' median panel.png',bbox_inches='tight')
        plt.close()

def plot_cov_ellipse(cov, mean, ax=None, n_std=1.0, **kwargs):
    from matplotlib.patches import Ellipse
    if ax is None:
        ax = plt.gca()
    vals, vecs = np.linalg.eigh(cov)
    order = vals.argsort()[::-1]
    vals, vecs = vals[order], vecs[:, order]
    width, height = 2 * n_std * np.sqrt(vals)
    angle = np.degrees(np.arctan2(*vecs[:,0][::-1]))
    ell = Ellipse(xy=mean, width=width, height=height,
                  angle=angle, **kwargs)
    ax.add_patch(ell)
    ax.autoscale_view() 
    return ell

def plot_diver_down(fluxes=None,split_name='lat_band',plot_save_dir=None,title=None):
    fx = dict.fromkeys(ob_sets)
    if split_name == 'lat_band':
        regions_list = ['NH Ext','Tropics','SH Ext']
    elif split_name == 'lat_band_land':
        regions_list = ['NH Ext Land','Tropical Land','SH Ext Land']
    reg_num = np.zeros(len(regions_list),'int')
    for ir,reg in enumerate(regions_list):
        reg_num[ir] = where([regi == reg for regi in region_names])[0]

    for iex,expt in enumerate(ob_sets):
        fx[expt] = dict.fromkeys(regions_list)
        for ir,reg in enumerate(regions_list):
            fx[expt][reg] = np.array([fluxes[expt][gp]['net'][:,region_list[reg_num[ir]]].mean() for gp in groups if ~isnp.nan(fluxes[expt][gp]['net'][:,region_list[reg_num[ir]]].mean())])
    if split_name in ['land_ocean','north_south']:
        reg1 = regions_list[1] 
        reg2 = regions_list[2]
        reg1_label = region_names_list[1]+' (PgC per y)'
        reg2_label = region_names_list[2]+' (PgC per y)'
        fig = plt.figure()
        ax = fig.add_plt.subplot(111)
        xl = [999,-999]
        yl = [999,-999]
        for iex,expt in enumerate(ob_sets):
            xvec = fx[expt][reg1]
            yvec = fx[expt][reg2]
            x = xvec.mean()
            y = yvec.mean()
            covr = np.cov(xvec,yvec)#dot(xp.T,xp)/(n_samples-1)
            wd,ht,ang,ell = plot_cov_ellipse(covr,[x,y],ax=ax,fc=styles[names[iex]][0],a=0.1,volume=0.5)
            rad_x = max((abs(ht*sin(ang*pi/180.)),abs(wd*cos(ang*pi/180.))))/2
            rad_y = max((abs(wd*sin(ang*pi/180.)),abs(ht*cos(ang*pi/180.))))/2
            plot(x,y,'o',color=styles[names[iex]][0])
            xl[0] = min((xl[0],x-rad_x))
            yl[0] = min((yl[0],y-rad_y))
            xl[1] = max((xl[1],x+rad_x))
            yl[1] = max((yl[1],y+rad_y))
        ax.set_xlabel(reg1_label)
        ax.set_ylabel(reg2_label)
        ax.set_ylim(yl)
        ax.set_xlim(xl)
        ax.legend(names,loc='best')
        grid()
        plt.savefig(plotdir+'/'+regions+'_'+reg1+'_vs_'+reg2+'_diver_down.pdf',bbox_inches='tight')
        plt.close()

    if split_name in ['lat_band','lat_band_land']:

        #North + Trop vs South
        reg1 = regions_list[0] 
        reg2 = regions_list[1]
        reg3 = regions_list[2]
        reg1_n = regions_list[0]
        reg2_n = regions_list[1]
        reg3_n = regions_list[2]
        fig = plt.figure()
        ax = fig.add_plt.subplot(111)
        xl = [999,-999]
        yl = [999,-999]
        for iex,expt in enumerate(ob_sets):
            yvec = fx[expt][reg1]+fx[expt][reg2]
            xvec = fx[expt][reg3]
            x = mean(xvec)
            y = mean(yvec)
            covr = cov(xvec,yvec)#dot(xp.T,xp)/(n_samples-1)
            wd,ht,ang,ell = plot_cov_ellipse(covr,[x,y],ax=ax,fc=styles[expt][0],a=0.1,volume=0.90)
            rad_x = max((abs(ht*sin(ang*pi/180.)),abs(wd*cos(ang*pi/180.))))/2
            rad_y = max((abs(wd*sin(ang*pi/180.)),abs(ht*cos(ang*pi/180.))))/2
            plot(x,y,'o',color=styles[expt][0])
            xl[0] = min((xl[0],x-1.5*rad_x))
            yl[0] = min((yl[0],y-1.5*rad_y))
            xl[1] = max((xl[1],x+1.5*rad_x))
            yl[1] = max((yl[1],y+1.5*rad_y))

        ax.set_ylabel(reg1_n+' + '+reg2_n+' (PgC per y)')
        ax.set_xlabel(reg3_n+' (PgC per y)')
        ax.set_xlim(xl)
        ax.set_ylim(yl)
        ax.legend(ob_sets,loc='best')
        grid()
        plt.savefig('ensemble_statistics/'+reg1+'_'+reg2+'_vs_'+reg3+'_diver_down.pdf',bbox_inches='tight')

        #SH + Trop vs NH
        fig = plt.figure()
        ax = fig.add_plt.subplot(111)
        xl = [999,-999]
        yl = [999,-999]
        for iex,expt in enumerate(ob_sets):
            yvec = fx[expt][reg1]
            xvec = fx[expt][reg2]+fx[expt][reg3]
            x = mean(xvec)
            y = mean(yvec)
            covr = cov(xvec,yvec)#dot(xp.T,xp)/(n_samples-1)
            wd,ht,ang,ell = plot_cov_ellipse(covr,[x,y],ax=ax,fc=styles[expt][0],a=0.1,volume=0.5)
            rad_x = max((abs(ht*sin(ang*pi/180.)),abs(wd*cos(ang*pi/180.))))/2
            rad_y = max((abs(wd*sin(ang*pi/180.)),abs(ht*cos(ang*pi/180.))))/2
            plot(x,y,'o',color=styles[expt][0])
            xl[0] = min((xl[0],x-1.5*rad_x))
            yl[0] = min((yl[0],y-1.5*rad_y))
            xl[1] = max((xl[1],x+1.5*rad_x))
            yl[1] = max((yl[1],y+1.5*rad_y))
        ax.set_ylabel(reg1_n+' (PgC per y)')
        ax.set_xlabel(reg2_n+' + '+reg3_n+' (PgC per y)')
        ax.set_xlim(xl)
        ax.set_ylim(yl)
        ax.legend(ob_sets,loc='best')
        grid()
        plt.savefig(plot_save_dir+'ensemble_statistics/'+reg1+'_vs_'+reg2+'_'+reg3+'_diver_down.pdf',bbox_inches='tight')

def plot_region_correlation():

    for iob,ob in enumerate(ob_sets):
        if ob == 'Prior': continue
        reg_cr = np.zeros((len(region_names),len(region_names)))
        for ir in region_plot_inds:
            fx_reg_i = np.array([fluxes[ob][gp][tp][:,ir].mean(0)-fluxes['Prior'][gp][tp][:,ir].mean(0) for gp in groups])
            for jr in region_plot_inds:
                fx_reg_j = np.array([fluxes[ob][gp][tp][:,jr].mean(0)-fluxes['Prior'][gp][tp][:,jr].mean(0) for gp in groups])
                reg_cr[ir,jr] = corrcoef(fx_reg_i,fx_reg_j)[0,1]
        fig = plt.figure()
        ax = fig.add_plt.subplot(111)
        bounds = np.array([-1,-0.5,-0.3,0.3,0.5,1])
        ticks = np.array([-1,-0.5,-0.3,0.3,0.5,1])#bounds[:-1]+0.5*diff(bounds)
        cmap = cm.RdBu_r
        norm = clrs.BoundaryNorm(bounds,cmap.N)
        plot_inds = range(16)
        p = ax.pcolormesh(reg_cr[:16,:16],vmin=-1,vmax=1,cmap=cmap,norm=norm)
        fig.colorbar(p,norm=norm,boundaries=bounds,aspect=20,ticks=ticks)
        ax.set_title(ob+' Region Correlations')
        ax.set_xticks(np.arange(0.5,len(pixel_names[:16])+1))
        ax.set_xticklabels(pixel_names[:16],rotation=90)
        ax.set_yticks(np.arange(0.5,len(region_names[:16])+1))
        ax.set_yticklabels(pixel_names[:16])
        fig.plt.savefig('ensemble_statistics/'+ob+'_region_corr.png',bbox_inches='tight')

        f1 = open(ob+'_region_corr.txt','w')
        f2 = open(ob+'_region_anticorr.txt','w')
        for ir in region_plot_inds:
            out_line_1 = pixel_names[ir]+': '
            out_line_2 = pixel_names[ir]+': '
            for jr in region_plot_inds:
                if reg_cr[ir,jr] >= 0.49: out_line_1 = out_line_1+('%s%4.2f%s')%(pixel_names[jr]+'(',reg_cr[ir,jr],') ')
                if reg_cr[ir,jr] <= -0.49: out_line_2 = out_line_2+('%s%5.2f%s')%(pixel_names[jr]+'(',reg_cr[ir,jr],') ')
            f1.write(out_line_1+'\n')
            f2.write(out_line_2+'\n')
        f1.plt.close()
        f2.plt.close()

def plot_lat_gradient_vs_insitu():
    nh_sites = ['alt','brw','cba','ice','shm','sum','zep']
    tr_sites = ['asc','ask','gmi','mlo','rpb','smo','sey']
    types = ['_surface-flask_1_representative']
    fig = plt.figure()
    fig2 = plt.figure()
    ax = fig.add_plt.subplot(111)
    ax2 = fig2.add_plt.subplot(111)
    for iob,ob in enumerate(ob_sets):
        if ob == 'Prior': continue
        fid_is = Dataset('../validation/'+ob+'_surface_stats.nc4')
        gp_names = fid_is['model_names'][:]
        for igp,gp in enumerate(groups):
            gp_ind = where(gp_names == gp)[0]
            nh_fx = fluxes[ob][gp]['net'][:,28:30].mean(1)
            tr_fx = fluxes[ob][gp]['net'][:,30:32].mean(1)
            nh_mod_mx = 0.
            tr_mod_mx = 0.
            nh_obs_mx = 0.
            tr_obs_mx = 0.
            nh_obs_std = 0.
            tr_obs_std = 0.
            nh_count = 0
            tr_count = 0
            nh_data_names = [st+types[0] for st in nh_sites]
            tr_data_names = [st+types[0] for st in tr_sites]
            for gp_nm in fid_is.groups.keys():
                ob_gp = fid_is[gp_nm]
                if gp_nm in nh_data_names:
                    nh_mod_mx += ob_gp['modeled_mean'][:][gp_ind]#*int(ob_gp.nsamples)
                    nh_obs_mx += ob_gp['obs_mean'][:][0]#*int(ob_gp.nsamples)
                    nh_obs_std += ob_gp['obs_std'][:][0]**2/float(ob_gp.nsamples)
                    nh_count += 1.#int(ob_gp.nsamples)
                    ax2.plot(igp,ob_gp['modeled_mean'][:][gp_ind],'o',color=styles[ob][0])
                    ax2.plot(igp,ob_gp['obs_mean'][:][gp_ind],'o',color=styles[ob][0])
                if gp_nm in tr_data_names:
                    tr_mod_mx += ob_gp['modeled_mean'][:][gp_ind]#*int(ob_gp.nsamples)
                    tr_obs_mx += ob_gp['obs_mean'][:][0]#*int(ob_gp.nsamples)
                    nh_obs_std += ob_gp['obs_std'][:][0]**2/float(ob_gp.nsamples)
                    tr_count += 1.#int(ob_gp.nsamples)
                    ax2.plot(igp,ob_gp['modeled_mean'][:][gp_ind],'*',color='k',fillstyle='none')
                    ax2.plot(igp,ob_gp['obs_mean'][:][gp_ind],'s',color='k',fillstyle='none')
            #pdb.set_trace()
            if nh_count == 0 or tr_count == 0: continue
            nh_mod_mx /= float(nh_count)
            nh_obs_mx /= float(nh_count)
            nh_obs_std = sqrt(nh_obs_std)/float(nh_count)
            tr_mod_mx /= float(tr_count)
            tr_obs_mx /= float(tr_count)
            tr_obs_std = sqrt(tr_obs_std)/float(tr_count)
            #grad_obs_std += (nh_obs_mx-tr_obs_mx)
            #ax2.plot(igp,nh_mod_mx,'o',color=styles[ob][0])
            #ax2.plot(igp,tr_mod_mx,'o',color=styles[ob][0],fillstyle='none')
            #ax2.plot(igp,nh_obs_mx,'*',color='k')
            #ax2.plot(igp,tr_obs_mx,'s',color='k')
            ax.plot(nh_mod_mx-tr_mod_mx,nh_fx.mean(),'o',color=styles[ob][0])
            ax.plot(nh_mod_mx-tr_mod_mx,tr_fx.mean(),'o',color=styles[ob][0],fillstyle='none')
    ax.plot((nh_obs_mx-tr_obs_mx)*np.ones(2),np.array([-3,3]),'k')
    ax.axvspan(nh_obs_mx-tr_obs_mx-0.5,nh_obs_mx-tr_obs_mx+0.5,color='grey',alpha=0.1)
    ax.set_ylim([-3,3])
    ax.set_ylabel('Posterior Fluxes (PgC per year)')
    ax.set_xlabel('Delta CO2 (40N-80N)-(20S-20N) (ppm)')
    fig.plt.savefig(plot_save_dir+'ensemble_statistics/houweling_fig9.png',bbox_inches='tight')

def plot_long_term_flux_with_models(ir=0,annual_flux_bnds=[],monthly_flux_bnds=[],flux_cats=['net'],models=['LoFi']):

    plot_save_dir = plot_save_dir+'iav/'
    os.makedirs(plot_save_dir,exist_ok=True)
    reg = region_names[ir]
    print(reg)
    if (len(annual_flux_bnds) == 0)*(len(monthly_flux_bnds) == 0):
        a_reg_min = 99999
        a_reg_max = -99999
        m_reg_min = 99999
        m_reg_max = -99999
        for iob,ob in enumerate(['IS','LNLG']):
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][gp][tp][:,ir]
                if len(fx) == 1: continue
                fx_a = np.zeros(4)
                for iyr in range(4):
                    fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
                fx_f = fx.copy()
                for i in range(1,47):
                    fx_f[i] = fx[i-1:i+2].mean()
                fx = fx_f[:]
                m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
                m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
                a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
                a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
            

    if len(annual_flux_bnds) > 0: [a_reg_min,a_reg_max] = [annual_flux_bnds[0],annual_flux_bnds[1]]
    if len(monthly_flux_bnds) > 0: [m_reg_min,m_reg_max] = [monthly_flux_bnds[0],monthly_flux_bnds[1]]

    fig = plt.figure()
    ax = fig.add_plt.subplot(111)
    p = []
    lg = []
    hatches = []
    
    if 'LoFi' in models:
        g = ax.bar(1,1,color='white',edgecolor='k')
        p.append(g)
        lg.append('LoFi')
        hatches.append('')
    if 'CT2019' in models:
        g = ax.bar(1,1,color='white',hatch='/',edgecolor='k')
        p.append(g)
        lg.append('CT2019')
        hatches.append('//')
    if 'SiB4' in models:
        g = ax.bar(1,1,color='white',hatch='\\\\',edgecolor='k')
        p.append(g)
        lg.append('SiB4')
        hatches.append('\\\\')
    if 'Landschutzer' in models:
        g = ax.bar(1,1,color='white',hatch='xxx',edgecolor='k')
        p.append(g)
        lg.append('Landsch')
        hatches.append('xxx')
    if 'bio' in flux_cats:
        g = ax.bar(1,1,color='green')
        p.append(g)
        lg.append('Bio')
    if 'fire' in flux_cats:
        g = ax.bar(1,1,color='red')
        p.append(g)
        lg.append('Fire')
    if 'ocean' in flux_cats:
        g = ax.bar(1,1,color='blue')
        p.append(g)
        lg.append('Ocean')

    g = ax.bar(1,1,color='tab:orange')
    p.append(g)
    lg.append('IS')
    g = ax.bar(1,1,color='tab:blue')
    p.append(g)
    lg.append('LNLG')
    plt.close()

    #models = ['LoFi','CT2019','SiB4']
    marker = ['s','o','x']
    ls = ['-',':','--','-.']
    fig = plt.figure(figsize=(8,10))
    gs = plt.GridSpec(2,1,wspace=0.001,hspace=0.002)
    ax = plt.subplot(gs[1,0])
    ax2 = plt.subplot(gs[0,0])
    #ax3 = ax.twinx()#plt.subplot(gs[2,0])
    for iyr in range(0,9,2):
        ax2.axvspan(iyr*(2*len(groups)+len(models)),(iyr+1)*(2*len(groups)+len(models)),alpha=0.1,color='grey')
        ax.axvspan(12*iyr,12*(iyr+1),alpha=0.1,color='grey')
#    for isn in range(0,40,2):
#        ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

    lb = []
#    lb.extend(['LoFi bio','LoFi ocean','LoFi fire'])
#    lb.extend(['CT2019 bio','CT2019 ocean','CT2019 fire'])

    plot_color = {'bio':'green','ocean':'blue','fire':'red','land':'black','net':'black'}
    igp =0
    for imd,md in enumerate(models):
        for flux_cat in flux_cats:
            linewidth=1
            fl = True
            if flux_cat == 'net' or flux_cat == 'land': 
                fl = False
                linewidth = 3
            if md == 'SiB4': 
                linewidth=1
                if not(flux_cat == 'bio' or flux_cat == 'net' or flux_cat == 'land'): continue
            if md == 'Landschutzer': 
                linewidth=1
                if not(flux_cat == 'ocean' or flux_cat == 'net'): continue

            lb.append(md+': '+flux_cat)
            fx = fluxes[md][flux_cat][120:,ir]
            fx_a = np.zeros(9)
            for iyr in range(9):
                fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
            fx_f = fx.copy()
            for i in range(1,107):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]
            for iyr in range(9):
                ax2.bar(iyr*(2*len(groups)+len(models))+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),linewidth=linewidth,edgecolor='k',fill=fl,facecolor=plot_color[flux_cat],hatch=hatches[imd],zorder=2)
            ax.plot(np.arange(9*12),fx,lw=linewidth,ls=ls[imd],color=plot_color[flux_cat])
        igp += 1

    for iob,ob in enumerate(['IS','LNLG']):
        for igp,gp in enumerate(groups):
            jgp = igp + iob + len(models)
            fx = fluxes[ob][gp][tp][:,ir]
            if fluxes[ob][gp][tp].shape[0] == 1: continue
            lb.append(gp)
            fx_f = fx.copy()
            for i in range(1,47):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]

            for iyr in range(4):
                ax2.bar((5+iyr)*(2*len(groups)+len(models))+jgp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[ob][0],zorder=2)
            lw = 1
            if gp == 'EnsMean': lw = 3
            ax.plot(np.arange(5*12,9*12),fx,color=styles[ob][0],lw=lw)

    ylim = max((abs(m_reg_min),abs(m_reg_max)))
    ax.set_ylim([m_reg_min,m_reg_max])
    [x0,x1] = ax.get_xlim()
    [y0,y1] = ax.get_ylim()
    ax.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax.set_xticks(range(6,12*9,12))
    ax.set_xticklabels(range(2010,2019,1))
    ax.set_ylabel(r'Monthly Flux (PgC y$^{-1}$)',fontsize=14)
    
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    ax.plt.grid(axis='y')
    ax.legend(lb[:2*len(flux_cats)+1],loc='upper left',ncol=3)

    ylim = max((abs(a_reg_min),abs(a_reg_max)))
    ax2.set_ylim([a_reg_min,a_reg_max])
    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax2.set_ylabel(r'Annual Flux (PgC y$^{-1}$)',fontsize=14)
    ax2.plt.grid(axis='y',zorder=3)
    ax2.set_title(reg,fontsize=22)
    ax2.set_xticks(np.arange((2*len(groups)+len(models))/2,9*(2*len(groups)+len(models)),(2*len(groups)+len(models))))
    ax2.set_xticklabels(range(2010,2019,1))#['2015','2016','2017','2018'],fontsize=16)
    ax2.legend(p,lg,ncol=4)
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)

    fig.tight_layout()
    plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_panel.png',bbox_inches='tight')

def plot_flux_panel_with_models(ir=0,annual_flux_bnds=[],monthly_flux_bnds=[],flux_cats=['net'],models=['LoFi'],groups=['EnsMean'],plot_suffix=''):

    plot_save_dir = plot_save_dir+'iav/'
    os.makedirs(plot_save_dir,exist_ok=True)
    reg = region_names[ir]
    print(reg)
    if (len(annual_flux_bnds) == 0)*(len(monthly_flux_bnds) == 0):
        a_reg_min = 99999
        a_reg_max = -99999
        m_reg_min = 99999
        m_reg_max = -99999
        for iob,ob in enumerate(['IS','LNLG']):
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][gp][tp][:,ir]
                if len(fx) == 1: continue
                fx_a = np.zeros(4)
                for iyr in range(4):
                    fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
                fx_f = fx.copy()
                for i in range(1,47):
                    fx_f[i] = fx[i-1:i+2].mean()
                fx = fx_f[:]
                m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
                m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
                a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
                a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
            

    if len(annual_flux_bnds) > 0: [a_reg_min,a_reg_max] = [annual_flux_bnds[0],annual_flux_bnds[1]]
    if len(monthly_flux_bnds) > 0: [m_reg_min,m_reg_max] = [monthly_flux_bnds[0],monthly_flux_bnds[1]]

    all_hatches = ['/','\\','x','//','\\\\','xx','///','\\\\\\','xxx']
    fig = plt.figure()
    ax = fig.add_plt.subplot(111)
    p = []
    lg = []
    hatches = []
    for imd,md in enumerate(models):
        g = ax.bar(1,1,color='white',edgecolor='k',hatch=all_hatches[imd])
        p.append(g)
        lg.append(md)
        hatches.append(all_hatches[imd])

#    if 'LoFi' in models:
#        g = ax.bar(1,1,color='white',edgecolor='k')
#        p.append(g)
#        lg.append('LoFi')
#        hatches.append('')
#    if 'CT2019' in models:
#        g = ax.bar(1,1,color='white',hatch='/',edgecolor='k')
#        p.append(g)
#        lg.append('CT2019')
#        hatches.append('//')
#    if 'SiB4' in models:
#        g = ax.bar(1,1,color='white',hatch='\\\\',edgecolor='k')
#        p.append(g)
#        lg.append('SiB4')
#        hatches.append('\\\\')
#    if 'Landschutzer' in models:
#        g = ax.bar(1,1,color='white',hatch='xxx',edgecolor='k')
#        p.append(g)
#        lg.append('Landsch')
#        hatches.append('xxx')
    if 'bio' in flux_cats:
        g = ax.bar(1,1,color='green')
        p.append(g)
        lg.append('Bio')
    if 'fire' in flux_cats:
        g = ax.bar(1,1,color='red')
        p.append(g)
        lg.append('Fire')
    if 'ocean' in flux_cats:
        g = ax.bar(1,1,color='blue')
        p.append(g)
        lg.append('Ocean')
    if len(groups) > 0:
        g = ax.bar(1,1,color='tab:orange')
        p.append(g)
        lg.append('IS')
        g = ax.bar(1,1,color='tab:blue')
        p.append(g)
        lg.append('LNLG')
    plt.close()

    #models = ['LoFi','CT2019','SiB4']
    marker = ['s','o','x','+','^']
    ls = ['-',':','--','-.',' ']
    fig = plt.figure(figsize=(8,10))
    gs = plt.GridSpec(2,1,wspace=0.001,hspace=0.002)
    ax = plt.subplot(gs[1,0])
    ax2 = plt.subplot(gs[0,0])
    #ax3 = ax.twinx()#plt.subplot(gs[2,0])
    for iyr in range(0,9,2):
        ax2.axvspan(iyr*(2*len(groups)+len(models)),(iyr+1)*(2*len(groups)+len(models)),alpha=0.3,color='grey')
        ax.axvspan(12*iyr,12*(iyr+1),alpha=0.1,color='grey')
#    for isn in range(0,40,2):
#        ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

    lb = []
#    lb.extend(['LoFi bio','LoFi ocean','LoFi fire'])
#    lb.extend(['CT2019 bio','CT2019 ocean','CT2019 fire'])

    plot_color = {'bio':'green','ocean':'blue','fire':'red','land':'black','net':'black'}
    igp =0
    for imd,md in enumerate(models):
        for flux_cat in flux_cats:
            linewidth=1
            fl = True
            line_color='k'
            if flux_cat == 'net' or flux_cat == 'land': 
                fl = False
                linewidth = 1
                line_color='orange'
            if md == 'SiB4': 
                linewidth=1
                if not(flux_cat == 'bio' or flux_cat == 'net' or flux_cat == 'land'): continue
            if md == 'Landschutzer': 
                linewidth=1
                if not(flux_cat == 'ocean' or flux_cat == 'net'): continue

            lb.append(md+': '+flux_cat)
            fx = fluxes[md][flux_cat][:,ir]
            fx_a = np.zeros(9)
            for iyr in range(9):
                fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
            fx_f = fx.copy()
            for i in range(1,107):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]
            for iyr in range(9):
                ax2.bar(iyr*(2*len(groups)+len(models))+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),linewidth=linewidth,edgecolor=line_color,fill=fl,facecolor=plot_color[flux_cat],hatch=hatches[imd],zorder=2)
            ax.plot(np.arange(9*12),fx,lw=linewidth,ls=ls[imd],color=plot_color[flux_cat])
        igp += 1

    for iob,ob in enumerate(['IS','LNLG']):
        for igp,gp in enumerate(groups):
            jgp = igp + iob + len(models)
            fx = fluxes[ob][gp][tp][:,ir]
            if fluxes[ob][gp][tp].shape[0] == 1: continue
            lb.append(gp)
            fx_f = fx.copy()
            for i in range(1,47):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]

            for iyr in range(4):
                ax2.bar((5+iyr)*(2*len(groups)+len(models))+jgp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[ob][0],zorder=2)
            lw = 1
            if gp == 'EnsMean': lw = 3
            ax.plot(np.arange(5*12,9*12),fx,color=styles[ob][0],lw=lw)

    ylim = max((abs(m_reg_min),abs(m_reg_max)))
    ax.set_ylim([m_reg_min,m_reg_max])
    [x0,x1] = ax.get_xlim()
    [y0,y1] = ax.get_ylim()
    ax.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax.set_xticks(range(6,12*9,12))
    ax.set_xticklabels(range(2010,2019,1))
    ax.set_ylabel(r'Monthly Flux (PgC y$^{-1}$)',fontsize=14)
    
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    ax.plt.grid(axis='y')
    ax.legend(lb[:2*len(flux_cats)+1],loc='upper left',ncol=3)

    ylim = max((abs(a_reg_min),abs(a_reg_max)))
    ax2.set_ylim([a_reg_min,a_reg_max])
    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax2.set_ylabel(r'Annual Flux (PgC y$^{-1}$)',fontsize=14)
    ax2.plt.grid(axis='y',zorder=3)
    ax2.set_title(reg,fontsize=22)
    ax2.set_xticks(np.arange((2*len(groups)+len(models))/2,9*(2*len(groups)+len(models)),(2*len(groups)+len(models))))
    ax2.set_xticklabels(range(2010,2019,1))#['2015','2016','2017','2018'],fontsize=16)
    ax2.legend(p,lg,ncol=4)
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)

    fig.tight_layout()
    plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_panel'+plot_suffix+'.png',bbox_inches='tight')

def plot_annual_flux_with_models(ir=0,annual_flux_bnds=[],monthly_flux_bnds=[],flux_cats=['net'],models=['LoFi'],groups=['EnsMean'],plot_suffix=''):

    plot_save_dir = plot_save_dir+'iav/'
    os.makedirs(plot_save_dir,exist_ok=True)
    reg = region_names[ir]
    print(reg)
    if len(annual_flux_bnds) == 0:
        a_reg_min = 99999
        a_reg_max = -99999
        for iob,ob in enumerate(['IS','LNLG']):
            for igp,gp in enumerate(groups):
                fx = fluxes[ob][gp][tp][:,ir]
                if len(fx) == 1: continue
                fx_a = np.zeros(4)
                for iyr in range(4):
                    fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
                a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
                a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
    else:
        [a_reg_min,a_reg_max] = [annual_flux_bnds[0],annual_flux_bnds[1]]

    fig = plt.figure()
    ax = fig.add_plt.subplot(111)
    p = []
    lg = []
    x = np.array([0,1])
    y = np.array([0,1])
    if 'bio' in flux_cats:
        g = ax.plot(x,y,color='green')
        p.append(g[0])
        lg.append('Bio')
    if 'gpp' in flux_cats:
        g = ax.plot(x,y,color='lightgreen')
        p.append(g[0])
        lg.append('GPP')
    if 're' in flux_cats:
        g = ax.plot(x,y,color='firebrick')
        p.append(g[0])
        lg.append('Re')
    if 'fire' in flux_cats:
        g = ax.plot(x,y,color='red')
        p.append(g[0])
        lg.append('Fire')
    if 'ocean' in flux_cats:
        g = ax.plot(x,y,color='blue')
        p.append(g[0])
        lg.append('Ocean')
    if 'land' in flux_cats:
        g = ax.plot(x,y,color='orange')
        p.append(g[0])
        lg.append('Land')

    if len(groups) > 0:
        g = ax.plot(x,y,color='tab:orange')
        p.append(g[0])
        lg.append('IS')
        g = ax.plot(x,y,color='tab:blue')
        p.append(g[0])
        lg.append('LNLG')

    marker = {'LoFi':'s','CT2019':'o','CMSGFED3':'x','CMSGFED3re':'+','SiB4':'^'}
    for imd,md in enumerate(models):
        g = ax.plot(x,y,color='k',lw=1,marker=marker[md])
        p.append(g[0])
        lg.append(md)


    plt.close()

    #models = ['LoFi','CT2019','SiB4']
    fig = plt.figure()
    ax = fig.add_plt.subplot(111)


    #ls = ['-',':','--','-.',' ']
    #fig = plt.figure()#figsize=(8,10))
    #gs = plt.GridSpec(2,1,wspace=0.001,hspace=0.002)
    #ax = plt.subplot(gs[1,0])
    #ax2 = plt.subplot(gs[0,0])
    #ax3 = ax.twinx()#plt.subplot(gs[2,0])
    for iyr in range(0,9,2):
        ax.axvspan(iyr,iyr+1,alpha=0.1,color='grey')

    lb = []
#    lb.extend(['LoFi bio','LoFi ocean','LoFi fire'])
#    lb.extend(['CT2019 bio','CT2019 ocean','CT2019 fire'])

    plot_color = {'bio':'green','gpp':'lightgreen','re':'firebrick','ocean':'blue','fire':'red','land':'orange','net':'black'}
    igp =0
    for imd,md in enumerate(models):
        for flux_cat in flux_cats:
            linewidth=1
            fl = True
            line_color=plot_color[flux_cat]
            if flux_cat == 'net' or flux_cat == 'land': 
                fl = False
                linewidth = 1
            if md == 'SiB4': 
                linewidth=1
                if not(flux_cat == 'bio' or flux_cat == 'gpp' or flux_cat == 're'): continue
            if md == 'Landschutzer': 
                linewidth=1
                if not(flux_cat == 'ocean' or flux_cat == 'net'): continue

            lb.append(md+': '+flux_cat)
            fx = fluxes[md][flux_cat][:,ir]
            if abs(fx).max() == 0: continue
            fx_a = np.array([fx[12*iyr:12*(iyr+1)].mean() for iyr in range(9)])
            ax.plot(np.arange(0.5,9.1,1),fx_a,lw=linewidth,marker=marker[md],color=line_color)
        igp += 1

    for iob,ob in enumerate(['IS','LNLG']):
        for igp,gp in enumerate(groups):
            jgp = igp + iob + len(models)
            if fluxes[ob][gp][tp].shape[0] == 1: continue
            lb.append(gp)
            fx = fluxes[ob][gp][tp][:,ir]
            fx_a = np.array([fx[12*iyr:12*(iyr+1)].mean() for iyr in range(4)]) 
            lw = 1
            if gp == 'EnsMean': lw = 3
            ax.plot(np.arange(5.5,9.1,1),fx_a,color=styles[ob][0],lw=lw)

    ylim = max((abs(a_reg_min),abs(a_reg_max)))
    ax.set_ylim([a_reg_min,a_reg_max])
    [x0,x1] = ax.get_xlim()
    [y0,y1] = ax.get_ylim()
    ax.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax.set_xticks(np.arange(0.5,9.1,1))
    ax.set_xticklabels(range(2010,2019,1))
    ax.set_ylabel(r'Annual Flux (PgC y$^{-1}$)',fontsize=14)
    ax.set_title(reg,fontsize=18) 
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    ax.plt.grid(axis='y')
    ax.legend(p,lg,loc='upper center',ncol=4,bbox_to_anchor=(0.5,1.45))

    plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_annual'+plot_suffix+'.png',bbox_inches='tight')

def plot_long_term_anom_with_lofi(ir=0,annual_flux_bnds=-1e10,monthly_flux_bnds=-1e10,ob='LN+LG',flux_cat='net'):

    lofi = {}
    fid = Dataset('lofi_region_fluxes_2000_2019.nc4','r')
    lofi['bio'] = fid['emco2nep'][:]
    lofi['ocean'] = fid['emco2ocn'][:]
    lofi['fossil'] = fid['emco2ff'][:]
    lofi['fire'] = fid['emco2bb'][:]
    if flux_cat == 'land':
        lofi['flux'] = (lofi['bio']+lofi['fire'])[:]
    elif flux_cat == 'ocean':
        lofi['flux'] = lofi['ocean'][:]
    else:
        lofi['flux'] = (lofi['bio']+lofi['fire']+lofi['ocean'])[:]

    plot_save_dir = plot_save_dir+'iav/'
    os.makedirs(plot_save_dir,exist_ok=True)
    reg = region_names[ir]
    print(reg)
    if (annual_flux_bnds==-1e10)*(monthly_flux_bnds==-1e10):
        a_reg_min = 99999
        a_reg_max = -99999
        m_reg_min = 99999
        m_reg_max = -99999
        for igp,gp in enumerate(groups):
            fx = fluxes[ob][gp][tp][:,ir]
            if len(fx) == 1: continue
            fx_a = np.zeros(4)
            for im in range(12):
                fx[im::12] -= fx[im::12].mean()
            for iyr in range(4):
                fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
            fx_f = fx.copy()
            for i in range(1,47):
                fx_f[i] = fx[i-1:i+2].mean()
            fx = fx_f[:]
            m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
            m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
            a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
            a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))
            
        fx_r = lofi['flux'][120:-12,ir]
        [m,b] = polyfit(x=np.arange(fx_r.shape[0]),y=fx_r,deg=1)
        fx = fx_r-m*np.arange(fx_r.shape[0])-b
        fx_a = np.zeros(10)
        for im in range(12):
            fx[im::12] -= fx[im::12].mean()
        for iyr in range(10):
            fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
        fx_f = fx.copy()
        for i in range(1,fx.shape[0]-1):
            fx_f[i] = fx[i-1:i+2].mean()
        fx = fx_f[:]
        m_reg_min = np.nanmin((np.nanmin(fx),m_reg_min))
        m_reg_max = np.nanmax((np.nanmax(fx),m_reg_max))
        a_reg_min = np.nanmin((np.nanmin(fx_a),a_reg_min))
        a_reg_max = np.nanmax((np.nanmax(fx_a),a_reg_max))

    if annual_flux_bnds > -1e10: [a_reg_min,a_reg_max] = [-annual_flux_bnds,annual_flux_bnds]
    if monthly_flux_bnds > -1e10: [m_reg_min,m_reg_max] = [-monthly_flux_bnds,monthly_flux_bnds]

    fig = plt.figure(figsize=(8,10))
    gs = plt.GridSpec(2,1,wspace=0.001,hspace=0.002)
    ax = plt.subplot(gs[1,0])
    ax2 = plt.subplot(gs[0,0])
    #ax3 = ax.twinx()#plt.subplot(gs[2,0])
    for iyr in range(0,9,2):
        ax2.axvspan(iyr*(len(groups)+1),(iyr+1)*(len(groups)+1),alpha=0.1,color='grey')
        ax.axvspan(12*iyr,12*(iyr+1),alpha=0.1,color='grey')
#    for isn in range(0,40,2):
#        ax.axvspan(3*isn+1.5,3*isn+4.5,alpha=0.1,color='grey')

    lb = []
    for igp,gp in enumerate(groups):
        fx = fluxes[ob][gp][tp][:,ir]
        if fluxes[ob][gp][tp].shape[0] == 1: continue
        lb.append(gp)
        for im in range(12):
            fx[im::12] -= fx[im::12].mean()
        fx_f = fx.copy()
        for i in range(1,47):
            fx_f[i] = fx[i-1:i+2].mean()
        fx = fx_f[:]

        for iyr in range(4):
            ax2.bar((5+iyr)*(len(groups)+1)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=styles[gp][0],zorder=2)
        lw = 1
        if gp == 'EnsMean': lw = 3
        ax.plot(np.arange(5*12,9*12),fx,color=styles[gp][0],lw=lw)
    lb.append('LoFi')

    lofi_color = {'bio':'green','ocean':'blue','fire':'red','land':'brown','net':'grey'}
    igp += 1
#    fx = lofi['flux'][120:-12,ir]
    fx_r = lofi['flux'][120:-12,ir]
    [m,b] = polyfit(x=np.arange(fx_r.shape[0]),y=fx_r,deg=1)
    fx = fx_r-m*np.arange(fx_r.shape[0])-b

    fx_a = np.zeros(9)
    for im in range(12):
        fx[im::12] -= fx[im::12].mean()
    for iyr in range(9):
        fx_a[iyr] = fx[12*iyr:12*(iyr+1)].mean()
    fx_f = fx.copy()
    for i in range(1,107):
        fx_f[i] = fx[i-1:i+2].mean()
    fx = fx_f[:]
    for iyr in range(9):
        ax2.bar(iyr*(len(groups)+1)+igp+0.5,fx[12*iyr:12*(iyr+1)].mean(),facecolor=lofi_color[flux_cat],hatch='/',zorder=2)
    ax.plot(np.arange(9*12),fx,lw=2,ls='--',color=lofi_color[flux_cat])

    ylim = max((abs(m_reg_min),abs(m_reg_max)))
    ax.set_ylim([-ylim,ylim])
    [x0,x1] = ax.get_xlim()
    [y0,y1] = ax.get_ylim()
    ax.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax.set_xticks(range(6,12*9,12))
    ax.set_xticklabels(range(2010,2019,1))
#    ax.set_xticks(range(len(months)))
#    ax.set_xticklabels(months,fontsize=12,rotation=45)
    ax.set_ylabel(r'Monthly Flux Anomaly (PgC y${-1}$)',fontsize=14)
    
    labels = ax.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)
    ax.plt.grid(axis='y')
    #ax.set_title('Monthly Fluxes (PgC per y): '+ob,fontsize=18)
    ax.legend(lb,loc='lower left',ncol=(len(groups)+1)//2)

    ylim = max((abs(a_reg_min),abs(a_reg_max)))
    ax2.set_ylim([-ylim,ylim])
    [x0,x1] = ax2.get_xlim()
    [y0,y1] = ax2.get_ylim()
    ax2.set_aspect(0.5*(x1-x0)/(y1-y0))
    ax2.set_ylabel(r'Annual Flux Anomaly (PgC y$^{-1}$)',fontsize=14)
    ax2.plt.grid(axis='y',zorder=3)
    ax2.set_title(reg,fontsize=22)
    ax2.set_xticks(np.arange((len(groups)+1)/2,9*(len(groups)+1),(len(groups)+1)))
    ax2.set_xticklabels(range(2010,2019,1))#['2015','2016','2017','2018'],fontsize=16)
    ax2.text(x0+0.05*(x1-x0),y0+0.05*(y1-y0),ob,fontsize=22,bbox={'facecolor':'orange','alpha':0.9,'edgecolor':'black'})
    labels = ax2.get_yticklabels()
    for l in labels:
        l.set_fontsize(18)

#    ax3.plot(vpdr,'red',ls=':',lw=3)
#    ax3.set_ylim([-abs(vpdr).max(),abs(vpdr).max()])
#    ax3.set_ylabel(r'VPD Anomaly (hPa)',fontsize=14,color='red')
#    labels = ax3.get_yticklabels()
#    for l in labels:
#        l.set_fontsize(18)
#        l.set_color('red')
    fig.tight_layout()
    plt.savefig(plot_save_dir+'/'+reg.replace(' ','_')+'_'+ob+'_anom_panel.png',bbox_inches='tight')
    #plt.close()

#fluxes = read_fluxes()
#print('done with reading fluxes')
#for ar in sys.argv[3:]:
#    print(ar)
#    eval(ar+'()')
#    print('done with '+ar)
