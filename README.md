# MARS Forecast Verification
**Evaluation of precipitation forecasts: verification against satellite estimates and analysis of differences between forecast horizons (Python)**

**Evaluación de pronósticos de precipitación: verificación frente a estimaciones satelitales y análisis de diferencias entre horizontes de pronóstico (Python)**

---

## English

### Overview
Precipitation forecasts are only useful if we know where, when and at which lead time they are reliable. This repository contains two complementary analyses of the precipitation forecasts of the **ECMWF MARS** archive (products `HRES`, `ENS` control and `ENS_ext`):

1. **`2_Metricas_MARS.py`** – verification against **IMERG** satellite precipitation: maps of correlation, bias and RMSE for every forecast horizon and season.
2. **`3_Analiza_diferencias_horz.py`** – how the forecast changes from one horizon to another: box plots by river basin and maps of the difference with respect to a reference horizon.

Both scripts share the helper modules `Funciones.py` (maps and spatial processing) and `Metricas.py` (metrics).

### 1. Verification against IMERG (`2_Metricas_MARS.py`)
1. The IMERG and MARS NetCDF files of each product are opened with `xarray`.
2. MARS is cropped to the IMERG domain and its longitudes are converted from the 0–360 to the −180–180 convention (all products except `ENS_ext`).
3. For each forecast horizon, only the dates available in both datasets are kept.
4. For every grid cell and every season (DEF, MAM, JJA, SON) three metrics are computed:
   - **Spearman rank correlation** between forecast and observation.
   - **Bias**: total forecast precipitation divided by total observed precipitation (1 = no bias).
   - **RMSE** in mm/day.
5. One four-panel map (one panel per season) is saved as PNG for each metric and horizon.

### 2. Differences between horizons (`3_Analiza_diferencias_horz.py`)
**Box plots by basin**
1. The MARS file of the product is opened, latitudes are sorted, longitudes are converted from 0–360 to −180–180 and the data are cropped to the study domain (lat 3.5–8.0, lon −76.2 to −72).
2. For each horizon the grid is refined to 0.05° (`cambia_res`) and the grid points inside the basin polygon are selected (`cut`).
3. The basin-mean precipitation is computed for every date, and a box plot per horizon is drawn for each basin (It is necessary to determine which watersheds are to be evaluated).

**Difference maps (only for HRES product)**
1. For the reference horizon (`horizontes_ultimos`, H9 by default), the difference with every other horizon is calculated and averaged over time.
2. Two modes are available through `ciclo`: absolute difference in mm/day (`diferencia_abs`, default) or percentage difference (`diferencia_porc`).
3. The result is drawn as a 3 × 4 panel of maps with a blue–white–red colour bar whose central values are shown in white (`center_white_anom`).

### Repository structure
```
├── src/
│   ├── 2_Metricas_MARS.py              # verification against IMERG
│   ├── 3_Analiza_diferencias_horz.py   # differences between horizons
│   ├── Funciones.py                    # maps, colour bars, resolution change, basin cut
│   └── Metricas.py                     # correlation, bias and RMSE (per series and per grid)
├── requirements.txt
├── .gitignore
└── README.md
```

### Requirements and usage
- Python 3 with the packages in `requirements.txt` (note: `matplotlib<3.9`). Cartopy downloads the borders and coastline layers the first time it draws a map, so an internet connection is needed.
- Run from the `src` folder (the modules are imported by name).
- Edit the folders defined at the top of each script, and the shapefile folder `ruta_shape` inside `grafica_metricas_trim_total` in `Funciones.py` (used by script 2).

**Script 2** – folders `ruta_nuevo_mars`, `ruta_imerg`, `ruta_fig`:
- `ruta_imerg/006_IMERG/04_Historicos/NC/PPT_<time res.>_<space res.>_IMERG.nc` (variable `ppt`). The time resolution code is `D` (daily, used by `HRES` and `ENS`) or `S` (weekly, used by `ENS_ext`).
- `ruta_nuevo_mars/01_NC/<product>/PPT_MARS_<product>_<first year>_<last year>.nc` (variables `tprate` and `fechas_hor`).
- `ruta_fig/1_Desempeño/` must exist; subfolders are created automatically.

