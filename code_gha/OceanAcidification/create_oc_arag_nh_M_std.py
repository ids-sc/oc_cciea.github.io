import xarray as xr
import pandas as pd
from fun_pd_df2csvR_time import fun_pd_df2csvR_time


# ----------------------------------------------------------------------
# --BEGIN: Change These
# ----------------------------------------------------------------------
# --station wanted, two stations newport hydrographic at 5 and 25 km
sttn_wnt = ['NH05', 'NH25']
num_sttn = len(sttn_wnt)

# --input directory
dir_out = './data_gha/aragoniteNH/'
dir_in = dir_out

# --input file was derived from this excel file
fn_excel_in = '_AragSat'

# --input file type extension
file_type_in = '.nc'

# --variable name
var_name = 'Aragonite Saturation'

# --variable xr.ds name
var_wnt = 'AragoniteSat'

# --name of useful attributes
att_wnt = ['station', 'depth', 'lat', 'lon']
num_att = len(att_wnt)

# --IEA file names
file_pre = 'oc_arg_Newport'

# --IEA labels
y_lbl = 'Saturation state'
ttl_lbl = var_name

# --names of time, depth, lat dimensions
var_time = 'time'

# --output CSV file
dir_out = './csv_for_erddap/'
yr_csv_bgn = 1998

# ----------------------------------------------------------------------
# --END: Change These
# ----------------------------------------------------------------------

df_list = []
ts_lbl = []
depth_list = []
lon_list = []
lat_list = []
for i in range(0, num_sttn):
    # --create input filename
    fn_in = dir_in + sttn_wnt[i] + fn_excel_in + file_type_in

    # --open the netcdf files as an xarray
    dall = xr.open_dataset(fn_in)

    # --get the last year of the dataset
    yr_csv_end = dall.time.dt.year.data[-1]

    # --get the attributes
    station = dall.attrs[att_wnt[0]]
    depth = dall.attrs[att_wnt[1]]
    lat = dall.attrs[att_wnt[2]]
    lon = dall.attrs[att_wnt[3]]

    depth_list.append(depth)
    lon_list.append(lon)
    lat_list.append(lat)

    # --station label
    line_sttn_lbl = station

    # --create location label for the IEA title
    loc_lbl = ' ({:4.2f}N {:4.2f}W)'.format(lat, lon)

    # --variable as a pd df
    dfi = dall[var_wnt].to_dataframe()

    # --resample by taking 'ME' means, i.e. monthly means
    dfMmn = dfi.resample('ME').mean()
    dfMsd = dfi.resample('ME').std()

    # --combine mean and sd into one pd.df
    dfM = dfMmn.rename(index=str, columns={var_wnt: "data"})
    dfM['Datetime'] = pd.to_datetime(dfM.index)
    dfM = dfM.set_index('Datetime')

    dfM['sd'] = dfMsd.values
    ts_lbl1 = 'Monthly ' + ttl_lbl + \
        ' at {}'.format(depth.astype(int)) + ' m: ' + line_sttn_lbl + loc_lbl

    df_list.append(dfM)
    ts_lbl.append(ts_lbl1)

# file name and save the CSV
fn_out = '{}_M.csv'.format(file_pre)

metric_lbl = y_lbl

clmns_iea = ['year', 'month', 'time', 'data', 'error', 'SElo', 'SEup',
             'metric', 'timeseries', 'lat', 'lon', 'depth', 'order']

fn_out_csv = fun_pd_df2csvR_time(
    clmns_iea, df_list, lat_list, lon_list, depth_list, metric_lbl, ts_lbl,
    dir_out, fn_out, yr_csv_bgn, yr_csv_end)
