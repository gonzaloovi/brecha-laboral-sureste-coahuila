import pandas as pd, numpy as np, json

d = pd.read_csv('imss_coahuila_agregado_2019-2026.csv', sep='|', dtype=str)
for c in ['ta', 'eventual', 'permanente', 'ta_sal', 'masa_sal']:
    d[c] = d[c].astype(float)
d = d[d.sexo.isin(['1', '2'])].copy()
d['sexo'] = d.sexo.map({'1': 'H', '2': 'M'})
MUN = {'A36': 'Saltillo', 'A34': 'Ramos Arizpe', 'A20': 'Arteaga', 'A31': 'Parras', 'M67': 'General Cepeda', 'R': 'Resto de Coahuila'}
d['mun'] = d.cve_mun.map(MUN)
d['region'] = np.where(d.cve_mun == 'R', 'Resto de Coahuila', 'Sureste')
man = d[d.sec1 == '3']
out = {}

def pct_m(g):
    p = g.pivot_table(index=g.columns[0] if False else None, values='ta', aggfunc='sum')
    return p

# 1. Serie % mujeres en manufactura
def serie(df, by):
    t = df.groupby(by + ['mes', 'sexo']).ta.sum().unstack('sexo').fillna(0)
    t['total'] = t.H + t.M
    t['pct_M'] = 100 * t.M / t.total
    return t
s_mun = serie(man, ['mun'])
s_reg = serie(man, ['region'])
s_coah = serie(man.assign(x='Coahuila'), ['x'])
out['serie_mun'] = s_mun.round(1).reset_index().to_dict('records')
out['serie_reg'] = s_reg.round(1).reset_index().to_dict('records')
out['serie_coah'] = s_coah.round(1).reset_index().to_dict('records')

# Todos los sectores (contexto)
s_all = serie(d, ['region'])
out['serie_all_reg'] = s_all.round(1).reset_index().to_dict('records')

# 2. Creación neta
def neta(df, by, a, b):
    t = df.groupby(by + ['mes', 'sexo']).ta.sum().unstack('sexo').fillna(0)
    r = t.xs(b, level='mes') - t.xs(a, level='mes')
    r['total'] = r.H + r.M
    r['pct_M_de_neta'] = 100 * r.M / r.total
    return r
out['neta_2019_2025_mun'] = neta(man, ['mun'], '2019-12', '2025-12').round(1).reset_index().to_dict('records')
out['neta_2019_2025_reg'] = neta(man, ['region'], '2019-12', '2025-12').round(1).reset_index().to_dict('records')
out['neta_oct25_oct26_mun'] = neta(man, ['mun'], '2025-10', '2026-10').round(1).reset_index().to_dict('records')
out['neta_oct25_oct26_reg'] = neta(man, ['region'], '2025-10', '2026-10').round(1).reset_index().to_dict('records')
# year by year sureste
yy = []
mos = ['2019-12', '2020-12', '2021-12', '2022-12', '2023-12', '2024-12', '2025-12']
t = man[man.region == 'Sureste'].groupby(['mes', 'sexo']).ta.sum().unstack()
for a, b in zip(mos[:-1], mos[1:]):
    yy.append({'periodo': f'{a[:4]}-{b[:4]}', 'H': t.loc[b, 'H'] - t.loc[a, 'H'], 'M': t.loc[b, 'M'] - t.loc[a, 'M']})
out['neta_anual_sureste'] = yy

# Sólo el sureste, último corte
cur = man[(man.mes == '2026-10') & (man.region == 'Sureste')]
c19 = man[(man.mes == '2019-12') & (man.region == 'Sureste')]

# 3. Ramas
RAMA = {'20': 'Alimentos', '21': 'Bebidas', '22': 'Tabaco', '23': 'Textil', '24': 'Prendas de vestir', '25': 'Calzado y cuero',
        '26': 'Madera', '27': 'Muebles', '28': 'Papel', '29': 'Editorial e impresión', '30': 'Química', '31': 'Refinación',
        '32': 'Hule y plástico', '33': 'Minerales no metálicos', '34': 'Metálicas básicas', '35': 'Productos metálicos',
        '36': 'Maquinaria y equipo (no eléctrico)', '37': 'Eléctrico y electrónico', '38': 'Equipo de transporte y autopartes', '39': 'Otras manufacturas'}
r = cur.groupby(['sec2', 'sexo']).ta.sum().unstack().fillna(0)
r['total'] = r.H + r.M; r['pct_M'] = 100 * r.M / r.total; r['rama'] = r.index.map(RAMA)
r = r.sort_values('total', ascending=False)
out['ramas_sureste_2026_10'] = r.round(1).reset_index().to_dict('records')
r19 = c19.groupby(['sec2', 'sexo']).ta.sum().unstack().fillna(0)
r19['pct_M'] = 100 * r19.M / (r19.H + r19.M)
out['ramas_sureste_2019_pctM'] = r19.pct_M.round(1).to_dict()

# 4. Edad
EDAD = {'E1': '<15', 'E2': '15-19', 'E3': '20-24', 'E4': '25-29', 'E5': '30-34', 'E6': '35-39', 'E7': '40-44', 'E8': '45-49',
        'E9': '50-54', 'E10': '55-59', 'E11': '60-64', 'E12': '65-69', 'E13': '70-74', 'E14': '75+'}
def edad(df):
    e = df.groupby(['edad', 'sexo']).ta.sum().unstack().fillna(0)
    e['grupo'] = e.index.map(EDAD)
    e = e.loc[[k for k in EDAD if k in e.index]]
    e['pct_M'] = 100 * e.M / (e.H + e.M)
    e['dist_M'] = 100 * e.M / e.M.sum(); e['dist_H'] = 100 * e.H / e.H.sum()
    return e
