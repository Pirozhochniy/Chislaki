import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.datasets import load_iris

rng = np.random.default_rng(67)

A = rng.normal(0, 1, 1000)
B = rng.uniform(-3, 3, 1000)
C1 = rng.normal(-2, 0.5, 500)
C2 = rng.normal(2, 0.5, 500)
C = np.concatenate([C1, C2])
rng.shuffle(C)

data = pd.DataFrame({'A': A, 'B': B, 'C': C})
data.to_csv('synthetic.csv', index=False, encoding='utf-8-sig')

iris = load_iris(as_frame=True)
iris_data = iris.data.copy()
features = ['sepal_length', 'sepal_width', 'petal_length', 'petal_width']
iris_data.columns = features
iris_data['species'] = iris.target_names[iris.target.to_numpy()]
species = list(iris.target_names)
colors = ['blue', 'orange', 'green']

counts = iris_data['species'].value_counts().reindex(species)
iris_data.head().to_csv('iris_first_five.csv', index=False, encoding='utf-8-sig')
pd.DataFrame({'rows': [iris_data.shape[0]], 'columns': [iris_data.shape[1]]}).to_csv(
    'iris_shape.csv', index=False, encoding='utf-8-sig')
info = pd.DataFrame({'dtype': iris_data.dtypes.astype(str), 'missing': iris_data.isna().sum()})
info.to_csv('iris_columns.csv', encoding='utf-8-sig')
counts.to_csv('iris_species_counts.csv', header=['count'], encoding='utf-8-sig')

sample_stats = data.describe().T
sample_stats = sample_stats.rename(columns={'25%': 'Q0.25', '50%': 'median', '75%': 'Q0.75'})
sample_stats['range'] = sample_stats['max'] - sample_stats['min']
sample_stats['IQR'] = sample_stats['Q0.75'] - sample_stats['Q0.25']
sample_stats.to_csv('synthetic_statistics.csv', encoding='utf-8-sig')

iris_stats = iris_data[features].describe().T
iris_stats = iris_stats.rename(columns={'25%': 'Q0.25', '50%': 'median', '75%': 'Q0.75'})
iris_stats['range'] = iris_stats['max'] - iris_stats['min']
iris_stats['IQR'] = iris_stats['Q0.75'] - iris_stats['Q0.25']
iris_stats.to_csv('iris_statistics.csv', encoding='utf-8-sig')

group_stats = iris_data.groupby('species')['petal_length'].describe()
group_stats = group_stats.rename(columns={'25%': 'Q0.25', '50%': 'median', '75%': 'Q0.75'})
group_stats = group_stats[['count', 'mean', 'median', 'std', 'Q0.25', 'Q0.75']]
group_stats['IQR'] = group_stats['Q0.75'] - group_stats['Q0.25']
group_stats = group_stats.reindex(species)
group_stats.to_csv('petal_length_by_species.csv', encoding='utf-8-sig')

sorted_A = np.sort(A)

pd.DataFrame({'first_five': sorted_A[:5], 'last_five': sorted_A[-5:]}).to_csv(
    'A_sorted_edges.csv', index=False, encoding='utf-8-sig')

left = data.min().min()
right = data.max().max()
borders = np.linspace(left, right, 21)
names = ['A', 'B', 'C']

figure, graphs = plt.subplots(1, 3, figsize=(16, 5), sharex=True, sharey=True)
for i in range(3):
    x = data[names[i]]
    graphs[i].hist(x, bins=borders, color=colors[i], edgecolor='black', alpha=0.7)
    graphs[i].axvline(x.mean(), color='red', linestyle='--', label=f'Среднее {x.mean():.3f}')
    graphs[i].axvline(x.median(), color='black', linestyle=':', label=f'Медиана {x.median():.3f}')
    graphs[i].set_title('Выборка ' + names[i])
    graphs[i].set_xlabel('Значение, усл. ед.')
    graphs[i].set_ylabel('Число наблюдений')
    graphs[i].legend(fontsize=8)
figure.suptitle('A, B, C: одинаковые интервалы гистограмм')
plt.tight_layout()
plt.savefig('3_1_histograms.png', dpi=200)
plt.close(figure)

interactive = make_subplots(rows=1, cols=3, subplot_titles=names, shared_yaxes=True)
for i in range(3):
    x = data[names[i]]
    counts_in_bins, edges = np.histogram(x, bins=borders)
    centers = (edges[:-1] + edges[1:]) / 2
    interactive.add_trace(go.Bar(x=centers, y=counts_in_bins, width=np.diff(edges),
                         name=names[i], marker_color=colors[i]), row=1, col=i+1)
    interactive.add_vline(x=x.mean(), line_color='red', line_dash='dash',
                  annotation_text=f'Среднее {x.mean():.3f}',
                  annotation_position='top left', row=1, col=i+1)
    interactive.add_vline(x=x.median(), line_color='black', line_dash='dot',
                  annotation_text=f'Медиана {x.median():.3f}',
                  annotation_position='bottom right', row=1, col=i+1)
    interactive.update_xaxes(title_text='Значение, усл. ед.', range=[left, right], row=1, col=i+1)
    interactive.update_yaxes(title_text='Число наблюдений', row=1, col=i+1)

