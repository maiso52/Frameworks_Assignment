# app/app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt


@st.cache_data
def load_data(nrows=None):
    df = pd.read_csv("data/metadata.csv", usecols=['cord_uid', 'title', 'abstract',
                     'publish_time', 'journal', 'source_x'], low_memory=False, nrows=nrows)
    df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
    df = df.dropna(subset=['title', 'publish_time']).reset_index(drop=True)
    df['year'] = df['publish_time'].dt.year
    return df


st.set_page_config(page_title="CORD-19 Explorer", layout="wide")
st.title("CORD-19 Data Explorer")
st.write("Simple exploration of CORD-19 metadata — publications, top journals, title words.")

# load (use a subset if you prefer)
df = load_data(nrows=30000)

# sidebar filters
min_year = int(df['year'].min())
max_year = int(df['year'].max())
year_range = st.sidebar.slider(
    "Year range", min_year, max_year, (2019, max_year))
journal_option = st.sidebar.selectbox("Top journals", options=[
                                      "All"] + list(df['journal'].fillna("NoJournal").value_counts().head(30).index))

# filter
filtered = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]
if journal_option != "All":
    filtered = filtered[filtered['journal'] == journal_option]

st.header("Summary")
st.markdown(f"- Papers in selection: **{len(filtered):,}**")
col1, col2 = st.columns(2)

with col1:
    st.subheader("Publications by year")
    year_counts = filtered['year'].value_counts().sort_index()
    fig, ax = plt.subplots()
    year_counts.plot(kind='bar', ax=ax)
    ax.set_xlabel("Year")
    ax.set_ylabel("Count")
    st.pyplot(fig)

with col2:
    st.subheader("Top journals (selection)")
    top_j = filtered['journal'].fillna("NoJournal").value_counts().head(10)
    fig2, ax2 = plt.subplots()
    top_j.plot(kind='barh', ax=ax2)
    ax2.invert_yaxis()
    st.pyplot(fig2)

st.header("Sample of data")
st.dataframe(filtered[['cord_uid', 'title', 'journal',
             'publish_time', 'source_x']].head(50))
