import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
import matplotlib.pyplot as plt
import cartopy # Importa cartopy
import cartopy.crs as ccrs # Importa cartopy
from cartopy.feature import ShapelyFeature # Leer shapefiles
from cartopy.io.shapereader import Reader  # Leer shapefiles
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm
from Metricas import *

mpl.rcParams['font.family'] = 'serif'
mpl.rcParams['font.size'] = 14


def center_white_anom(cmap, num, bounds, limite):
	import matplotlib as mtp
	barcmap = mtp.cm.get_cmap(cmap, num) 
	barcmap.set_bad(color = 'gray', alpha = 0.5)
	bar_vals = barcmap(np.arange(num)) #extract those values as an array 
	pos=np.arange(num)
	centro= pos[(bounds>-limite) & (bounds<limite)]
	for i in centro:
		bar_vals[i] = [1, 1, 1, 1] #change the middle value 
	newcmap = mtp.colors.LinearSegmentedColormap.from_list("new"+cmap, bar_vals)    
	return newcmap

def dibujar_malla(ax,minlon, maxlon, deltalon, decim_lon, minlat, maxlat, deltalat, decim_lat, fontsize=9, ticks=True):
	import numpy as np
	import matplotlib.pyplot as plt

	hlines = np.arange(minlat, maxlat, deltalat)
	vlines = np.arange(minlon, maxlon, deltalon)

	yticks = []
	for ytick in hlines:
		if ytick < 0:
			yticks.append(str(np.round(abs(ytick), decim_lat)) + ' °S')
		if ytick == 0:
			yticks.append(str(np.round(abs(ytick), decim_lat)) + ' °')
		if ytick > 0:
			yticks.append(str(np.round(abs(ytick), decim_lat)) + ' °N')
	xticks = []
	for xtick in vlines:
		if xtick < 0:
			xticks.append(str(np.round(abs(xtick), decim_lon)) + ' °W')
		if xtick == 0:
			xticks.append(str(np.round(abs(xtick), decim_lon)) + ' °')
		if xtick > 0:
			xticks.append(str(np.round(abs(xtick), decim_lon)) + ' °E')

	ax.hlines(hlines, -180, 180, lw=0.4, color='k', ls='--')
	ax.vlines(vlines, -90, 90, lw=0.4, color='k', ls='--')
	if ticks:
		ax.set_yticks(hlines)
		ax.set_yticklabels(yticks, fontsize=fontsize)
		ax.set_xticks(vlines)
		ax.set_xticklabels(xticks, fontsize=fontsize)

def ShapeFile_Cartopy(fname, alpha=1.0):

	from cartopy.feature import ShapelyFeature
	from cartopy.io.shapereader import Reader
	import cartopy.crs as ccrs

	shape_feature = ShapelyFeature(Reader(fname).geometries(), 
									ccrs.PlateCarree(), 
									edgecolor='black', 
									facecolor='none', 
									alpha=alpha)
	return(shape_feature)

def Color_Bar(clevs, colors):
	import matplotlib as mpl
	from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm

	norm = BoundaryNorm(boundaries=clevs, ncolors=256)
	cm   = LinearSegmentedColormap.from_list('my_cmap', colors)
	return norm, cm

