
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# =========================================================
# 1. PRESSURE DERIVATIVE CALCULATION
# =========================================================

def calculate_pressure_derivative(time, pressure_change):

    time = np.asarray(time, dtype=float)
    pressure_change = np.asarray(pressure_change, dtype=float)

    valid = (
        np.isfinite(time)
        & np.isfinite(pressure_change)
        & (time > 0)
    )

    time = time[valid]
    pressure_change = pressure_change[valid]

    if len(time) < 3:
        raise ValueError("At least three positive-time points are required.")

    order = np.argsort(time)
    time = time[order]
    pressure_change = pressure_change[order]

    if np.any(np.diff(time) <= 0):
        raise ValueError("Time values must be unique.")

    log_time = np.log(time)
    derivative = np.full(len(time), np.nan)

    for i in range(1, len(time) - 1):

        dx_left = log_time[i] - log_time[i - 1]
        dx_right = log_time[i + 1] - log_time[i]

        slope_left = (
            pressure_change[i] - pressure_change[i - 1]
        ) / dx_left

        slope_right = (
            pressure_change[i + 1] - pressure_change[i]
        ) / dx_right

        derivative[i] = (
            slope_left * dx_right
            + slope_right * dx_left
        ) / (dx_left + dx_right)

    return time, pressure_change, derivative


# =========================================================
# 2. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Pressure Transient Analysis",
    page_icon="🛢️",
    layout="wide"
)

st.title("Pressure Transient Analysis")
st.caption("Petroleum Engineering | Drawdown & Buildup Analysis")

st.divider()


# =========================================================
# 3. WELL TEST SELECTION
# =========================================================

st.header("1. Well Test Selection")

test_type = st.radio(
    "Select test type:",
    ["Drawdown Test", "Pressure Buildup Test"],
    horizontal=True
)


# =========================================================
# 4. DATA INPUT
# =========================================================

st.header("2. Well Test Data Input")

if test_type == "Drawdown Test":

    st.info(
        "Upload producing time and flowing bottom-hole pressure."
    )

    time_label = "Producing Time (minutes)"
    pressure_label = "Flowing Bottom-Hole Pressure (psi)"

else:

    st.info(
        "Upload shut-in time and shut-in bottom-hole pressure."
    )

    time_label = "Shut-in Time (minutes)"
    pressure_label = "Shut-in Bottom-Hole Pressure (psi)"

    production_time = st.number_input(
        "Production time before shut-in (minutes)",
        min_value=0.1,
        value=600.0
    )


uploaded_file = st.file_uploader(
    "Upload well-test dataset",
    type=["csv", "xlsx"]
)


# =========================================================
# 5. DATA PROCESSING
# =========================================================

