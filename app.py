import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

st.set_page_config(page_title='EDA Dashboard - IBM HR Analytics', layout='wide')
st.title('Análisis Exploratorio de Rotación y Desempeño Laboral (IBM HR Analytics)')

# Carga de datos
df = pd.read_csv('WA_Fn-UseC_-HR-Employee-Attrition.csv')

# Creación de la variable categorizada usada en el gráfico de violín (Parte 2 y 3)
df['DistanceFromHome_Group'] = pd.cut(
    df['DistanceFromHome'],
    bins=[0, 5, 15, 30],
    labels=['Cerca (1-5 km)', 'Media (6-15 km)', 'Lejos (>15 km)'],
    include_lowest=True
)

# Sidebar - Filtros
with st.sidebar:
    st.header('Filtros')
    departamento = st.selectbox('Selecciona departamento:', df['Department'].unique())
    
    min_ingreso = int(df['MonthlyIncome'].min())
    max_ingreso = int(df['MonthlyIncome'].max())
    rango_ingreso = st.slider(
        'Rango de ingreso mensual (USD):',
        min_value=min_ingreso,
        max_value=max_ingreso,
        value=(min_ingreso, max_ingreso),
        step=500
    )

df_filtrado = df[
    (df['Department'] == departamento) &
    (df['MonthlyIncome'] >= rango_ingreso[0]) &
    (df['MonthlyIncome'] <= rango_ingreso[1])
]

if len(df_filtrado) == 0:
    st.warning('No hay registros para la combinación de filtros seleccionada. Amplía el rango salarial.')
    st.stop()

# Métricas
st.header('Exploración de datos')
col1, col2, col3 = st.columns(3)
col1.metric('Registros', len(df_filtrado))
col2.metric('Ingreso mensual promedio (USD)', f"${df_filtrado['MonthlyIncome'].mean():,.2f}")
col3.metric('Desviación estándar ingreso (USD)', f"${df_filtrado['MonthlyIncome'].std():,.2f}")

st.dataframe(
    df_filtrado[
        ['EmployeeNumber', 'Department', 'JobRole', 'JobLevel', 'Attrition',
         'Age', 'MonthlyIncome', 'OverTime', 'JobSatisfaction', 'BusinessTravel', 'YearsAtCompany']
    ],
    use_container_width=True
)

# Visualización
st.header('Visualizaciones')
sns.set_theme(style='whitegrid')

col_g1, col_g2 = st.columns(2)

# Gráfico 1: Barras de frecuencia de viajes de negocios (Parte 3)
with col_g1:
    fig1, ax1 = plt.subplots(figsize=(8, 5))
    order_bt = df_filtrado['BusinessTravel'].value_counts().index
    sns.countplot(
        data=df_filtrado,
        x='BusinessTravel',
        order=order_bt,
        hue='BusinessTravel',
        legend=False,
        palette='viridis',
        ax=ax1
    )
    for p in ax1.patches:
        if p.get_height() > 0:
            ax1.annotate(
                f'{int(p.get_height())}',
                (p.get_x() + p.get_width() / 2., p.get_height()),
                ha='center',
                va='bottom',
                fontsize=10,
                color='black',
                xytext=(0, 4),
                textcoords='offset points'
            )
    etiquetas_bt = {
        'Travel_Rarely': 'Viaja Raramente',
        'Travel_Frequently': 'Viaja Frecuentemente',
        'Non-Travel': 'No Viaja'
    }
    ax1.set_xticks(range(len(order_bt)))
    ax1.set_xticklabels([etiquetas_bt.get(c, str(c)) for c in order_bt])
    ax1.set_title('Distribución de la Frecuencia de Viajes de Negocios', fontsize=12, fontweight='bold', pad=12)
    ax1.set_xlabel('Categoría de Viaje de Negocios', fontsize=10)
    ax1.set_ylabel('Cantidad de Empleados', fontsize=10)
    fig1.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