interactive.update_layout(title='A, B, C: 20 общих интервалов', bargap=0,
                   width=1500, height=550, margin=dict(t=100, b=80), font=dict(size=10))
interactive.update_annotations(font_size=10)
interactive.write_html('3_1_histograms.html', include_plotlyjs=True)

figure, graphs = plt.subplots(1, 3, figsize=(16, 5), sharex=True)
bin_counts = [5, 15, 40]
for i in range(3):
    edges = np.linspace(C.min(), C.max(), bin_counts[i] + 1)
    graphs[i].hist(C, bins=edges, color='green', edgecolor='black', alpha=0.7)
    graphs[i].set_title(f'C: {bin_counts[i]} интервалов')
    graphs[i].set_xlabel('Значение, усл. ед.')
    graphs[i].set_ylabel('Число наблюдений')
plt.tight_layout()
plt.savefig('3_2_bins.png', dpi=200)
plt.close(figure)

figure, graph = plt.subplots(figsize=(9, 6))
graph.bar(species, counts.values, color=colors)
for i in range(3):
    count = counts.iloc[i]
    graph.text(i, count + 1, f'{count} ({count / len(iris_data):.1%})', ha='center')
graph.set_title('Количество растений каждого вида Iris')
graph.set_xlabel('Вид ириса')
graph.set_ylabel('Количество растений, шт.')
graph.set_ylim(0, counts.max() + 10)
plt.tight_layout()
plt.savefig('3_3_species_counts.png', dpi=200)
plt.close(figure)

groups = []
for name in species:
    x = iris_data[iris_data['species'] == name]['petal_length'].to_numpy()
    groups.append(x)

figure, graph = plt.subplots(figsize=(9, 6))
graph.boxplot(groups, whis=1.5)
graph.set_xticks([1, 2, 3])
graph.set_xticklabels(species)
graph.set_title('Длина лепестка по видам Iris')
graph.set_xlabel('Вид ириса')
graph.set_ylabel('Длина лепестка, см')
plt.tight_layout()
plt.savefig('3_4_boxplot.png', dpi=200)
plt.close(figure)

figure, graph = plt.subplots(figsize=(9, 6))
interactive = go.Figure()
for i in range(3):
    flowers = iris_data[iris_data['species'] == species[i]]
    graph.scatter(flowers['petal_length'], flowers['petal_width'], color=colors[i], label=species[i], alpha=0.7)
    interactive.add_trace(go.Scatter(x=flowers['petal_length'], y=flowers['petal_width'],
                             mode='markers', name=species[i], marker_color=colors[i]))
graph.set_title('Связь длины и ширины лепестка Iris')
graph.set_xlabel('Длина лепестка, см')
graph.set_ylabel('Ширина лепестка, см')
graph.legend()
graph.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('3_5_scatter.png', dpi=200)
plt.close(figure)
interactive.update_layout(title='Связь длины и ширины лепестка Iris',
                   xaxis_title='Длина лепестка, см', yaxis_title='Ширина лепестка, см')
interactive.write_html('3_5_scatter.html', include_plotlyjs=True)

corr = iris_data[features].corr()

interactive = go.Figure(go.Heatmap(
    z=corr.values,
    x=features,
    y=features,
    zmin=-1,
    zmax=1,
    colorscale='RdBu',
    reversescale=True,
    texttemplate='%{z:.2f}'
))
interactive.update_layout(title='Корреляции числовых признаков Iris',
                   xaxis_title='Числовой признак', yaxis_title='Числовой признак')
interactive.update_yaxes(autorange='reversed')
interactive.write_html('3_6_correlation.html', include_plotlyjs=True)

best_r = 0
first = ''
second = ''
for i in range(4):
    for j in range(i + 1, 4):
        r = corr.iloc[i, j]
        if abs(r) > abs(best_r):
            best_r = r
            first = features[i]
            second = features[j]

results = pd.DataFrame({
    'result': ['max_synthetic_std', 'max_iris_IQR', 'strongest_correlation'],
    'name': [sample_stats['std'].idxmax(), iris_stats['IQR'].idxmax(), first + ' / ' + second],
    'value': [sample_stats['std'].max(), iris_stats['IQR'].max(), best_r]
})
results.to_csv('results.csv', index=False, encoding='utf-8-sig')

