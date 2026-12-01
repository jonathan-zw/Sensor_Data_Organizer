import streamlit as st
import pandas as pd
from modules.organize import organize_data
from io import BytesIO

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Sensor Data Organizer",
    page_icon="📊",
    layout="wide"
)
st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #f4f6fa;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #172554;
}

[data-testid="stSidebar"] * {
    color: white;
}

/* Main headings */
h1 {
    color: #172554;
    font-weight: 800;
}

h2, h3 {
    color: #1e3a8a;
    font-weight: 650;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 2px 5px rgba(0,0,0,0.04);
}

/* Buttons */
.stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
}

/* Download buttons */
.stDownloadButton > button {
    background-color: #15803d;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
}

/* Data tables */
[data-testid="stDataFrame"] {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}

/* Section separators */
hr {
    border-color: #dbe3ef;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------
# SESSION STORAGE
# --------------------------------

if "raw_data" not in st.session_state:
    st.session_state.raw_data = None

if "filename" not in st.session_state:
    st.session_state.filename = None


# --------------------------------
# SIDEBAR NAVIGATION
# --------------------------------

st.sidebar.title("📊 SENSOR DATA ORGANIZER")

pages = [
    "🏠 Home",
    "⚙️ Organise Data",
    "📊 Data Analysis",
    "📈 Graphs & Export"
]

if "current_page" not in st.session_state:
    st.session_state.current_page = pages[0]

page = st.sidebar.radio(
    "Navigation",
    pages,
    index=pages.index(st.session_state.current_page)
)

st.session_state.current_page = page

# --------------------------------
# HOME PAGE
# --------------------------------

if page == "🏠 Home":

    st.title("📊 Sensor Data Organizer")
    st.caption("Your central workspace for managing and understanding sensor data.")

    st.divider()

    # Upload section
    st.subheader("📂 Upload Sensor Data")
    st.write("Upload one or multiple CSV files to get started.")

    uploaded_files = st.file_uploader(
        "Choose CSV files",
        type=["csv"],
        accept_multiple_files=True,
        key="home_file_uploader"
    )

    if uploaded_files:

        dataframes = []

        for uploaded_file in uploaded_files:
            df = pd.read_csv(
                uploaded_file,
                dtype=str,
                keep_default_na=False
            )
            dataframes.append(df)

        combined_data = pd.concat(dataframes, ignore_index=True)

        st.session_state.raw_data = combined_data.copy()

        st.session_state.filename = ", ".join(
            file.name for file in uploaded_files
        )

        st.success("All CSV files combined successfully!")

    st.divider()

    # Dashboard
    if st.session_state.raw_data is not None:

        df = st.session_state.raw_data

        st.subheader("Dashboard Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Records", f"{len(df):,}")
        col2.metric("Total Columns", len(df.columns))
        col3.metric("File Status", "Uploaded", delta="Ready")

        st.divider()

        st.subheader("Current Dataset")

        st.success(f"📁 Loaded file: {st.session_state.filename}")

        info1, info2 = st.columns(2)

        with info1:
            st.write("**Dataset size**")
            st.write(f"{len(df):,} records")

        with info2:
            st.write("**Available columns**")
            st.write(f"{len(df.columns)} columns")

        st.subheader("Data Preview")
        st.dataframe(df.head(5), use_container_width=True)

    else:

        st.subheader("Welcome!")

        st.info("No dataset has been uploaded yet. Upload a CSV file to get started.")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Records", "0")
        col2.metric("Total Columns", "0")
        col3.metric("File Status", "Waiting")

        st.divider()

        st.markdown("### Getting Started")
        st.write("1. Upload your sensor CSV file above.")
        st.write("2. Go to **Organise Data** to prepare your dataset.")
        st.write("3. Explore your data using the analysis and graphs pages.")

# --------------------------------
# UPLOAD DATA PAGE
# --------------------------------

# --------------------------------
# ORGANISE DATA PAGE
# --------------------------------

elif page == "⚙️ Organise Data":

    st.title("⚙️ Organise Data")

    if st.session_state.raw_data is None:

        st.warning("Please upload a CSV file first.")

    else:

        st.success(
            f"Loaded file: {st.session_state.filename}"
        )

        st.write(
            "Your original data will remain unchanged."
        )

        col1, col2 = st.columns(2)

        with col1:
            organise_clicked = st.button(
                "⚙️ Organise Data",
                type="primary"
            )

        if organise_clicked:

            with st.spinner("Organising your data. Please wait..."):

                try:

                    organized, unclassified, conflicts = organize_data(
                        st.session_state.raw_data
                    )

                    st.session_state.organized_data = organized
                    st.session_state.unclassified_data = unclassified
                    st.session_state.conflicts_data = conflicts

                    st.success("Organisation completed successfully!")

                except Exception as e:

                    st.error(f"Something went wrong: {e}")

        # Download button

        with col2:
            if (
                "organized_data" in st.session_state
                and st.session_state.organized_data is not None
            ):
                st.download_button(
                    "⬇️ Download Organised CSV",
                    data=st.session_state.organized_data.to_csv(index=False).encode("utf-8"),
                    file_name="organised_sensor_data.csv",
                    mime="text/csv"
                )

        # Display results after organisation

        if (
            "organized_data" in st.session_state
            and st.session_state.organized_data is not None
        ):

            organized = st.session_state.organized_data
            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Organised Records",
                f"{len(organized):,}"
            )

            col2.metric(
                "Unclassified Records",
                f"{len(st.session_state.unclassified_data):,}"
            )

            col3.metric(
                "Conflicts",
                f"{len(st.session_state.conflicts_data):,}"
            )

            st.subheader("Organised Data Preview")

            st.dataframe(
                organized.head(100),
                use_container_width=True
            )

    



