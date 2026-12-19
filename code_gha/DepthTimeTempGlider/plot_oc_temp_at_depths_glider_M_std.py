import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
from fun_pd_df2IEA_fig_blue import fun_pd_df2IEA_fig_blue


# turn of toolbar on fig, set font
mpl.rcParams['mathtext.fontset'] = 'stix'
mpl.rcParams['font.family'] = 'STIXGeneral'
mpl.rcParams.update({'font.size': 12})
# ----------------------------------------------------------------------
# --BEGIN: Change These
# ----------------------------------------------------------------------
# iea year
iea_yr = 2026
# iea_yr = 2026

# variable to plot
var_wnt = 'temperature'

# --station wanted
line_wnt = [66, 80, 90]

# dis from shore
dis_wnt_list = [np.arange(0, 30, 5), np.arange(0, 80, 5), np.arange(75, 155, 5), np.arange(0, 155, 5), np.arange(0, 205, 5)]

# depths for the CSV file
z_wnt = [20, 50, 100]

# --input directory
dir_out = './data_gha/DepthTimeTempGlider/'
# dir_out = './data_p14/DepthTimeTempGlider/'
dir_in = dir_out

# --IEA files
fn_in = '{}oc_line{}_dis_{}_{}km_temperature_at_depths_M.csv'

# --IEA year clim
yr_clim_bgn = 2007
yr_clim_end = iea_yr

# --IEA window size
wndw = 5
yy_wnt = yr_clim_end

# --subplot info
nr = 4
nc = 1

# --plot directory
dir_plot_out = './figures_gha/DepthTimeTempGlider/'
# dir_plot_out = './figures_p14/DepthTimeTempGlider/'
fig_type = '.png'

# ----------------------------------------------------------------------
# --END: Change These
# ----------------------------------------------------------------------
num_line_wnt = len(line_wnt)
num_dis_wnt_list = len(dis_wnt_list)

# figure size
fig_wdth = 11
fig_hght = 8.5

plt.close()
fig = plt.figure(figsize=(fig_wdth, fig_hght))

# create plot output directory
dir_plots = '{}{}/'.format(dir_plot_out, iea_yr)

# check if directory exist, if it doesn't then create
try:
    os.makedirs(dir_plots)
except OSError:
    if not os.path.isdir(dir_plots):
        raise

for iii in range(num_dis_wnt_list):
    # distance average
    dis_wnt = dis_wnt_list[iii]

    for jjj in range(num_line_wnt):
        file_M = fn_in.format(dir_in, line_wnt[jjj], dis_wnt[0], dis_wnt[-1])

        dfM = pd.read_csv(file_M)

        # Plot monthly on one figure
        fun_pd_df2IEA_fig_blue(dfM, nr, nc, [1, 2, 3], yr_clim_bgn, yr_clim_end, wndw, yy_wnt, marker_flag=1)

        file_pre = 'oc_{}'.format(var_wnt)
        fn_fig_M_all = '{}{}_line{}_dis_{}_{}km_Month{}'.format(
            dir_plots, file_pre, line_wnt[jjj], dis_wnt[0], dis_wnt[-1], fig_type)

        plt.savefig(fn_fig_M_all, dpi=300, bbox_inches='tight')
