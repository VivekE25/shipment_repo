import os
os.environ["PILLOW_AVIF_SUPPORT"] = "0"
import streamlit as st
import pandas as pd
from calculator import calculate_costs
from gsheet_integration import read_sheet, write_results

st.set_page_config(page_title="UPL Cost Calculator", layout="centered")

st.title("📦 UPL Shipment Cost Calculator")
st.markdown("---")

# ---------------------------------------------------------------
# Sidebar – Google Sheet configuration
# ---------------------------------------------------------------
st.sidebar.header("Google Sheet Settings")
sheet_id = st.sidebar.text_input("Sheet ID (long string in URL)", "")
worksheet_name = st.sidebar.text_input("Data worksheet name", "Shipment Data")

run_local = st.sidebar.checkbox("Run locally with CSV files (ignore Sheet ID)", value=False)

if run_local:
    st.sidebar.info("When checked, the app will ignore Google Sheet inputs and use the sample CSV files in the *data/* folder.")
    shipment_path = st.sidebar.selectbox("Shipment CSV", ["data/shipment_data.csv"])
    rate_path = st.sidebar.selectbox("Rate‑card CSV", ["data/rate_card.csv"])

# ---------------------------------------------------------------
# Main button
# ---------------------------------------------------------------
if st.button("🚀 Run Calculation"):
    try:
        if run_local:
            shipments = pd.read_csv(shipment_path)
            rates = pd.read_csv(rate_path)
        else:
            if not sheet_id:
                st.error("🛑 Please provide a Google Sheet ID or enable *Run locally*.")
                st.stop()
            shipments = read_sheet(sheet_id, worksheet_name)
            rates = read_sheet(sheet_id, "Rate Card")  # expect a "Rate Card" tab
        # Perform calculations
        results, warnings = calculate_costs(shipments, rates)
        if warnings:
            st.warning("⚠️ Some rows were skipped:")
            for w in warnings:
                st.write("- " + w)
        st.success("✅ Calculation completed!")
        st.dataframe(results)

        # Write back to Google Sheet if not in local mode
        if not run_local:
            write_results(sheet_id, results, worksheet_name="Results")
            st.info("🔄 Results written to a new worksheet **Results** in the Google Sheet.")
    except Exception as e:
        st.exception(e)
        st.error("❗ An error occurred. Check the sidebar for configuration details.")