# --------------------------------
# DATA ANALYSIS PAGE
# --------------------------------

elif page == "📊 Data Analysis":

        st.title("📊 Data Analysis")

        if "organized_data" not in st.session_state:
            st.warning("Please organise your data first.")

        else:
            data = st.session_state.organized_data

            st.subheader("Dataset Overview")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Records", f"{len(data):,}")

            col2.metric(
                "Unique Devices",
                data["Device ID"].nunique()
            )

            col3.metric(
                "Offices",
                data["Office"].nunique()
            )

            measurement_columns = [
                column for column in data.columns
                if column not in [
                    "Date", "Time", "Office", "Position",
                    "Device", "Device ID", "Unclassified"
                ]
            ]  

            col4.metric(
                "Measurement Types",
                len(measurement_columns)
            )
            st.subheader("Device Overview")

            device_counts = data["Device"].value_counts().reset_index()
            device_counts.columns = ["Device", "Number of Records"]

            st.dataframe(device_counts, use_container_width=True)

            st.subheader("Measurement Overview")

            measurement_counts = {}

            for column in measurement_columns:
                count = data[column].notna().sum()
                if count > 0:
                    measurement_counts[column] = count

            measurement_table = pd.DataFrame(
                list(measurement_counts.items()),
                columns=["Measurement", "Number of Records"]
            )

            st.dataframe(measurement_table, use_container_width=True)
            st.subheader("Data Quality Overview")

            unclassified_count = len(st.session_state.unclassified_data)
            conflicts_count = len(st.session_state.conflicts_data)

            col1, col2 = st.columns(2)

            col1.metric("Unclassified Records", unclassified_count)
            col2.metric("Conflicting Records", conflicts_count)
            st.subheader("Unclassified Records")

            if not st.session_state.unclassified_data.empty:
                st.dataframe(
                    st.session_state.unclassified_data,
                    use_container_width=True
                )
            else:
                st.success("No unclassified records found!")

            st.subheader("Conflicting Records")

            if not st.session_state.conflicts_data.empty:
                st.dataframe(
                st.session_state.conflicts_data,
                use_container_width=True
                )
            else:
               st.success("No conflicting records found!")
            st.subheader("Data Preview")

            st.dataframe(data.head(100), use_container_width=True)

# --------------------------------
# GRAPHS AND EXPORT PAGE
# --------------------------------

