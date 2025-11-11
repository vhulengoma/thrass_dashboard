import streamlit as st
import pandas as pd
import plotly.express as px

# --- Page setup ---
st.set_page_config(page_title="Zimbabwe THRASS Implementation Dashboard", layout="wide")

st.title("Zimbabwe THRASS Implementation Dashboard")
st.markdown("This dashboard summarizes school-level data on THRASS implementation.")

# --- Load data ---
@st.cache_data
def load_data():
    df = pd.read_excel("Kobo data_10_11_25.xlsx", sheet_name="Sheet1")
    return df

df = load_data()

# --- Sidebar filters ---
st.sidebar.header("Filter Data")
province = st.sidebar.multiselect("Select Province(s):", sorted(df["Province"].dropna().unique()))
district = st.sidebar.multiselect("Select District(s):", sorted(df["District"].dropna().unique()))

filtered_df = df.copy()
if province:
    filtered_df = filtered_df[filtered_df["Province"].isin(province)]
if district:
    filtered_df = filtered_df[filtered_df["District"].isin(district)]

st.sidebar.markdown(f"**Total Schools:** {len(filtered_df)}")

# --- Summary Metrics ---
# col1, col2, col3 = st.columns(3)
# col1.metric("Average Infant Teachers Trained", f"{filtered_df['Enter number of infant teachers trained in THRASS in your school'].mean():.1f}")
# col2.metric("Average Male Teachers", f"{filtered_df['Enter number of male infant teachers trained in THRASS in your school'].mean():.1f}")
# col3.metric("Average Female Teachers", f"{filtered_df['Enter number of female infant teachers trained in THRASS in your school'].mean():.1f}")

# --- Summary Metrics ---
st.subheader("Summary Metrics")

col1, col2, col3 = st.columns(3)

# Calculate totals
total_infant = filtered_df['Enter number of infant teachers trained in THRASS in your school'].sum()
total_male = filtered_df['Enter number of male infant teachers trained in THRASS in your school'].sum()
total_female = filtered_df['Enter number of female infant teachers trained in THRASS in your school'].sum()

# Display metrics
col1.metric("Total Infant Teachers Trained", f"{int(total_infant):,}")
col2.metric("Total Male Teachers Trained", f"{int(total_male):,}")
col3.metric("Total Female Teachers Trained", f"{int(total_female):,}")

# --- Summary Metrics ---
# st.subheader("📊 Summary Metrics")

# col1, col2, col3 = st.columns(3)

# Calculate totals
# total_infant = filtered_df['Enter number of infant teachers trained in THRASS in your school'].sum()
# total_male = filtered_df['Enter number of male infant teachers trained in THRASS in your school'].sum()
# total_female = filtered_df['Enter number of female infant teachers trained in THRASS in your school'].sum()

# Avoid division by zero
# if total_infant > 0:
#     male_pct = (total_male / total_infant) * 100
#     female_pct = (total_female / total_infant) * 100
# else:
#     male_pct = female_pct = 0

# Display metrics (with totals + percentages)
# col1.metric("Total Infant Teachers Trained", f"{int(total_infant):,}")
# col2.metric("Male Teachers", f"{int(total_male):,} ({male_pct:.1f}%)")
# col3.metric("Female Teachers", f"{int(total_female):,} ({female_pct:.1f}%)")


# --- Grant Status ---
st.subheader("Grant Status Distribution")
grant_counts = filtered_df["Grant Status"].value_counts().reset_index()
grant_counts.columns = ["Grant Status", "Count"]
fig_grant = px.bar(grant_counts, x="Grant Status", y="Count", color="Grant Status",
                   title="Distribution of Grant Status among Schools")
st.plotly_chart(fig_grant, use_container_width=True)

# --- Schools by Province ---
st.subheader("Schools by Province")
province_counts = filtered_df["Province"].value_counts().reset_index()
province_counts.columns = ["Province", "Number of Schools"]
fig_province = px.bar(province_counts, x="Province", y="Number of Schools", color="Province",
                      title="Number of Schools per Province")
st.plotly_chart(fig_province, use_container_width=True)

# --- THRASS Training Activities Participation ---
st.subheader("THRASS Training Activities Participation")

# Prefix for the question (adjust if your Excel has extra spaces)
activity_prefix = "1. What THRASS training activities have infant teachers in your school participated in, following the training of trainers session?"
activity_cols = [col for col in filtered_df.columns if col.startswith(activity_prefix)]