out['edad_sureste_2026_10'] = edad(cur).round(1).reset_index().to_dict('records')
out['edad_sureste_2019_12'] = edad(c19).round(1).reset_index().to_dict('records')
def mayores(df):
    g = df.assign(m40=df.edad.isin(['E7', 'E8', 'E9', 'E10', 'E11', 'E12', 'E13', 'E14']))
    t = g.groupby(['m40', 'sexo']).ta.sum().unstack()
    return {'pct_M_40mas_entre_mujeres': 100 * t.loc[True, 'M'] / t.M.sum(), 'pct_H_40mas_entre_hombres': 100 * t.loc[True, 'H'] / t.H.sum(),
            'pct_M_en_40mas': 100 * t.loc[True, 'M'] / t.loc[True].sum(), 'pct_M_en_menos40': 100 * t.loc[False, 'M'] / t.loc[False].sum(),
            'M_40mas': t.loc[True, 'M'], 'H_40mas': t.loc[True, 'H']}
out['mayores40_2026'] = mayores(cur); out['mayores40_2019'] = mayores(c19)
# creación neta por edad 2019-2025 sureste
a = man[(man.region == 'Sureste') & (man.mes == '2019-12')].groupby(['edad', 'sexo']).ta.sum().unstack().fillna(0)
b = man[(man.region == 'Sureste') & (man.mes == '2025-12')].groupby(['edad', 'sexo']).ta.sum().unstack().fillna(0)
nd = (b - a).loc[[k for k in EDAD if k in b.index]]; nd['grupo'] = nd.index.map(EDAD)
out['neta_edad_sureste_2019_2025'] = nd.round(0).reset_index().to_dict('records')

# 5. Salario (SBC diario promedio)
def sal(df, by):
    t = df.groupby(by + ['sexo'])[['masa_sal', 'ta_sal']].sum()
    t['sbc'] = t.masa_sal / t.ta_sal
    s = t.sbc.unstack()
    s['brecha_pct'] = 100 * (s.H - s.M) / s.H
    return s
out['salario_mun_2026'] = sal(man[man.mes == '2026-10'], ['mun']).round(1).reset_index().to_dict('records')
out['salario_reg_2026'] = sal(man[man.mes == '2026-10'], ['region']).round(1).reset_index().to_dict('records')
out['salario_reg_2019'] = sal(man[man.mes == '2019-12'], ['region']).round(1).reset_index().to_dict('records')
out['salario_rama_sureste_2026'] = sal(cur, ['sec2']).round(1).assign(rama=lambda x: x.index.map(RAMA)).reset_index().to_dict('records')
out['salario_edad_sureste_2026'] = sal(cur, ['edad']).round(1).reset_index().to_dict('records')
# Rango salarial (veces SM)
def bucket(w):
    if not isinstance(w, str) or not w.startswith('W'): return 'NA'
    n = int(w[1:])
    return '1) Hasta 1 SM' if n == 1 else '2) 1-2 SM' if n == 2 else '3) 2-3 SM' if n == 3 else '4) 3-5 SM' if n <= 5 else '5) Más de 5 SM'
rs = cur.assign(b=cur.rango_sal.map(bucket)).groupby(['b', 'sexo']).ta_sal.sum().unstack().fillna(0)
rs['dist_M'] = 100 * rs.M / rs.M.sum(); rs['dist_H'] = 100 * rs.H / rs.H.sum(); rs['pct_M'] = 100 * rs.M / (rs.M + rs.H)
out['rango_sal_sureste_2026'] = rs.round(1).reset_index().to_dict('records')

# 6. Eventual vs permanente
ev = cur.groupby('sexo')[['eventual', 'permanente', 'ta']].sum()
ev['pct_eventual'] = 100 * ev.eventual / ev.ta
out['eventual_sureste_2026'] = ev.round(1).reset_index().to_dict('records')
ev19 = c19.groupby('sexo')[['eventual', 'ta']].sum(); ev19['pct_eventual'] = 100 * ev19.eventual / ev19.ta
out['eventual_sureste_2019'] = ev19.round(1).reset_index().to_dict('records')

# 7. Tamaño
TAM = {'S1': '1', 'S2': '2-5', 'S3': '6-50', 'S4': '51-250', 'S5': '251-500', 'S6': '501-1000', 'S7': '>1000'}
tm = cur.groupby(['tam', 'sexo']).ta.sum().unstack().fillna(0)
tm['pct_M'] = 100 * tm.M / (tm.M + tm.H); tm['tamano'] = tm.index.map(TAM); tm['dist_M'] = 100 * tm.M / tm.M.sum()
out['tamano_sureste_2026'] = tm.round(1).reset_index().to_dict('records')

# 8. Contexto: industria ampliada (extractiva, construcción, electricidad) y todos los sectores, sureste 2026
SEC1 = {'0': 'Agropecuario', '1': 'Extractiva', '3': 'Transformación (manufactura)', '4': 'Construcción', '5': 'Electricidad y agua', '6': 'Comercio',
        '7': 'Transportes y comunicaciones', '8': 'Servicios a empresas y personas', '9': 'Servicios sociales y comunales'}
sx = d[(d.mes == '2026-10') & (d.region == 'Sureste')].groupby(['sec1', 'sexo']).ta.sum().unstack().fillna(0)
sx['pct_M'] = 100 * sx.M / (sx.M + sx.H); sx['sector'] = sx.index.map(SEC1)
out['sectores_sureste_2026'] = sx.round(1).reset_index().to_dict('records')

json.dump(out, open('resultados_imss.json', 'w'), ensure_ascii=False, indent=1, default=float)
print('ok')