if uploaded_file is not None:

    try:

        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        st.success("Dataset uploaded successfully!")

        st.subheader("Uploaded Data")
        st.dataframe(df, use_container_width=True)

        if len(df.columns) < 2:

            st.error("Dataset must contain at least two columns.")

        else:

            col1, col2 = st.columns(2)

            with col1:

                time_column = st.selectbox(
                    "Select time column",
                    df.columns
                )

            with col2:

                pressure_column = st.selectbox(
                    "Select pressure column",
                    df.columns,
                    index=1
                )

            data = df[[time_column, pressure_column]].copy()

            data[time_column] = pd.to_numeric(
                data[time_column],
                errors="coerce"
            )

            data[pressure_column] = pd.to_numeric(
                data[pressure_column],
                errors="coerce"
            )

            data = data.replace(
                [np.inf, -np.inf],
                np.nan
            ).dropna()

            data = data.sort_values(
                time_column
            ).reset_index(drop=True)

            time = data[time_column].to_numpy(dtype=float)

            pressure = data[pressure_column].to_numpy(dtype=float)

            if len(data) < 3:

                st.error(
                    "At least three valid observations are required."
                )

            elif (time < 0).any():

                st.error(
                    "Time values cannot be negative."
                )

            elif len(np.unique(time)) != len(time):

                st.error(
                    "Duplicate time values found. "
                    "Please check your dataset."
                )

            else:

                # =================================================
                # 6. PRESSURE-TIME PLOT
                # =================================================

                st.divider()
                st.header("3. Pressure-Time Analysis")

                fig, ax = plt.subplots(figsize=(10, 5))

                ax.plot(
                    time,
                    pressure,
                    "o-",
                    linewidth=2
                )

                ax.set_xlabel(time_label)
                ax.set_ylabel(pressure_label)

                ax.set_title(
                    test_type + " - Pressure vs Time"
                )

                ax.grid(True, alpha=0.3)

                st.pyplot(fig)
                plt.close(fig)


                # =================================================
                # 7. PRESSURE CHANGE
                # =================================================

                st.divider()
                st.header("4. Log-Log Pressure Derivative Analysis")

                if test_type == "Drawdown Test":

                    reference_pressure = st.number_input(
                        "Initial reservoir pressure (psi)",
                        min_value=0.1,
                        value=float(np.max(pressure))
                    )

                    pressure_change = (
                        reference_pressure - pressure
                    )

                    derivative_title = "Drawdown"

                else:

                    reference_pressure = float(pressure[0])

                    pressure_change = (
                        pressure - reference_pressure
                    )

                    derivative_title = "Pressure Buildup"

                if (pressure_change < 0).any():

                    st.warning(
                        "Some pressure-change values are negative. "
                        "Check the reference pressure and dataset."
                    )

                else:

                    try:

                        derivative_time, delta_p, dp_derivative = (
                            calculate_pressure_derivative(
                                time,
                                pressure_change
                            )
                        )

                        valid = (
                            (derivative_time > 0)
                            & (delta_p > 0)
                            & (dp_derivative > 0)
                            & np.isfinite(dp_derivative)
                        )

                        if valid.sum() >= 2:

                            fig, ax = plt.subplots(
                                figsize=(10, 6)
                            )

                            ax.loglog(
                                derivative_time[valid],
                                delta_p[valid],
                                "o-",
                                label="Pressure Change"
                            )

                            ax.loglog(
                                derivative_time[valid],
                                dp_derivative[valid],
                                "s-",
                                label="Pressure Derivative"
                            )

                            ax.set_xlabel("Time (minutes)")

                            ax.set_ylabel(
                                "Pressure Change / Derivative (psi)"
                            )

                            ax.set_title(
                                derivative_title
                                + " - Log-Log Diagnostic Plot"
                            )

                            ax.grid(
                                True,
                                which="both",
                                linestyle="--",
                                alpha=0.5
                            )

                            ax.legend()

                            st.pyplot(fig)
                            plt.close(fig)

                            st.success(
                                "Pressure derivative calculated successfully."
                            )

                            st.caption(
                                "The derivative shown is a three-point "
                                "logarithmic approximation. It is not yet "
                                "the fully smoothed Bourdet derivative."
                            )

                        else:

                            st.warning(
                                "Insufficient positive pressure-change "
                                "and derivative values for the log-log plot."
                            )

                    except ValueError as error:

                        st.warning(str(error))


                # =================================================
                # 8. SEMILOG / HORNER ANALYSIS
                # =================================================

                st.divider()
                st.header("5. Semilog / Horner Analysis")

                if test_type == "Drawdown Test":

                    x_values = time

                    x_label = "Producing Time (minutes)"

                    plot_title = "Drawdown Semilog Plot"

                else:

                    x_values = np.full_like(
                        time,
                        np.nan,
                        dtype=float
                    )

                    positive_time = time > 0

                    x_values[positive_time] = (
                        production_time + time[positive_time]
                    ) / time[positive_time]

                    x_label = "Horner Time Ratio"

                    plot_title = "Horner Buildup Plot"


                valid_x = (
                    np.isfinite(x_values)
                    & (x_values > 0)
                )

                if valid_x.sum() < 3:

                    st.warning(
                        "At least three positive time values "
                        "are required for semilog analysis."
                    )

                else:

                    fig, ax = plt.subplots(figsize=(10, 5))

                    ax.semilogx(
                        x_values[valid_x],
                        pressure[valid_x],
                        "o-",
                        label="Measured pressure"
                    )

                    ax.set_title(plot_title)

                    ax.set_xlabel(x_label)

                    ax.set_ylabel(pressure_label)

                    ax.grid(
                        True,
                        which="both",
                        alpha=0.3
                    )

                    if test_type == "Pressure Buildup Test":
                        ax.invert_xaxis()

                    ax.legend()

                    st.pyplot(fig)
                    plt.close(fig)


                    # =================================================
                    # 9. STRAIGHT-LINE INTERVAL SELECTION
                    # =================================================

                    st.subheader("Select Analysis Interval")

                    st.warning(
                        "Select a physically justified radial-flow "
                        "straight-line interval. High R-squared alone "
                        "does not establish radial flow."
                    )

                    valid_indices = np.where(valid_x)[0]

                    selected_range = st.slider(
                        "Select row-index interval",
                        min_value=0,
                        max_value=len(valid_indices) - 1,
                        value=(
                            0,
                            len(valid_indices) - 1
                        )
                    )

                    start, end = selected_range

                    selected_indices = valid_indices[
                        start:end + 1
                    ]

                    selected_x = x_values[selected_indices]

                    selected_pressure = pressure[
                        selected_indices
                    ]

                    if len(selected_x) >= 3:

                        log_x = np.log10(selected_x)

                        slope, intercept = np.polyfit(
                            log_x,
                            selected_pressure,
                            1
                        )

                        predicted = (
                            slope * log_x + intercept
                        )

                        ss_res = np.sum(
                            (selected_pressure - predicted) ** 2
                        )

                        ss_tot = np.sum(
                            (
                                selected_pressure
                                - np.mean(selected_pressure)
                            ) ** 2
                        )

                        r_squared = (
                            1 - ss_res / ss_tot
                            if ss_tot > 0
                            else np.nan
                        )

                        semilog_slope = abs(slope)

                        st.subheader("Regression Results")

                        c1, c2, c3 = st.columns(3)

                        c1.metric(
                            "Absolute Semilog Slope",
                            f"{semilog_slope:.3f} psi/cycle"
                        )

                        c2.metric(
                            "R-squared",
                            f"{r_squared:.4f}"
                        )

                        c3.metric(
                            "Selected Data Points",
                            len(selected_x)
                        )


                        # Regression plot

                        fig, ax = plt.subplots(
                            figsize=(10, 5)
                        )

                        ax.semilogx(
                            x_values[valid_x],
                            pressure[valid_x],
                            "o",
                            alpha=0.4,
                            label="All observations"
                        )

                        ax.semilogx(
                            selected_x,
                            selected_pressure,
                            "o",
                            label="Selected observations"
                        )

                        sorted_indices = np.argsort(selected_x)

                        ax.semilogx(
                            selected_x[sorted_indices],
                            predicted[sorted_indices],
                            "r--",
                            linewidth=2,
                            label="Regression line"
                        )

                        ax.set_title(
                            "Selected Semilog Straight-Line Interval"
                        )

                        ax.set_xlabel(x_label)

                        ax.set_ylabel(pressure_label)

                        ax.grid(
                            True,
                            which="both",
                            alpha=0.3
                        )

                        ax.legend()

                        if test_type == "Pressure Buildup Test":
                            ax.invert_xaxis()

                        st.pyplot(fig)
                        plt.close(fig)


                        # =================================================
                        # 10. PERMEABILITY ESTIMATION
                        # =================================================

                        st.divider()

                        st.header("6. Permeability Estimation")

                        st.write(
                            "Enter reservoir and fluid properties "
                            "in consistent field units."
                        )

                        a, b = st.columns(2)

                        with a:

                            q = st.number_input(
                                "Production rate (STB/day)",
                                min_value=0.001,
                                value=100.0
                            )

                            Bo = st.number_input(
                                "Oil FVF (RB/STB)",
                                min_value=0.001,
                                value=1.2
                            )

                            mu = st.number_input(
                                "Oil viscosity (cP)",
                                min_value=0.001,
                                value=2.0
                            )

                        with b:

                            h = st.number_input(
                                "Net pay thickness (ft)",
                                min_value=0.001,
                                value=50.0
                            )

                        if st.button("Calculate Permeability"):

                            if semilog_slope <= 0:

                                st.error(
                                    "Slope must be positive."
                                )

                            else:

                                permeability = (
                                    162.6 * q * Bo * mu
                                ) / (
                                    semilog_slope * h
                                )

                                st.success(
                                    "Estimated permeability: "
                                    f"{permeability:.3f} mD"
                                )

                                st.caption(
                                    "Conditional estimate using the "
                                    "field-unit radial-flow equation. "
                                    "Valid only when the selected slope "
                                    "represents the appropriate radial-flow "
                                    "period and the single-phase assumptions "
                                    "are satisfied."
                                )

                    else:

                        st.error(
                            "Select at least three valid data points."
                        )

    except Exception as error:

        st.error(
            f"Processing error: {error}"
        )

