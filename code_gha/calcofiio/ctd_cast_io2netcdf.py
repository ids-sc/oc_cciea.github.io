import os
import xarray as xr
import pandas as pd
import numpy as np
import requests
import datetime
import seawater as sw
from numpy import ma


# ----------------------------------------------------------------------
# --BEGIN: Change These
# ----------------------------------------------------------------------
# Creates two netcdf files
# 1) 'io_cast_all_ctd.nc' -- has most the data interopolated on bottle depth
# 2) 'io_cast_ctd.nc' -- has the best available columns interpolated 1 m 
#                       intervals, data to be appended to the bottle database
# --max depth of data matrix (time x depth) for each station
dpth1_int = np.array([0, 2, 4, 8, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 125, 150, 200, 250, 300, 350, 400, 450, 500, 520, 540])

# -- max depth of data matrix (time x depth) used to append to the bottle database
max_b_dpth = 500
dpth2_int = np.arange(0, max_b_dpth+1)

# -- files of stations
file_s = './data_gha/CalCofiIO/calcofi_stations66.csv'
# file_s = './oc_cciea.github.io/data_gha/CalCofiIO/calcofi_stations66.csv'

# -- download url for the ctd-cast netcdf file and temporary directory to save it 
url_d = 'https://storage.calcofi.io/calcofi-files-public/netcdf/calcofi_ctd-cast/df8c4b4ef4bf2284390c3384/calcofi_ctd-cast.nc'

dir_ctd_d = './data_gha/CalCofiIO/data_from_calcofi_org/tmp/'
# dir_ctd_d = './oc_cciea.github.io/data_gha/CalCofiIO/data_from_calcofi_io/tmp/'

# -- organize the data by year and quarter
yrs_bgn_d = 2021
qrtr_d = [1, 2, 3, 4]
mon_qrtr_subset_d = np.array([1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 4])

# ---------------------STATION
line_s = 'Line'
sttn_s = 'Station'

# ---------------------CTD
var1_d_lbl = ['line', 'sttn', 'lat', 'lon', 'quarter', 'month']

# var2_d_wnt = ['btl_ammonium', 'btl_chlorophyll_a', 'btl_depth', 'btl_nitrate', 'btl_nitrite','btl_phaeopigment', 'btl_phosphate', 'btl_silicate', 'btl_temperature', 'dynamic_height', 'est_chlorophyll_a_cruise_corr', 'est_chlorophyll_a_sta_corr', 'est_nitrate_cruise_corr', 'est_nitrate_sta_corr', 'fluorescence_v', 'isus_v', 'oxygen_btl_ml_l', 'oxygen_btl_umol_kg', 'oxygen_ml_l_1', 'oxygen_ml_l_1_cruise_corr', 'oxygen_ml_l_1_sta_corr', 'oxygen_ml_l_2', 'oxygen_ml_l_2_cruise_corr', 'oxygen_ml_l_2_sta_corr', 'oxygen_ml_l_ave_cruise_corr', 'oxygen_ml_l_ave_sta_corr', 'oxygen_umol_kg_1', 'oxygen_umol_kg_2', 'oxygen_umol_kg_ave_sta_corr', 'par', 'ph', 'pressure', 'salinity_1', 'salinity_1_corr', 'salinity_2', 'salinity_2_corr', 'salinity_ave_corr', 'salinity_btl', 'sigma_theta_1', 'spar', 'specific_volume_anomaly', 'temperature_ave', 'transmissometer']
var2_d_wnt = ['btl_ammonium', 'btl_chlorophyll_a', 'btl_depth', 'btl_nitrate', 'btl_nitrite','btl_phaeopigment', 'btl_phosphate', 'btl_silicate', 'btl_temperature', 'dynamic_height', 'fluorescence_v', 'oxygen_btl_ml_l', 'oxygen_btl_umol_kg', 'oxygen_ml_l_1', 'oxygen_ml_l_1_cruise_corr', 'oxygen_ml_l_1_sta_corr', 'oxygen_ml_l_2', 'oxygen_ml_l_2_cruise_corr', 'oxygen_ml_l_2_sta_corr', 'oxygen_ml_l_ave_cruise_corr', 'oxygen_ml_l_ave_sta_corr', 'oxygen_umol_kg_1', 'oxygen_umol_kg_2', 'oxygen_umol_kg_ave_sta_corr', 'par', 'ph', 'salinity_1', 'salinity_1_corr', 'salinity_2', 'salinity_2_corr', 'salinity_ave_corr', 'salinity_btl', 'sigma_theta_1', 'spar', 'specific_volume_anomaly', 'temperature_ave']

