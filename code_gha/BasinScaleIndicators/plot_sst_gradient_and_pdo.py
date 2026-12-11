import os
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from scipy.stats import pearsonr
from matplotlib.ticker import AutoMinorLocator
from matplotlib import gridspec
from matplotlib import rcParams
import cartopy.crs as ccrs
import cartopy.feature as cfeature


def fun_remove_trend_mtrx(t, data_mtrx):
    [num_obs, num_var] = data_mtrx.shape

    detrend_mtrx = np.zeros([num_obs, num_var])
    trend_mtrx = np.zeros([num_obs, num_var])
    for i in range(0, num_var):
        # print('i:{} {}'.format(i, num_var))
        t1 = np.copy(t)
        data1 = data_mtrx[:, i]

        # check for NaN
        ind = np.isfinite(data1)
        num_data = len(ind.nonzero()[0])

        if (num_data >= 0.25*num_obs):
            td = t1[ind]
            datad = data1[ind]

            # fit linear
            mb = np.polyfit(td, datad, 1)
            ply = np.poly1d(mb)
            data_fit = ply(t)
        else:
            data_fit = np.zeros(num_obs)*np.nan

        detrend_mtrx[:, i] = data1 - data_fit
        trend_mtrx[:, i] = data_fit
        # detrend_mtrx[:, i] = data1

    return detrend_mtrx, trend_mtrx


def sttn_create_lbl(ds, sttn_pre, sttn_lst1):
    ttl = sttn_pre
    for i in range(0, len(sttn_lst1)):
        ttl = ttl + str(ds[sttn_lst1[i]].data[0]) + ' '
    return ttl

# ----------------------------------------------------------------------
# --BEGIN: Change These
# ----------------------------------------------------------------------
# end year
iea_yr = 2026
# iea_yr = 2026

# input file
# dir_out = './data_p14/BasinScaleIndicators/'
dir_out = './data_gha/BasinScaleIndicators/'
dir_in = dir_out
fn_in = '{}/basin_sst_timeseries.nc'.format(dir_in)

# directory out
dir_plot_out = './figures_gha/BasinScaleIndicators/'
# dir_plot_out = './figures_p14/BasinScaleIndicators/'

# plot labels for the different variables
plt_lbl = ['a', 'b', 'c']
ttl_lbl = ['Onshore SST anom (°C)', 'Offshore SST anom (°C)', 'Onshore - Offshore (°C)']
var_wnt = ['NEP_shlf', 'NEP_off', 'NEP_shlf-NEP_off']
roll_vec = [3]

# ylim
ylm_wnt = [[-2, 2], [-2, 2], [-2.5, 2.5], [-1.5, 1.5], [-2.5, 2.5]]

# last x years
x_yrs = 5

# figure size
fig_wdth = 8.5
fig_hght = 6

map_wdth = 8.5
map_hght = 4
# ----------------------------------------------------------------------
# --END: Change These
# ----------------------------------------------------------------------
# len input vars
num_var_wnt = len(var_wnt)
num_roll_wnt = len(roll_vec)

dir_list = os.listdir()
print("Files and directories in  :")
print(dir_list)

