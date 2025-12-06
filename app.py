from dash import Dash, dcc, html, Input, Output
import plotly.express as px
import pandas as pd


def load_data():
    dataframe = pd.read_csv('./data/scrubbed.csv', low_memory=False)
    dataframe['datetime'] = pd.to_datetime(dataframe['datetime'], errors='coerce')
    dataframe = dataframe.dropna(subset=['datetime', 'latitude', 'longitude', 'country'])
    dataframe['year'] = dataframe['datetime'].dt.year
    dataframe = dataframe[dataframe['country'].isin(['us', 'ca'])]
    dataframe['shape'] = dataframe['shape'].fillna('unknown').astype(str).str.lower()
    return dataframe


df = load_data()

shape_map = {
    'light': 'Luz', 'triangle': 'Triângulo', 'circle': 'Círculo',
    'fireball': 'Bola de Fogo', 'disk': 'Disco', 'sphere': 'Esfera',
    'unknown': 'Desconhecido', 'oval': 'Oval', 'other': 'Outro',
    'cylinder': 'Cilindro', 'rectangle': 'Retângulo', 'diamond': 'Diamante',
    'changing': 'Mudando', 'formation': 'Formação', 'flash': 'Flash',
    'cigar': 'Charuto', 'chevron': 'Em V', 'teardrop': 'Gota',
    'egg': 'Ovo', 'cone': 'Cone',
    'delta': 'Delta', 'cross': 'Cruz', 'pyramid': 'Pirâmide',
    'flare': 'Clarão', 'hexagon': 'Hexágono',
    'crescent': 'Crescente', 'changed': 'Mudou de Forma', 'round': 'Arredondado'
}

df['shape'] = df['shape'].map(lambda x: shape_map.get(x, x.title()))

available_shapes = sorted(df['shape'].unique())

app = Dash(__name__)

colors = {
    'background': '#050505',
    'text': '#39ff14',
    'text_secondary': '#e0e0e0',
    'panel_bg': '#111111'
}

app.layout = html.Div(
    style={'backgroundColor': colors['background'], 'fontFamily': 'Courier New, monospace', 'padding': '20px'},
    children=[
        html.Div([
            html.H1("ANÁLISE DATASET NUFORC",
                    style={'textAlign': 'center', 'color': colors['text'], 'marginBottom': '10px'}),
            html.P("Uma jornada interativa através de 80.000+ avistamentos documentados na América do Norte.",
                   style={'textAlign': 'center', 'color': colors['text_secondary'], 'fontSize': '18px'}),
        ], style={'marginBottom': '50px'}),

        html.Div([
            html.Label("Selecione o Formato do OVNI:", style={'color': colors['text']}),
            dcc.Dropdown(
                id='shape-dropdown',
                options=[{'label': i.title(), 'value': i} for i in available_shapes],
                value=None,
                placeholder="Todos os formatos",
                style={'backgroundColor': '#222', 'color': '#333'}
            ),
            html.Br(),
            html.Label("Selecione o Intervalo de Anos:", style={'color': colors['text']}),
            dcc.RangeSlider(
                id='year-slider',
                min=df['year'].min(),
                max=df['year'].max(),
                value=[df['year'].min(), df['year'].max()],
                marks={str(year): str(year) for year in range(df['year'].min(), df['year'].max(), 10)},
                step=1,
                updatemode='drag',
                className='custom-slider',

                tooltip={
                    "placement": "bottom",
                    "always_visible": True,
                    "style": {
                        "backgroundColor": colors['text'],
                        "color": colors['background'],
                        "border": f"1px solid {colors['text']}",
                        "boxShadow": f"0 0 5px {colors['text']}",
                        "borderRadius": "4px",
                        "fontFamily": "Courier New, monospace",
                        "fontWeight": "bold",
                        "padding": "3px 6px"
                    }
                }
            )
        ], style={'backgroundColor': colors['panel_bg'], 'padding': '20px', 'borderRadius': '10px',
                  'marginBottom': '30px', 'border': f'1px solid {colors["text"]}'}),

        html.Div([
            html.H2("Onde eles estão?", style={'color': colors['text_secondary']}),
            html.P(
                "O mapa abaixo revela as concentrações de avistamentos. Note as altas densidades nas costas e próximo a bases militares.",
                style={'color': '#888'}),
            dcc.Graph(id='map-graph')
        ], style={'marginBottom': '50px'}),

        html.Div([
            html.Div([
                html.H2("A Evolução Temporal", style={'color': colors['text_secondary']}),
                html.P("Houve um aumento drástico na era digital ou estamos apenas olhando mais para o céu?",
                       style={'color': '#888'}),
                dcc.Graph(id='timeline-graph')
            ], style={'width': '48%', 'display': 'inline-block'}),

            html.Div([
                html.H2("Morfologia Alienígena", style={'color': colors['text_secondary']}),
                html.P("Quais são as formas mais reportadas? Discos clássicos ou triângulos modernos?",
                       style={'color': '#888'}),
                dcc.Graph(id='shapes-graph')
            ], style={'width': '48%', 'display': 'inline-block', 'float': 'right'})
        ]),

        html.Div([
            html.Hr(style={'borderColor': colors['text']}),
            html.P("A verdade está lá fora",
                   style={'textAlign': 'center', 'color': '#555', 'fontSize': '12px'})
        ], style={'marginTop': '50px'})
    ])


