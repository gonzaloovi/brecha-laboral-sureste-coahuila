import pandas as pd, numpy as np, geopandas as gpd, json, warnings
import statsmodels.api as sm
warnings.filterwarnings('ignore')
B = 'raw/'
SE = {'030': 'Saltillo', '027': 'Ramos Arizpe', '004': 'Arteaga', '024': 'Parras', '011': 'General Cepeda'}

# --- Censo 2020 por AGEB urbana
d = pd.read_csv(B + 'ageb/ageb_mza_urbana_05_cpv2020/conjunto_de_datos/conjunto_de_datos_ageb_urbana_05_cpv2020.csv', dtype=str)
a = d[(d.MZA == '000') & (d.AGEB != '0000') & (d.MUN.isin(SE))].copy()
num = ['POBTOT', 'POBFEM', 'P_12YMAS_F', 'P_12YMAS_M', 'PEA_F', 'PEA_M', 'PE_INAC_F', 'PE_INAC_M', 'POCUPADA_F', 'POCUPADA_M',
       'GRAPROES_F', 'PROM_HNV', 'HOGJEF_F', 'HOGJEF_M', 'P_60YMAS', 'PSINDER', 'P_15A49_F', 'P_18YMAS_F', 'P_60YMAS_F']
for c in num:
    a[c] = pd.to_numeric(a[c], errors='coerce')
a['CVEGEO'] = '05' + a.MUN + a.LOC + a.AGEB
a['mun'] = a.MUN.map(SE)
a = a[(a.P_12YMAS_F >= 100) & a.PEA_F.notna() & a.PEA_M.notna()].copy()   # AGEB con datos suficientes
a['tp_f'] = 100 * a.PEA_F / a.P_12YMAS_F
a['tp_m'] = 100 * a.PEA_M / a.P_12YMAS_M
a['brecha_tp'] = a.tp_m - a.tp_f
a['pct_jef_f'] = 100 * a.HOGJEF_F / (a.HOGJEF_F + a.HOGJEF_M)
a['pct_60'] = 100 * a.P_60YMAS / a.POBTOT
a['pct_sinder'] = 100 * a.PSINDER / a.POBTOT

# --- Geometría AGEB urbana (Marco Geoestadístico 2020)
g = gpd.read_file(B + 'mg/conjunto_de_datos/05a.shp')
g = g[g.CVEGEO.isin(a.CVEGEO)].to_crs(32614)
g = g.merge(a, on='CVEGEO', how='inner')
g['cent'] = g.geometry.centroid

# --- DENUE: manufactura
den = pd.read_csv(B + 'denue/conjunto_de_datos/denue_inegi_05_.csv', dtype=str, encoding='latin1')
den['scian2'] = den.CODIGO_ACT.str[:2]
man = den[den.scian2.isin(['31', '32', '33'])].copy()
mid = {'0 a 5 personas': 3, '6 a 10 personas': 8, '11 a 30 personas': 20, '31 a 50 personas': 40, '51 a 100 personas': 75,
       '101 a 250 personas': 175, '251 y más personas': 500}
man['emp'] = man.PER_OCU.map(mid)
man = man[man.emp.notna() & man.LATITUD.notna()]
mg = gpd.GeoDataFrame(man, geometry=gpd.points_from_xy(man.LONGITUD.astype(float), man.LATITUD.astype(float)), crs=4326).to_crs(32614)
big = mg[mg.emp >= 175]   # 101+ personas
grandes = mg[mg.emp >= 500]  # 251+ personas
# distancia al establecimiento grande más cercano y empleo manufacturero estimado a 5 km
cx = np.c_[g.cent.x, g.cent.y]
bx = np.c_[grandes.geometry.x, grandes.geometry.y]
mx = np.c_[mg.geometry.x, mg.geometry.y]
dist = np.sqrt(((cx[:, None, :] - bx[None, :, :]) ** 2).sum(-1)).min(1) / 1000
g['dist_km'] = dist
dd = np.sqrt(((cx[:, None, :] - mx[None, :, :]) ** 2).sum(-1)) / 1000
g['emp_man_5km'] = (dd <= 5).astype(float) @ mg.emp.values

# --- Nombre de colonia aproximado (asentamiento más frecuente en DENUE dentro de la AGEB)
den['CVEGEO_AGEB'] = den.CVE_ENT + den.CVE_MUN + den.CVE_LOC + den.CVE_AGEB
col = den[den.NOMB_ASENT.notna()].groupby('CVEGEO_AGEB').NOMB_ASENT.agg(lambda s: s.str.strip().str.title().value_counts().index[0])
g['colonia'] = g.CVEGEO.map(col)