**Script 3** – folders `ruta_nuevo_mars`, `ruta_fig`, `ruta_shape`:
- `ruta_nuevo_mars/1_NC_historico/PPT_<product>_<first year>_<last year>.nc` (variables `tprate` and `fechas_hor`).
- `ruta_shape/Departamentos.shp`, `ruta_shape/Cuencas_Join.shp` and one basin shapefile per basin inside `ruta_shape/Cuencas_IND/` (file names are defined in the script).
- `ruta_fig/3_Difs_horizontes/` and one subfolder per product (`HRES`, `ENS`, `ENS_ext`) must exist; `Boxplot/` and `Espacial/` are created automatically.
- The script is set up for the case study: the box plots are produced for the product selected with `list(comandos.keys())[1:2]` (`ENS`), and the map layout (3 × 4 panels, reference horizon H9) corresponds to a product with 11 horizons (`HRES`). Adjust these selectors to run other products.

### Output
- Script 2, under `1_Desempeño/<product>/`: folders `Correlacion/`, `BIAS/` and `RMSE/` with `Correlacion_<product>_IMERG_H<H>_Spearman.png`, `Bias_<product>_IMERG_H<H>.png` and `RMSE_<product>_IMERG_H<H>.png`.
- Script 3, under `3_Difs_horizontes/<product>/`: `Boxplot/PPT_<product>_<basin>.png` and `Espacial/Diferencia_horizontes_H<reference>_MARS_<product>.png`.

### Data availability
The NetCDF files and the shapefiles are **not included**: they are very large and/or restricted-use. The expected inputs are described above.

### Notes
- Author: **Juan José Toro Yepes** · juantoro31296@gmail.com

---

## Español

### Descripción general
Los pronósticos de precipitación solo son útiles si se sabe dónde, cuándo y con qué horizonte son confiables. Este repositorio contiene dos análisis complementarios de los pronósticos de precipitación del archivo **ECMWF MARS** (productos `HRES`, `ENS` control y `ENS_ext`):

1. **`2_Metricas_MARS.py`** – verificación frente a la precipitación satelital **IMERG**: mapas de correlación, bias y RMSE para cada horizonte de pronóstico y cada trimestre.
2. **`3_Analiza_diferencias_horz.py`** – cómo cambia el pronóstico de un horizonte a otro: diagramas de caja por cuenca y mapas de la diferencia respecto a un horizonte de referencia.

Ambos scripts comparten los módulos de apoyo `Funciones.py` (mapas y procesamiento espacial) y `Metricas.py` (métricas).

### 1. Verificación frente a IMERG (`2_Metricas_MARS.py`)
1. Se abren con `xarray` los archivos NetCDF de IMERG y de MARS de cada producto.
2. MARS se recorta al dominio de IMERG y sus longitudes se convierten de la convención 0–360 a −180–180 (todos los productos excepto `ENS_ext`).
3. Para cada horizonte de pronóstico se conservan solo las fechas disponibles en ambos conjuntos de datos.
4. Para cada celda y cada trimestre (DEF, MAM, JJA, SON) se calculan tres métricas:
   - **Correlación de Spearman** entre pronóstico y observación.
   - **Bias**: precipitación total pronosticada dividida por la precipitación total observada (1 = sin sesgo).
   - **RMSE** en mm/día.
5. Para cada métrica y horizonte se guarda en PNG un mapa de cuatro paneles (uno por trimestre).

### 2. Diferencias entre horizontes (`3_Analiza_diferencias_horz.py`)
**Diagramas de caja por cuenca**
1. Se abre el archivo de MARS del producto, se ordenan las latitudes, se convierten las longitudes de 0–360 a −180–180 y se recortan los datos al dominio de estudio (lat 3.5–8.0, lon −76.2 a −72).
2. Para cada horizonte se refina la malla a 0.05° (`cambia_res`) y se seleccionan los puntos de malla dentro del polígono de la cuenca (`cut`).
3. Se calcula la precipitación media de la cuenca para cada fecha y se dibuja un diagrama de caja por horizonte para cada cuenca (Se debe establecer cuáles cuencas se quiere evaluar).