for iii in range(num_roll_wnt):
    roll_wnt = roll_vec[iii]

    ds1 = xr.open_dataset(fn_in).sel(day_roll=roll_wnt)
    yr_bgn = ds1.time.dt.year[0].data
    yr_end = ds1.time.dt.year[-1].data

    # 5 year window
    yrs_last = np.arange(yr_end-x_yrs+1, yr_end+1)
    # setup subplots, spacing and figure size
    plt.close()
    gs1 = gridspec.GridSpec(num_var_wnt, 1)
    gs1.update(left=0.1, right=0.8, bottom=0.05, top=0.9, wspace=0.1, hspace=0.1)
    fig = plt.figure(figsize=(fig_wdth, fig_hght))
    rcParams.update({'font.size': 7})

    # loop over variables
    for i in range(0, num_var_wnt):
        da1 = ds1[var_wnt[i]]

        # print the last dates
        print(da1.time.data[-1])

        dates = da1.time.astype('datetime64[M]')
        Y = da1.data
        pdo = ds1['PDO'].data

        ax1 = plt.subplot(gs1[i])
        ax1.fill_between(dates, 0, Y, where=Y >= 0, color='red',
                         linewidth=0.1, interpolate=True)
        ax1.fill_between(dates, 0, Y, where=Y <= 0, color='blue',
                         linewidth=0.1, interpolate=True)

        if i == 2:
            ax2 = ax1.twinx()
            ax2.plot(dates, pdo, '-k', linewidth=0.5)
            ax2.set_ylabel('PDO')
            ax2.set_ylim([-3, 3])

            tt1 = np.arange(0, len(dates))
            tt2 = np.arange(0, len(dates))
            ts1 = Y
            ts2 = pdo
            ind1 = np.isfinite(ts1)
            ind2 = np.isfinite(ts2)
            tt1d = tt1[ind1]
            ts1d = ts1[ind1]
            tt2d = tt2[ind2]
            ts2d = ts2[ind2]
            ia = np.isin(tt1d, tt2d)
            ib = np.isin(tt2d, tt1d)
            ttf = tt1d[ia]
            ts1f = ts1d[ia]
            ts2f = ts2d[ib]

            data1_de = fun_remove_trend_mtrx(ttf, np.expand_dims(ts1f, axis=1))
            data2_de = fun_remove_trend_mtrx(ttf, np.expand_dims(ts2f, axis=1))
            ts1_de = data1_de[0].squeeze()
            ts2_de = data2_de[0].squeeze()

            csf, psf = pearsonr(ts1_de, ts2_de)
            print(csf)

        # xlimits
        # plt.xlim(dates[0], dates[-1])
        xlm1 = np.datetime64('{}-01-01'.format(yr_bgn))
        xlm2 = np.datetime64('{}-02-01'.format(yr_end+1))
        plt.xlim([xlm1, xlm2])

        # y labels
        ax1.set_ylabel(ttl_lbl[i])

        # --set format of the dates for the x-axis
        if i < num_var_wnt-1:
            xfmt = mdates.DateFormatter('')
        else:
            xfmt = mdates.DateFormatter('%Y')
        ax1.xaxis.set_major_formatter(xfmt)

        # --add x-minor tick marks at intervals of 5, this will produce
        # --a tick mark at Jan of every year
        minorLocator = AutoMinorLocator(5)
        ax1.xaxis.set_minor_locator(minorLocator)

        minorLocator = AutoMinorLocator(2)
        ax1.yaxis.set_minor_locator(minorLocator)

        # --vertical lines for the last x years
        ax1.set_ylim(ylm_wnt[i])
        ylm = ax1.get_ylim()
        for j in range(0, len(yrs_last)):
            datej = '{}-01-01'.format(yrs_last[j])
            plt.vlines(np.datetime64(datej),
                       ylm[0], ylm[1], color='gray',
                       alpha=0.3, linewidth=0.5)

        # plot labels
        # xlm = ax1.get_xlim()
        # xpt = xlm[0] - np.diff(xlm)[0]/8
        # ypt = ylm[1] + np.diff(ylm)[0]/30
        # plt.text(xpt, ypt, '{})'.format(plt_lbl[i]), fontsize=12)

    # create plot output directory
    dir_plots = '{}{}/'.format(dir_plot_out, iea_yr)

    # check if directory exist, if it doesn't then create
    try:
        os.makedirs(dir_plots)
    except OSError:
        if not os.path.isdir(dir_plots):
            raise

    # --Save the figure
    fn_fig = '{}on_off_diff_blue_red_basin_roll{}.png'.format(dir_plots, roll_wnt)
    plt.savefig(fn_fig, dpi=300, bbox_inches='tight')

# box
da1_box = ds1['box'].sel(region='NEP_shlf')
da2_box = ds1['box'].sel(region='NEP_off')

