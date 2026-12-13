#!/usr/bin/env python
# -*- coding: utf-8 -*-

import warnings
warnings.filterwarnings('ignore')

def m_corr_rezago (serie_explicativa, serie_explicada, rezago):

    import numpy as np
    import scipy.stats as sc

    serie_a = serie_explicativa[0 : len(serie_explicativa) - rezago]
    serie_b = serie_explicada[rezago : len(serie_explicada)]
    bad = ~np.logical_or(np.isnan(serie_a), np.isnan(serie_b))
    serie_a = np.compress(bad,serie_a)
    serie_b = np.compress(bad,serie_b)
    if (len(serie_a)==0) | (len(serie_b)==0):
        r = np.nan
        s = np.nan
    else:
        r = sc.pearsonr(serie_a,serie_b)[0]
        s = sc.spearmanr(serie_a, serie_b)[0]
    m = len(serie_a)
    return r, s, m

def m_corr_rezago_2D(data_obs, data_sim, rezago=0):
    
    import numpy as np

    correlacion_pearson = []
    correlacion_spearman = []
    for i in range(data_obs.shape[1]):
        tmp1 = []
        tmp2 = []
        for j in range(data_obs.shape[2]):
            serie_obs = data_obs[:,i,j]
            serie_sim = data_sim[:,i,j]
            correlacion = m_corr_rezago(serie_sim, serie_obs, rezago)
            tmp1.append(correlacion[0])
            tmp2.append(correlacion[1])
        correlacion_pearson.append(tmp1)
        correlacion_spearman.append(tmp2)
    correlacion_pearson = np.array(correlacion_pearson)
    correlacion_spearman = np.array(correlacion_spearman)
    return correlacion_pearson, correlacion_spearman

def m_bias(serie_sim, serie_obs):
    
    import numpy as np
    
    bad = ~np.logical_or(np.isnan(serie_sim), np.isnan(serie_obs))
    serie_sim = np.compress(bad,serie_sim)
    serie_obs = np.compress(bad,serie_obs)
    if (len(serie_sim)==0) | (len(serie_obs)==0):
        bias = np.nan
    else:
        bias = np.nansum(serie_sim)/np.nansum(serie_obs)
    m = len(serie_obs)
    return bias, m

def m_bias_2D(data_obs, data_sim):
    
    import numpy as np

    bias = []
    for i in range(data_obs.shape[1]):
        tmp1 = []
        for j in range(data_obs.shape[2]):
            serie_obs = data_obs[:,i,j]
            serie_sim = data_sim[:,i,j]
            tmp1.append(m_bias(serie_sim, serie_obs)[0])
        bias.append(tmp1)
    bias = np.array(bias)
    return bias

def m_rmse(serie_sim, serie_obs):

    import numpy as np
    
    bad = ~np.logical_or(np.isnan(serie_sim), np.isnan(serie_obs))
    serie_sim = np.compress(bad,serie_sim)
    serie_obs = np.compress(bad,serie_obs)
    if (len(serie_sim)==0) | (len(serie_obs)==0):
        rmse = np.nan
    else:
        rmse = ((1/len(serie_obs))*np.nansum((serie_sim-serie_obs)**2))**0.5
    return rmse

def m_rmse_2D(data_obs, data_sim):

    import numpy as np

    rmse = []
    for i in range(data_obs.shape[1]):
        tmp1 = []
        for j in range(data_obs.shape[2]):
            serie_obs = data_obs[:,i,j]
            serie_sim = data_sim[:,i,j]
            tmp1.append(m_rmse(serie_sim, serie_obs))
        rmse.append(tmp1)
    rmse = np.array(rmse)
    return rmse