# var2_b_wnt = ['temperature_ave', 'salinity_ave_corr', 'sigma_theta_1', 'dynamic_height', 'oxygen_ml_l_ave_sta_corr', 'oxygen_btl_ml_l', 'btl_silicate', 'btl_phosphate', 'btl_nitrate', 'btl_nitrite', 'btl_chlorophyll_a', 'btl_phaeopigment']
var2_b_wnt = ['temperature_ave', 'salinity_ave_corr', 'sigma_theta_1', 'dynamic_height', 'oxygen_ml_l_1', 'oxygen_ml_l_ave_sta_corr', 'btl_silicate', 'btl_phosphate', 'btl_nitrate', 'btl_nitrite', 'btl_chlorophyll_a', 'btl_phaeopigment']

# use the bottle labels for the (doesn't seem to have O2Sat so I just put bottle oxygen
var2_b_lbl = ['R_POTEMP', 'R_SALINITY', 'R_SIGMA', 'R_DYNHT', 'R_O2', 'R_O2Sat', 'R_SIO3', 'R_PO4', 'R_NO3', 'R_NO2', 'R_CHLA', 'R_PHAEO']

# -- output NetCDF file
var2_d_lbl = var2_d_wnt

# output directory, save two data files
# fn1_out: can be used for diagnostic as it has all the data saved, especially oxygen
# fn2_out: will be a curated dataset using the best columns so that it can be append to the bottle
dir_out = './data_gha/CalCofiIO/'
# dir_out = './data_p14/CalCofiIO/'
fn1_out = 'io_cast_all_ctd.nc'
fn2_out = 'io_cast_ctd.nc'

# ----------------------------------------------------------------------
# --END: Change These
# ----------------------------------------------------------------------

# --get the size of input variables
#num_var1_d = len(var1_d_wnt)
num_int1 = np.size(dpth1_int)
num_int2 = np.size(dpth2_int)
num_var1_d = len(var1_d_lbl)
num_var2_d = len(var2_d_wnt)
num_var2_b = len(var2_b_wnt)
num_qrtr_d = len(qrtr_d)

# --------------------------------------------------------------------
# --Lines and Stations
# --get line/sttn of 66 "core" stations
# --------------------------------------------------------------------
df_s = pd.read_csv(file_s)
sttn_ps = df_s[line_s].astype(str)+'_'+df_s[sttn_s].astype(str)
sttn_wnt = sttn_ps.values
num_sttn = len(sttn_wnt)

# --------------------------------------------------------------------
# --download the netcdf ctd_cast file form calcofi.io
# check if temporary directory exist, if it doesn't then create
# --------------------------------------------------------------------
try:
    os.makedirs(dir_ctd_d)
except OSError:
    if not os.path.isdir(dir_ctd_d):
        raise
fn_dir_download = '{}calcofi_io_ctd_cast.nc'.format(dir_ctd_d)
ddd = requests.get(url_d, timeout=50)
open(fn_dir_download, 'wb').write(ddd.content)

ds1 = xr.open_dataset(fn_dir_download)

# --------------------------------------------------------------------
# --Process CTD data
# --------------------------------------------------------------------
da1 = ds1['grid_key']

num_profile = da1.shape[0]

station_list = []
sttn_vec = np.zeros(num_profile)
line_vec = np.zeros(num_profile)
yrs_vec = np.zeros(num_profile)
mon_vec = np.zeros(num_profile)
day_vec = np.zeros(num_profile)

in1_vec = np.zeros(num_profile)
in2_vec = np.zeros(num_profile)
in1 = 0

for i in range(num_profile):
    d1 = da1.data[i]
    sttn_vec[i] = float(str(d1).split('-')[0][4:])
    line_vec[i] = float(str(d1).split('-')[1][2:-1])

    yrs_vec[i] = int(str(ds1.time.data[i])[0:4])
    mon_vec[i] = int(str(ds1.time.data[i])[5:7])
    day_vec[i] = int(str(ds1.time.data[i])[8:10])
    station_list.append('{}_{}'.format(line_vec[i], sttn_vec[i]))

    in1_vec[i] = in1
    in2 = in1 + ds1['rowSize'][i].data
    in2_vec[i] = in2
    in1 = in2
    
yrs_d = np.arange(yrs_bgn_d, np.nanmax(yrs_vec)+1)
num_yrs_d = len(yrs_d)
station_d = np.unique(station_list)

var1_mtrx_qrtr_d = np.zeros([num_sttn, num_var1_d, num_yrs_d, num_qrtr_d])*np.nan
var2_mtrx_qrtr_d = np.zeros([num_sttn, num_var2_d, num_int1, num_yrs_d, num_qrtr_d])*np.nan
yr_vec_qrtr_d = np.zeros([num_sttn, num_yrs_d, num_qrtr_d])*np.nan
jd_vec_qrtr_d = np.zeros([num_sttn, num_yrs_d, num_qrtr_d])*np.nan