elif page == "📈 Graphs & Export":

        st.title("📈 Graphs & Export")

        if "organized_data" not in st.session_state:
            st.warning("Please organise your data first.")

        else:
            data = st.session_state.organized_data
            data["Timestamp"] = pd.to_datetime(
                data["Date"].astype(str) + " " + data["Time"].astype(str),
                errors="coerce",
                utc=True
            )
            st.subheader("Filter Your Data")

            # Office filter
            office_options = ["All"] + sorted(
                data["Office"].dropna().astype(str).unique().tolist()
            )

            selected_office = st.selectbox(
                "Select Office",
                office_options
            )

            if selected_office != "All":
                data = data[
                    data["Office"].astype(str) == selected_office
                ]

        # Device filter
            device_options = ["All"] + sorted(
                data["Device"].dropna().astype(str).unique().tolist()
            )

            selected_device = st.selectbox(
                "Select Device",
                device_options
            )

            if selected_device != "All":
                data = data[
                    data["Device"].astype(str) == selected_device
                ] 

            st.write(f"Records displayed: {len(data):,}")
            st.subheader("Filter by Date")

            data["Timestamp"] = pd.to_datetime(
                data["Timestamp"],
                errors="coerce",
                utc=True
            )

            valid_dates = data["Timestamp"].dropna()

            if not valid_dates.empty:

                start_date = st.date_input(
                    "Start Date",
                    value=valid_dates.min().date()
                )

                end_date = st.date_input(
                    "End Date",
                    value=valid_dates.max().date()
                )

                data = data[
                    (data["Timestamp"].dt.date >= start_date)
                    & (data["Timestamp"].dt.date <= end_date)
                ]

                st.write(f"Records after date filtering: {len(data):,}")

            else:
                st.warning("No valid timestamps available.")
                st.divider()

                st.subheader("Export Filtered Data")

                st.write(
                    f"You are exporting {len(data):,} records "
                    "based on your selected filters."
                )

                csv_data = data.to_csv(index=False).encode("utf-8")

                st.download_button(
                    label="Download Filtered Data (CSV)",
                    data=csv_data,
                    file_name="filtered_sensor_data.csv",
                    mime="text/csv"
                )
                st.divider()

                st.subheader("Export Complete Dataset to Excel")

                if st.button("Prepare Excel Workbook"):

                    excel_buffer = BytesIO()
    
                    with pd.ExcelWriter(
                        excel_buffer,
                        engine="openpyxl"
                    ) as writer:

                        st.session_state.raw_data.to_excel(
                            writer,
                            sheet_name="Original Data",
                            index=False
                        )

                        st.session_state.organized_data.to_excel(
                            writer,
                            sheet_name="Organised Data",
                            index=False
                        )

                        st.session_state.unclassified_data.to_excel(
                            writer,
                            sheet_name="Unclassified",
                            index=False
                        )

                        st.session_state.conflicts_data.to_excel(
                            writer,
                            sheet_name="Conflicts",
                            index=False
                        )

                    st.session_state.excel_file = excel_buffer.getvalue()

                if "excel_file" in st.session_state:

                    st.download_button(
                    label="Download Complete Excel Workbook",
                    data=st.session_state.excel_file,
                    file_name="sensor_data_analysis.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            st.subheader("Records by Device")

            device_counts = (
                data["Device"]
                .value_counts()
                .reset_index()
            )

            device_counts.columns = ["Device", "Records"]

            st.subheader("Number of Records per Device")

            st.bar_chart(
                device_counts,
                x="Device",
                y="Records"
            )

            
            
            st.subheader("Records Over Time")

            time_data = data.copy()

            time_data["Timestamp"] = pd.to_datetime(
                time_data["Timestamp"],
                errors="coerce",
                utc=True
            )

            time_data = time_data.dropna(subset=["Timestamp"])

            time_counts = (
                time_data.set_index("Timestamp")
                .resample("D")
                .size()
                .reset_index(name="Records")
            )

            st.line_chart(
                time_counts,
                x="Timestamp",
                y="Records",
            )

           
            st.subheader("Individual Measurement Analysis")

            excluded_columns = [
                "entity_id", "state", "last_changed",
                "Office", "Position", "Device", "Device ID",
                "Measurement", "Domain", "Timestamp"
            ]

            measurement_columns = [
                col for col in data.columns
                if col not in excluded_columns
            ]

            selected_measurement = st.selectbox(
                "Choose a measurement",
                measurement_columns
            )

            chart_data = data[
                ["Timestamp", "Device", selected_measurement]
            ].copy()

            chart_data[selected_measurement] = pd.to_numeric(
                chart_data[selected_measurement],
                errors="coerce"
            )

            chart_data = chart_data.dropna(
                subset=["Timestamp", selected_measurement]
            )

            chart_data = chart_data.sort_values("Timestamp")

            if not chart_data.empty:

                st.line_chart(
                    chart_data,
                    x="Timestamp",
                    y=selected_measurement,
                    color="Device",
                    
                )

                

            else:
                st.warning("No numeric data available for this measurement.")

# Bottom page navigation
st.divider()

current_index = pages.index(st.session_state.current_page)

left_space, previous_col, next_col = st.columns([7, 2, 2])

with previous_col:
    if st.button(
        "← Previous",
        disabled=current_index == 0,
        use_container_width=True
    ):
        st.session_state.current_page = pages[current_index - 1]
        st.rerun()

with next_col:
    if st.button(
        "Next →",
        disabled=current_index == len(pages) - 1,
        use_container_width=True
    ):
        st.session_state.current_page = pages[current_index + 1]
        st.rerun()
