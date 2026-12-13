# ECMWF MARS data vs IMERG – Precipitation Forecast Verification Maps
**Spatial evaluation of precipitation forecasts against satellite estimates (Python)**

**Evaluación espacial de pronósticos de precipitación frente a estimaciones satelitales (Python)**

---

## English

### Overview
Precipitation forecasts are only useful if we know where and when they are reliable. This project compares gridded precipitation forecasts from the **ECMWF MARS** archive (products HRES, ENS control and ENS extended) with **IMERG** satellite precipitation, and maps three verification metrics for every forecast horizon and every season.

### How it works
1. The IMERG and MARS NetCDF files of each product are opened with `xarray`.
2. MARS is cropped to the IMERG domain and its longitudes are converted from the 0–360 to the −180–180 convention (all products except `ENS_ext`).
3. For each forecast horizon, only the dates available in both datasets are kept.
4. For every grid cell and every season (DEF, MAM, JJA, SON) three metrics are computed:
   - **Spearman rank correlation** between forecast and observation.
   - **Bias**: total forecast precipitation divided by total observed precipitation (1 = no bias).
   - **RMSE** in mm/day.
5. One four-panel map (one panel per season) is saved as PNG for each metric and horizon, with country borders, coastline and the department and basin shapefiles.

### Repository structure
```
├── src/
│   ├── 2_Metricas_MARS.py   # main script: loops over products and horizons, saves the maps
│   ├── Funciones.py         # map and colour-bar functions
│   └── Metricas.py          # correlation, bias and RMSE functions (per series and per grid)
├── requirements.txt
├── .gitignore
└── README.md
```

### Requirements and usage
- Python 3 with the packages in `requirements.txt`. Cartopy downloads the borders and coastline layers (Natural Earth) the first time it draws a map, so an internet connection is needed.
- Edit the three folders at the top of `src/2_Metricas_MARS.py` (`ruta_nuevo_mars`, `ruta_imerg`, `ruta_fig`) and the shapefile folder `ruta_shape` inside `grafica_metricas_trim_total` in `src/Funciones.py`.
- Expected input layout:
  - `ruta_imerg/006_IMERG/04_Historicos/NC/PPT_<time res.>_<space res.>_IMERG.nc` (variable `ppt`).
    The time resolution code is `D` (daily, used by `HRES` and `ENS`) or `S` (weekly, used by `ENS_ext`).
  - `ruta_nuevo_mars/01_NC/<product>/PPT_MARS_<product>_<first year>_<last year>.nc` (variables `tprate` and `fechas_hor`).
  - `ruta_fig/1_Desempeño/` must exist; subfolders per product and metric are created automatically.
- Run from the `src` folder: `python 2_Metricas_MARS.py`

### Output
For each product (`HRES`, `ENS`, `ENS_ext`) and horizon `H`, under `1_Desempeño/<product>/`:
`Correlacion/`, `BIAS/` and `RMSE/` folders with `Correlacion_<product>_IMERG_H<H>_Spearman.png`, `Bias_<product>_IMERG_H<H>.png` and `RMSE_<product>_IMERG_H<H>.png`.

### Data availability
The NetCDF files and the shapefiles are **not included**: they are very large and/or restricted-use. The expected inputs are described above.

### Notes
- Author: **Juan José Toro Yepes** · juantoro31296@gmail.com

---

## Español

### Descripción general
Los pronósticos de precipitación solo son útiles si se sabe dónde y cuándo son confiables. Este proyecto compara pronósticos de precipitación en malla del archivo **ECMWF MARS** (productos HRES, ENS control y ENS extendido) con la precipitación satelital **IMERG**, y mapea tres métricas de verificación para cada horizonte de pronóstico y cada trimestre.

### Cómo funciona
1. Se abren con `xarray` los archivos NetCDF de IMERG y de MARS de cada producto.
2. MARS se recorta al dominio de IMERG y sus longitudes se convierten de la convención 0–360 a −180–180 (todos los productos excepto `ENS_ext`).
3. Para cada horizonte de pronóstico se conservan solo las fechas disponibles en ambos conjuntos de datos.
4. Para cada celda y cada trimestre (DEF, MAM, JJA, SON) se calculan tres métricas:
   - **Correlación de Spearman** entre pronóstico y observación.
   - **Bias**: precipitación total pronosticada dividida por la precipitación total observada (1 = sin sesgo).
   - **RMSE** en mm/día.
5. Para cada métrica y horizonte se guarda en PNG un mapa de cuatro paneles (uno por trimestre), con fronteras, línea de costa y los shapefiles de departamentos y cuencas.

### Estructura del repositorio
```
├── src/
│   ├── 2_Metricas_MARS.py   # script principal: recorre productos y horizontes y guarda los mapas
│   ├── Funciones.py         # funciones de mapas y barras de color
│   └── Metricas.py          # funciones de correlación, bias y RMSE (por serie y por malla)
├── requirements.txt
├── .gitignore
└── README.md
```

### Requisitos y uso
- Python 3 con los paquetes de `requirements.txt`. Cartopy descarga las capas de fronteras y línea de costa (Natural Earth) la primera vez que dibuja un mapa, por lo que se necesita conexión a internet.
- Editar las tres carpetas al inicio de `src/2_Metricas_MARS.py` (`ruta_nuevo_mars`, `ruta_imerg`, `ruta_fig`) y la carpeta de shapefiles `ruta_shape` dentro de `grafica_metricas_trim_total` en `src/Funciones.py`.
- Organización esperada de las entradas:
  - `ruta_imerg/006_IMERG/04_Historicos/NC/PPT_<res. temporal>_<res. espacial>_IMERG.nc` (variable `ppt`).
    El código de resolución temporal es `D` (diario, usado por `HRES` y `ENS`) o `S` (semanal, usado por `ENS_ext`).
  - `ruta_nuevo_mars/01_NC/<producto>/PPT_MARS_<producto>_<año inicial>_<año final>.nc` (variables `tprate` y `fechas_hor`).
  - `ruta_fig/1_Desempeño/` debe existir; las subcarpetas por producto y métrica se crean automáticamente.
- Ejecutar desde la carpeta `src`: `python 2_Metricas_MARS.py`

### Resultados
Para cada producto (`HRES`, `ENS`, `ENS_ext`) y horizonte `H`, dentro de `1_Desempeño/<producto>/`:
carpetas `Correlacion/`, `BIAS/` y `RMSE/` con `Correlacion_<producto>_IMERG_H<H>_Spearman.png`, `Bias_<producto>_IMERG_H<H>.png` y `RMSE_<producto>_IMERG_H<H>.png`.

### Disponibilidad de datos
Los archivos NetCDF y los shapefiles **no se incluyen**: son muy pesados y/o de uso restringido. Las entradas esperadas están descritas arriba.

### Notas
- Autor: **Juan José Toro Yepes** · juantoro31296@gmail.com
