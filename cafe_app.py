
import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium", css_file="cafe_theme.css")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import polars as pl
    import altair as alt

    return alt, duckdb, mo, pl


@app.cell
def _(mo):
    mo.md("""
    <div class="cafe-hero">
      <div class="cafe-eyebrow">THE CAMPUS COFFEE REPORT</div>
      <h1>☕ Babson Bean Café</h1>
      <p class="cafe-subtitle">Sales Explorer</p>
      <p>Discover your best-selling products, explore how weather relates to
      café purchases, and ask questions in plain English.</p>
      <div class="cafe-note">Simulated café transactions · Historical weather from Open-Meteo</div>
    </div>
    """)
    return


@app.cell
def _(duckdb, mo):
    database = mo.notebook_dir() / "db" / "database.duckdb"

    def ask(sql, params=None):
        with duckdb.connect(database, read_only=True) as con:
            return con.execute(sql, params or []).pl()

    return (ask,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Sales Overview

    Select a product category and weather condition to explore café sales.
    """)
    return


@app.cell
def _(mo):
    category_filter = mo.ui.dropdown(
        options=["All", "coffee", "tea", "food", "other"],
        value="All",
        label="Product Category",
    )

    weather_filter = mo.ui.dropdown(
        options=["All", "Cold", "Mild", "Hot", "Rainy", "Dry"],
        value="All",
        label="Weather Condition",
    )

    mo.hstack(
        [category_filter, weather_filter],
        justify="start",
        gap=2,
    )

    return category_filter, weather_filter


@app.cell
def _():
    weather_conditions = {
        "All": "1 = 1",
        "Cold": "w.temperature_max < 40",
        "Mild": "w.temperature_max >= 40 AND w.temperature_max < 75",
        "Hot": "w.temperature_max >= 75",
        "Rainy": "w.weather_code IN (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82)",
        "Dry": "w.precipitation = 0",
    }

    return (weather_conditions,)


@app.cell
def _(ask, weather_conditions):
    def get_sales(category, condition):
        sql = f"""
            SELECT
                p.name AS product_name,
                p.category,
                SUM(ol.quantity) AS units_sold,
                ROUND(SUM(ol.quantity * ol.unit_price), 2) AS revenue
            FROM orders o
            JOIN order_lines ol
                ON o.order_id = ol.order_id
            JOIN products p
                ON ol.product_id = p.product_id
            JOIN weather w
                ON CAST(o.ordered_at AS DATE) = w.weather_date
            WHERE {weather_conditions[condition]}
                AND (? = 'All' OR p.category = ?)
            GROUP BY p.name, p.category
            ORDER BY units_sold DESC
        """

        return ask(sql, [category, category])

    return (get_sales,)


@app.cell
def _(category_filter, get_sales, weather_filter):
    sales_results = get_sales(
        category_filter.value,
        weather_filter.value,
    )

    return (sales_results,)


@app.cell
def _(sales_results):
    total_units = sales_results["units_sold"].sum() or 0
    total_revenue = sales_results["revenue"].sum() or 0

    best_seller = (
        sales_results["product_name"][0]
        if sales_results.height > 0
        else "No sales"
    )

    return best_seller, total_revenue, total_units


@app.cell
def _(ask, total_units, weather_conditions, weather_filter):
    matching_days = ask(f"""
        SELECT COUNT(*) AS days
        FROM weather w
        WHERE {weather_conditions[weather_filter.value]}
    """)["days"][0]

    average_daily_sales = (
        total_units / matching_days
        if matching_days > 0
        else 0
    )

    return (average_daily_sales,)


@app.cell
def _(average_daily_sales, best_seller, mo, total_revenue, total_units):
    mo.hstack([
        mo.stat(
            value=f"{total_units:,}",
            label="Total Units Sold",
            bordered=True,
        ),
        mo.stat(
            value=f"${total_revenue:,.2f}",
            label="Product Revenue",
            bordered=True,
        ),
        mo.stat(
            value=f"{average_daily_sales:.2f}",
            label="Average Daily Units",
            bordered=True,
        ),
        mo.stat(
            value=best_seller,
            label="Best-Selling Product",
            bordered=True,
        ),
    ], widths="equal")

    return


@app.cell
def _(alt, mo, sales_results):
    sales_chart = (
        alt.Chart(sales_results.head(10))
        .mark_bar(color="#84523b", size=24)
        .encode(
            x=alt.X(
                "units_sold:Q",
                title="Units Sold",
                axis=alt.Axis(grid=False),
            ),
            y=alt.Y(
                "product_name:N",
                title=None,
                sort="-x",
                axis=alt.Axis(labelLimit=250),
            ),
            tooltip=[
                "product_name",
                "category",
                "units_sold",
                "revenue",
            ],
        )
        .properties(
            title="Top 10 Products by Units Sold",
            width=650,
            height=alt.Step(35),
        )
        .configure_axis(
            labelFontSize=16,
            titleFontSize=17,
            labelPadding=8,
        )
        .configure_title(
            fontSize=22,
            anchor="start",
            offset=20,
        )
        .configure_view(stroke=None)
    )

    mo.ui.altair_chart(sales_chart)

    return


@app.cell
def _(mo, sales_results):
    mo.vstack([
        mo.md("### Detailed Product Sales"),
        mo.ui.table(
            sales_results.rename({
                "product_name": "Product",
                "category": "Category",
                "units_sold": "Units Sold",
                "revenue": "Product Revenue ($)",
            })
        ),
        mo.md("*Product revenue excludes drink add-ons.*"),
    ])

    return


# =====================================
# AI SALES ASSISTANT
# =====================================

@app.cell
def _(mo):
    ai_question = mo.ui.text_area(
        placeholder="Which coffee products sell the most on cold days?",
        label="Ask the Café Sales Assistant",
        full_width=True,
    )

    ai_button = mo.ui.run_button(
        label="Analyze Question"
    )

    mo.vstack([
        mo.md("## AI Sales Assistant"),
        mo.md(
            "Explore historical café sales using natural language questions."
        ),
        ai_question,
        ai_button,
    ])

    return ai_button, ai_question


@app.cell
def _(mo):
    import os
    import json
    from dotenv import load_dotenv
    from openai import OpenAI

    load_dotenv(mo.notebook_dir() / ".env")

    api_key = os.getenv("OPENROUTER_API_KEY")

    ai_client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    return ai_client, json


@app.cell
def _(ai_client, json, weather_conditions):
    def interpret_question(question):
        prompt = """
        You are a café sales assistant.

        Extract the product category and weather condition
        from the user's question.

        Valid categories:
        All, coffee, tea, food, other

        Valid weather conditions:
        All, Cold, Mild, Hot, Rainy, Dry

        If a filter is not specified, use All.

        Return only a JSON object with two fields:
        category and condition.

        Do not include explanations or markdown.
        """

        response = ai_client.chat.completions.create(
            model="deepseek/deepseek-v4.1-flash-1017",
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": question},
            ],
            temperature=0,
            max_tokens=200,
        )

        answer = response.choices[0].message.content

        filters = json.loads(answer.strip())

        if filters["category"] not in [
            "All", "coffee", "tea", "food", "other"
        ]:
            raise ValueError("Invalid product category")

        if filters["condition"] not in weather_conditions:
            raise ValueError("Invalid weather condition")

        return filters

    return (interpret_question,)


@app.cell
def _(ai_button, ai_question, get_sales, interpret_question, mo):
    if ai_button.value and ai_question.value.strip():
        try:
            ai_filters = interpret_question(ai_question.value)

            ai_sales = get_sales(
                ai_filters["category"],
                ai_filters["condition"],
            )

            ai_output = mo.vstack([
                mo.md("### AI Search Results"),
                mo.md(
                    f"Product category: {ai_filters['category']}"
                    f"\n\nWeather condition: {ai_filters['condition']}"
                ),
                mo.ui.table(
                    ai_sales.rename({
                        "product_name": "Product",
                        "category": "Category",
                        "units_sold": "Units Sold",
                        "revenue": "Product Revenue ($)",
                    })
                ),
            ])

        except Exception as ai_error:
            print(
                f"Error type: {type(ai_error).__name__}",
                flush=True,
            )

            print(
                f"Status code: {getattr(ai_error, 'status_code', 'N/A')}",
                flush=True,
            )

            print(
                f"Error details: {ai_error}",
                flush=True,
            )

            ai_output = mo.md(
                "Unable to process the question. Check the Render logs."
            )

    else:
        ai_output = mo.md(
            "Enter a question and click Analyze Question."
        )

    ai_output

    return


# =====================================
# UPCOMING WEATHER IN WELLESLEY
# =====================================

@app.cell
def _(pl):
    import requests

    def get_weather_forecast():
        url = "https://api.open-meteo.com/v1/forecast"

        params = {
            "latitude": 42.2968,
            "longitude": -71.2924,
            "daily": (
                "temperature_2m_max,"
                "temperature_2m_min,"
                "precipitation_probability_max"
            ),
            "temperature_unit": "fahrenheit",
            "timezone": "America/New_York",
            "forecast_days": 7,
        }

        response = requests.get(
            url,
            params=params,
            timeout=15,
        )

        response.raise_for_status()

        forecast = response.json()["daily"]

        return pl.DataFrame({
            "Date": forecast["time"],
            "High (F)": forecast["temperature_2m_max"],
            "Low (F)": forecast["temperature_2m_min"],
            "Precipitation Chance (%)":
                forecast["precipitation_probability_max"],
        })

    return get_weather_forecast, requests


# =====================================
# WEATHER FORECAST BUTTON
# =====================================

@app.cell
def _(mo):
    weather_button = mo.ui.run_button(
        label="Load Weather Forecast"
    )

    weather_button

    return (weather_button,)


# =====================================
# WEATHER FORECAST DISPLAY
# =====================================

@app.cell
def _(get_weather_forecast, mo, requests, weather_button):

    if weather_button.value:
        try:
            forecast_data = get_weather_forecast()

            forecast_output = mo.vstack([
                mo.md("## Upcoming Weather in Wellesley"),

                mo.md(
                    "View the upcoming seven-day weather "
                    "forecast for Wellesley."
                ),

                mo.ui.table(forecast_data),

                mo.md(
                    "Source: [Open-Meteo](https://open-meteo.com/en/docs)"
                ),
            ])

        except requests.HTTPError as weather_error:
            print(
                f"Weather error: {weather_error}",
                flush=True,
            )

            if (
                weather_error.response is not None
                and weather_error.response.status_code == 429
            ):
                forecast_output = mo.md(
                    "## Upcoming Weather in Wellesley\n\n"
                    "The weather service has reached its daily "
                    "request limit. Please try again tomorrow."
                )
            else:
                forecast_output = mo.md(
                    "## Upcoming Weather in Wellesley\n\n"
                    "Weather forecast is temporarily unavailable."
                )

        except requests.RequestException as weather_error:
            print(
                f"Weather error: {weather_error}",
                flush=True,
            )

            forecast_output = mo.md(
                "## Upcoming Weather in Wellesley\n\n"
                "Weather forecast is temporarily unavailable."
            )

    else:
        forecast_output = mo.md(
            "## Upcoming Weather in Wellesley\n\n"
            "Click Load Weather Forecast to view "
            "the upcoming seven-day forecast."
        )

    forecast_output

    return


# =====================================
# DATA VALIDATION
# =====================================

@app.cell
def _(ask, mo):
    join_check = ask("""
        SELECT
            (SELECT COUNT(*) FROM order_lines) AS original_rows,
            COUNT(*) AS joined_rows,
            COUNT(DISTINCT ol.line_id) AS unique_lines
        FROM orders o
        JOIN order_lines ol
            ON o.order_id = ol.order_id
        JOIN products p
            ON ol.product_id = p.product_id
        JOIN weather w
            ON CAST(o.ordered_at AS DATE) = w.weather_date
    """)

    mo.vstack([
        mo.md("## Data Validation"),

        mo.md(
            "Checking that the SQL joins do not "
            "duplicate or exclude order lines."
        ),

        mo.ui.table(
            join_check.rename({
                "original_rows": "Original Rows",
                "joined_rows": "Joined Rows",
                "unique_lines": "Unique Order Lines",
            })
        ),
    ])

    return


@app.cell
def _(mo):
    import csv

    python_total_units = 0

    with open(
        mo.notebook_dir() / "db" / "data" / "order_lines.csv",
        encoding="utf-8",
    ) as csv_file:
        reader = csv.DictReader(csv_file)

        for row in reader:
            python_total_units += int(row["quantity"])

    return (python_total_units,)


@app.cell
def _(get_sales):
    sql_total_units = int(
        get_sales("All", "All")["units_sold"].sum()
    )

    return (sql_total_units,)


@app.cell
def _(mo, python_total_units, sql_total_units):
    verification_passed = (
        python_total_units == sql_total_units
    )

    mo.md(f"""
    ### Data Accuracy Verification

    | Method | Total Units Sold |
    |---|---:|
    | Python | {python_total_units:,} |
    | SQL | {sql_total_units:,} |
    | Difference | {python_total_units - sql_total_units} |
    | Verification | {"PASSED" if verification_passed else "FAILED"} |
    """)

    return


if __name__ == "__main__":
    app.run()
