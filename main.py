import streamlit as st
import pandas as pd
import numpy_financial as npf

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="FinSight | Financial Analyzer",
    page_icon="📊",
    layout="wide"
)

# ============================================================
# DASHBOARD DESIGN
# ============================================================

st.markdown("""
<style>
.block-container { padding-top: 2rem; max-width: 1250px; }
.hero {
    padding: 28px; border-radius: 16px;
    background: linear-gradient(120deg, #10243a, #17616b);
    color: white; margin-bottom: 24px;
}
.hero h1 { margin-bottom: 8px; }
div[data-testid="stMetric"] {
    padding: 16px; border-radius: 12px;
    border: 1px solid rgba(128,128,128,0.25);
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>📊 FinSight Financial Analyzer</h1>
    <p>Flexible cash-flow analysis, investment appraisal and DCF valuation.</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    "An educational financial analysis tool. "
    "Results depend on the assumptions you enter."
)

# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("Financial Workspace")

analysis = st.sidebar.radio(
    "Choose an analysis",
    [
        "Overview",
        "Custom Cash-Flow Analysis",
        "Constant-Growth DCF",
        "ARR Calculator"
    ]
)

currency = st.sidebar.selectbox(
    "Currency",
    ["₹ INR", "$ USD", "€ EUR", "£ GBP", "Other"]
)

symbol = {
    "₹ INR": "₹", "$ USD": "$", "€ EUR": "€", "£ GBP": "£", "Other": ""
}[currency]


def money(value):
    """Format a numeric value using the selected currency."""
    return f"{symbol}{value:,.2f}"


def dcf_components(fcf0, growth, discount, years, include_tv, perp):
    """Return (PV of forecast FCFs, terminal value, PV of terminal value)."""
    fcf = fcf0
    total_pv = 0.0
    for year in range(1, years + 1):
        fcf = fcf * (1 + growth)
        total_pv += fcf / ((1 + discount) ** year)
    tv = 0.0
    pv_tv = 0.0
    if include_tv:
        tv = fcf * (1 + perp) / (discount - perp)
        pv_tv = tv / ((1 + discount) ** years)
    return total_pv, tv, pv_tv


# ============================================================
# OVERVIEW
# ============================================================

if analysis == "Overview":

    st.subheader("Welcome to your financial workspace")
    st.markdown("### What can you calculate?")
    st.markdown("""
    - **Custom Cash-Flow Analysis:** Enter annual inflows and
      outflows and calculate NPV, IRR and payback periods.
    - **Constant-Growth DCF:** Forecast cash flows, add terminal value,
      and get intrinsic value per share with a sensitivity table.
    - **ARR Calculator:** Calculate Accounting Rate of Return
      using accounting profit and investment assumptions.
    """)
    st.info("Choose an analysis from the sidebar to begin.")


# ============================================================
# CUSTOM CASH-FLOW ANALYSIS
# ============================================================

elif analysis == "Custom Cash-Flow Analysis":

    st.subheader("Custom Cash-Flow Analysis")

    st.write(
        "Enter each year's inflows and outflows independently. "
        "FinSight will calculate net cash flow, discounted net cash "
        "flow, NPV, IRR and payback periods."
    )

    years = st.number_input(
        "Number of forecast years",
        min_value=1, max_value=100, value=4, step=1,
        key="custom_cashflow_years"
    )

    st.caption(
        f"You have selected {int(years)} forecast year(s). "
        "The annual cash-flow fields adjust automatically."
    )

    with st.form("cashflow_form"):

        st.markdown("### Initial Investment")

        include_initial = st.checkbox(
            "Include an initial investment at Year 0",
            value=True, key="include_initial_investment"
        )

        initial_investment = st.number_input(
            "Initial investment amount",
            min_value=0.0, value=200000.0, step=1000.0,
            disabled=not include_initial,
            key="initial_investment_amount"
        )

        st.markdown("### Annual Cash Flows")

        st.caption(
            "Enter cash outflows as positive amounts. "
            "They will be subtracted automatically. "
            "Sample values are pre-filled so you can see results instantly."
        )

        inflows = []
        outflows = []

        for year in range(1, int(years) + 1):

            st.markdown(f"**Year {year}**")
            col1, col2 = st.columns(2)

            with col1:
                inflow = st.number_input(
                    f"Cash inflow — Year {year}",
                    min_value=0.0,
                    value=float(60000 + 10000 * year),
                    step=1000.0,
                    key=f"inflow_{year}"
                )

            with col2:
                outflow = st.number_input(
                    f"Cash outflow — Year {year}",
                    min_value=0.0, value=20000.0, step=1000.0,
                    key=f"outflow_{year}"
                )

            inflows.append(inflow)
            outflows.append(outflow)

        st.markdown("### Choose Calculations")

        calculate_npv = st.checkbox("Calculate NPV", value=True)
        calculate_irr = st.checkbox("Calculate IRR", value=True)
        calculate_payback = st.checkbox(
            "Calculate simple payback period", value=True
        )
        calculate_discounted_payback = st.checkbox(
            "Calculate discounted payback", value=True
        )
        show_discounted_cashflows = st.checkbox(
            "Show discounted cash flows in the schedule", value=True
        )

        needs_discount = (
            calculate_npv
            or calculate_discounted_payback
            or show_discounted_cashflows
        )

        use_discount = st.checkbox("Enter a discount rate", value=True)

        discount_pct = st.number_input(
            "Discount rate (%)",
            min_value=-99.99, max_value=10000.0, value=10.0, step=0.5,
            disabled=not use_discount
        )

        submitted = st.form_submit_button(
            "Calculate Results", type="primary", use_container_width=True
        )

    if submitted:

        rate = discount_pct / 100

        if needs_discount and not use_discount:
            st.error(
                "Enable the discount-rate option to calculate "
                "discounted cash flows, NPV or discounted payback."
            )

        elif needs_discount and rate <= -1:
            st.error("The discount rate must be greater than -100%.")

        else:

            net_flows = [
                inflows[i] - outflows[i] for i in range(int(years))
            ]

            if include_initial:
                cash_flows = [-initial_investment] + net_flows
                periods = ["Year 0"] + [
                    f"Year {i}" for i in range(1, int(years) + 1)
                ]
                displayed_inflows = [0.0] + inflows
                displayed_outflows = [initial_investment] + outflows
                displayed_flows = [-initial_investment] + net_flows
                year_numbers = list(range(0, int(years) + 1))
            else:
                cash_flows = net_flows
                periods = [f"Year {i}" for i in range(1, int(years) + 1)]
                displayed_inflows = inflows
                displayed_outflows = outflows
                displayed_flows = net_flows
                year_numbers = list(range(1, int(years) + 1))

            if use_discount:
                discount_factors = [
                    1 / ((1 + rate) ** y) for y in year_numbers
                ]
                discounted_flows = [
                    f * d for f, d in zip(displayed_flows, discount_factors)
                ]
            else:
                discount_factors = [None] * len(periods)
                discounted_flows = [None] * len(periods)

            results_data = {
                "Period": periods,
                "Cash Inflow": displayed_inflows,
                "Cash Outflow": displayed_outflows,
                "Net Cash Flow": displayed_flows
            }

            if show_discounted_cashflows and use_discount:
                results_data["Discount Factor"] = discount_factors
                results_data["Discounted Net Cash Flow"] = discounted_flows

            results_df = pd.DataFrame(results_data)

            st.markdown("### Cash-Flow Schedule")
            st.caption(
                "Discounted net cash flow = Net cash flow × "
                "Discount factor. Year 0 is not discounted."
            )

            format_columns = {
                "Cash Inflow": "{:,.2f}",
                "Cash Outflow": "{:,.2f}",
                "Net Cash Flow": "{:,.2f}"
            }
            if show_discounted_cashflows and use_discount:
                format_columns["Discount Factor"] = "{:.4f}"
                format_columns["Discounted Net Cash Flow"] = "{:,.2f}"

            st.dataframe(
                results_df.style.format(format_columns),
                use_container_width=True, hide_index=True
            )

            st.markdown("### Cash-Flow Summary")
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Cash Inflows", money(sum(inflows)))
            col2.metric("Total Annual Outflows", money(sum(outflows)))
            col3.metric("Total Net Cash Flow", money(sum(displayed_flows)))

            # NPV
            if calculate_npv and use_discount:

                npv_value = sum(discounted_flows)

                st.markdown("### Net Present Value")
                st.metric("Net Present Value (NPV)", money(npv_value))

                if npv_value > 0:
                    st.success(
                        "Positive NPV: the project adds value, so on this "
                        "criterion it should be accepted."
                    )
                elif npv_value < 0:
                    st.warning(
                        "Negative NPV: the project destroys value at this "
                        "discount rate, so on this criterion it should be "
                        "rejected."
                    )
                else:
                    st.info(
                        "NPV is zero: the project exactly earns the "
                        "required return."
                    )

            # IRR
            if calculate_irr:

                st.markdown("### Internal Rate of Return")

                try:
                    irr = float(npf.irr(cash_flows))

                    if (
                        any(x < 0 for x in cash_flows)
                        and any(x > 0 for x in cash_flows)
                        and pd.notna(irr)
                        and abs(irr) != float("inf")
                    ):
                        st.metric(
                            "Internal Rate of Return (IRR)",
                            f"{irr * 100:.2f}%"
                        )
                    else:
                        st.warning(
                            "IRR requires both negative and positive "
                            "cash flows. A unique IRR may not exist."
                        )

                except (ValueError, OverflowError, ZeroDivisionError):
                    st.warning(
                        "IRR could not be calculated for these cash flows."
                    )

            # Simple payback
            if calculate_payback:

                st.markdown("### Simple Payback Period")

                if not include_initial or initial_investment <= 0:
                    st.info(
                        "Simple payback requires a positive "
                        "initial investment at Year 0."
                    )
                else:
                    cumulative = -initial_investment
                    payback = None

                    for i, flow in enumerate(net_flows, start=1):
                        previous = cumulative
                        cumulative += flow
                        if cumulative >= 0 and flow > 0:
                            payback = i - 1 + (0 - previous) / flow
                            break

                    if payback is None:
                        st.metric(
                            "Simple Payback", "Not recovered in forecast"
                        )
                    else:
                        st.metric("Simple Payback", f"{payback:.2f} years")

            # Discounted payback
            if calculate_discounted_payback:

                st.markdown("### Discounted Payback Period")

                if not use_discount:
                    st.warning(
                        "Enable the discount rate to calculate "
                        "discounted payback."
                    )
                elif not include_initial or initial_investment <= 0:
                    st.info(
                        "Discounted payback requires a positive "
                        "initial investment at Year 0."
                    )
                else:
                    cumulative = -initial_investment
                    discounted_payback = None

                    for year, flow in enumerate(net_flows, start=1):
                        pv_flow = flow / ((1 + rate) ** year)
                        previous = cumulative
                        cumulative += pv_flow
                        if cumulative >= 0 and pv_flow > 0:
                            discounted_payback = (
                                year - 1 + (0 - previous) / pv_flow
                            )
                            break

                    if discounted_payback is None:
                        st.metric(
                            "Discounted Payback", "Not recovered in forecast"
                        )
                    else:
                        st.metric(
                            "Discounted Payback",
                            f"{discounted_payback:.2f} years"
                        )

            # Chart
            st.markdown("### Cash-Flow Chart")

            chart_columns = ["Net Cash Flow"]
            if show_discounted_cashflows and use_discount:
                chart_columns.append("Discounted Net Cash Flow")

            chart_df = results_df.copy()
            chart_df["Period"] = pd.Categorical(
                chart_df["Period"], categories=periods, ordered=True
            )
            st.bar_chart(chart_df.set_index("Period")[chart_columns])

            with st.expander("How are discounted cash flows calculated?"):
                st.markdown("""
                **Discount Factor** = 1 / (1 + discount rate) ^ year

                **Discounted Net Cash Flow** = Net Cash Flow × Discount Factor

                **NPV** = Sum of all discounted net cash flows, including
                the initial investment at Year 0 (discount factor of 1).
                """)


# ============================================================
# CONSTANT-GROWTH DCF
# ============================================================

elif analysis == "Constant-Growth DCF":

    st.subheader("Constant-Growth DCF Valuation")

    st.write(
        "Forecast free cash flow using a constant annual growth "
        "assumption, then bridge from enterprise value to equity value "
        "and intrinsic value per share."
    )

    with st.form("dcf_form"):

        st.markdown("### Cash-Flow Assumptions")

        col1, col2 = st.columns(2)

        with col1:
            current_fcf = st.number_input(
                "Current free cash flow", value=10000.0, step=1000.0
            )
            growth_pct = st.number_input(
                "Annual growth rate (%)",
                min_value=-99.99, max_value=10000.0, value=8.0, step=0.5
            )

        with col2:
            discount_pct = st.number_input(
                "Discount rate (%)",
                min_value=-99.99, max_value=10000.0, value=12.0, step=0.5
            )
            forecast_years = st.number_input(
                "Forecast years",
                min_value=1, max_value=100, value=5, step=1
            )

        include_terminal = st.checkbox(
            "Include terminal value (recommended)", value=True
        )

        perpetual_growth_pct = st.number_input(
            "Perpetual growth rate (%)",
            min_value=-99.99, max_value=10000.0, value=2.0, step=0.5,
            disabled=not include_terminal
        )

        st.markdown("### Equity Bridge")

        col3, col4 = st.columns(2)

        with col3:
            total_debt = st.number_input(
                "Total debt", min_value=0.0, value=40000.0, step=1000.0
            )
            cash_balance = st.number_input(
                "Cash and cash equivalents",
                min_value=0.0, value=15000.0, step=1000.0
            )

        with col4:
            shares_outstanding = st.number_input(
                "Shares outstanding",
                min_value=0.0, value=1000.0, step=100.0
            )
            market_price = st.number_input(
                "Current market price per share (optional, 0 to skip)",
                min_value=0.0, value=90.0, step=1.0
            )

        submitted = st.form_submit_button(
            "Run DCF Valuation", type="primary", use_container_width=True
        )

    if submitted:

        growth = growth_pct / 100
        discount = discount_pct / 100
        perpetual_growth = perpetual_growth_pct / 100
        years_int = int(forecast_years)

        if discount <= -1:
            st.error("Discount rate must be greater than -100%.")

        elif include_terminal and discount <= perpetual_growth:
            st.error(
                "Discount rate must be greater than perpetual growth. "
                "Otherwise the Gordon Growth terminal value becomes "
                "infinite or negative and the model breaks."
            )

        elif shares_outstanding <= 0:
            st.error(
                "Shares outstanding must be greater than zero to "
                "calculate value per share."
            )

        else:

            if include_terminal and perpetual_growth >= growth:
                st.warning(
                    "Perpetual growth is not lower than the forecast "
                    "growth rate. Long-term growth is usually set below "
                    "short-term growth and near GDP growth."
                )

            # Year-by-year forecast table
            records = []
            fcf = current_fcf

            for year in range(1, years_int + 1):
                fcf = fcf * (1 + growth)
                factor = 1 / ((1 + discount) ** year)
                records.append({
                    "Year": year,
                    "Forecast FCF": fcf,
                    "Discount Factor": factor,
                    "Present Value": fcf * factor
                })

            df = pd.DataFrame(records)

            st.markdown("### Forecast Results")
            st.dataframe(
                df.style.format({
                    "Forecast FCF": "{:,.2f}",
                    "Discount Factor": "{:.4f}",
                    "Present Value": "{:,.2f}"
                }),
                use_container_width=True, hide_index=True
            )

            total_pv, terminal_value, pv_terminal = dcf_components(
                current_fcf, growth, discount, years_int,
                include_terminal, perpetual_growth
            )

            enterprise_value = total_pv + pv_terminal
            equity_value = enterprise_value - total_debt + cash_balance
            value_per_share = equity_value / shares_outstanding

            # Enterprise value
            st.markdown("### Enterprise Value")

            c1, c2, c3 = st.columns(3)
            c1.metric("PV of Forecast Cash Flows", money(total_pv))

            if include_terminal:
                c2.metric("PV of Terminal Value", money(pv_terminal))
            c3.metric("Enterprise Value", money(enterprise_value))

            if include_terminal and enterprise_value > 0:
                tv_share = pv_terminal / enterprise_value * 100
                st.caption(
                    f"Terminal value makes up {tv_share:.1f}% of "
                    "enterprise value. A high share means the valuation "
                    "depends heavily on long-term assumptions."
                )

            # Equity bridge
            st.markdown("### From Enterprise Value to Value per Share")

            b1, b2, b3 = st.columns(3)
            b1.metric("Less: Total Debt", money(total_debt))
            b2.metric("Add: Cash", money(cash_balance))
            b3.metric("Equity Value", money(equity_value))

            st.metric("Intrinsic Value per Share", money(value_per_share))

            # Plain-English conclusion
            if equity_value <= 0:
                st.error(
                    "Equity value is zero or negative: debt outweighs the "
                    "value of the business under these assumptions."
                )
            elif market_price > 0:
                gap = (value_per_share / market_price - 1) * 100

                if gap > 10:
                    st.success(
                        f"The model values the share at "
                        f"{money(value_per_share)}, which is {gap:.1f}% "
                        f"above the market price of {money(market_price)}. "
                        "The stock looks undervalued under these "
                        "assumptions."
                    )
                elif gap < -10:
                    st.warning(
                        f"The model values the share at "
                        f"{money(value_per_share)}, which is "
                        f"{abs(gap):.1f}% below the market price of "
                        f"{money(market_price)}. The stock looks "
                        "overvalued under these assumptions."
                    )
                else:
                    st.info(
                        f"The model value of {money(value_per_share)} is "
                        f"within 10% of the market price of "
                        f"{money(market_price)}. The stock looks fairly "
                        "valued under these assumptions."
                    )

            # Chart
            st.markdown("### Forecast Cash Flow Chart")
            st.line_chart(
                df.set_index("Year")[["Forecast FCF", "Present Value"]]
            )

            # Sensitivity table
            st.markdown("### Sensitivity Analysis: Value per Share")
            st.caption(
                "Rows change the discount rate, columns change the annual "
                "growth rate. The centre cell is your base case. "
                "n/a means the discount rate is not above perpetual growth."
            )

            disc_steps = [-0.02, -0.01, 0.0, 0.01, 0.02]
            grow_steps = [-0.02, -0.01, 0.0, 0.01, 0.02]

            table = {}
            for g_step in grow_steps:
                g = growth + g_step
                column = []
                for d_step in disc_steps:
                    d = discount + d_step
                    if d <= -1 or (include_terminal and d <= perpetual_growth):
                        column.append(None)
                        continue
                    pv_f, _, pv_t = dcf_components(
                        current_fcf, g, d, years_int,
                        include_terminal, perpetual_growth
                    )
                    column.append(
                        (pv_f + pv_t - total_debt + cash_balance)
                        / shares_outstanding
                    )
                table[f"Growth {g * 100:.1f}%"] = column

            sens_df = pd.DataFrame(
                table,
                index=[f"Discount {(discount + s) * 100:.1f}%"
                       for s in disc_steps]
            )

            st.dataframe(
                sens_df.style.format("{:,.2f}", na_rep="n/a"),
                use_container_width=True
            )

            st.caption(
                "Simplified DCF model for education. Real valuations also "
                "adjust for minority interest, leases, preferred stock and "
                "other items."
            )


# ============================================================
# ARR CALCULATOR
# ============================================================

elif analysis == "ARR Calculator":

    st.subheader("Accounting Rate of Return (ARR)")

    st.write(
        "ARR uses accounting profit, not cash flow. "
        "Enter the accounting profit and investment assumptions."
    )

    with st.form("arr_form"):

        average_profit = st.number_input(
            "Average annual accounting profit", value=12000.0, step=1000.0
        )

        initial_investment = st.number_input(
            "Initial investment",
            min_value=0.0, value=50000.0, step=1000.0
        )

        use_residual = st.checkbox(
            "Include residual / salvage value", value=False
        )

        residual_value = st.number_input(
            "Residual value",
            min_value=0.0, value=0.0, step=1000.0,
            disabled=not use_residual
        )

        method = st.selectbox(
            "Investment denominator",
            ["Average Investment", "Initial Investment"]
        )

        submitted = st.form_submit_button(
            "Calculate ARR", type="primary", use_container_width=True
        )

    if submitted:

        residual = residual_value if use_residual else 0.0

        if initial_investment <= 0:
            st.error("Initial investment must be greater than zero.")

        else:

            if method == "Average Investment":
                denominator = (initial_investment + residual) / 2
            else:
                denominator = initial_investment

            if denominator <= 0:
                st.error(
                    "Investment denominator must be greater than zero."
                )
            else:
                arr = average_profit / denominator

                st.metric("Accounting Rate of Return", f"{arr * 100:.2f}%")

                st.caption(
                    "ARR ignores the time value of money, so use it "
                    "alongside NPV and IRR. Methods differ across "
                    "textbooks; confirm the one your analysis requires."
                )
