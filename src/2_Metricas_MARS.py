import warnings
warnings.filterwarnings("ignore")
from netCDF4 import Dataset
import numpy as np
import datetime as dt
import glob
import pandas as pd
import datetime as dt
import xarray as xr
import os
import matplotlib.pyplot as plt
import cartopy # Importa cartopy
import cartopy.crs as ccrs # Importa cartopy
from cartopy.feature import ShapelyFeature # Leer shapefiles
from cartopy.io.shapereader import Reader  # Leer shapefiles
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm
from Funciones import *
from Metricas import *

#Rutas: carpetas donde se almacenan los datos y las figuras (ejemplos genericos)
ruta_nuevo_mars = '/ruta/datos_mars/'   #contiene 01_NC/<producto>/PPT_MARS_*.nc
ruta_imerg = '/ruta/datos_imerg/'       #contiene 006_IMERG/04_Historicos/NC/PPT_*_IMERG.nc
ruta_fig = '/ruta/figuras/'             #carpeta donde se guardan las figuras generadas

meses_dict = {1: 'ENE', 2: 'FEB', 3: 'MAR', 4: 'ABR', 5: 'MAY', 6: 'JUN',
			7: 'JUL', 8: 'AGO', 9: 'SEP', 10: 'OCT', 11: 'NOV', 12: 'DIC'}

trimestres = {'DEF':[12,1,2], 'MAM':[3,4,5], 'JJA':[6,7,8], 'SON':[9,10,11]}

comandos = {'HRES':['01', 'D', '2010-01-01', '2024-12-31',11],
			'ENS':['01', 'D', '2010-01-01', '2024-12-31',16],
			'ENS_ext':['04', 'S', '2012-01-02', '2024-12-31',6]	}


for prod in list(comandos.keys())[:]:
	print(prod)
	if prod == 'ENS': name_prod = 'ENS_control'
	else: name_prod = prod

	cant_horizontes = comandos[prod][4]
	resol_espacial = comandos[prod][0]
	resol_temporal = comandos[prod][1]
	
	#abrir IMERG
	archivo_imerg = f'{ruta_imerg}006_IMERG/04_Historicos/NC/PPT_{resol_temporal}_{resol_espacial}_IMERG.nc'
	ds_imerg_total = xr.open_dataset(archivo_imerg)
	fechas_imerg = ds_imerg_total.indexes['time']
	lat_imerg, lon_imerg = ds_imerg_total.lat.data, ds_imerg_total.lon.data
	ppt_imerg = np.array(ds_imerg_total['ppt'])
	ds_imerg_total.close()
	
	lat_min, lat_max = lat_imerg[-1], lat_imerg[0]
	lon_min, lon_max = lon_imerg[0], lon_imerg[-1]
	

	#Leer MARS
	year_i = comandos[prod][2][:4]
	year_f = comandos[prod][3][:4]
	
	if prod == 'ENS_ext': archivo_mars = f'{ruta_nuevo_mars}01_NC/{name_prod}/PPT_MARS_ENS_ext_2012_2024_P50.nc'
	else: archivo_mars = f'{ruta_nuevo_mars}01_NC/{name_prod}/PPT_MARS_{prod}_{year_i}_{year_f}.nc'
	ds_mars_total = xr.open_dataset(archivo_mars)
	fechas_mars = np.array(ds_mars_total['fechas_hor'])
	if prod != 'ENS_ext':ds_mars_total['lon'] = np.round(ds_mars_total['lon'] - 360,1)
	ds_mars_total.close()
	
	#Recortar MARS al dominio de IMERG
	ds_mars = ds_mars_total.sel(lat=slice(lat_max, lat_min),lon=slice(lon_min, lon_max))
	lat_mars, lon_mars = ds_mars.lat.data, ds_mars.lon.data 
	ppt_mars = np.array(ds_mars['tprate'])
	ds_mars.close()
	
	horizontes = range(cant_horizontes)
	for j, horizonte in enumerate(horizontes[:]):
		print(horizonte)

		fechas_horizonte = pd.to_datetime(fechas_mars[:,horizonte])
		ppt_mars_horizonte = ppt_mars[:,horizonte,:,:]

		ppt_mars_horizonte = ppt_mars_horizonte[np.isin(fechas_horizonte, fechas_imerg)]
		fechas_horizonte = fechas_horizonte[np.isin(fechas_horizonte, fechas_imerg)]
		ppt_imerg_horizonte = ppt_imerg[np.isin(fechas_imerg, fechas_horizonte)]

		print('Análisis de CORRELACION')
		'CORRELACIÓN'
		tipo_graf = 'Correlacion'
		ruta_var = f'{ruta_fig}1_Desempeño/{prod}/'
		if not os.path.isdir(ruta_var): os.mkdir(ruta_var)
		ruta_graf = f'{ruta_var}{tipo_graf}/'
		if not os.path.isdir(ruta_graf): os.mkdir(ruta_graf)
		name = f'{tipo_graf}_{prod}_IMERG_H{horizonte}_Spearman.png'
		ruta_save = f'{ruta_graf}{name}'
		norm, cm = Color_Bar(np.arange(0,1.1,0.1), ['white', 'gold', 'darkred', 'black'])
		grafica_metricas_trim_total(tipo_graf, prod, fechas_horizonte, ppt_mars_horizonte, ppt_imerg_horizonte, lon_mars, lat_mars, norm,cm, horizonte, ruta_save)

		print('Análisis de BIAS')
		'BIAS'
		tipo_graf = 'BIAS'
		ruta_var = f'{ruta_fig}1_Desempeño/{prod}/'
		if not os.path.isdir(ruta_var): os.mkdir(ruta_var)
		ruta_graf = f'{ruta_var}{tipo_graf}/'
		if not os.path.isdir(ruta_graf): os.mkdir(ruta_graf)
		name = f'Bias_{prod}_IMERG_H{horizonte}.png'
		ruta_save = f'{ruta_graf}{name}'
		norm, cm = Color_Bar([0.0,0.2,0.4,0.6,0.8,1.2,1.4,1.6,1.8,2.0], ['purple', 'white', 'orange'])
		grafica_metricas_trim_total(tipo_graf, prod, fechas_horizonte, ppt_mars_horizonte, ppt_imerg_horizonte, lon_mars, lat_mars, norm,cm, horizonte, ruta_save)

		print('Análisis de RMSE')
		'RMSE'
		tipo_graf = 'RMSE'
		ruta_var = f'{ruta_fig}1_Desempeño/{prod}/'
		if not os.path.isdir(ruta_var): os.mkdir(ruta_var)
		ruta_graf = f'{ruta_var}{tipo_graf}/'
		if not os.path.isdir(ruta_graf): os.mkdir(ruta_graf)
		name = f'RMSE_{prod}_IMERG_H{horizonte}.png'
		ruta_save = f'{ruta_graf}{name}'

		if prod == 'ENS_ext': lim_ppt = 85; dif = 5
		else: lim_ppt = 21; dif = 2
		norm, cm = Color_Bar(np.arange(0,lim_ppt,dif), ['white', 'green', 'dodgerblue', 'darkblue'])
		grafica_metricas_trim_total(tipo_graf, prod, fechas_horizonte, ppt_mars_horizonte, ppt_imerg_horizonte, lon_mars, lat_mars, norm,cm, horizonte, ruta_save)
		