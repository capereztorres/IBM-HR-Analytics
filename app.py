from pathlib import Path
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import ttest_ind

st.set_page_config(page_title='EDA Dashboard - IBM HR Analytics', layout='wide')
st.title('Análisis Exploratorio de Rotación y Desempeño Laboral (IBM HR Analytics)')

# Carga de datos
df = pd.read_csv('IBM_HR_Analytics.csv')

# Variable continua categorizada en la Parte 2 en 4 grupos (Cercano, Moderado, Distante, Muy Distante)
orden_distancia = ['Cercano', 'Moderado', 'Distante', 'Muy Distante']
try:
    df['DistanceFromHome_Group'] = pd.qcut(
        df['DistanceFromHome'],
        q=4,
        labels=orden_distancia,
        duplicates='drop'
    )
except ValueError:
    max_dist = max(30, int(df['DistanceFromHome'].max()) + 1)
    df['DistanceFromHome_Group'] = pd.cut(
        df['DistanceFromHome'],
        bins=[0, 3, 8, 15, max_dist],
        labels=orden_distancia,
        include_lowest=True
    )

# Sidebar - Filtros interactivos (1 variable categórica + 2 variables numéricas del gráfico)
with st.sidebar:
    st.header('Filtros de exploración')

    opciones_rol = ['Todos'] + sorted(df['JobRole'].dropna().unique().tolist())
    rol_sel = st.selectbox('Cargo (JobRole):', opciones_rol)

    min_ingreso = int(df['MonthlyIncome'].min())
    max_ingreso = int(df['MonthlyIncome'].max())
    rango_ingreso = st.slider(
        'Ingreso mensual (USD):',
        min_value=min_ingreso,
        max_value=max_ingreso,
        value=(min_ingreso, max_ingreso),
        step=500
    )

    min_exp = int(df['TotalWorkingYears'].min())
    max_exp = int(df['TotalWorkingYears'].max())
    rango_exp = st.slider(
        'Años totales de experiencia laboral (TotalWorkingYears):',
        min_value=min_exp,
        max_value=max_exp,
        value=(min_exp, max_exp),
        step=1
    )

# Filtrado dinámico según controles del sidebar
df_filtrado = df[
    (df['MonthlyIncome'] >= rango_ingreso[0]) &
    (df['MonthlyIncome'] <= rango_ingreso[1]) &
    (df['TotalWorkingYears'] >= rango_exp[0]) &
    (df['TotalWorkingYears'] <= rango_exp[1])
].copy()

if rol_sel != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['JobRole'] == rol_sel]

st.caption(
    f"Filtros activos -> Cargo: **{rol_sel}** | "
    f"Ingreso mensual: **${rango_ingreso[0]:,} a ${rango_ingreso[1]:,} USD** | "
    f"Experiencia laboral: **{rango_exp[0]} a {rango_exp[1]} años** | "
    f"Registros seleccionados: **{len(df_filtrado)}**"
)

if len(df_filtrado) == 0:
    st.warning('No hay registros para la combinación de filtros seleccionada. Ajusta el cargo o amplía los rangos numéricos.')
    st.stop()
    
# Métricas
st.header('Exploración de datos')
col1, col2, col3 = st.columns(3)
col1.metric('Registros', len(df_filtrado))
col2.metric('Media ingreso mensual (USD)', f"${df_filtrado['MonthlyIncome'].mean():,.2f}")
col3.metric('Desviación estándar ingreso (USD)', f"${df_filtrado['MonthlyIncome'].std():,.2f}")

st.dataframe(df_filtrado, use_container_width=True)

# Visualización
st.header('Visualizaciones')

# Fila 1: Gráfico 1 (izquierda) y Gráfico 2 (derecha)
fila1_col1, fila1_col2 = st.columns(2)