else:

    st.info(
        "Upload a dataset to begin analysis."
    )

# ============================================================
# MODULE 6: SKIN FACTOR ESTIMATION
# ============================================================

st.divider()
st.header("6. Skin Factor Estimation")

st.info(
    "Estimate the skin factor using the conventional "
    "Horner buildup method. Enter values in consistent field units."
)

col1, col2 = st.columns(2)

with col1:
    p_1hr = st.number_input(
        "Extrapolated pressure at 1-hour shut-in (psi)",
        min_value=0.0,
        value=3000.0,
        step=10.0,
        key="skin_p1hr"
    )

    p_wf = st.number_input(
        "Flowing bottom-hole pressure before shut-in (psi)",
        min_value=0.0,
        value=2300.0,
        step=10.0,
        key="skin_pwf"
    )

    slope = st.number_input(
        "Absolute Horner semilog slope (psi/cycle)",
        min_value=0.01,
        value=324.28,
        step=1.0,
        key="skin_slope"
    )

with col2:
    permeability = st.number_input(
        "Permeability (mD)",
        min_value=0.001,
        value=100.0,
        step=1.0,
        key="skin_k"
    )

    porosity = st.number_input(
        "Porosity (fraction, e.g. 0.20)",
        min_value=0.001,
        max_value=1.0,
        value=0.20,
        step=0.01,
        key="skin_phi"
    )

    viscosity = st.number_input(
        "Oil viscosity (cP)",
        min_value=0.001,
        value=2.0,
        step=0.1,
        key="skin_mu"
    )

