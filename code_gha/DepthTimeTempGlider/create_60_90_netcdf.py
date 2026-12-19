import os
import itertools
import shutil
import requests
import xarray as xr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.ticker import AutoMinorLocator
from matplotlib import gridspec
from fun_pd_df2csvR_time import fun_pd_df2csvR_time

import xarray as xr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import gridspec
from matplotlib import interactive
from matplotlib import rcParams
from fun_mkdir import fun_mkdir
interactive(True)



mpl.rcParams['mathtext.fontset'] = 'stix'
mpl.rcParams['font.family'] = 'STIXGeneral'
mpl.rcParams.update({'font.size': 11})
mpl.rcParams.update({'savefig.bbox': 'tight'})

# -----------------------------------------------------------------------------
# Input variables, change these
# -----------------------------------------------------------------------------
# iea year
iea_yr = 2026
# iea_yr = 2026

# years to plot
yr_bgn = 2007
yr_end = iea_yr

# download and plot thes
line_wnt = [66, 80, 90]
fn1_tmplt  = './tmp/anomaly_z_{}.nc'

var_wnt = 'temperature'
# dis_wnt = np.arange(0, 205, 5)
# dis_wnt = np.arange(0, 25, 5)

dis_wnt_list = [np.arange(0, 30, 5), np.arange(0, 80, 5), np.arange(75, 155, 5), np.arange(0, 155, 5), np.arange(0, 205, 5)]

nlvl = np.arange(-3.0, 3.25, 0.25)

clr_bar_lbl = 'Anomaly of Temperature (°C)'

# --plot directory
dir_plot_out = './figures_gha/DepthTimeTempGlider/'
# dir_plot_out = './figures_p14/DepthTimeTempGlider/'
fig_type = '.png'

# figure size
fig_wdth = 11
fig_hght = 8.5

# depths for the CSV file
z_wnt = [20, 50, 100]
y_lbl = var_wnt+'(°C)'

# output data directory
dir_out = './data_gha/DepthTimeTempGlider/'
# dir_out = './data_p14/DepthTimeTempGlider/'

# -----------------------------------------------------------------------------
# END: Input variables, change these
# -----------------------------------------------------------------------------
# len input variables
num_line_wnt = len(line_wnt)
num_dis_wnt_list = len(dis_wnt_list)
num_z_wnt = len(z_wnt)


# create tmp directory, will save the download data here
dir_tmp = 'tmp'
# check if directory exist, if it doesn't then create
try:
    os.makedirs(dir_tmp)
except OSError:
    if not os.path.isdir(dir_tmp):
        raise

# create plot output directory
dir_plots = '{}{}/'.format(dir_plot_out, iea_yr)

# check if directory exist, if it doesn't then create
try:
    os.makedirs(dir_plots)
except OSError:
    if not os.path.isdir(dir_plots):
        raise

# years wanted
yrs_wnt = np.arange(yr_bgn, yr_end+1)
xlm = [np.datetime64('{}-01-01'.format(yr_bgn)), np.datetime64('{}-12-31'.format(yr_end))]

# download and put dataset in a list, find common years
ds_anom_list = []
for i in range(num_line_wnt):
    url = 'https://spraydata.ucsd.edu/data/cugn/clim/netcdf/anomaly_z_{}.nc'.format(line_wnt[i])
    fn1 = fn1_tmplt.format(line_wnt[i])
    ddd = requests.get(url, timeout=40)
    open(fn1, 'wb').write(ddd.content)
    ds1 = xr.open_dataset(fn1)
    ds_anom_list.append(ds1)

ds_total_list = []
for i in range(num_line_wnt):
    url = 'https://spraydata.ucsd.edu/data/cugn/clim/netcdf/total_z_{}.nc'.format(line_wnt[i])
    fn1 = fn1_tmplt.format(line_wnt[i])
    ddd = requests.get(url, timeout=40)
    open(fn1, 'wb').write(ddd.content)
    ds1 = xr.open_dataset(fn1)
    ds_total_list.append(ds1)

# end year is even
if np.mod(yr_end, 2) == 0:
    xend = yr_end
    xbgn = yr_bgn + 1

# end year is odd
if np.mod(yr_end, 2) == 1:
    xend = yr_end
    xbgn = yr_bgn

xtcks = np.arange(xbgn, xend + 1, 2)
xtcks_dt = []
for i in range(len(xtcks)):
    xtcks_dt.append(np.datetime64('{}-01-01'.format(xtcks[i])))

