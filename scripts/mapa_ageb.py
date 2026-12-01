import geopandas as gpd, matplotlib.pyplot as plt, matplotlib as mpl, numpy as np, json
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm
plt.rcParams['font.family'] = 'DejaVu Sans'
g = gpd.read_file('ageb_sureste.gpkg')
p = gpd.read_file('plantas_grandes.gpkg').to_crs(g.crs)
pr = gpd.read_file('prioritarias.gpkg').to_crs(g.crs)
r = json.load(open('resultados_ageb.json'))
metro = g[g.mun.isin(['Saltillo', 'Ramos Arizpe', 'Arteaga'])]
c = metro.geometry.centroid; cx, cy = c.x.median(), c.y.median()
metro = metro[((c.x-cx)**2+(c.y-cy)**2)**0.5 < 20000]
xmin, ymin, xmax, ymax = metro.total_bounds
pad = 1500
pm = p.cx[xmin - pad:xmax + pad, ymin - pad:ymax + pad]
import pandas as pd
pc = pd.read_csv('prioritarias_por_colonia.csv').head(10)
rows = []
for _, c in pc.iterrows():
    sub = pr[pr.colonia == c.colonia]
    big = sub.loc[sub.geometry.area.idxmax()]
    rows.append({'colonia': c.colonia, 'geometry': big.geometry})
top = gpd.GeoDataFrame(rows, crs=pr.crs)

fig, ax = plt.subplots(figsize=(10, 12), dpi=200)
cmap = LinearSegmentedColormap.from_list('b', ['#0b3d91', '#3f78c9', '#a9c6ea', '#eef3fa'])
bins = [0, 40, 44, 48, 52, 100]
norm = BoundaryNorm(bins, cmap.N)
metro.plot(column='tp_f', cmap=cmap, norm=norm, ax=ax, edgecolor='white', linewidth=0.25)
pr[pr.CVEGEO.isin(metro.CVEGEO)].boundary.plot(ax=ax, color='#111111', linewidth=0.9)
pm.plot(ax=ax, marker='^', color='#d1495b', markersize=14, edgecolor='white', linewidth=0.3, zorder=5)
for i, row in top.iterrows():
    c = row.geometry.representative_point()
    ax.annotate(str(i + 1), (c.x, c.y), fontsize=8, fontweight='bold', ha='center', va='center', color='#111111',
                bbox=dict(boxstyle='circle,pad=0.18', fc='white', ec='#111111', lw=0.6), zorder=6)
ax.set_xlim(xmin - pad, xmax + pad); ax.set_ylim(ymin - pad, ymax + pad)
ax.set_axis_off()
ax.set_title('Las zonas con menos mujeres en el mercado laboral están a pocos kilómetros de las plantas',
             loc='left', fontsize=13, fontweight='bold', pad=26)
ax.text(0, 1.012, 'Tasa de participación laboral de las mujeres de 12 años y más por AGEB urbana, Saltillo, Ramos Arizpe y Arteaga (Censo 2020)',
        transform=ax.transAxes, fontsize=8.5, color='#555555')
# leyenda
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
labs = ['Menos de 40 %', '40 a 44 %', '44 a 48 %', '48 a 52 %', '52 % o más']
cols = [cmap(norm(v)) for v in [38, 42, 46, 50, 60]]
h = [Patch(fc=c, ec='white', label=l) for c, l in zip(cols, labs)]
h += [Line2D([], [], marker='^', ls='', color='#d1495b', markersize=7, label='Planta manufacturera de 251+ personas (DENUE 2026)'),
      Patch(fc='none', ec='#111111', lw=1, label='Zona prioritaria (20 % de AGEB con menor participación)')]
leg = ax.legend(handles=h, loc='lower right', fontsize=8, frameon=True, framealpha=0.95, title='Participación de las mujeres', title_fontsize=8.5)
leg._legend_box.align = 'left'
fig.text(0.02, 0.01, 'Fuentes: INEGI, Censo de Población y Vivienda 2020 (AGEB urbana) y Marco Geoestadístico 2020; DENUE, noviembre 2026. Los números señalan las 10 colonias prioritarias con más mujeres fuera del mercado laboral (ver tabla).',
         fontsize=7, color='#555555', wrap=True)
plt.tight_layout(rect=[0, 0.03, 1, 1])
plt.savefig('mapa_participacion_ageb.png', dpi=200, bbox_inches='tight')
print(top.colonia.tolist())
print(len(pm))