col3, col4 = st.columns(2)

with col3:
    compressibility = st.number_input(
        "Total compressibility (psi⁻¹)",
        min_value=0.000000001,
        value=1e-5,
        format="%.8f",
        key="skin_ct"
    )

with col4:
    well_radius = st.number_input(
        "Wellbore radius (ft)",
        min_value=0.001,
        value=0.25,
        step=0.01,
        key="skin_rw"
    )

if st.button("Calculate Skin Factor", key="calculate_skin"):

    pressure_difference = p_1hr - p_wf

    dimensionless_term = (
        permeability /
        (porosity * viscosity * compressibility * well_radius**2)
    )

    if pressure_difference <= 0:
        st.error(
            "Extrapolated pressure must be greater than "
            "flowing bottom-hole pressure."
        )

    elif dimensionless_term <= 0:
        st.error("Check the reservoir and fluid properties.")

    else:
        skin = 1.151 * (
            (pressure_difference / slope)
            - __import__("math").log10(dimensionless_term)
            + 3.23
        )

        st.subheader("Skin Factor Result")

        st.metric("Calculated Skin Factor", f"{skin:.3f}")

        if skin > 0:
            st.warning(
                "Positive skin: Indicates additional near-wellbore "
                "pressure loss, commonly associated with formation damage."
            )

        elif skin < 0:
            st.success(
                "Negative skin: Indicates improved near-wellbore "
                "flow, potentially due to stimulation."
            )

        else:
            st.info("Zero skin: Idealized undamaged well condition.")

        st.write("**Engineering interpretation:**")

        st.write(f"- Pressure difference: {pressure_difference:.2f} psi")
        st.write(f"- Horner slope: {slope:.2f} psi/cycle")
        st.write(f"- Permeability: {permeability:.3f} mD")
        st.write(f"- Calculated skin: {skin:.3f}")


# ============================================================
# MODULE 7: BOURDET PRESSURE DERIVATIVE ANALYSIS
# ============================================================

st.header("7. Bourdet Pressure Derivative Analysis")

st.info(
    "Calculates pressure change and Bourdet pressure derivative "
    "for drawdown and pressure buildup tests."
)

# ------------------------------------------------------------
# 1. Retrieve the uploaded data
# ------------------------------------------------------------

if (
    "data" not in locals()
    or "time_column" not in locals()
    or "pressure_column" not in locals()
):
    st.warning(
        "Please upload your well-test dataset and select "
        "the time and pressure columns in Module 2."
    )