for iii in range(num_dis_wnt_list):
    # distance average
    dis_wnt = dis_wnt_list[iii]

    # open new figure of set size
    plt.close()
    fig = plt.figure(figsize=(fig_wdth, fig_hght))

    # subplots using gridspec
    num_row = num_line_wnt
    num_clmn = 1
    gs1 = gridspec.GridSpec(num_row, num_clmn)
    gs1.update(left=0.1, right=0.9, bottom=0.1,
               top=0.9, wspace=0.1, hspace=0.4)

    for i in range(num_line_wnt):
        da1 = ds_anom_list[i][var_wnt].sel(distance=dis_wnt).mean('distance').sel(time=ds_anom_list[i].time.dt.year.isin(yrs_wnt))    
        # subplot axes
        ax1 = plt.subplot(gs1[i, 0])

        # tt = da1_list[i].time.data
        # z = da1_list[i].depth.data
        # data1 = da1_list[i].data
        tt = da1.time.data
        z = da1.depth.data
        data1 = da1.data
        plt.contourf(tt, z, data1, nlvl, extend='max', cmap='RdBu_r')

        # find missing dates
        data1_mn = np.mean(data1, axis=0)
        ind = np.isfinite(data1_mn).nonzero()[0]
        tt_end = tt[ind[-1]].astype('datetime64[D]')
        plt.axvline(tt[ind[-1]], linestyle=':', color='black')
        plt.text(tt_end, z[0], tt_end, va='bottom', ha='center')

        # intert axis, surface at top
        ax1.invert_yaxis()

        # add labels
        plt.title('Line {}, {} - {} km'.format(line_wnt[i], dis_wnt[0], dis_wnt[-1]))
        plt.ylabel('Depth (m)')

        if i < num_line_wnt - 1:
            ax1.set_xticklabels('')
        else:
            plt.xlabel('Time')
        cb1 = plt.colorbar()
        cb1.set_label(clr_bar_lbl)

        yrs = np.unique(da1.time.dt.year.data)
        yr_bgn = yrs[0]
        yr_end = yrs[-1]

        ax1.set_xticks(xtcks_dt)
        ax1.set_xticklabels(xtcks)
        plt.minorticks_on()
        plt.gca().xaxis.set_minor_locator(AutoMinorLocator(2))
        plt.xlim(xlm)

    line_str = '_'.join(list(map(str,line_wnt)))
    fn_plot = '{}oc_z_{}_gldr_lines_{}_distance_{}_{}km.png'.format(dir_plots, var_wnt, line_str, dis_wnt[0], dis_wnt[-1])
    plt.savefig(fn_plot, dpi=300, bbox_inches='tight')

# create CSV at selected depths
for iii in range(num_dis_wnt_list):
    # distance average
    dis_wnt = dis_wnt_list[iii]

    for jjj in range(num_line_wnt):
        da0 = ds_total_list[jjj][var_wnt].sel(distance=dis_wnt).mean('distance').sel(time=ds_total_list[jjj].time.dt.year.isin(yrs_wnt))
        da0_lat = ds_total_list[jjj]['latitude'].sel(distance=dis_wnt).mean('distance')
        da0_lon = ds_total_list[jjj]['longitude'].sel(distance=dis_wnt).mean('distance')

        # nt, nd = ds0M[var_wnt[0]].shape
        nt = da0.time.shape[0]
        nd = da0.depth.shape[0]

        df_all_list = []
        ts_lbl_list = []
        metric_list = []
        lon_list = []
        lat_list = []
        for i in range(0, num_z_wnt):
            # --get the attributes
            station = line_wnt[i]
            lat = da0_lat.data
            lon = da0_lon.data
            lon_list.append(lon)
            lat_list.append(lat)

            # --station label
            line_sttn_lbl = station

            # --create location label for the IEA title
            # loc_lbl = ' ({:4.2f}N {:4.2f}W)'.format(lat, lon)

            # --variable as a xr.da and pd.df
            dai = da0.sel(depth=z_wnt[i])
            dfi = dai.to_dataframe()

            # remove depth column
            dfi = dfi.drop('depth', axis=1)

            # the last year of the csv file
            yr_csv_bgn = dfi.index.year[0]
            yr_csv_end = dfi.index.year[-1]

            # resample by taking 'M' means, i.e. monthly means
            dfMmn = dfi.resample('ME').mean()
            dfMsd = dfi.resample('ME').std()

            # combine mean and sd into one pd.df
            dfM = dfMmn.rename(index=str, columns={var_wnt: "data"})
            dfM['Datetime'] = pd.to_datetime(dfM.index)
            dfM = dfM.set_index('Datetime')
            dfM['sd'] = dfMsd.values

            ts_lbl1 = 'Line {} over {}-{} km at {} m'.format(line_wnt[jjj], int(dis_wnt[0]), int(dis_wnt[-1]), z_wnt[i])

            # --Create monthly CSV, 'fun_pd_df2csvR' expects a list of pd.df. For
            # --the case of monthly means this list only consists of dfM, but a
            # --CSV for seasonal means will need a list of 4 pd.df for each season.
            df_list = [dfM]
            num_order = len(df_list)

            metric_lbl = y_lbl
            ts_lbl = [ts_lbl1]
            clmns_iea = ['year', 'month', 'time', 'index', 'error', 'SElo', 'SEup',
                         'metric', 'timeseries', 'lat', 'lon', 'depth', 'order']

            df_all_list.append(df_list)
            ts_lbl_list.append(ts_lbl)
            metric_list.append([str(metric_lbl)])

        df_flat = list(itertools.chain(*df_all_list))
        ts_lbl_flat = list(itertools.chain(*ts_lbl_list))
        metric_flat = list(itertools.chain(*metric_list))

        fn_out = 'oc_line{}_dis_{}_{}km_temperature_at_depths_M.csv'.format(line_wnt[jjj], int(dis_wnt[0]), int(dis_wnt[-1]))
        print(fn_out)
        fn_out_csv = fun_pd_df2csvR_time(clmns_iea, df_flat, lat, lon, z_wnt, metric_flat, ts_lbl_flat, dir_out, fn_out, yr_csv_bgn, yr_csv_end)
        
# remove the directory and files that has the downloaded
shutil.rmtree(dir_tmp)