# =============================================================================
# 3. CALLBACKS (INTERATIVIDADE)
# =============================================================================

@app.callback(
    [Output('map-graph', 'figure'),
     Output('timeline-graph', 'figure'),
     Output('shapes-graph', 'figure')],
    [Input('year-slider', 'value'),
     Input('shape-dropdown', 'value')]
)
def update_charts(year_range, selected_shape):
    # 1. Filtrar DataFrame
    filtered_df = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]

    if selected_shape:
        filtered_df = filtered_df[filtered_df['shape'] == selected_shape]

    # Se não houver dados após filtro, evitar erro
    if filtered_df.empty:
        return px.scatter(), px.line(), px.bar()

    # 2. Gráfico do Mapa (Scatter Mapbox)
    # DICA: Para 80k pontos, Density Mapbox é mais rápido que Scatter, mas Scatter permite hover
    fig_map = px.scatter_map(
        filtered_df,
        lat="latitude",
        lon="longitude",
        hover_name="city",
        hover_data=["shape", "duration (seconds)"],
        color_discrete_sequence=[colors['text']],
        zoom=3,
        center={"lat": 39.8283, "lon": -98.5795},  # Centro dos EUA
        height=500
    )
    fig_map.update_layout(
        map_style="carto-darkmatter",
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
        paper_bgcolor=colors['panel_bg'],
    )

    # 3. Gráfico de Linha (Timeline)
    counts_by_year = filtered_df.groupby('year').size().reset_index(name='counts')
    fig_timeline = px.area(
        counts_by_year, x='year', y='counts',
        template='plotly_dark'
    )
    fig_timeline.update_traces(line_color=colors['text'], fillcolor='rgba(57, 255, 20, 0.2)')
    fig_timeline.update_layout(
        paper_bgcolor=colors['background'],
        plot_bgcolor=colors['background'],
        title_text='',
        margin={"l": 40, "r": 20, "t": 20, "b": 40}
    )

    # 4. Gráfico de Barras (Shapes)
    top_shapes = filtered_df['shape'].value_counts().nlargest(10).reset_index()
    top_shapes.columns = ['shape', 'count']

    fig_shapes = px.bar(
        top_shapes, x='count', y='shape', orientation='h',
        template='plotly_dark'
    )
    fig_shapes.update_traces(marker_color=colors['text'])
    fig_shapes.update_layout(
        paper_bgcolor=colors['background'],
        plot_bgcolor=colors['background'],
        yaxis={'categoryorder': 'total ascending'},
        margin={"l": 100, "r": 20, "t": 20, "b": 40}
    )

    return fig_map, fig_timeline, fig_shapes


if __name__ == '__main__':
    app.run(debug=True)