else:

    pta_data = data[[time_column, pressure_column]].copy()

    pta_data[time_column] = pd.to_numeric(
        pta_data[time_column], errors="coerce"
    )

    pta_data[pressure_column] = pd.to_numeric(
        pta_data[pressure_column], errors="coerce"
    )

    pta_data = pta_data.dropna()

    pta_data = pta_data.sort_values(
        by=time_column
    )

    # Remove duplicate time values
    pta_data = pta_data.drop_duplicates(
        subset=time_column
    )

    pta_time = pta_data[time_column].to_numpy(dtype=float)
    pta_pressure = pta_data[pressure_column].to_numpy(dtype=float)

    # --------------------------------------------------------
    # 2. Validate data
    # --------------------------------------------------------

    if len(pta_time) < 3:

        st.error(
            "At least three valid, unique time observations are required."
        )

    elif np.any(pta_time <= 0):

        st.error(
            "All time values must be greater than zero."
        )

    elif test_type not in ["Drawdown Test", "Pressure Buildup Test"]:

        st.error("Please select a valid well test type.")

    else:

        # ----------------------------------------------------
        # 3. Calculate pressure change
        # ----------------------------------------------------

        if test_type == "Drawdown Test":

            initial_pressure = pta_pressure[0]

            pressure_change = (
                initial_pressure - pta_pressure
            )

        else:

            # First pressure must be flowing pressure
            # immediately before shut-in.

            initial_pressure = pta_pressure[0]

            pressure_change = (
                pta_pressure - initial_pressure
            )

        # ----------------------------------------------------
        # 4. Calculate Bourdet derivative
        # ----------------------------------------------------

        bourdet_derivative = np.full(
            len(pta_time),
            np.nan,
            dtype=float
        )

        for i in range(1, len(pta_time) - 1):

            t1 = pta_time[i - 1]
            t2 = pta_time[i]
            t3 = pta_time[i + 1]

            p1 = pressure_change[i - 1]
            p2 = pressure_change[i]
            p3 = pressure_change[i + 1]

            delta_left = np.log(t2 / t1)
            delta_right = np.log(t3 / t2)

            if delta_left > 0 and delta_right > 0:

                slope_left = (
                    (p2 - p1) / delta_left
                )

                slope_right = (
                    (p3 - p2) / delta_right
                )

                bourdet_derivative[i] = (
                    slope_left * delta_right
                    + slope_right * delta_left
                ) / (
                    delta_left + delta_right
                )

        # ----------------------------------------------------
        # 5. Create results table
        # ----------------------------------------------------

        derivative_data = pd.DataFrame({
            "Time (minutes)": pta_time,
            "Pressure (psi)": pta_pressure,
            "Pressure Change (psi)": pressure_change,
            "Bourdet Derivative (psi)": bourdet_derivative
        })

        st.subheader("Bourdet Derivative Results")

        st.dataframe(
            derivative_data,
            use_container_width=True
        )

        # ----------------------------------------------------
        # 6. Plot pressure change and derivative
        # ----------------------------------------------------

        plot_mask = (
            np.isfinite(bourdet_derivative)
            & (pta_time > 0)
            & (pressure_change > 0)
            & (bourdet_derivative > 0)
        )

        if np.any(plot_mask):

            fig, ax = plt.subplots(figsize=(10, 6))

            ax.loglog(
                pta_time[plot_mask],
                pressure_change[plot_mask],
                marker="o",
                label="Pressure Change"
            )

            ax.loglog(
                pta_time[plot_mask],
                bourdet_derivative[plot_mask],
                marker="s",
                label="Bourdet Derivative"
            )

            ax.set_title(
                "Pressure Transient Derivative Plot"
            )

            ax.set_xlabel("Time (minutes)")
            ax.set_ylabel("Pressure / Derivative (psi)")

            ax.grid(
                True,
                which="both",
                linestyle="--",
                alpha=0.5
            )

            ax.legend()

            st.pyplot(fig)

            plt.close(fig)

        else:

            st.warning(
                "No positive derivative points are available "
                "for the log-log plot."
            )

        # ----------------------------------------------------
        # 7. Derivative statistics
        # ----------------------------------------------------

        valid_derivatives = bourdet_derivative[
            np.isfinite(bourdet_derivative)
            & (bourdet_derivative > 0)
        ]

        st.subheader("Derivative Statistics")

        if len(valid_derivatives) > 0:

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Valid Points",
                len(valid_derivatives)
            )

            col2.metric(
                "Maximum Derivative",
                f"{np.max(valid_derivatives):.3f} psi"
            )

            col3.metric(
                "Minimum Derivative",
                f"{np.min(valid_derivatives):.3f} psi"
            )

        else:

            st.warning(
                "No positive derivative values were calculated."
            )

        # ----------------------------------------------------
        # 8. Download CSV
        # ----------------------------------------------------

        csv_data = derivative_data.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Bourdet Derivative Results CSV",
            data=csv_data,
            file_name="bourdet_derivative_results.csv",
            mime="text/csv"
        )

# ============================================================
# MODULE 8: FLOW REGIME IDENTIFICATION
# ============================================================

st.divider()
st.header("8. Flow Regime Identification")