for iii in range(num_yrs_d):
    print('d - {}: {}'.format(iii, num_yrs_d))
    # get all profiles for a year
    in_yr = np.where(yrs_vec == yrs_d[iii])[0]
    # get the unique cruise_key for the year
    ck = np.unique(ds1.cruise_key.data[in_yr])
    num_ck = len(ck)

    for ii in range(num_ck):
        # check to see the quarter
        ck_split = str(ck[ii]).split('-')
        ck_mon = int(ck_split[1])
        qrtr1 = mon_qrtr_subset_d[ck_mon-1]
        in_qrtr1 = qrtr1 - 1
        # now get all profiles associated with this cruise_key for this year
        in_ck = np.where(ds1.cruise_key.data[in_yr] == ck[ii])
        in1 = in1_vec[in_yr][in_ck]
        in2 = in2_vec[in_yr][in_ck]
        station1 = np.array(station_list)[in_yr][in_ck]
        line1 = line_vec[in_yr][in_ck]
        sttn1 = sttn_vec[in_yr][in_ck]
        yrs1 = yrs_vec[in_yr][in_ck]
        mon1 = mon_vec[in_yr][in_ck]
        day1 = day_vec[in_yr][in_ck]
        lat1 = ds1['latitude'][in_yr][in_ck]
        lon1 = ds1['longitude'][in_yr][in_ck]
        for jj in range(0, num_sttn):
            in_sttn = np.where(station1 == sttn_wnt[jj])[0]
            num_d_unq = len(in_sttn)
            if num_d_unq > 0:
                var1_mtrx_qrtr_d[jj, 0, iii, in_qrtr1] = line1[in_sttn][0]
                var1_mtrx_qrtr_d[jj, 1, iii, in_qrtr1] = sttn1[in_sttn][0]
                var1_mtrx_qrtr_d[jj, 2, iii, in_qrtr1] = lat1[in_sttn][0]
                var1_mtrx_qrtr_d[jj, 3, iii, in_qrtr1] = lon1[in_sttn][0]
                var1_mtrx_qrtr_d[jj, 4, iii, in_qrtr1] = qrtr1
                var1_mtrx_qrtr_d[jj, 5, iii, in_qrtr1] = ck_mon
                # var1_mtrx_qrtr_d[jj, 6, iii, in_qrtr1] = day1[in_sttn][0]

                yy = int(yrs1[in_sttn][0])
                mm = int(mon1[in_sttn][0])
                dd = int(day1[in_sttn][0])
                date = datetime.datetime(yy, mm, dd, 12)
                julian_day = int(date.strftime('%j'))

                yr_vec_qrtr_d[jj, iii, in_qrtr1] = yy
                jd_vec_qrtr_d[jj, iii, in_qrtr1] = julian_day

                # --create data matrix (variables X interp depths X unique dates)
                unq_mtrx_d = np.zeros([num_var2_d, num_int1, num_d_unq])*np.nan

                for kk in range(0, num_d_unq):
                    in_sttnk = in_sttn[kk]
                    in1k = int(in1[in_sttnk])
                    in2k = int(in2[in_sttnk])
                    for ll in range(0, num_var2_d):
                        lbl_var_wnt = var2_d_wnt[ll]
                        da1z = ds1['depth'][in1k:in2k]
                        da1l = ds1[lbl_var_wnt][in1k:in2k]

                        # interpolate
                        z1 = da1z.data
                        var_ll = da1l.data
                        # --masked array for missing values
                        vard = ma.array(var_ll, mask=np.isnan(var_ll))
                        dpthd = ma.array(z1, mask=np.isnan(var_ll))
                        if dpthd.compressed().size > 0:
                            data_int = np.interp(dpth1_int, dpthd.compressed(
                            ), vard.compressed(), left=np.nan, right=np.nan)
                        else:
                            data_int = np.zeros(num_int1)*np.nan

                        unq_mtrx_d[ll, :, kk] = data_int

                # --2D variables, take mean of all casts to get a single profile
                # --for a given station
                var2_mtrx_qrtr_d[jj, :, :, iii, in_qrtr1] = np.nanmean(unq_mtrx_d, axis=2)

