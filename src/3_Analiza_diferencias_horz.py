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
import shapefile
import seaborn as sns
from shapely.geometry import Point
from shapely.geometry import Polygon
from Funciones import *
from Metricas import *

csfont = {'fontname':'serif', 'size':16,'weight' : 500}
mpl.rcParams['font.family'] = 'serif'
mpl.rcParams['font.size'] = 14

#Rutas: carpetas donde se almacenan los datos y las figuras (ejemplos genericos)
ruta_nuevo_mars = '/ruta/datos_mars/'   #contiene 1_NC_historico/PPT_<producto>_<anio inicial>_<anio final>.nc
ruta_fig = '/ruta/figuras/'             #carpeta donde se guardan las figuras generadas
ruta_shape = '/ruta/shapefiles/'        #contiene Departamentos.shp, Cuencas_Join.shp y la carpeta Cuencas_IND/

shp = [ruta_shape + 'Departamentos.shp', ruta_shape + 'Cuencas_Join.shp']; alphas=[0.1, 1]

comandos = {'HRES':['01', 'D', '2010-01-01', '2024-12-31',11],
			'ENS':['02', 'D', '2010-01-01', '2024-12-31',16],
			'ENS_ext':['04', 'S', '2010-01-01', '2024-12-31',6]	}




#box plots
if True:
	cuencas = ['Sogamoso', 'Jaguas', 'San_Carlos']
	for prod in list(comandos.keys())[1:2]:
		print(prod)

		cant_horizontes = comandos[prod][4]
		resol_espacial = comandos[prod][0]
		resol_temporal = comandos[prod][1]
		
		lat_min, lat_max =  8.0, 3.5
		lon_min, lon_max = -76.2, -72

		#Leer MARS
		year_i = comandos[prod][2][:4]
		year_f = comandos[prod][3][:4]
		archivo_mars = f'{ruta_nuevo_mars}1_NC_historico/PPT_{prod}_{year_i}_{year_f}.nc'
		ds_mars_total = xr.open_dataset(archivo_mars)
		ds_mars_total = ds_mars_total.sortby('lat', ascending=True)
		ds_mars_total['lon'] = np.round(ds_mars_total['lon'] - 360,1)
		fechas_mars = np.array(ds_mars_total['fechas_hor'])
		ds_mars_total.close()

		#Recortar MARS al dominio de cuencas
		ds_mars = ds_mars_total.sel(lat=slice(lat_max, lat_min),lon=slice(lon_min, lon_max))
		lat_mars, lon_mars = ds_mars.lat.data, ds_mars.lon.data 
		ppt_mars = np.array(ds_mars['tprate'])
		ds_mars.close()

		horizontes = range(cant_horizontes)
		horizontes_ultimos = [8,9,10]

		for cuenca in cuencas[:]:
			print(cuenca)
			#Leer shape cuenca
			if cuenca == 'Jaguas':
				ruta_shp_cuenca = f'{ruta_shape}Cuencas_IND/Cuencas_SIN_Name_1_ASANLORENZO'
			elif cuenca == 'San_Carlos':
				ruta_shp_cuenca = f'{ruta_shape}Cuencas_IND/Cuencas_SIN_Name_1_SANCARLOS'
			elif cuenca == 'Sogamoso':
				ruta_shp_cuenca = f'{ruta_shape}Cuencas_IND/Cuencas_SIN_Name_1_SOGAMOSO'

			#Se evalúa la diferencia de los últimos horz respecto a los otros horiozntes
			promedios_por_horizonte = []
			for j, horizonte in enumerate(horizontes[:]):

				fechas_horizonte = pd.to_datetime(fechas_mars[:,horizonte])
				ppt_mars_horizonte = ppt_mars[:,horizonte,:,:]

				new_ppt, new_lat, new_lon = cambia_res(0.05, ppt_mars_horizonte, lat_mars, lon_mars, norte_sur = False)

				data_cuenca_ult_hor, lon_lat_nc = cut(ruta_shp_cuenca, new_ppt, new_lat, new_lon)

				#promedio de lat y lon 
				data_hor_tiempo = np.nanmean(data_cuenca_ult_hor, axis=(1,2))

				promedios_por_horizonte.append(data_hor_tiempo)
			
			df_boxplot = pd.DataFrame()

			for j, valores in enumerate(promedios_por_horizonte):
				df_tmp = pd.DataFrame({
					"Horizonte": [horizontes[j]] * len(valores),
					"Promedio": valores
				})
				df_boxplot = pd.concat([df_boxplot, df_tmp], ignore_index=True)
			
			if prod == 'HRES':
				if cuenca == 'Jaguas': lim_y = 120
				elif cuenca == 'San_Carlos': lim_y = 125
				else: lim_y = 60
			if prod == 'ENS':
				if cuenca == 'Jaguas': lim_y = 100
				elif cuenca == 'San_Carlos': lim_y = 125
				else: lim_y = 65
			

			plt.figure(figsize=(10, 6))
			sns.boxplot(data=df_boxplot, x="Horizonte", y="Promedio")
			plt.xlabel("Horizonte")
			plt.ylabel("PPT [mm/día]")
			plt.ylim(0,lim_y)
			plt.title(f"Distribución temporal por horizonte {cuenca}", fontweight = 'bold')
			plt.grid(True)
			plt.tight_layout()

			ruta_prod = f'{ruta_fig}3_Difs_horizontes/{prod}/'
			if not os.path.isdir(ruta_prod): os.mkdir(ruta_prod)

			ruta_var = f'{ruta_prod}Boxplot/'
			if not os.path.isdir(ruta_var): os.mkdir(ruta_var)
			name = f'PPT_{prod}_{cuenca}.png'
			plt.savefig(f'{ruta_var}{name}', bbox_inches='tight', dpi=150)
			plt.close()
			


