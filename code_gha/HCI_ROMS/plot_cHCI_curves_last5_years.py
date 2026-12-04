import os
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib import rcParams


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
color_xyrs = ['limegreen', 'orange', 'dodgerblue', 'red', 'black']
mrkr_list = ['+', '*', '^', 's', 'o']
mon_lbl = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D']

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

yrs_plot = yrs[-wndw:]

# .2) plot
# create new figure and close old one
plt.close()
fig = plt.figure(figsize=(fig_wdth, fig_hght))

num_row = int(num_rgn/2)
num_clmn = 2
gs1 = gridspec.GridSpec(num_row, num_clmn)
gs1.update(left=0.1, right=0.9, bottom=0.1,
           top=0.9, wspace=0.15, hspace=0.1)

for i in range(num_rgn):
    chci_mtrx = da1.data[i, :, :].T
    
    # subplot axes
    ax1 = plt.subplot(gs1[i])

    # all years as gray lines
    plt.plot(mon, chci_mtrx, '-', color='lightgray', linewidth=0.5)

    for j in range(wndw):
        # in1 = num_yrs - wndw + j
        in1 = np.where(yrs==yrs_plot[j])[0][0]
        yr_wnt = yrs[in1]

        plt.plot(mon, chci_mtrx[:, in1], color=color_xyrs[j], label=yr_wnt, linewidth=1.5, marker=mrkr_list[j])

    # long-term mean in black
    chci_mtrx_mn = np.nanmean(chci_mtrx, axis=1)
    plt.plot(mon, chci_mtrx_mn, '--', color='black', label='mean')
        
    if i == 0:
        plt.legend(bbox_to_anchor=(0.0, 1.1, 2.1, .502), loc=3,
                   ncol=wndw+1, mode="expand", borderaxespad=0.,
                   frameon=None)

    # xticks
    plt.gca().set_xticks(mon)
    if i < num_rgn-2:
        plt.gca().set_xticklabels('')
    else:
        plt.gca().set_xticklabels(mon_lbl)
        plt.xlabel('Month', fontsize=14)

    # yticks
    plt.gca().set_yticks(np.arange(0, plt.ylim()[1]+2, 2))
    if i == 1 or i == 3:
        plt.gca().set_yticklabels('')
    else:
        # plt.gca().set_yticklabels(mon_lbl)
        plt.ylabel('cHCI', fontsize=14)

    # region text
    plt.text(2, 7.5, 'Region {}\n{}N'.format(i+1, lat_label[i]))

    plt.xlim([0.5, 12.5])
    plt.ylim([-0.5, 9])

# save figure
# create plot output directory
dir_plots = '{}/{}/'.format(dir_plot_out, iea_yr)

# check if directory exist, if it doesn't then create
try:
    os.makedirs(dir_plots)
except OSError:
    if not os.path.isdir(dir_plots):
        raise
fn_fig = '{}oc_cHCI_curves_last_5years.png'.format(dir_plots)
plt.savefig(fn_fig, dpi=300, bbox_inches='tight')