if activity_cols:
    # Remove the first column if it contains non-numeric values (e.g. the base question column)
    numeric_activity_cols = activity_cols[1:] if len(activity_cols) > 1 else []

    if numeric_activity_cols:
        # Convert safely to numeric (Yes/No, text -> 1/0)
        activity_df = filtered_df[numeric_activity_cols].apply(
            lambda x: pd.to_numeric(x, errors='coerce')
        ).fillna(0)

        # Sum up how many schools participated in each activity
        activity_data = activity_df.sum().reset_index()
        activity_data.columns = ["Activity", "Number of Schools"]

        # Clean labels (everything after the '/')
        activity_data["Activity"] = activity_data["Activity"].str.split("/").str[-1].str.strip()

        # Create vertical column chart
        fig_activities = px.bar(
            activity_data,
            x="Activity",
            y="Number of Schools",
            color="Activity",
            text="Number of Schools",
            title="THRASS Training Activities Participated In"
        )
        fig_activities.update_traces(textposition="outside")
        fig_activities.update_layout(
            xaxis_title="Activity Type",
            yaxis_title="Number of Schools",
            showlegend=False
        )
        st.plotly_chart(fig_activities, use_container_width=True)

    else:
        st.warning("No numeric activity columns found after excluding the main question column.")
else:
    st.info("No columns found for the THRASS training activities question. Please check your Excel column names.")


# --- THRASS Usage Frequency ---
freq_col = [col for col in df.columns if "frequent" in col.lower()]
if freq_col:
    st.subheader("Frequency of THRASS Strategy Use")
    freq_data = filtered_df[freq_col[0]].value_counts().reset_index()
    freq_data.columns = ["Frequency", "Count"]
    fig_freq = px.pie(freq_data, names="Frequency", values="Count", title="Frequency of THRASS Usage")
    st.plotly_chart(fig_freq, use_container_width=True)


# --- Commonly Used THRASS Strategies ---
st.subheader("Commonly Used THRASS Strategies")

strategies_prefix = "3. Which specific THRASS strategies are most commonly used by infant teachers in your school?"
strategies_cols = [col for col in filtered_df.columns if col.startswith(strategies_prefix)]

if strategies_cols:
    # Exclude the first column (main question text)
    numeric_strategy_cols = strategies_cols[1:] if len(strategies_cols) > 1 else []

    if numeric_strategy_cols:
        # Convert to numeric (handle text like 'Yes' or blanks)
        strategies_df = filtered_df[numeric_strategy_cols].apply(
            lambda x: pd.to_numeric(x, errors='coerce')
        ).fillna(0)

        # Sum across schools for each strategy
        strategy_data = strategies_df.sum().reset_index()
        strategy_data.columns = ["Strategy", "Number of Schools"]

        # Extract clean strategy labels
        strategy_data["Strategy"] = strategy_data["Strategy"].str.split("/").str[-1].str.strip()

        # Create a vertical column chart
        fig_strategies = px.bar(
            strategy_data,
            x="Strategy",
            y="Number of Schools",
            color="Strategy",
            text="Number of Schools",
            title="Most Commonly Used THRASS Strategies"
        )
        fig_strategies.update_traces(textposition="outside")
        fig_strategies.update_layout(
            xaxis_title="Strategy",
            yaxis_title="Number of Schools",
            showlegend=False
        )
        st.plotly_chart(fig_strategies, use_container_width=True)

    else:
        st.warning("No numeric columns found after excluding the main question column for THRASS strategies.")
else:
    st.info("No columns found for Question 3 (THRASS strategies). Please check your Excel column names.")


# --- Teacher Confidence Levels ---
st.subheader("Teacher Confidence in Implementing THRASS")

# Column name in your Excel for Question 4
confidence_col = "4. How confident are infant teachers in their ability to implement THRASS effectively in your school?"

if confidence_col in filtered_df.columns:
    # Count how many teachers selected each confidence level
    confidence_counts = filtered_df[confidence_col].value_counts().reindex([
        "Not confident at all", 
        "Slightly confident", 
        "Moderately confident", 
        "Very confident", 
        "Extremely confident"
    ], fill_value=0).reset_index()
    confidence_counts.columns = ["Confidence Level", "Number of Schools"]

    # Create a horizontal bar chart
    fig_confidence = px.bar(
        confidence_counts,
        x="Number of Schools",
        y="Confidence Level",
        color="Confidence Level",
        text="Number of Schools",
        orientation="h",
        title="Infant Teacher Confidence in Implementing THRASS"
    )
    fig_confidence.update_traces(textposition="outside")
    fig_confidence.update_layout(
        yaxis={'categoryorder':'array', 'categoryarray':[
            "Not confident at all", 
            "Slightly confident", 
            "Moderately confident", 
            "Very confident", 
            "Extremely confident"]},
        xaxis_title="Number of Schools",
        yaxis_title="Confidence Level",
        showlegend=False
    )
    st.plotly_chart(fig_confidence, use_container_width=True)

