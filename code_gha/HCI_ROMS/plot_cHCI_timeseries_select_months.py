import os
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import calendar as clndr
from matplotlib import rcParams
from matplotlib import interactive


import xarray as xr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import gridspec
from matplotlib import interactive
from matplotlib import rcParams
from fun_mkdir import fun_mkdir
interactive(True)



# rc('font', **{'family': 'sans-serif', 'sans-serif': ['Times New Roman']})
# turn of toolbar on fig, set font
rcParams['mathtext.fontset'] = 'stix'
rcParams['font.family'] = 'STIXGeneral'
rcParams.update({'font.size': 12})

# -----------------------------------------------------------------------------
# Input variables, change these
# -----------------------------------------------------------------------------
# end year
iea_yr = 2026
# iea_yr = 2026

# .1) input directory
dir_out = './data_gha/HCI_ROMS/'
dir_in = dir_out
# dir_out = './data_p14/HCI_ROMS/'
# dir_in = './data_p14/HCI_ROMS/'

# .2) plot
mon_plot = [3, 7, 12]
xlbl = 'Year'
clr_vec = ['blue', 'dodgerblue', 'seagreen', 'red']
mrkr_list = ['^', '*', 's', 'o']

# .3) years want
wndw = 5

# figure size
fig_wdth = 8.5
fig_hght = 11

# --plot directory
dir_plot_out = './figures_gha/HCI_ROMS/'
# dir_plot_out = './figures_p14/HCI_ROMS/'
# -----------------------------------------------------------------------------
# END: Input variables, change these
# -----------------------------------------------------------------------------
# len input variables
num_mon_plot = len(mon_plot)

# .1) open and get years
fn1 = '{}cHCI_4regions.nc'.format(dir_in)
ds1 = xr.open_dataset(fn1)
da1 = ds1['cHCI']

rgn = ds1.region.data
num_rgn = len(rgn)

lat_label = ds1.lat_label.data

mon = ds1.month.data
num_mon = len(mon)

yr_bgn = ds1.year.data[0]
yr_end = iea_yr
yrs = np.arange(1980, iea_yr + 1)
num_yrs = len(yrs)

xtck = np.arange(yr_bgn, yr_end+4, 4)

# .2) plot
# create new figure and close old one
plt.close()
fig = plt.figure(figsize=(fig_wdth, fig_hght))

num_row = num_mon_plot
num_clmn = 1
gs1 = gridspec.GridSpec(num_row, num_clmn)
gs1.update(left=0.1, right=0.8, bottom=0.3,
           top=0.7, wspace=0.15, hspace=0.1)

for i in range(num_mon_plot):
    in_mon = np.where(mon == mon_plot[i])[0]
    chci_mtrx = da1.data[:, :, in_mon[0]].T

    # subplot axes
    ax1 = plt.subplot(gs1[i, 0])

    for j in range(num_rgn):
        plt.plot(yrs, chci_mtrx[:, j], marker=mrkr_list[j], color=clr_vec[j], label='Region {}'.format(rgn[j]), markersize=3)

    if i == 0:
        plt.legend(bbox_to_anchor=(0., 1.1, 1.0, .502), loc=3,
                   ncol=num_rgn, mode="expand", borderaxespad=0.,
                   frameon=None)
    # xticks
    plt.gca().set_xticks(xtck)
    if i < num_mon_plot-1:
        plt.gca().set_xticklabels('')
    else:
        plt.xlabel(xlbl, fontsize=14)

    plt.ylabel('{} cHCI'.format(clndr.month_name[mon_plot[i]]))
    plt.minorticks_on()
    plt.xlim([yrs[0]-0.3, yrs[-1]+0.3])

# save figure
# create plot output directory
dir_plots = '{}/{}/'.format(dir_plot_out, iea_yr)

# check if directory exist, if it doesn't then create
try:
    os.makedirs(dir_plots)
except OSError:
    if not os.path.isdir(dir_plots):
        raise
fn_fig = '{}cHCI_timeseries_select_months.png'.format(dir_plots)
plt.savefig(fn_fig, dpi=300, bbox_inches='tight')