# 1. Gráfico de Barras - Frecuencia de Viajes de Negocios
with fila1_col1:
    fig1, ax1 = plt.subplots(figsize=(7.5, 4.8))
    sns.set_theme(style='whitegrid')

    order = df_filtrado['BusinessTravel'].value_counts().index
    sns.countplot(
        data=df_filtrado,
        x='BusinessTravel',
        order=order,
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
    ax1.set_xticks(range(len(order)))
    ax1.set_xticklabels([etiquetas_bt.get(c, str(c)) for c in order])
    ax1.set_title('Cantidad de empleados según frecuencia de viajes laborales', fontsize=12, fontweight='bold', pad=12)
    ax1.set_xlabel('Frecuencia de viajes por trabajo', fontsize=10)
    ax1.set_ylabel('Cantidad de empleados', fontsize=10)

    fig1.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

    st.markdown(
        "**Conclusión:** La mayoría del personal viaja raramente (1.043 empleados en el total), seguida por quienes "
        "viajan frecuentemente (277) y quienes no viajan (150), lo que refleja que los desplazamientos laborales "
        "son ocasionales en la mayor parte de la organización."
    )

# 2. Gráfico Scatter plot - Relación entre Nivel de Cargo e Ingreso Mensual
with fila1_col2:
    fig2, ax2 = plt.subplots(figsize=(7.5, 4.8))
    sns.set_theme(style='whitegrid')

    df_temp = df_filtrado.copy()
    df_temp['Situación laboral'] = df_temp['Attrition'].map({
        'Yes': 'Salió de la empresa',
        'No': 'Continúa en la empresa'
    })

    sns.scatterplot(
        data=df_temp,
        x='JobLevel',
        y='MonthlyIncome',
        hue='Situación laboral',
        palette={'Salió de la empresa': '#ff5a5f', 'Continúa en la empresa': '#1f4e79'},
        alpha=0.7,
        s=70,
        edgecolor='w',
        ax=ax2
    )

    ax2.set_title('Salario mensual según nivel del cargo y permanencia o salida', fontsize=12, fontweight='bold', pad=12)
    ax2.set_xlabel('Nivel jerárquico del cargo (1 = inicial, 5 = mayor nivel)', fontsize=10)
    ax2.set_ylabel('Salario mensual (USD)', fontsize=10)
    ax2.legend(title='Situación laboral', loc='upper left', fontsize=9, title_fontsize=9)

    fig2.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

    st.markdown(
        "**Conclusión:** El ingreso mensual sube de forma clara a mayor nivel de cargo (del nivel 1 al 5), con "
        "variación salarial dentro de cada nivel. Las renuncias (rosado) se concentran principalmente en los "
        "niveles 1 a 3, mientras que quienes permanecen (azul) se reparten en todos los niveles."
    )

# Fila 2: Gráfico 3 (izquierda) y Gráfico 4 (derecha)
fila2_col1, fila2_col2 = st.columns(2)

# 3. Gráfico de violín - Satisfacción laboral según Distancia al Trabajo y Rotación
with fila2_col1:
    fig3, ax3 = plt.subplots(figsize=(7.5, 4.8))
    sns.set_theme(style='whitegrid')

    try:
        sns.violinplot(
            data=df_filtrado,
            x='DistanceFromHome_Group',
            order=orden_distancia,
            y='JobSatisfaction',
            hue='Attrition',
            hue_order=['Yes', 'No'],
            split=True,
            palette={'Yes': '#7b1113', 'No': '#1f4e79'},
            inner='quart',
            ax=ax3
        )
        ax3.set_title('Satisfacción laboral según distancia al trabajo y permanencia o salida', fontsize=12, fontweight='bold', pad=12)
        ax3.set_xlabel('Distancia desde el hogar al lugar de trabajo', fontsize=10)
        ax3.set_ylabel('Nivel de satisfacción laboral', fontsize=10)

        handles_v, _ = ax3.get_legend_handles_labels()
        if len(handles_v) >= 2:
            ax3.legend(
                handles_v[:2],
                ['Salió de la empresa', 'Continúa en la empresa'],
                title='Situación laboral',
                loc='upper right',
                fontsize=9,
                title_fontsize=9
            )
        fig3.tight_layout()
        st.pyplot(fig3)
    except Exception:
        st.info(
            'Con los filtros actuales no hay suficiente variedad en ambos grupos por distancia '
            'para mostrar esta comparación dividida.'
        )
    finally:
        plt.close(fig3)

    st.markdown(
        "**Conclusión:** La satisfacción laboral se concentra en los niveles 3 y 4 en todos los grupos de distancia, "
        "sin cambios marcados solo por la distancia al hogar. Quienes permanecen suelen concentrarse más en "
        "niveles 3 y 4, mientras que las salidas tienen mayor peso en niveles bajos como 1 y 3."
    )

# 4. Gráfico combinado - Ingresos Mensuales, Experiencia Laboral, Antigüedad y Horas Extra
with fila2_col2:
    fig4, ax4 = plt.subplots(figsize=(7.5, 4.8))
    sns.set_theme(style='whitegrid')

    sns.scatterplot(
        data=df_filtrado,
        x='TotalWorkingYears',
        y='MonthlyIncome',
        hue='OverTime',
        size='YearsAtCompany',
        sizes=(25, 180),
        alpha=0.7,
        palette={'Yes': '#7b1113', 'No': '#1f4e79'},
        edgecolor='w',
        ax=ax4
    )

    ax4.set_title('Salario mensual, experiencia total, horas extra y antigüedad', fontsize=12, fontweight='bold', pad=12)
    ax4.set_xlabel('Años totales de experiencia laboral', fontsize=10)
    ax4.set_ylabel('Salario mensual (USD)', fontsize=10)

    handles, labels = ax4.get_legend_handles_labels()
    labels_es = []
    for label in labels:
        if label == 'OverTime':
            labels_es.append('Realiza horas extra')
        elif label == 'YearsAtCompany':
            labels_es.append('Años en la empresa')
        elif label == 'Yes':
            labels_es.append('Sí')
        elif label == 'No':
            labels_es.append('No')
        else:
            labels_es.append(label)

    ax4.legend(
        handles=handles,
        labels=labels_es,
        title='Detalles',
        loc='upper left',
        bbox_to_anchor=(1.02, 1),
        borderaxespad=0,
        frameon=True,
        fontsize=8.5,
        title_fontsize=9
    )

    fig4.tight_layout()
    st.pyplot(fig4)
    plt.close(fig4)

    st.markdown(
        "**Conclusión:** Los ingresos tienden a crecer junto con la experiencia total y la antigüedad en la "
        "empresa, y las horas extra aparecen tanto en perfiles de menor experiencia como en "
        "trayectorias más largas, evidenciando dónde se combinan jornadas adicionales y compensación."
    )

# Validación estadística (Prueba t de Welch de Tarea 3 - Parte 1)
st.header('Validación estadística')

grupo_yes_total = df[df['Attrition'] == 'Yes']['MonthlyIncome']
grupo_no_total = df[df['Attrition'] == 'No']['MonthlyIncome']
t_stat_total, p_val_total = ttest_ind(grupo_yes_total, grupo_no_total, equal_var=False)

st.subheader('Resultado general de la Tarea 3 (Parte 1)')
st.write(
    f"**Media Rotación ('Yes'):** ${grupo_yes_total.mean():.2f} | "
    f"**Media Permanencia ('No'):** ${grupo_no_total.mean():.2f} | "
    f"**Estadístico t:** {t_stat_total:.4f} | "
    f"**Valor p:** {p_val_total:.4e}"
)
st.write(
    "Interpretación en lenguaje claro: En el conjunto general analizado, quienes permanecen en la empresa "
    "registran un ingreso mensual promedio más alto ($6,832.74) que quienes presentan rotación ($4,787.09). "
    "Esto muestra una diferencia clara asociada al nivel de ingresos, aunque no significa por sí solo que el "
    "salario sea la causa única de la salida de los empleados."
)

st.subheader('Comparación según los filtros activos')
grupo_yes_filt = df_filtrado[df_filtrado['Attrition'] == 'Yes']['MonthlyIncome']
grupo_no_filt = df_filtrado[df_filtrado['Attrition'] == 'No']['MonthlyIncome']

if len(grupo_yes_filt) >= 2 and len(grupo_no_filt) >= 2:
    t_stat_filt, p_val_filt = ttest_ind(grupo_yes_filt, grupo_no_filt, equal_var=False)
    st.write(
        f"**Media Rotación (filtrado):** ${grupo_yes_filt.mean():.2f} | "
        f"**Media Permanencia (filtrado):** ${grupo_no_filt.mean():.2f} | "
        f"**Estadístico t:** {t_stat_filt:.4f} | "
        f"**Valor p:** {p_val_filt:.4e}"
    )
    if p_val_filt < 0.05:
        st.write(
            "Interpretación en lenguaje claro: Dentro de la selección filtrada actual también se observa una "
            "diferencia clara en el ingreso mensual promedio entre quienes permanecen y quienes salen de la empresa."
        )
    else:
        st.write(
            "Interpretación en lenguaje claro: Dentro de este subgrupo filtrado los ingresos mensuales promedio "
            "son más cercanos entre ambos grupos y no muestran una brecha tan marcada."
        )
else:
    st.write(
        "Amplía el rango de ingreso mensual en el panel lateral para contar con suficientes registros en ambos "
        "grupos y calcular la comparación filtrada."
    )
    
# Hallazgos
st.header('Hallazgos')
st.markdown("""
**¿Qué analicé?**
Revisé la información de los trabajadores de la organización (1.470 personas en el registro completo, o el grupo que hayas filtrado a la izquierda) observando su cargo, salario mensual, frecuencia de viajes de trabajo, distancia desde casa, satisfacción con su empleo, años de experiencia y si realizan horas extra, junto con el hecho de que hayan salido de la empresa o continúen en ella.

**¿Qué encontré?**
Las personas que dejan la organización suelen tener salarios mensuales más bajos en promedio que quienes se quedan (por ejemplo, en el grupo general el promedio de quienes salen ronda los $4,787 USD al mes frente a unos $6,833 USD en quienes permanecen), y la mayoría de las salidas ocurre en cargos de menor escala salarial. Además, la mayor parte del equipo viaja ocasionalmente, la distancia al trabajo no cambia por sí sola la satisfacción general, aunque quienes se quedan suelen reportar mayor satisfacción y las horas extra se presentan tanto en perfiles con poca experiencia como en empleados con más años en la empresa.

**¿Qué significa?**
Cuando las salidas se concentran en puestos con menor remuneración o con mayor exigencia de jornada, la empresa pierde talento en su operación diaria y asume costos repetitivos de selección, inducción y aprendizaje de nuevos integrantes. Que dos factores aparezcan juntos no significa que uno obligue al otro por sí solo, pero sí marca dónde se acumulan las mayores tensiones laborales.

**¿Qué se recomendaría?**
Conviene revisar los pagos y las oportunidades de ascenso en los cargos iniciales e intermedios donde hay más salidas, vigilar que las horas extra y los viajes frecuentes no se vuelvan recurrentes en los mismos equipos y ofrecer esquemas flexibles o de apoyo cuando los traslados o las tareas demanden más esfuerzo.
""")

col_n1, col_n2 = st.columns(2)

with col_n1:
    fig_n1, ax_n1 = plt.subplots(figsize=(7, 4.5))
    sns.set_theme(style="whitegrid")
    df_nar1 = df_filtrado.copy()
    df_nar1['Situación del empleado'] = df_nar1['Attrition'].map({'Yes': 'Salió de la empresa', 'No': 'Continúa en la empresa'})
    promedios_sal = df_nar1.groupby('Situación del empleado', observed=False)['MonthlyIncome'].mean().reset_index()

    sns.barplot(
        data=promedios_sal,
        x='Situación del empleado',
        y='MonthlyIncome',
        hue='Situación del empleado',
        legend=False,
        palette={'Salió de la empresa': '#c0392b', 'Continúa en la empresa': '#1f4e79'},
        ax=ax_n1
    )
    for bar in ax_n1.patches:
        h = bar.get_height()
        if pd.notna(h) and h > 0:
            ax_n1.annotate(
                f"${h:,.0f}",
                (bar.get_x() + bar.get_width() / 2, h),
                ha='center',
                va='bottom',
                fontsize=10,
                xytext=(0, 4),
                textcoords='offset points'
            )
    ax_n1.set_title('Salario mensual promedio según permanencia o salida', fontsize=12, fontweight='bold', pad=12)
    ax_n1.set_xlabel('Situación laboral')
    ax_n1.set_ylabel('Salario mensual promedio (USD)')
    fig_n1.tight_layout()
    st.pyplot(fig_n1)
    plt.close(fig_n1)

with col_n2:
    fig_n2, ax_n2 = plt.subplots(figsize=(7, 4.5))
    sns.set_theme(style="whitegrid")
    df_nar2 = df_filtrado.copy()
    df_nar2['Situación del empleado'] = df_nar2['Attrition'].map({'Yes': 'Salió de la empresa', 'No': 'Continúa en la empresa'})
    df_nar2['Realiza horas extra'] = df_nar2['OverTime'].map({'Yes': 'Sí hace horas extra', 'No': 'No hace horas extra'})

    sns.countplot(
        data=df_nar2,
        x='Realiza horas extra',
        hue='Situación del empleado',
        palette={'Salió de la empresa': '#c0392b', 'Continúa en la empresa': '#1f4e79'},
        ax=ax_n2
    )
    for bar in ax_n2.patches:
        h = bar.get_height()
        if pd.notna(h) and h > 0:
            ax_n2.annotate(
                f"{int(h)}",
                (bar.get_x() + bar.get_width() / 2, h),
                ha='center',
                va='bottom',
                fontsize=9,
                xytext=(0, 3),
                textcoords='offset points'
            )
    ax_n2.set_title('Cantidad de personas según horas extra y salida de la empresa', fontsize=12, fontweight='bold', pad=12)
    ax_n2.set_xlabel('Jornada adicional')
    ax_n2.set_ylabel('Número de personas')
    ax_n2.legend(title='Situación laboral', loc='upper right')
    fig_n2.tight_layout()
    st.pyplot(fig_n2)
    plt.close(fig_n2)