else:
    st.info("Question 4 column not found in the dataset. Please check your Excel column name.")


# --- Resources Available for THRASS ---
st.subheader("Resources Available to Support THRASS")

resources_prefix = "5. What resources (e.g., materials, THRASS focal person) are available to infant teachers to support their use of THRASS in your school?"
resources_cols = [col for col in filtered_df.columns if col.startswith(resources_prefix)]

if resources_cols:
    # Exclude the first column (main question text)
    numeric_resource_cols = resources_cols[1:] if len(resources_cols) > 1 else []

    if numeric_resource_cols:
        # Convert to numeric safely
        resources_df = filtered_df[numeric_resource_cols].apply(
            lambda x: pd.to_numeric(x, errors='coerce')
        ).fillna(0)

        # Sum across schools
        resource_data = resources_df.sum().reset_index()
        resource_data.columns = ["Resource", "Number of Schools"]

        # Extract clean resource labels
        resource_data["Resource"] = resource_data["Resource"].str.split("/").str[-1].str.strip()

        # Create vertical column chart
        fig_resources = px.bar(
            resource_data,
            x="Resource",
            y="Number of Schools",
            color="Resource",
            text="Number of Schools",
            title="Resources Available to Support THRASS"
        )
        fig_resources.update_traces(textposition="outside")
        fig_resources.update_layout(
            xaxis_title="Resource Type",
            yaxis_title="Number of Schools",
            showlegend=False
        )
        st.plotly_chart(fig_resources, use_container_width=True)

    else:
        st.warning("No numeric resource columns found after excluding the main question column.")
else:
    st.info("No columns found for Question 5 (THRASS resources). Please check your Excel column names.")


# --- Question 9: How is student progress in THRASS-related skills assessed? ---
st.subheader("Student Progress Assessment Methods)")

# Find all columns belonging to Question 9
q9_prefix = "9. How is student progress in THRASS-related skills assessed in your school?"
q9_cols = [col for col in df.columns if q9_prefix in col and "/" in col]

# Skip if none found
if q9_cols:
    # Drop the first column if it is non-numeric (e.g., school name or ID)
    q9_numeric_cols = [c for c in q9_cols if pd.api.types.is_numeric_dtype(filtered_df[c])]
    
    # Sum across all responses (each column is a response)
    q9_summary = filtered_df[q9_numeric_cols].sum().reset_index()
    q9_summary.columns = ["Assessment Method", "Count"]

    # Clean up labels
    q9_summary["Assessment Method"] = q9_summary["Assessment Method"].apply(lambda x: x.split("/")[-1].strip())

    # Plot
    fig_q9 = px.bar(
        q9_summary,
        x="Assessment Method",
        y="Count",
        color="Assessment Method",
        title="How Student Progress in THRASS-related Skills is Assessed",
        text="Count"
    )
    fig_q9.update_traces(textposition='outside')
    st.plotly_chart(fig_q9, use_container_width=True)
else:
    st.info("No data found for Question 9 in the dataset.")


# --- Question 10: Observed Changes in Student Literacy Outcomes ---
st.subheader("Observed Changes in Student Literacy Outcomes")

# Identify all columns related to Question 10 (select multiple structure)
q10_cols = [col for col in df.columns if "10. Has the school observed any changes in student literacy outcomes" in col and "/" in col]

if q10_cols:
    # Exclude the first column if it's a non-numeric identifier
    q10_numeric = filtered_df[q10_cols].select_dtypes(include=["number"])

    # Sum up selections across schools
    q10_data = q10_numeric.sum().reset_index()
    q10_data.columns = ["Response", "Count"]

    # Clean up response labels for readability
    q10_data["Response"] = q10_data["Response"].apply(lambda x: x.split("/")[-1].strip())

    # Create bar chart
    fig_q10 = px.bar(
        q10_data,
        x="Response",
        y="Count",
        color="Response",
        text="Count",
        title="Observed Changes in Student Literacy Outcomes Since Implementing THRASS"
    )
    fig_q10.update_traces(textposition="outside")
    fig_q10.update_layout(
        xaxis_title="Observed Changes",
        yaxis_title="Number of Schools",
        showlegend=True
    )

    st.plotly_chart(fig_q10, use_container_width=True)
else:
    st.info("No data found for Question 10 in the dataset.")


# --- Raw Data ---
with st.expander("📄 View Raw Data"):
    st.dataframe(filtered_df)

st.markdown("---")
st.caption("Dashboard created by Tapera | Streamlit + Plotly | 2025")