**Mapas de diferencias (solo para producto HRES)**
1. Para el horizonte de referencia (`horizontes_ultimos`, H9 por defecto) se calcula la diferencia con cada uno de los demás horizontes y se promedia en el tiempo.
2. Hay dos modos mediante `ciclo`: diferencia absoluta en mm/día (`diferencia_abs`, por defecto) o diferencia porcentual (`diferencia_porc`).
3. El resultado se dibuja como un panel de mapas de 3 × 4 con una barra de color azul–blanco–rojo cuyos valores centrales se muestran en blanco (`center_white_anom`).

### Estructura del repositorio
```
├── src/
│   ├── 2_Metricas_MARS.py              # verificación frente a IMERG
│   ├── 3_Analiza_diferencias_horz.py   # diferencias entre horizontes
│   ├── Funciones.py                    # mapas, barras de color, cambio de resolución, recorte por cuenca
│   └── Metricas.py                     # correlación, bias y RMSE (por serie y por malla)
├── requirements.txt
├── .gitignore
└── README.md
```

### Requisitos y uso
- Python 3 con los paquetes de `requirements.txt` (ojo: `matplotlib<3.9`). Cartopy descarga las capas de fronteras y línea de costa la primera vez que dibuja un mapa, por lo que se necesita conexión a internet.
- Ejecutar desde la carpeta `src` (los módulos se importan por nombre).
- Editar las carpetas definidas al inicio de cada script y la carpeta de shapefiles `ruta_shape` dentro de `grafica_metricas_trim_total` en `Funciones.py` (la usa el script 2).

**Script 2** – carpetas `ruta_nuevo_mars`, `ruta_imerg`, `ruta_fig`:
- `ruta_imerg/006_IMERG/04_Historicos/NC/PPT_<res. temporal>_<res. espacial>_IMERG.nc` (variable `ppt`). El código de resolución temporal es `D` (diario, usado por `HRES` y `ENS`) o `S` (semanal, usado por `ENS_ext`).
- `ruta_nuevo_mars/01_NC/<producto>/PPT_MARS_<producto>_<año inicial>_<año final>.nc` (variables `tprate` y `fechas_hor`).
- `ruta_fig/1_Desempeño/` debe existir; las subcarpetas se crean automáticamente.

**Script 3** – carpetas `ruta_nuevo_mars`, `ruta_fig`, `ruta_shape`:
- `ruta_nuevo_mars/1_NC_historico/PPT_<producto>_<año inicial>_<año final>.nc` (variables `tprate` y `fechas_hor`).
- `ruta_shape/Departamentos.shp`, `ruta_shape/Cuencas_Join.shp` y un shapefile por cuenca dentro de `ruta_shape/Cuencas_IND/` (los nombres de archivo están definidos en el script).
- `ruta_fig/3_Difs_horizontes/` y una subcarpeta por producto (`HRES`, `ENS`, `ENS_ext`) deben existir; `Boxplot/` y `Espacial/` se crean automáticamente.
- El script está configurado para el caso de estudio: los diagramas de caja se generan para el producto seleccionado con `list(comandos.keys())[1:2]` (`ENS`), y la disposición de los mapas (3 × 4 paneles, horizonte de referencia H9) corresponde a un producto con 11 horizontes (`HRES`). Ajustar estos selectores para ejecutar otros productos.

### Resultados
- Script 2, dentro de `1_Desempeño/<producto>/`: carpetas `Correlacion/`, `BIAS/` y `RMSE/` con `Correlacion_<producto>_IMERG_H<H>_Spearman.png`, `Bias_<producto>_IMERG_H<H>.png` y `RMSE_<producto>_IMERG_H<H>.png`.
- Script 3, dentro de `3_Difs_horizontes/<producto>/`: `Boxplot/PPT_<producto>_<cuenca>.png` y `Espacial/Diferencia_horizontes_H<referencia>_MARS_<producto>.png`.

### Disponibilidad de datos
Los archivos NetCDF y los shapefiles **no se incluyen**: son muy pesados y/o de uso restringido. Las entradas esperadas están descritas arriba.

### Notas
- Autor: **Juan José Toro Yepes** · juantoro31296@gmail.com