# create new figure and close old one
plt.close()
fig = plt.figure(figsize=(map_wdth, map_hght))
rcParams.update({'font.size': 7})

# subplots using gridspec
num_row = 1
num_clmn = 1
gs1 = gridspec.GridSpec(num_row, num_clmn)
gs1.update(left=0.1, right=0.9, bottom=0.1,
           top=0.9, wspace=0.1, hspace=0.1)

# coastlines
land1 = cfeature.NaturalEarthFeature(
    'physical', 'land', '50m', edgecolor='gray',
    facecolor='lightgray', zorder=100, linewidth=0.5)

ax1 = plt.subplot(gs1[0, 0], projection=ccrs.PlateCarree())

lon1_box = da1_box.data[2:4] - 360
lat1_box = da1_box.data[0:2]
plt.contourf(lon1_box,lat1_box,np.zeros([2,2]), colors='lightblue')

lon2_box = da2_box.data[2:4] - 360
lat2_box = da2_box.data[0:2]
plt.contourf(lon2_box,lat2_box,np.zeros([2,2]), colors='lightgreen')

dy = 0.5

plt.plot(lon1_box[0], lat1_box[0], 'ok', markersize=1)
plt.plot(lon1_box[1], lat1_box[0], 'ok', zorder=1000, markersize=1)
plt.plot(lon1_box[0], lat1_box[1], 'ok', zorder=1000, markersize=1)
plt.plot(lon1_box[1], lat1_box[1], 'ok', zorder=1000, markersize=1)

plt.text(lon1_box[0], lat1_box[0]+dy, '{:0d}N {:0d}W'.format(int(lat1_box[0]), int(lon1_box[0])), ha='center', zorder=1000)
plt.text(lon1_box[1], lat1_box[0]+dy, '{:0d}N {:0d}W'.format(int(lat1_box[0]), int(lon1_box[1])), ha='center', zorder=1000)
plt.text(lon1_box[0], lat1_box[1]+dy, '{:0d}N {:0d}W'.format(int(lat1_box[1]), int(lon1_box[0])), ha='center', zorder=1000)
plt.text(lon1_box[1], lat1_box[1]+dy, '{:0d}N {:0d}W'.format(int(lat1_box[1]), int(lon1_box[1])), ha='center', zorder=1000)

plt.text(-123, 40, 'Onshore', fontsize=20, ha='center', zorder=1000)
plt.text(-165, 40, 'Offshore', fontsize=20, ha='center', zorder=1000)

plt.plot(lon2_box[0]+0.2, lat2_box[0], 'ok', markersize=1)
plt.plot(lon2_box[1], lat2_box[0], 'ok', zorder=1000, markersize=1)
plt.plot(lon2_box[0]+0.1, lat2_box[1], 'ok', zorder=1000, markersize=1)
plt.plot(lon2_box[1], lat2_box[1], 'ok', zorder=1000, markersize=1)

plt.text(lon2_box[0], lat2_box[0]+dy, '{:0d}N {:0d}W'.format(int(lat2_box[0]), int(lon2_box[0])), ha='center', zorder=1000)
plt.text(lon2_box[1], lat2_box[0]+dy, '{:0d}N {:0d}W'.format(int(lat2_box[0]), int(lon2_box[1])), ha='center', zorder=1000)
plt.text(lon2_box[0], lat2_box[1]+dy, '{:0d}N {:0d}W'.format(int(lat2_box[1]), int(lon2_box[0])), ha='center', zorder=1000)
plt.text(lon2_box[1], lat2_box[1]+dy, '{:0d}N {:0d}W'.format(int(lat2_box[1]), int(lon2_box[1])), ha='center', zorder=1000)

ax1.set_extent([-180, -115, 25, 61], crs=ccrs.PlateCarree())
ax1.spines['geo'].set_edgecolor('white')

# land mask
ax1.add_feature(land1)

# --Save the figure
fn_fig = '{}map_on_off_boxes.png'.format(dir_plots)
plt.savefig(fn_fig, dpi=300, bbox_inches='tight')
