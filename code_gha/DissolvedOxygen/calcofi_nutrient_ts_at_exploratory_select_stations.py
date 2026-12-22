import os
import xarray as xr
import pandas as pd
import numpy as np
from fun_hampel_outlier import hampel
import xarray as xr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import gridspec
from matplotlib import interactive
from matplotlib import rcParams
from fun_mkdir import fun_mkdir
interactive(True)




# ----------------------------------------------------------------------
# --BEGIN: Change These
# ----------------------------------------------------------------------

iea_yr = 2025

sttn_wnt = ['800_550', '933_300', '900_900', '800_800']
sttnO_wnt = ['80.0_55.0', '93.3_30.0', '90.0_90.0', '80.0_80.0']

sttn_wnt = ['800_550', '933_300', '900_900', '900_1000']
sttnO_wnt = ['80.0_55.0', '93.3_30.0', '90.0_90.0', '90.0_100.0']


# sttn_wnt = ['933_300', '933_600', '933_900', '933_1200']
# sttnO_wnt = ['93.3_30.0', '93.3_60.0', '93.3_90.0', '93.3_120.0']

sttn_wnt = ['900_300', '900_600', '900_900', '900_1200']
sttnO_wnt = ['90.0_30.0', '90.0_60.0', '90.0_90.0', '90.0_120.0']

line1_wnt = '933'
line2_wnt = '93.3'
line1_wnt = '900'
line2_wnt = '90.0'
sttn_wnt = ['{}_300'.format(line1_wnt), '{}_600'.format(line1_wnt), '{}_900'.format(line1_wnt), '{}_1000'.format(line1_wnt)]
sttnO_wnt = ['{}_30.0'.format(line2_wnt), '{}_60.0'.format(line2_wnt), '{}_90.0'.format(line2_wnt), '{}_100.0'.format(line2_wnt)]

line1_wnt = '867'
line2_wnt = '86.7'
sttn_wnt = ['{}_400'.format(line1_wnt), '{}_600'.format(line1_wnt), '{}_900'.format(line1_wnt), '{}_1000'.format(line1_wnt)]
sttnO_wnt = ['{}_40.0'.format(line2_wnt), '{}_60.0'.format(line2_wnt), '{}_90.0'.format(line2_wnt), '{}_100.0'.format(line2_wnt)]

line1_wnt = '833'
line2_wnt = '83.3'
line1_wnt = '800'
line2_wnt = '80.0'
line1_wnt = '767'
line2_wnt = '76.7'
sttn_wnt = ['{}_510'.format(line1_wnt), '{}_600'.format(line1_wnt), '{}_900'.format(line1_wnt), '{}_1000'.format(line1_wnt)]
sttnO_wnt = ['{}_51.0'.format(line2_wnt), '{}_60.0'.format(line2_wnt), '{}_90.0'.format(line2_wnt), '{}_100.0'.format(line2_wnt)]





# --input file
fn1_in = '/home/isaac/Work/oc_cciea/data_x13/CalCofiCSV/calcofi_csv_6_var_mtrx_quarterly_dz05.nc'


yrs_wnt = np.arange(1983, 2026)
# --names of salinity and temperature in the netcdf file
var_wnt = ['R_O2']
var_wnt = ['R_NO3']
num_var = len(var_wnt)

# --names of time, depth, lat, lon dimensions
var_dpth = 'depth'
var_time = 'time'
var_lat = 'Lat_Dec'
vear_lon = 'Lon_Dec'

# input file oxygen
fnO_in = '/home/isaac/Work/oc_cciea/prelim_ctd.nc'


# depth range to find min value, data stored in min_mtrx and z_min_mtrx
z1 = 0
z2 = 500

# qrtr
qrtr = np.arange(1, 5)

# dir out
dir_out = './data_x13/DissolvedOxygen/'



# --plot directory
dir_plot_out = './figures_x13/DissolvedOxygen/new/'
fig_type = '.png'

# ----------------------------------------------------------------------
# --END: Change These
# ----------------------------------------------------------------------
num_sttn = len(sttn_wnt)
num_qrtr = len(qrtr)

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

#
ds1 = xr.open_dataset(fn1_in).sel(year=yrs_wnt)
z = ds1.depth.data


dsO = xr.open_dataset(fnO_in)
zO = dsO.depth.data

# subplots using gridspec
num_row = num_qrtr
num_clmn = num_sttn
gs1 = gridspec.GridSpec(num_row, num_clmn)
gs1.update(left=0.1, right=0.9, bottom=0.1,
           top=0.9, wspace=0.1, hspace=0.1)



# loop over all stations
for i in range(num_sttn):
    da1 = ds1['varQ_mtrx'].sel(variable=var_wnt[0]).sel(station=sttn_wnt[i])
    da1_yr = ds1['varQ_mtrx'].sel(variable=var_wnt[0]).sel(station=sttn_wnt[i]).sel(year=iea_yr)

    da1s = ds1['sttn'].sel(station=sttn_wnt[i])
    da1l = ds1['line'].sel(station=sttn_wnt[i])
    da1M = ds1['monQ_mtrx'].sel(station=sttn_wnt[i]).sel(year=iea_yr)


    daO_yr = dsO['yr_d'].sel(station=sttnO_wnt[i])
    in_yr = np.where(daO_yr.data == iea_yr)[0]
    # daO = dsO['varO_mtrx_d'].sel(station=sttnO_wnt[i]).sel(depth=z)[:, :, in_yr]
    daO = dsO['var2_mtrx_d'].sel(station=sttnO_wnt[i]).sel(depth=z)[:, :, in_yr].sel(var2=var_wnt[0])
    
    for j in range(num_qrtr):
        data1 = da1.sel(quarter=j+1).data
        data1_yr = da1_yr.sel(quarter=j+1).data

        mon1 = da1M.sel(quarter=j+1).data
        # subplot axes
        ax1 = plt.subplot(gs1[j, i])

        plt.plot(data1.T, -z, color='lightgray')
        plt.plot(data1_yr, -z, color='red')

        if j == 0:
            ttxt = 'CalCOFI {} {}'.format(da1l.data, da1s.data)
            plt.title(ttxt)

        if i == 0:
            ytxt = 'Quarter {}\nDepth'.format(j + 1)
            plt.ylabel(ytxt)

        if j == num_qrtr - 1:
            plt.xlabel(var_wnt[0])

        if i > 0:
            plt.gca().set_yticklabels('')

        if j < num_qrtr - 1:
            plt.gca().set_xticklabels('')
        # date txt
        if np.isfinite(mon1):
            date_txt = '{}-{:02d}'.format(iea_yr, int(mon1))
            plt.text(3, -450, date_txt)

        # horizontal lines at 100 and 250 m
        plt.axhline(-100)
        plt.axhline(-250)

fn_fig = '{}/{}_{}_casts_select_stations.png'.format(dir_plots, var_wnt[0], line1_wnt)
plt.savefig(fn_fig, dpi=300, bbox_inches='tight')