st.info(
    "Identify possible flow regimes using the pressure derivative "
    "and select an interval for engineering evaluation."
)

if "derivative_data" not in locals():

    st.warning("Run Module 7 first to calculate the Bourdet derivative.")

else:

    # --------------------------------------------------------
    # 1. Prepare valid derivative data
    # --------------------------------------------------------

    flow_data = derivative_data.copy()

    flow_data = flow_data.replace(
        [np.inf, -np.inf],
        np.nan
    )

    flow_data = flow_data.dropna(
        subset=[
            "Time (minutes)",
            "Pressure Change (psi)",
            "Bourdet Derivative (psi)"
        ]
    )

    flow_data = flow_data[
        (flow_data["Time (minutes)"] > 0)
        & (flow_data["Pressure Change (psi)"] > 0)
        & (flow_data["Bourdet Derivative (psi)"] > 0)
    ].reset_index(drop=True)

    # --------------------------------------------------------
    # 2. Check sufficient data
    # --------------------------------------------------------

    if len(flow_data) < 3:

        st.error(
            "At least three positive derivative observations "
            "are required for flow-regime analysis."
        )

    else:

        flow_time = flow_data["Time (minutes)"].to_numpy()
        flow_derivative = flow_data[
            "Bourdet Derivative (psi)"
        ].to_numpy()

        # ----------------------------------------------------
        # 3. Select analysis interval
        # ----------------------------------------------------

        st.subheader("Select Analysis Interval")

        min_time = float(flow_time.min())
        max_time = float(flow_time.max())

        selected_interval = st.slider(
            "Select time interval (minutes)",
            min_value=min_time,
            max_value=max_time,
            value=(min_time, max_time)
        )

        start_time, end_time = selected_interval

        selected_data = flow_data[
            (flow_data["Time (minutes)"] >= start_time)
            & (flow_data["Time (minutes)"] <= end_time)
        ].copy()

        # ----------------------------------------------------
        # 4. Calculate interval statistics
        # ----------------------------------------------------

        if len(selected_data) < 3:

            st.warning(
                "Select an interval containing at least "
                "three derivative observations."
            )

        else:

            selected_time = selected_data[
                "Time (minutes)"
            ].to_numpy()

            selected_derivative = selected_data[
                "Bourdet Derivative (psi)"
            ].to_numpy()

            average_derivative = float(
                np.mean(selected_derivative)
            )

            standard_deviation = float(
                np.std(selected_derivative, ddof=1)
            )

            coefficient_variation = (
                standard_deviation / average_derivative
            ) * 100

            # Log-log slope of derivative against time
            log_slope = float(
                np.polyfit(
                    np.log10(selected_time),
                    np.log10(selected_derivative),
                    1
                )[0]
            )

            # ------------------------------------------------
            # 5. Classify candidate flow behaviour
            # ------------------------------------------------

            if abs(log_slope) <= 0.20 and coefficient_variation <= 20:

                regime = "Candidate radial-flow interval"

                explanation = (
                    "The derivative is approximately horizontal. "
                    "This is consistent with infinite-acting radial flow, "
                    "subject to confirmation from test quality and "
                    "other diagnostic evidence."
                )

            elif log_slope >= 0.70:

                regime = "Possible unit-slope behaviour"

                explanation = (
                    "The derivative rises strongly with time. "
                    "This may be consistent with wellbore storage "
                    "or another transient effect."
                )

            elif log_slope > 0.20:

                regime = "Increasing derivative trend"

                explanation = (
                    "The derivative increases with time. "
                    "Possible explanations include transition effects "
                    "or late-time boundary influence."
                )

            elif log_slope < -0.20:

                regime = "Decreasing derivative trend"

                explanation = (
                    "The derivative decreases with time. "
                    "Investigate changing flow conditions, "
                    "fracture behaviour or other reservoir effects."
                )

            else:

                regime = "Approximately flat trend"

                explanation = (
                    "The derivative is relatively flat, but its "
                    "variation is too high for a confident plateau."
                )

            # ------------------------------------------------
            # 6. Display results
            # ------------------------------------------------

            st.subheader("Flow Regime Results")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Average Derivative",
                f"{average_derivative:.3f} psi"
            )

            col2.metric(
                "Log-Log Slope",
                f"{log_slope:.3f}"
            )

            col3.metric(
                "Coefficient of Variation",
                f"{coefficient_variation:.2f}%"
            )

            st.subheader("Engineering Interpretation")

            st.write(f"**Selected interval:** {start_time:.2f}–{end_time:.2f} minutes")

            st.write(f"**Candidate behaviour:** {regime}")

            st.info(explanation)

            # ------------------------------------------------
            # 7. Plot selected interval
            # ------------------------------------------------

            fig, ax = plt.subplots(figsize=(10, 6))

            ax.loglog(
                flow_time,
                flow_derivative,
                marker="o",
                label="All derivative observations"
            )

            ax.loglog(
                selected_time,
                selected_derivative,
                marker="s",
                linewidth=2,
                label="Selected interval"
            )

            ax.axhline(
                average_derivative,
                linestyle="--",
                label="Average selected derivative"
            )

            ax.set_title("Flow Regime Identification")
            ax.set_xlabel("Time (minutes)")
            ax.set_ylabel("Bourdet Derivative (psi)")

            ax.grid(
                True,
                which="both",
                linestyle="--",
                alpha=0.5
            )

            ax.legend()

            st.pyplot(fig)
            plt.close(fig)

            # ------------------------------------------------
            # 8. Download selected interval
            # ------------------------------------------------

            st.download_button(
                label="Download Selected Flow Regime Data",
                data=selected_data.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="flow_regime_analysis.csv",
                mime="text/csv"
            )