#Grafica diferencias espacial
if True:
	for prod in list(comandos.keys())[:]:
		print(prod)

		cant_horizontes = comandos[prod][4]
		resol_espacial = comandos[prod][0]
		resol_temporal = comandos[prod][1]
		
		lat_min, lat_max = 3.5, 8.0
		lon_min, lon_max = 283.8, 288.0

		#Leer MARS
		year_i = comandos[prod][2][:4]
		year_f = comandos[prod][3][:4]
		archivo_mars = f'{ruta_nuevo_mars}1_NC_historico/PPT_{prod}_{year_i}_{year_f}.nc'
		ds_mars_total = xr.open_dataset(archivo_mars)
		fechas_mars = np.array(ds_mars_total['fechas_hor'])
		ds_mars_total.close()

		#Recortar MARS al dominio de cuencas
		ds_mars = ds_mars_total.sel(lat=slice(lat_max, lat_min),lon=slice(lon_min, lon_max))
		lat_mars, lon_mars = ds_mars.lat.data, ds_mars.lon.data 
		ppt_mars = np.array(ds_mars['tprate'])
		ds_mars.close()

		#Transforma lons de MARS
		lon_mars = lon_mars - 360

		horizontes = range(cant_horizontes)
		horizontes_ultimos = [8,9,10]

		for hor_ult in horizontes_ultimos[1:2]:
			print(f'Últ. hor: {hor_ult}')

			ppt_mars_ult_hor = ppt_mars[:,hor_ult,:,:]

			#Se evalúa la diferencia de los últimos horz respecto a los otros horiozntes
			ciclo = 'diferencia_abs' #diferencia_abs diferencia_porc

			fig, ax = plt.subplots(3, 4, figsize=(12, 8), subplot_kw={'projection': ccrs.PlateCarree()})
			for j, horizonte in enumerate(horizontes[:]):
				print(horizonte)

				if horizonte == hor_ult: continue #no evalúa info del mismo horizonte

				fechas_horizonte = pd.to_datetime(fechas_mars[:,horizonte])
				ppt_mars_horizonte = ppt_mars[:,horizonte,:,:]


				if ciclo == 'diferencia_porc':
					data, lat, lon = ((ppt_mars_horizonte - ppt_mars_ult_hor)/ppt_mars_ult_hor)*100, lat_mars, lon_mars #diferencia
					colors = ['b', 'white','r']
					lim = 45#1 45
					delta_g = 5#0.2 5
					bounds = np.arange(-lim,lim+delta_g,delta_g)
					norm_data, cm_data = Color_Bar(bounds, colors)
					limite =  6 #6 delta_g+0.1
					num = len(bounds)
					label_bar  = f'Diferencia % PPT MARS H{hor_ult} PPT MARS [%]'
					titulo = f'Diferencia % PPT MARS H{hor_ult}'
				else:
					data, lat, lon = (ppt_mars_horizonte - ppt_mars_ult_hor), lat_mars, lon_mars #diferencia
					colors = ['b', 'white','r']
					lim = 6#1 45
					delta_g = 1#0.2 5
					bounds = np.arange(-lim,lim+delta_g,delta_g)
					norm_data, cm_data = Color_Bar(bounds, colors)
					limite =  delta_g+0.1 #6
					num = len(bounds)
					label_bar  = f'Diferencia PPT MARS H{hor_ult} [mm/día]'
					titulo = f'Diferencia absoluta PPT MARS H{hor_ult}'

				cmap_data = center_white_anom('bwr', num, bounds, limite)
				
				if horizonte < 4: h = 0; i = horizonte
				elif horizonte >=4 and horizonte <=7: h = 1; i = horizonte - 4
				else: 
					if hor_ult == 8: sustrae = hor_ult + 1
					elif hor_ult == 9: 
						if horizonte == 8: sustrae = 8
						else: sustrae = hor_ult
					else: sustrae = 8
					h = 2; i = horizonte - sustrae

				mean_data = np.nanmean(data, axis = 0)

				dx = 5.0; dy = 5.0; decim_lon = 1; decim_lat = 1
				set_extent = [np.min(lon), np.max(lon), np.min(lat), np.max(lat)]
				x, y = np.meshgrid(lon, lat)

				ax[h][i].set_extent(set_extent, crs=ccrs.PlateCarree())
				ax[h][i].add_feature(cartopy.feature.BORDERS)
				ax[h][i].add_feature(cartopy.feature.COASTLINE)

				for m in range(len(shp)):
					if alphas != None:shape_feature = ShapeFile_Cartopy(shp[m], alphas[m])
					else:shape_feature = ShapeFile_Cartopy(shp[m])
					ax[h][i].add_feature(shape_feature)
				
				datos = ax[h][i].pcolormesh(x, y, mean_data, cmap=cmap_data, norm= norm_data, alpha=1, zorder=0, shading='nearest')
				ax[h][i].set_title(f'H{horizonte}')
			
			#Agrega cbars
			tamaño_cbar = 14
			cbar_ax1 = fig.add_axes([0.9, 0.3, 0.01, 0.5])
			if 'diferencia' not in ciclo:cbar1 = fig.colorbar(datos, cax=cbar_ax1, orientation='vertical', extend='max')
			else: cbar1 = fig.colorbar(datos, cax=cbar_ax1, orientation='vertical', extend='both')
			cbar1.ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:.1f}'))
			cbar1.set_label(label_bar, fontsize = tamaño_cbar)

			fig.delaxes(ax[2][2])
			fig.delaxes(ax[2][3])

			plt.suptitle(f'{titulo}', fontsize = 14, fontweight = 'bold')

			ruta_var = f'{ruta_fig}3_Difs_horizontes/{prod}/Espacial/'
			if not os.path.isdir(ruta_var): os.mkdir(ruta_var)
			name = f'Diferencia_horizontes_H{hor_ult}_MARS_{prod}.png'
			plt.savefig(f'{ruta_var}{name}', bbox_inches='tight', dpi=150)
			plt.close()
		

