import itertools
import xarray as xr
import pandas as pd
import numpy as np
from fun_pd_df2csvR_time import fun_pd_df2csvR_time

# ----------------------------------------------------------------------
# --BEGIN: Change These
# ----------------------------------------------------------------------
# iea year
iea_yr = 2026
# iea_yr = 2026

# --station wanted, two stations newport hydrographic at 5 and 25 km
sttn_wnt = ['NH25_CTD', '933_300']
# sttn_wnt = ['NH05_CTD', '933_267']
num_sttn = len(sttn_wnt)

# --input directory
dir_in = ['./data_gha/DepthTimeTempIO', './data_gha/CalCofiIO/']
dir_in = ['./data_p14/DepthTimeTemp/', './data_p14/CalCofiIO/']

# --input file type extension
file_type_in = 'nc'

# --names of salinity and temperature in the netcdf file
var_wnt = ['Temperature', 'R_POTEMP']
var_name = ['Temperature', 'Temperature']
sttn_pre = ['Newport Hydrographic Station ', 'CalCOFI Station ']

# depths for the CSV file
z_wnt = [25, 50, 100]

# can have seperate label for each ds
title = var_name[0]
y_lbl = var_name[0]+'(°C)'
yr_clim_bgn = 1997
yr_clim_end = iea_yr

# directory out
dir_out = './data_gha/DepthTimeTempIO/'
# dir_out = './data_p14/DepthTimeTempIO/'


# ----------------------------------------------------------------------
# --END: Change These
# ----------------------------------------------------------------------

# months over clim time period
time_bgn = np.datetime64('{}-01'.format(yr_clim_bgn), 'M')
time_end = np.datetime64('{}-12'.format(yr_clim_end), 'M')
dtM = np.arange(time_bgn, time_end+1, dtype='datetime64[M]')
ntM = len(dtM)

# ----------------------------------------------------------------------------- Newport DATA
fn_in = dir_in[0] + '/' + sttn_wnt[0] + '.' + file_type_in
ds0 = xr.open_dataset(fn_in)
da0 = ds0[var_wnt[0]]

# nt, nd = ds0M[var_wnt[0]].shape
nt = da0.time.shape[0]
nd = da0.depth.shape[0]


num_z_wnt = len(z_wnt)
df_all_list = []
ts_lbl_list = []
metric_list = []
lon_list = []
lat_list = []
for i in range(0, num_z_wnt):
    # --get the attributes
    station = ds0.Station.data[0]
    lat = np.nanmean(ds0.Lat.data)
    lon = np.nanmean(ds0.Long.data)
    lon_list.append(lon)
    lat_list.append(lat)

    # --station label
    line_sttn_lbl = station

    # --create location label for the IEA title
    loc_lbl = ' ({:4.2f}N {:4.2f}W)'.format(lat, lon)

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
    dfM = dfMmn.rename(index=str, columns={var_wnt[0]: "data"})
    dfM['Datetime'] = pd.to_datetime(dfM.index)
    dfM = dfM.set_index('Datetime')
    dfM['sd'] = dfMsd.values

    ts_lbl1 = '{} m '.format(z_wnt[i]) + 'Monthly ' + title + ' ({}°N)'.format(int(lat))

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

fn_out = 'oc_{}_temperature_at_depths_M.csv'.format(sttn_wnt[0])
fn_out_csv = fun_pd_df2csvR_time(clmns_iea, df_flat, lat, lon, z_wnt, metric_flat, ts_lbl_flat, dir_out, fn_out, yr_csv_bgn, yr_csv_end)


# ----------------------------------------------------------------------------- CalCOFI data
fn_in = dir_in[1] + '/' + sttn_wnt[1] + '.' + file_type_in
ds1CC = xr.open_dataset(fn_in)

# get data on clim time period
da1CC = ds1CC[var_wnt[1]].sel(time=ds1CC[var_wnt[1]].time.dt.year.isin(np.arange(yr_clim_bgn, yr_clim_end+1)))

