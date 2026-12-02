import os
import xarray as xr
import numpy as np


# -----------------------------------------------------------------------------
# Input variables, change these
# -----------------------------------------------------------------------------
# --input directory
dir_out = './data_gha/HCI_ROMS/'
dir_in = dir_out
# dir_out = './data_p14/HCI_ROMS/'
# dir_in = './oc_cciea.github.io/data_gha/HCI_ROMS/'

# .1)
lat_rgn = [[43.5, 48], [40, 43.5], [35.5, 40], [30, 35.5]]
rgn_lbl = [1, 2, 3, 4]

depth = 2
thrsh_scenario = 'mn_75kmM'
xdis = 150
# -----------------------------------------------------------------------------
# END: Input variables, change these
# -----------------------------------------------------------------------------
# len input variables
num_lat_rgn = len(lat_rgn)

# .1)
da1_list = []
lat_lbl_list = []
for i in range(num_lat_rgn):
    fn1 = '{}hci_temp_mtrx_lat_{}_{}_xdis_150km_thresh_xdis_75km.nc'.format(dir_in, lat_rgn[i][0], lat_rgn[i][1])

    ds1 = xr.open_dataset(fn1)
    da1_list.append(ds1['hci'].sel(threshold=thrsh_scenario))
    lat_lbl_list.append('{}-{}'.format(lat_rgn[i][0], lat_rgn[i][1]))

nt = len(da1_list[0].time)
yrs = np.unique(da1_list[0].time.dt.year.data)
mon = np.unique(da1_list[0].time.dt.month.data)

num_yrs = len(yrs)
num_mon = len(mon)

data_mtrx = np.zeros([num_lat_rgn, num_yrs, num_mon])*np.nan
for i in range(num_lat_rgn):
    da1 = da1_list[i]
    for j in range(nt):
        yr1 = da1[j].time.dt.year.data - 0
        mon1 = da1[j].time.dt.month.data - 1
        in_yr = np.where(yrs == yr1)[0]
        in_mon = mon1
        data_mtrx[i, in_yr, in_mon] = da1[j].data

# cumsum across the years
chci_mtrx = np.cumsum(data_mtrx, axis=2)

# dataarray
da1_out = xr.DataArray(chci_mtrx, coords=[rgn_lbl, yrs, mon], dims=['region', 'year', 'month'])
da2_out = xr.DataArray(lat_lbl_list, coords=[rgn_lbl], dims=['region'])

# dataset and save
ds1_out = da1_out.to_dataset(name='cHCI')
ds1_out['lat_label'] = da2_out

# check if directory exist, if it doesn't then create
try:
    os.makedirs(dir_out)
except OSError:
    if not os.path.isdir(dir_out):
        raise
fn_out = '{}cHCI_4regions.nc'.format(dir_out)
ds1_out.to_netcdf(fn_out)