# --- Resumen
res = {}
res['n_ageb'] = int(len(g)); res['n_ageb_mun'] = g.mun.value_counts().to_dict()
w = g.P_12YMAS_F
res['tp_f_sureste'] = float(100 * g.PEA_F.sum() / g.P_12YMAS_F.sum()); res['tp_m_sureste'] = float(100 * g.PEA_M.sum() / g.P_12YMAS_M.sum())
res['tp_f_quintiles'] = g.tp_f.quantile([.1, .2, .5, .8, .9]).round(1).to_dict()
res['n_grandes'] = int(len(grandes)); res['n_101mas'] = int(len(big)); res['n_man'] = int(len(mg))
res['grandes_por_mun'] = grandes.MUNICIPIO.value_counts().to_dict()
# participación por banda de distancia
g['banda'] = pd.cut(g.dist_km, [0, 2, 4, 6, 10, 100], labels=['<2 km', '2-4 km', '4-6 km', '6-10 km', '>10 km'])
bd = g.groupby('banda').agg(PEA_F=('PEA_F', 'sum'), P12F=('P_12YMAS_F', 'sum'), PEA_M=('PEA_M', 'sum'), P12M=('P_12YMAS_M', 'sum'), n=('CVEGEO', 'count'), inac=('PE_INAC_F', 'sum'))
bd['tp_f'] = 100 * bd.PEA_F / bd.P12F; bd['tp_m'] = 100 * bd.PEA_M / bd.P12M
res['por_distancia'] = bd.round(1).reset_index().astype({'banda': str}).to_dict('records')
# por municipio
bm = g.groupby('mun').agg(PEA_F=('PEA_F', 'sum'), P12F=('P_12YMAS_F', 'sum'), PEA_M=('PEA_M', 'sum'), P12M=('P_12YMAS_M', 'sum'), n=('CVEGEO', 'count'), inac=('PE_INAC_F', 'sum'))
bm['tp_f'] = 100 * bm.PEA_F / bm.P12F; bm['tp_m'] = 100 * bm.PEA_M / bm.P12M
res['por_mun'] = bm.round(1).reset_index().to_dict('records')
# por quintil de escolaridad y de hijos
for v, lab in [('GRAPROES_F', 'esc'), ('PROM_HNV', 'hnv')]:
    q = pd.qcut(g[v], 5, labels=['Q1 (más bajo)', 'Q2', 'Q3', 'Q4', 'Q5 (más alto)'])
    t = g.groupby(q).agg(PEA_F=('PEA_F', 'sum'), P12F=('P_12YMAS_F', 'sum'), lo=(v, 'min'), hi=(v, 'max'))
    t['tp_f'] = 100 * t.PEA_F / t.P12F
    res['por_' + lab] = t.round(2).reset_index().rename(columns={v: 'q'}).astype({'q': str}).to_dict('records')

# --- Regresión (MCO ponderada por mujeres de 12+)
X = g[['dist_km', 'GRAPROES_F', 'PROM_HNV', 'pct_jef_f', 'pct_60', 'pct_sinder']].copy()
X['log_dist'] = np.log1p(X.dist_km); X = X.drop(columns='dist_km')
X = X.dropna(); y = g.loc[X.index, 'tp_f']; ww = g.loc[X.index, 'P_12YMAS_F']
m = sm.WLS(y, sm.add_constant(X), weights=ww).fit(cov_type='HC1')
res['reg'] = {'n': int(m.nobs), 'r2': round(m.rsquared, 3), 'coef': m.params.round(3).to_dict(), 'p': m.pvalues.round(4).to_dict(), 'se': m.bse.round(3).to_dict()}
# efecto ilustrativo: de 1 km a 8 km
b = m.params['log_dist']; res['reg']['efecto_1a8km'] = round(b * (np.log1p(8) - np.log1p(1)), 2)
# modelo con empleo a 5 km
X2 = X.drop(columns='log_dist').assign(log_emp5=np.log1p(g.loc[X.index, 'emp_man_5km']))
m2 = sm.WLS(y, sm.add_constant(X2), weights=ww).fit(cov_type='HC1')
res['reg2'] = {'n': int(m2.nobs), 'r2': round(m2.rsquared, 3), 'coef': m2.params.round(3).to_dict(), 'p': m2.pvalues.round(4).to_dict()}
# correlaciones simples
res['corr'] = g[['tp_f', 'dist_km', 'GRAPROES_F', 'PROM_HNV', 'pct_jef_f', 'pct_60']].corr().tp_f.round(3).to_dict()

# --- Zonas prioritarias: participación femenina en el quintil más bajo y muchas mujeres inactivas
q20 = g.tp_f.quantile(.2)
pr = g[(g.tp_f <= q20)].sort_values('PE_INAC_F', ascending=False)
cols = ['CVEGEO', 'mun', 'colonia', 'tp_f', 'tp_m', 'PE_INAC_F', 'GRAPROES_F', 'PROM_HNV', 'dist_km']
res['prioritarias_top'] = pr[cols].head(15).round(1).to_dict('records')
res['prioritarias_n'] = int(len(pr)); res['prioritarias_inac'] = float(pr.PE_INAC_F.sum())
res['inac_total'] = float(g.PE_INAC_F.sum())
res['q20'] = round(float(q20), 1)
json.dump(res, open('resultados_ageb.json', 'w'), ensure_ascii=False, indent=1, default=str)
g.drop(columns=['cent','MUN']).to_file('ageb_sureste.gpkg', driver='GPKG')
grandes[['NOM_ESTAB', 'CODIGO_ACT', 'NOMBRE_ACT', 'PER_OCU', 'MUNICIPIO', 'geometry']].to_file('plantas_grandes.gpkg', driver='GPKG')
pr[cols + ['geometry']].to_file('prioritarias.gpkg', driver='GPKG')
print(json.dumps({k: v for k, v in res.items() if k not in ('prioritarias_top',)}, ensure_ascii=False, indent=1, default=str))
print(pd.DataFrame(res['prioritarias_top']).to_string())