# summer 2020 has very large value > 40, remove and set to nan
time_correct = np.array('2020-07-13T00:00:00.000000000', dtype='datetime64[ns]')

in_time_correct = np.where(da1CC.time.data == time_correct)[0]
in_z_correct = np.logical_and(da1CC.depth.data >= 42, da1CC.depth.data <= 51).nonzero()[0]
data_correct = da1CC[:, in_time_correct].data.squeeze()
data_correct[in_z_correct] = np.nan
ind_correct = np.isfinite(data_correct)
data_int = np.interp(da1CC.depth.data, da1CC.depth.data[ind_correct],
                     data_correct[ind_correct], left=np.nan, right=np.nan)
da1CC[:, in_time_correct[0]] = data_int


df1_all_list = []
ts1_lbl_list = []
metric1_list = []
lon1_list = []
lat1_list = []
for i in range(0, num_z_wnt):
    # --get the attributes
    station = '{} {}'.format(ds1CC.Rpt_Line.data[0], ds1CC.Rpt_Sta.data[0])
    lat = np.nanmean(ds1CC.Lat_Dec.data)
    lon = np.nanmean(ds1CC.Lon_Dec.data)
    lon_list.append(lon)
    lat_list.append(lat)

    # --station label
    line_sttn_lbl = station

    # --create location label for the IEA title
    loc_lbl = ' ({:4.2f}N {:4.2f}W)'.format(lat, lon)

    # --variable as a xr.da and pd.df
    dai = da1CC.sel(depth=z_wnt[i])
    dfi = dai.to_dataframe()

    # remove depth column
    dfi = dfi.drop('depth', axis=1)

    # the last year of the csv file
    yr_csv_bgn = dfi.index.year[0]
    yr_csv_end = dfi.index.year[-1]

    # resample by taking 'M' means, i.e. monthly means
    dfMmn = dfi.resample('ME').mean()

    # --get std from xr.da 
    daMsd = dai.resample(time='ME').std(skipna=1)

    # combine mean and sd into one pd.df
    # dfM = dfMmn.rename(index=str, columns={var_wnt[1]: "data"})
    dfM = dfMmn.rename(columns={var_wnt[1]: "data"})
    dfM['Datetime'] = pd.to_datetime(dfM.index)
    dfM = dfM.set_index('Datetime')

    dfMmn = dfM.resample('QE-FEB').mean()
    dfMsd = dfM.resample('QE-FEB').std()
    # dfQ = dfMmn.rename(index=str, columns={var_wnt[1]: "data"})
    dfQ = dfMmn.rename(columns={var_wnt[1]: "data"})
    dfQ['sd'] = dfMsd.values.squeeze()

    ts_lbl1 = '{} m '.format(z_wnt[i]) + 'Quarterly ' + title + ' ({}°N)'.format(int(lat))

    # --Create monthly CSV, 'fun_pd_df2csvR' expects a list of pd.df. For
    # --the case of monthly means this list only consists of dfM, but a
    # --CSV for seasonal means will need a list of 4 pd.df for each season.
    df1_list = [dfQ]
    num_order = len(df_list)

    metric_lbl = y_lbl
    ts_lbl = [ts_lbl1]
    clmns_iea = ['year', 'month', 'time', 'index', 'error', 'SElo', 'SEup',
                 'metric', 'timeseries', 'lat', 'lon', 'depth', 'order']

    df1_all_list.append(df1_list)
    ts1_lbl_list.append(ts_lbl)
    metric1_list.append([str(metric_lbl)])

df1_flat = list(itertools.chain(*df1_all_list))
ts1_lbl_flat = list(itertools.chain(*ts1_lbl_list))
metric1_flat = list(itertools.chain(*metric1_list))

fn_out = 'oc_{}_temperature_at_depths_M.csv'.format(sttn_wnt[1])
fn_out_csv = fun_pd_df2csvR_time(clmns_iea, df1_flat, lat, lon, z_wnt, metric1_flat, ts1_lbl_flat, dir_out, fn_out, yr_csv_bgn, yr_csv_end)
