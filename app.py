import pandas as pd
import streamlit as st
from io import BytesIO

st.set_page_config(page_title="EB Live Tenders Dashboard", layout="wide")
st.title("📊 EB Live Tenders Dashboard")

# ----------------- Load Excel ----------------- #
df = pd.read_excel("Tender_Details.xlsx")
df.columns = df.columns.str.strip()
df["Ref.No."] = df["Ref.No."].astype(str)  # Fix ArrowTypeError for mixed types
df["Tender ID"] = df["Tender ID"].astype(str) 
# ----------------- Sidebar Filters ----------------- #
st.sidebar.header("🔍 Filter Options")

# Live Status Filter
all_live = df["Live Status"].dropna().unique().tolist()
select_all_live = st.sidebar.checkbox("Select all Live Status", value=True)
selected_live = st.sidebar.multiselect(
    "Live Status",
    options=all_live,
    default=all_live if select_all_live else []
)

# Circle Filter
all_circle = df["State/UT/Central"].dropna().unique().tolist()
select_all_circle = st.sidebar.checkbox("Select all State/UT/Central", value=True)
selected_circle = st.sidebar.multiselect(
    "State/UT/Central",
    options=all_circle,
    default=all_circle if select_all_circle else []
)

# Ministry Filter
all_ministry = df["Ministry"].dropna().unique().tolist()
select_all_ministry = st.sidebar.checkbox("Select all Ministry", value=True)
selected_ministry = st.sidebar.multiselect(
    "Ministry",
    options=all_ministry,
    default=all_ministry if select_all_ministry else []
)

# ----------------- Filter Data ----------------- #
filtered_df = df[
    df["Live Status"].isin(selected_live) &
    df["State/UT/Central"].isin(selected_circle) &
    df["Ministry"].isin(selected_ministry)
]

st.subheader("📄 Live Tenders")
st.write(f"Showing {len(filtered_df)} records")

# ----------------- Color Styling ----------------- #
def highlight_days_left(val):
    try:
        num_days = int(str(val).split()[0])
        if num_days <= 2:
            color = 'red'
        elif 3 <= num_days <= 7:
            color = 'orange'
        else:
            color = 'green'
    except:
        color = 'white'
    return f'background-color: {color}; color: white'

styled_df = filtered_df.style.applymap(highlight_days_left, subset=["Days Left"])
st.dataframe(styled_df, use_container_width=True)

# ----------------- Legend ----------------- #
col1, col2, col3, col4, col5 = st.columns([6, 0.5, 0.5, 0.5, 2])
with col3:
    st.markdown("🟥 **0–2 Days Left**")
with col4:
    st.markdown("🟧 **3–7 Days Left**")
with col5:
    st.markdown("🟩 **>7 Days Left**")

# ----------------- Download Option ----------------- #
def convert_df_to_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='FilteredData')
    return output.getvalue()

excel_data = convert_df_to_excel(filtered_df)

st.sidebar.download_button(
    label="📥 Download Filtered Data as Excel",
    data=excel_data,
    file_name="filtered_tenders.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