# ============================================================
# MODULE 9: RESERVOIR PERMEABILITY ESTIMATION
# ============================================================

st.divider()
st.header("9. Reservoir Permeability Estimation")

st.info(
    "Estimate permeability from the Bourdet derivative plateau "
    "using the conventional oilfield-unit equation."
)

st.latex(
    r"k = \frac{70.6\,q\,\mu\,B}{h\,\Delta p'}"
)

st.caption(
    "q = oil production rate (STB/day), "
    "μ = oil viscosity (cP), B = oil FVF (RB/STB), "
    "h = net pay thickness (ft), and Δp' = "
    "Bourdet derivative plateau (psi)."
)

col1, col2 = st.columns(2)

with col1:
    perm_rate = st.number_input(
        "Oil production rate (STB/day)",
        min_value=0.01,
        value=100.0,
        step=5.0,
        key="m9_rate"
    )

    perm_viscosity = st.number_input(
        "Oil viscosity (cP)",
        min_value=0.01,
        value=2.0,
        step=0.1,
        key="m9_viscosity"
    )

    perm_fvf = st.number_input(
        "Oil formation volume factor (RB/STB)",
        min_value=0.01,
        value=1.2,
        step=0.05,
        key="m9_fvf"
    )

with col2:
    perm_thickness = st.number_input(
        "Net pay thickness (ft)",
        min_value=0.01,
        value=50.0,
        step=1.0,
        key="m9_thickness"
    )

    perm_derivative = st.number_input(
        "Bourdet derivative plateau (psi)",
        min_value=0.01,
        value=100.0,
        step=1.0,
        key="m9_derivative"
    )

st.caption(
    "Enter a representative plateau derivative, not an arbitrary "
    "average across a rising or falling derivative curve."
)

if st.button("Calculate Reservoir Permeability", key="m9_calculate"):

    permeability = (
        70.6
        * perm_rate
        * perm_viscosity
        * perm_fvf
        / (perm_thickness * perm_derivative)
    )

    st.subheader("Permeability Result")

    st.metric(
        "Estimated Permeability",
        f"{permeability:.3f} mD"
    )

    if permeability < 1:
        st.info("Very low permeability range.")
    elif permeability < 10:
        st.info("Low permeability range.")
    elif permeability < 100:
        st.info("Moderate permeability range.")
    else:
        st.info("High permeability range.")

    st.subheader("Calculation Details")

    st.write(
        f"Production rate: {perm_rate:.2f} STB/day"
    )

    st.write(
        f"Oil viscosity: {perm_viscosity:.2f} cP"
    )

    st.write(
        f"Oil FVF: {perm_fvf:.3f} RB/STB"
    )

    st.write(
        f"Net pay thickness: {perm_thickness:.2f} ft"
    )

    st.write(
        f"Derivative plateau: {perm_derivative:.2f} psi"
    )

    st.write(
        f"Calculated permeability: {permeability:.3f} mD"
    )

# ============================================================
# MODULE 10: COMPREHENSIVE WELL TEST INTERPRETATION REPORT
# ============================================================

st.divider()
st.header("10. Comprehensive Well Test Interpretation Report")

st.info(
    "Prepare a consolidated well test interpretation report "
    "using the results obtained from the previous modules."
)