# Gráfico 2: Dispersión Nivel de Cargo vs Ingreso Mensual (Parte 3 - 3.1.4)
with col_g2:
    fig2, ax2 = plt.subplots(figsize=(8, 5))
    df_temp = df_filtrado.copy()
    df_temp['Rotación'] = df_temp['Attrition'].map({'Yes': 'Sí (Renuncia)', 'No': 'No (Permanencia)'})
    sns.scatterplot(
        data=df_temp,
        x='JobLevel',
        y='MonthlyIncome',
        hue='Rotación',
        palette={'Sí (Renuncia)': '#ff5a5f', 'No (Permanencia)': '#1f4e79'},
        alpha=0.7,
        s=75,
        edgecolor='w',
        ax=ax2
    )
    ax2.set_title('Relación entre Nivel de Cargo e Ingreso Mensual', fontsize=12, fontweight='bold', pad=12)
    ax2.set_xlabel('Nivel del Cargo (JobLevel)', fontsize=10)
    ax2.set_ylabel('Ingreso Mensual en USD (MonthlyIncome)', fontsize=10)
    ax2.legend(title='Rotación Laboral', loc='upper left')
    fig2.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

col_g3, col_g4 = st.columns(2)

# Gráfico 3: Violín Satisfacción según Distancia y Rotación (Parte 3 - 3.1.5)
with col_g3:
    fig3, ax3 = plt.subplots(figsize=(8, 5))
    sns.violinplot(
        data=df_filtrado,
        x='DistanceFromHome_Group',
        order=['Cerca (1-5 km)', 'Media (6-15 km)', 'Lejos (>15 km)'],
        y='JobSatisfaction',
        hue='Attrition',
        hue_order=['Yes', 'No'],
        split=True,
        palette={'Yes': '#7b1113', 'No': '#1f4e79'},
        inner='quart',
        ax=ax3
    )
    ax3.set_title('Distribución de satisfacción laboral según Distancia y Rotación', fontsize=12, fontweight='bold', pad=12)
    ax3.set_xlabel('Distancia al Trabajo (Categorizado)', fontsize=10)
    ax3.set_ylabel('Satisfacción laboral (JobSatisfaction)', fontsize=10)
    handles_v, _ = ax3.get_legend_handles_labels()
    if len(handles_v) >= 2:
        ax3.legend(handles_v[:2], ['Sí', 'No'], title='Rotación', loc='upper right')
    fig3.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)

# Gráfico 4: Gráfico combinado multivariable (Parte 3 - 3.1.8)
with col_g4:
    fig4, ax4 = plt.subplots(figsize=(8, 5))
    sns.scatterplot(
        data=df_filtrado,
        x='TotalWorkingYears',
        y='MonthlyIncome',
        hue='OverTime',
        size='YearsAtCompany',
        sizes=(30, 220),
        alpha=0.7,
        palette={'Yes': '#7b1113', 'No': '#1f4e79'},
        edgecolor='w',
        ax=ax4
    )
    ax4.set_title('Relación entre Ingresos, Experiencia, Antigüedad y Horas Extra', fontsize=12, fontweight='bold', pad=12)
    ax4.set_xlabel('Años Totales de Experiencia Laboral', fontsize=10)
    ax4.set_ylabel('Ingresos Mensuales (USD)', fontsize=10)

    handles, labels = ax4.get_legend_handles_labels()
    labels_es = []
    for label in labels:
        if label == 'OverTime':
            labels_es.append('Horas Extra')
        elif label == 'YearsAtCompany':
            labels_es.append('Años en la Empresa')
        elif label == 'Yes':
            labels_es.append('Sí')
        elif label == 'No':
            labels_es.append('No')
        else:
            labels_es.append(label)

    ax4.legend(
        handles=handles,
        labels=labels_es,
        title='Dimensiones',
        loc='upper left',
        bbox_to_anchor=(1.02, 1),
        borderaxespad=0,
        frameon=True
    )
    fig4.tight_layout()
    st.pyplot(fig4)
    plt.close(fig4)