def grafica_metricas_trim_total(tipo_graf, prod, fechas_horizonte, ppt_mars_horizonte, ppt_imerg_horizonte, lon_mars, lat_mars, norm,cm, horizonte, ruta_save):

	#Carpeta donde se almacenan los shapefiles (Departamentos.shp y Cuencas_Join.shp). Ruta de ejemplo generica
	ruta_shape = '/ruta/shapefiles/'
	shp = [ruta_shape + 'Departamentos.shp', ruta_shape + 'Cuencas_Join.shp']; alphas=[0.1, 1]

	trimestres = {'DEF':[12,1,2], 'MAM':[3,4,5], 'JJA':[6,7,8], 'SON':[9,10,11]}
	
	fig, ax = plt.subplots(1, 4, figsize=(18, 5), subplot_kw={'projection': ccrs.PlateCarree()})
	
	if prod == 'ENS_ext': dx=5; dy=2.5; decim_lon=2; decim_lat=2
	else: dx=1.0; dy=1.0; decim_lon=2; decim_lat=2
	for k, trimestre in enumerate(list(trimestres.keys())[:]):

		meses = trimestres[trimestre]        
		pos = np.isin(fechas_horizonte.month, meses)

		data_sim = ppt_mars_horizonte.copy()[pos]

		data_obs = ppt_imerg_horizonte.copy()[pos]
		if tipo_graf == 'Correlacion':
			correlacion_pearson, data_graficar = m_corr_rezago_2D(data_obs, data_sim, 0)
		elif tipo_graf == 'BIAS':
			data_graficar = m_bias_2D(data_obs, data_sim)
		elif tipo_graf == 'RMSE':
			data_graficar = m_rmse_2D(data_obs, data_sim)

		set_extent = [np.min(lon_mars), np.max(lon_mars), np.min(lat_mars), np.max(lat_mars)]
		x, y = np.meshgrid(lon_mars, lat_mars)

		ax[k].set_extent(set_extent, crs=ccrs.PlateCarree())
		ax[k].add_feature(cartopy.feature.BORDERS)
		ax[k].add_feature(cartopy.feature.COASTLINE)

		for i in range(len(shp)):
			if alphas != None:shape_feature = ShapeFile_Cartopy(shp[i], alphas[i])
			else:shape_feature = ShapeFile_Cartopy(shp[i])
			ax[k].add_feature(shape_feature)
		
		hist = ax[k].pcolor(x, y, data_graficar, cmap=cm, norm= norm, alpha=1, zorder=0, shading='nearest')
		ax[k].set_title(f'Trimestre: {trimestre}', fontsize=24)
		if prod == 'ENS_ext': fs_malla = 12
		else: fs_malla = 14
		dibujar_malla(ax[k], set_extent[0], set_extent[1], dx, decim_lon, set_extent[2], set_extent[3], dy, decim_lat, fontsize=fs_malla)
	
	plt.suptitle(f'{prod} Horizonte: {horizonte}', fontweight = 'bold', fontsize = 24)
	#Agrega cbars

	if tipo_graf == 'Correlacion':
		label = 'Correlación de Spearman'
		extension_cbar = 'min'
	elif tipo_graf == 'BIAS':
		label = 'Bias'
		extension_cbar = 'max'
	elif tipo_graf == 'RMSE':
		label = 'RMSE [mm/día]'
		extension_cbar = 'max'
	
	tamaño_cbar = 14
	cbar_ax1 = fig.add_axes([0.2, -0.1, 0.5, 0.03])
	cbar1 = fig.colorbar(hist, cax=cbar_ax1, orientation='horizontal', extend=extension_cbar)
	cbar1.ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:.1f}'))
	cbar1.set_label(label, fontsize = tamaño_cbar)

	fig.tight_layout()
	plt.savefig(f'{ruta_save}', bbox_inches='tight', dpi=150)
	plt.close()

def cambia_res(dx, data, lats, lons, norte_sur):
	repeticiones = round(abs(lats[0] - lats[1]) / dx, 0)
	delta = dx*repeticiones/2
	data_new2 = np.repeat(data, int(repeticiones), axis=1)
	data_new = np.repeat(data_new2, int(repeticiones), axis=2)
	new_lats = np.round(np.linspace(lats.min()-delta, lats.max()+delta, int(len(lats) * repeticiones), endpoint=True), 2)

	if norte_sur: #cuenado vienen de N a S
		new_lats = new_lats[::-1]
	new_lons = np.round(np.linspace(lons.min()-delta, lons.max()+delta, int(len(lons) * repeticiones), endpoint=True), 2)
	return data_new, new_lats, new_lons

def cut(Shapefile, data, lats, lons):
	import numpy as np
	import shapefile
	from shapely.geometry import Point
	from shapely.geometry.polygon import Polygon
	# "Encuentra las latitudes y las longitudes del shapefile"
	listx=[]
	listy=[]
	test = shapefile.Reader(Shapefile)
	for sr in test.shapeRecords():
		for xNew,yNew in sr.shape.points:
			listx.append(xNew)
			listy.append(yNew)
	# "Trues y Falses de posiciones que están dentro del shape"
	lons_lats_vect = np.column_stack((listx, listy))
	polygon        = Polygon(lons_lats_vect)
	resultado = []
	lon_lat   = []
	for i in lons:
		for j in lats:
			lon_lat.append([i,j])
			point = Point(i, j)
			resultado.append(polygon.contains(point))
	result  = np.array(resultado)
	lon_lat = np.array(lon_lat)
	# "Posiciones que están dentro del shape"
	lon_lat_nc = []
	for i in range(len(result)):
		if result[i] == True:
			lon_lat_nc.append(lon_lat[i])
	lon_lat_nc = np.array(lon_lat_nc)
	# "Matríz con 1's y NAN's para generar índice"
	mat_mult = np.zeros((data.shape[1], data.shape[2]))
	for P in lon_lat_nc:
		pos_lat = np.where(lats == P[1]) [0][0]
		pos_lon = np.where(lons == P[0]) [0][0]
		mat_mult[pos_lat, pos_lon] = 1
	mat_mult[mat_mult == 0] = np.nan
	# "Cortando"
	cut_data = data * mat_mult
	return cut_data, lon_lat_nc