# WELL INFORMATION
st.subheader("1. Well Information")

col1, col2 = st.columns(2)

with col1:
    report_well = st.text_input(
        "Well Name",
        value="Well-01",
        key="m10_well"
    )

    report_field = st.text_input(
        "Field Name",
        value="Sample Field",
        key="m10_field"
    )

with col2:
    report_reservoir = st.text_input(
        "Reservoir",
        value="Oil Reservoir",
        key="m10_reservoir"
    )

    report_date = st.date_input(
        "Analysis Date",
        key="m10_date"
    )

# TEST INFORMATION
st.subheader("2. Well Test Information")

col1, col2 = st.columns(2)

with col1:
    report_test = st.selectbox(
        "Test Type",
        ["Drawdown Test", "Pressure Buildup Test"],
        key="m10_test"
    )

    report_rate = st.number_input(
        "Production Rate (STB/day)",
        min_value=0.0,
        value=100.0,
        key="m10_rate"
    )

with col2:
    report_pressure = st.number_input(
        "Initial Reservoir Pressure (psi)",
        min_value=0.0,
        value=3200.0,
        key="m10_pressure"
    )

    report_final_pressure = st.number_input(
        "Final Recorded Pressure (psi)",
        min_value=0.0,
        value=3100.0,
        key="m10_final_pressure"
    )

# INTERPRETATION RESULTS
st.subheader("3. Interpretation Results")

col1, col2 = st.columns(2)

with col1:
    report_perm = st.number_input(
        "Permeability (mD)",
        min_value=0.0,
        value=3.389,
        key="m10_perm"
    )

    report_skin = st.number_input(
        "Skin Factor",
        value=-3.699,
        key="m10_skin"
    )

with col2:
    report_slope = st.number_input(
        "Semilog Slope (psi/cycle)",
        min_value=0.0,
        value=324.281,
        key="m10_slope"
    )

    report_derivative = st.number_input(
        "Bourdet Derivative (psi)",
        min_value=0.0,
        value=100.0,
        key="m10_derivative"
    )

report_flow = st.selectbox(
    "Interpreted Flow Regime",
    [
        "Radial Flow",
        "Linear Flow",
        "Bilinear Flow",
        "Spherical Flow",
        "Boundary-Dominated Flow",
        "Inconclusive / Requires Further Analysis"
    ],
    key="m10_flow"
)

report_comments = st.text_area(
    "Engineering Observations",
    placeholder="Enter observations and interpretation notes...",
    key="m10_comments"
)

# GENERATE REPORT
st.divider()

if st.button("Generate Well Test Report", key="m10_generate"):

    from datetime import datetime

    report_text = f"""
============================================================
          WELL TEST INTERPRETATION REPORT
============================================================

1. WELL INFORMATION
------------------------------------------------------------
Well Name                  : {report_well}
Field Name                 : {report_field}
Reservoir                  : {report_reservoir}
Analysis Date              : {report_date}

2. WELL TEST INFORMATION
------------------------------------------------------------
Test Type                  : {report_test}
Production Rate            : {report_rate:.2f} STB/day
Initial Reservoir Pressure : {report_pressure:.2f} psi
Final Recorded Pressure    : {report_final_pressure:.2f} psi

3. PRESSURE TRANSIENT ANALYSIS
------------------------------------------------------------
Semilog Slope              : {report_slope:.3f} psi/cycle
Bourdet Derivative         : {report_derivative:.3f} psi

4. RESERVOIR CHARACTERIZATION
------------------------------------------------------------
Permeability               : {report_perm:.3f} mD
Skin Factor                : {report_skin:.3f}
Interpreted Flow Regime    : {report_flow}

5. ENGINEERING OBSERVATIONS
------------------------------------------------------------
{report_comments if report_comments.strip() else "No additional observations entered."}

6. CONCLUSION
------------------------------------------------------------
The well test data has been reviewed using the
provided pressure transient interpretation results.

The estimated reservoir and well parameters should
be validated against the original field data and
appropriate analytical assumptions before operational
decisions are made.

============================================================
                  END OF REPORT
============================================================
"""

    st.success("Well test report generated successfully!")

    st.download_button(
        label="Download Well Test Report",
        data=report_text,
        file_name=f"{report_well.replace(' ', '_')}_Well_Test_Report.txt",
        mime="text/plain",
        key="m10_download"
    )

    st.text_area(
        "Report Preview",
        value=report_text,
        height=450,
        key="m10_preview"
    )