# Create a netcdf file with the prelim data
var1_mtrx_d = np.reshape(var1_mtrx_qrtr_d, [num_sttn, num_var1_d, num_yrs_d*num_qrtr_d])
var2_mtrx_d = np.reshape(var2_mtrx_qrtr_d, [num_sttn, num_var2_d, num_int1, num_yrs_d*num_qrtr_d])
yr_vec_d = np.reshape(yr_vec_qrtr_d, [num_sttn, num_yrs_d*num_qrtr_d])
jd_vec_d = np.reshape(jd_vec_qrtr_d, [num_sttn, num_yrs_d*num_qrtr_d])
indx_time_d = np.arange(0, num_yrs_d*num_qrtr_d)
da1d_out = xr.DataArray(var1_mtrx_d, coords=[sttn_wnt, var1_d_lbl, indx_time_d], dims=['station', 'var1', 'index_time'])
da2d_out = xr.DataArray(var2_mtrx_d, coords=[sttn_wnt, var2_d_lbl, dpth1_int, indx_time_d], dims=['station', 'var2', 'depth', 'index_time'])
da3d_out = xr.DataArray(yr_vec_d, coords=[sttn_wnt, indx_time_d], dims=['station', 'index_time'])
da4d_out = xr.DataArray(jd_vec_d, coords=[sttn_wnt, indx_time_d], dims=['station', 'index_time'])

ds1d_out = da1d_out.to_dataset(name='var1_mtrx_d')
ds1d_out['var2_mtrx_d'] = da2d_out
ds1d_out['yr_d'] = da3d_out
ds1d_out['jd_d'] = da4d_out

# # -------------------------------------------------------
# # --create the ctd cast data that will be append to the bottle
# # -------------------------------------------------------
var2_b_list = [var2_b_wnt]
var2_mtrx_b = np.zeros([num_sttn, num_var2_b, num_int2, num_yrs_d*num_qrtr_d])*np.nan
for ii in range(0, num_yrs_d*num_qrtr_d):
    print('b - {}: {}'.format(iii, num_yrs_d))

    # get the column variable names
    var2_b_wnt = var2_b_list[0]

    for jj in range(0, num_sttn):
        da1jj = ds1d_out['var2_mtrx_d'][jj, :, :, ii]
        zjj = da1jj.depth.data
        for ll in range(0, num_var2_b):
            # get the data wanted
            lbl_var_wnt = var2_b_wnt[ll]
            lbl_chck = var2_b_lbl[ll]
            if lbl_chck == 'R_O2Sat':
                t = da1jj.sel(var2=var2_b_wnt[0])
                s = da1jj.sel(var2=var2_b_wnt[1])
                sato2 = sw.satO2(s, t)
                da1ll = xr.DataArray(sato2, coords=[zjj], dims=['depth'])
            else:
                da1ll = da1jj.sel(var2=lbl_var_wnt)

            # interpolate
            dpth_ll = da1ll.depth.data
            var_ll = da1ll.data

            # --masked array for missing values
            var_ll_m = ma.array(var_ll, mask=np.isnan(var_ll))
            dpth_ll_m = ma.array(dpth_ll, mask=np.isnan(var_ll))

            if dpth_ll_m.compressed().size > 0:
                data_int = np.interp(dpth2_int, dpth_ll_m.compressed(
                ), var_ll_m.compressed(), left=np.nan, right=np.nan)
            else:
                data_int = np.zeros(num_int2)*np.nan

            var2_mtrx_b[jj, ll, :, ii] = data_int

# Create a netcdf file with the ctd_cast data
da1b_out = xr.DataArray(var1_mtrx_d, coords=[sttn_wnt, var1_d_lbl, indx_time_d], dims=['station', 'var1', 'index_time'])
da2b_out = xr.DataArray(var2_mtrx_b, coords=[sttn_wnt, var2_b_lbl, dpth2_int, indx_time_d], dims=['station', 'var2', 'depth', 'index_time'])
da3b_out = xr.DataArray(yr_vec_d, coords=[sttn_wnt, indx_time_d], dims=['station', 'index_time'])
da4b_out = xr.DataArray(jd_vec_d, coords=[sttn_wnt, indx_time_d], dims=['station', 'index_time'])

ds1b_out = da1b_out.to_dataset(name='var1_mtrx_d')
ds1b_out['var2_mtrx_d'] = da2b_out
ds1b_out['yr_d'] = da3b_out
ds1b_out['jd_d'] = da4b_out

# -------------------------------------------------------
# --create output directory and save xarray dataset to netcdf file
# -------------------------------------------------------
# --check if directory exist, if it doesn't then create
try:
    os.makedirs(dir_out)
except OSError:
    if not os.path.isdir(dir_out):
        raise

# --Save Dataset to a netcdf file
dir1_fn = dir_out + '/' + fn1_out
dir2_fn = dir_out + '/' + fn2_out
ds1d_out.to_netcdf(dir1_fn)
ds1b_out.to_netcdf(dir2_fn)

# remove netcdf downloaded from calcofi.io
os.remove(fn_dir_download)