figure, graph = plt.subplots(figsize=(11, 6))
for i in range(3):
    x = np.sort(data[names[i]].to_numpy())
    y = np.arange(1, len(x) + 1) / len(x)
    x_plot = np.concatenate([[left - 0.5], x, [right + 0.5]])
    y_plot = np.concatenate([[0], y, [1]])
    median = np.median(x)
    graph.step(x_plot, y_plot, where='post', label=names[i], color=colors[i])
    graph.axvline(median, color=colors[i], linestyle=':', label=f'Медиана {names[i]}: {median:.3f}')
graph.axhline(0.5, color='black', linestyle='--', label='Уровень 0.5')
graph.set_title('Эмпирические функции распределения A, B, C')
graph.set_xlabel('Значение, усл. ед.')
graph.set_ylabel('Накопленная доля наблюдений')
graph.set_ylim(-0.02, 1.02)
graph.legend(fontsize=9)
graph.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('3_8_ecdf_synthetic.png', dpi=200)
plt.close(figure)

figure, graph = plt.subplots(figsize=(11, 6))
for i in range(3):
    values, counts_in_bins = np.unique(groups[i], return_counts=True)
    y = np.cumsum(counts_in_bins) / len(groups[i])
    x_plot = np.concatenate([[iris_data['petal_length'].min() - 0.5], values,
                             [iris_data['petal_length'].max() + 0.5]])
    y_plot = np.concatenate([[0], y, [1]])
    median = np.median(groups[i])
    graph.step(x_plot, y_plot, where='post', label=species[i], color=colors[i])
    graph.axvline(median, color=colors[i], linestyle=':', label=f'Медиана {species[i]}: {median:.2f}')
graph.axhline(0.5, color='black', linestyle='--', label='Уровень 0.5')
graph.axvline(4, color='purple', linestyle='--', label='Длина 4 см')
graph.set_title('Эмпирические функции распределения длины лепестка по видам')
graph.set_xlabel('Длина лепестка, см')
graph.set_ylabel('Накопленная доля наблюдений внутри вида')
graph.set_ylim(-0.02, 1.02)
graph.legend(fontsize=8)
graph.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('3_8_ecdf_iris.png', dpi=200)
plt.close(figure)

threshold_rows = []
for i in range(3):
    count = np.sum(groups[i] <= 4)
    fraction = count / len(groups[i])
    threshold_rows.append([species[i], len(groups[i]), count, fraction])

threshold_table = pd.DataFrame(threshold_rows, columns=['species', 'n', 'count_le_4', 'fraction_le_4'])
threshold_table.to_csv('petal_length_le_4.csv', index=False, encoding='utf-8-sig')

x = iris_data[iris_data['species'] == 'versicolor']['petal_length'].to_numpy()
n = len(x)
original_mean = np.mean(x)
original_median = np.median(x)

means = []
medians = []
for i in range(1000):
    sample = rng.choice(x, size=n, replace=True)
    means.append(np.mean(sample))
    medians.append(np.median(sample))

bootstrap = pd.DataFrame({'mean': means, 'median': medians})
bootstrap.to_csv('bootstrap.csv', index=False, encoding='utf-8-sig')

left = min(min(means), min(medians))
right = max(max(means), max(medians))
borders = np.linspace(left, right, 26)
figure, graphs = plt.subplots(1, 2, figsize=(14, 5), sharex=True, sharey=True)
graphs[0].hist(means, bins=borders, edgecolor='black', color='blue', alpha=0.7)
graphs[0].axvline(original_mean, color='red', linestyle='--', label='Исходное среднее')
graphs[0].set_title('Распределение 1000 бутстреп-средних')
graphs[0].set_xlabel('Среднее длины лепестка, см')
graphs[1].hist(medians, bins=borders, edgecolor='black', color='orange', alpha=0.7)
graphs[1].axvline(original_median, color='red', linestyle='--', label='Исходная медиана')
graphs[1].set_title('Распределение 1000 бутстреп-медиан')
graphs[1].set_xlabel('Медиана длины лепестка, см')
for i in range(2):
    graphs[i].set_ylabel('Число повторных выборок')
    graphs[i].legend()
plt.tight_layout()
plt.savefig('5_bootstrap.png', dpi=200)
plt.close(figure)

comparison = pd.DataFrame({
    'species': ['versicolor', 'versicolor'],
    'n': [n, n],
    'statistic': ['mean', 'median'],
    'original_value_cm': [original_mean, original_median],
    'bootstrap_std_cm': [np.std(means, ddof=1), np.std(medians, ddof=1)]
})
comparison.to_csv('bootstrap_comparison.csv', index=False, encoding='utf-8-sig')