
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from sklearn.linear_model import LinearRegression
import numpy as np
from streamlit_option_menu import option_menu

st.markdown(
    """
    <style>
    /* Titre principal */
    .main-header {
        font-size:40px;
        color:#1F77B4;
        font-weight:bold;
        text-align:center;
    }
    /* KPIs */
    .stMetric {
        background-color:#F0F8FF;
        border-radius:10px;
        padding:10px;
    }
    /* Sidebar */
    .sidebar .sidebar-content {
        background-color:#E6F2FF;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown('<h1 class="main-header">Dashboard Analytique des Ventes</h1>', unsafe_allow_html=True)

st.title("Dashboard des Ventes")

# Lire le fichier Excel
st.sidebar.header("Importer vos données")

uploaded_file = st.sidebar.file_uploader(
    "Uploader un fichier Excel",
    type=["xlsx"]
)

if uploaded_file is not None:
    data = pd.read_excel(uploaded_file)
else:
    st.warning("Veuillez importer un fichier Excel")
    st.stop()

# Afficher le tableau
st.write("Aperçu des données")
st.dataframe(data)

st.sidebar.header("Filtres")

# liste des produits
products = data["Product"].unique()

selected_product = st.sidebar.selectbox(
    "Choisir un produit",
    products
)
filtered_data = data[data["Product"] == selected_product]
monthly_sales = filtered_data.groupby("Month")["Sales"].sum().reset_index()

fig = px.line(
    monthly_sales,
    x="Month",
    y="Sales",
    title=f"Evolution des ventes pour le produit {selected_product}",
    markers=True
)

st.plotly_chart(fig)

months = data["Month"].unique()

selected_month = st.sidebar.selectbox(
    "Choisir un mois",
    months
)

filtered_data = data[
    (data["Product"] == selected_product) &
    (data["Month"] == selected_month)
]


selected_tab = option_menu(
    menu_title=None,
    options=["Analyse", "Prédictions", "Insights IA"],
    icons=["bar-chart-line", "line-chart", "lightbulb"],
    menu_icon="cast",
    default_index=0,
    orientation="horizontal"
)

if selected_tab == "Analyse":
    st.subheader("Données filtrées")
    st.dataframe(filtered_data)
    st.download_button(
        label="📥 Télécharger les données filtrées",
        data=filtered_data.to_csv(index=False),
        file_name="ventes_filtrees.csv",
        mime="text/csv"
    )
    # KPIs dynamiques avec icônes et colonnes
    total_sales = filtered_data["Sales"].sum()
    avg_sales = filtered_data["Sales"].mean()
    best_product = filtered_data.groupby("Product")["Sales"].sum().idxmax()
    num_products = filtered_data["Product"].nunique()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💰 Total ventes", total_sales)
    col2.metric("📊 Moyenne ventes", round(avg_sales,2))
    col3.metric("🏆 Produit le plus vendu", best_product)
    col4.metric("🛒 Nombre produits", num_products)

    # Graphiques stylés
    monthly_sales = data.groupby("Month")["Sales"].sum().reset_index()
    fig = px.line(monthly_sales, x="Month", y="Sales", title="📈 Évolution des ventes par mois",
                  markers=True, line_shape="spline", template="plotly_dark", color_discrete_sequence=["#1F77B4"])

    top_products = data.groupby("Product")["Sales"].sum().reset_index()
    fig_top = px.bar(top_products, x="Product", y="Sales", title="🏅 Top Produits",
                     color="Sales", color_continuous_scale=px.colors.sequential.Blues)

    heatmap_data = data.pivot_table(values="Sales", index="Product", columns="Month", aggfunc="sum")
    fig_heatmap = px.imshow(heatmap_data, text_auto=True, title="🔥 Carte thermique des ventes",
                            color_continuous_scale="Agsunset")

    col1_graph, col2_graph = st.columns(2)
    with col1_graph:
        st.plotly_chart(fig)
    with col2_graph:
        st.plotly_chart(fig_top)
    st.plotly_chart(fig_heatmap)

    # Histogramme cumulé
    fig_hist = px.histogram(data, x="Product", y="Sales", color="Month", barmode="group",
                            title="📊 Ventes par produit et par mois", template="plotly_dark")
    st.plotly_chart(fig_hist)

    # Diagramme circulaire
    top_prod_sum = data.groupby("Product")["Sales"].sum().reset_index()
    fig_pie = px.pie(top_prod_sum, names="Product", values="Sales", title="🥧 Répartition des ventes par produit",
                      template="plotly_dark")
    st.plotly_chart(fig_pie)
    

elif selected_tab == "Prédictions":
    st.subheader("Prévision des ventes")
    X = np.arange(len(monthly_sales)).reshape(-1,1)
    y = monthly_sales["Sales"].values
    model = LinearRegression()
    model.fit(X, y)
    future_X = np.arange(len(monthly_sales)+1).reshape(-1,1)
    future_pred = model.predict(future_X)
    
    fig_pred = px.line(x=list(range(1,len(future_pred)+1)), y=future_pred, title="Prévision des ventes futures")
    st.plotly_chart(fig_pred)
    st.write("Prévision du mois suivant :", int(future_pred[-1]))

elif selected_tab == "Insights IA":
    st.subheader("Analyse automatique et assistant IA")
    
    best_month = data.groupby("Month")["Sales"].sum().idxmax()
    worst_month = data.groupby("Month")["Sales"].sum().idxmin()
    best_product_overall = data.groupby("Product")["Sales"].sum().idxmax()
    
    st.write("Le meilleur mois de vente est :", best_month)
    st.write("Le mois avec le moins de ventes est :", worst_month)
    st.write("Le produit le plus performant est :", best_product_overall)
    
    st.subheader("Assistant IA avancé")
question = st.text_input("Posez une question sur vos ventes")

def answer_question(question, data):
    question_lower = question.lower()
    
    # Top produit
    if "meilleur produit" in question_lower or "produit top" in question_lower:
        best_product = data.groupby("Product")["Sales"].sum().idxmax()
        value = data.groupby("Product")["Sales"].sum().max()
        return f"Le produit le plus vendu est {best_product} avec {value} ventes."
    
    # Mois meilleur
    elif "meilleur mois" in question_lower or "mois top" in question_lower:
        best_month = data.groupby("Month")["Sales"].sum().idxmax()
        value = data.groupby("Month")["Sales"].sum().max()
        return f"Le meilleur mois est {best_month} avec {value} ventes."
    
    # Mois moins vendu
    elif "mois faible" in question_lower or "moins vendu" in question_lower:
        worst_month = data.groupby("Month")["Sales"].sum().idxmin()
        value = data.groupby("Month")["Sales"].sum().min()
        return f"Le mois avec le moins de ventes est {worst_month} avec {value} ventes."
    
    # Total ventes
    elif "total ventes" in question_lower or "total" in question_lower:
        total = data["Sales"].sum()
        return f"Le total des ventes est {total}."
    
    # Moyenne ventes
    elif "moyenne" in question_lower:
        avg = round(data["Sales"].mean(),2)
        return f"La moyenne des ventes est {avg}."
    
    # Produit spécifique
    elif "produit" in question_lower:
        for product in data["Product"].unique():
            if product.lower() in question_lower:
                total = data[data["Product"]==product]["Sales"].sum()
                return f"Le produit {product} a totalisé {total} ventes."
    
    # Mois spécifique
    elif "mois" in question_lower:
        for month in data["Month"].unique():
            if month.lower() in question_lower:
                total = data[data["Month"]==month]["Sales"].sum()
                return f"Le mois {month} a totalisé {total} ventes."
    
    else:
        return "Désolé, je ne comprends pas la question. Essayez 'meilleur produit', 'meilleur mois', 'total ventes', 'produit X' ou 'mois Y'."

# Affichage de la réponse
if question:
    st.write(answer_question(question, data))
# Ventes par mois
monthly_sales = data.groupby("Month")["Sales"].sum()
fig, ax = plt.subplots()
monthly_sales.plot(kind="line", marker="o", ax=ax)
ax.set_title("Ventes par mois")
ax.set_ylabel("Ventes")
st.pyplot(fig)

st.subheader("Top Produits")

top_products = data.groupby("Product")["Sales"].sum().reset_index()

fig_top = px.bar(
    top_products,
    x="Product",
    y="Sales",
    title="Produits les plus vendus",
    color="Sales"
)

st.plotly_chart(fig_top)

st.subheader("Carte thermique des ventes")

heatmap_data = data.pivot_table(
    values="Sales",
    index="Product",
    columns="Month",
    aggfunc="sum"
)

fig_heatmap = px.imshow(
    heatmap_data,
    text_auto=True,
    title="Heatmap des ventes"
)

st.plotly_chart(fig_heatmap)



