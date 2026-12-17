# Babson Bean Café Sales Explorer

## The Plan

I developed an interactive application for a café manager to explore product sales across different weather conditions. Users can select a product category and weather condition to view the best-selling products, quantities sold, product revenue, and average daily units through charts and tables.

The application builds on my existing Babson Bean Café database and includes a weather table containing historical weather data for Wellesley, Massachusetts, from November 2, 2025, to November 1, 2026. I retrieved the weather data using Python from the [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api). The café transactions are simulated, while the historical weather data is real.

The application joins the `orders` and `weather` tables using the order date, the `orders` and `order_lines` tables using `order_id`, and the `order_lines` and `products` tables using `product_id`.

The AI Sales Assistant allows users to ask questions in natural language, such as "Which coffee products sold the most on cold days?" The model extracts the relevant product category and weather condition, validates the returned values, and passes them to a SQL query. This allows users to explore sales data without needing to write SQL.

I also incorporated user testing to evaluate how easily someone unfamiliar with the project could navigate the dashboard and interpret its results.

## How to use it

Live application: [Babson Bean Café Sales Explorer](https://babson-bean-cafe.onrender.com)

The application allows users to explore simulated café sales alongside real historical weather data for Wellesley, Massachusetts.

1. Select a product category and weather condition from the dropdown menus.
2. Review the total units sold, product revenue, average daily units, and best-selling product.
3. Explore the top 10 products in the bar chart and view all matching products in the detailed sales table.
4. Enter a natural-language question in the AI Sales Assistant and click **Analyze Question**.
5. Click **Load Weather Forecast** to request the upcoming seven-day forecast for Wellesley.
6. Review the Data Validation and Data Accuracy Verification sections to see how the application's calculations are checked.

Product revenue excludes additional charges for drink add-ons.

If the Open-Meteo daily API request limit has been reached, the forecast section displays an explanatory message without interrupting the rest of the application.

### Running the application locally

Run the following commands from the project folder:

```bash
uv sync
uv run python db/build.py
uv run marimo run cafe_app.py
```

A valid OpenRouter API key must be configured as `OPENROUTER_API_KEY` in a local `.env` file to use the AI functionality.

The application uses the course-authorized DeepSeek model through OpenRouter. The API key is not included in the repository.

The hosted application uses Render's free instance, so the initial loading time may be longer after a period of inactivity.

## The person who tried it

### Initial User Testing: Eiman

I initially shared the application with my roommate, Eiman, who has a master's degree in Bioengineering and is not enrolled in this course.

She explored the application by selecting different product categories and weather conditions. She wanted to understand which coffee products sold the most on cold days, so she selected Coffee as the product category and Cold as the weather condition.

She confirmed that the filters worked correctly and suggested improving the visual presentation of the dashboard.

Based on her feedback, I made the following changes:

- Moved the key sales metrics above the chart and detailed sales table.
- Limited the bar chart to the top 10 products to reduce scrolling.
- Positioned the dropdown filters closer together.
- Renamed table columns to make them easier to understand.
- Added clearer section headings and descriptions.
- Improved consistency between the main sales table and AI-generated results.

These changes improved the organization and readability of the application without changing its underlying calculations.

Her feedback helped me understand the importance of visual presentation alongside functionality and analytical accuracy.

### Additional User Testing: Focus Group

Since I was unable to attend the final class session, I organized an additional focus group with three of my other roommates.

The participants were:

- A student enrolled in Babson's two-year MBA program.
- A student completing the MSBA program and graduating in December.
- A student enrolled in Babson's Master of Science in Finance (MSF) program.

I wanted to gather perspectives from students with different academic backgrounds because the application combines business decision-making, data analysis, and financial reporting.

The MBA perspective focused on how useful the dashboard would be for a café manager and whether important information could be identified quickly.

The MSBA perspective focused on analytical accuracy, SQL calculations, the relationship between filters, and consistency between the dashboard and AI-generated results.

The MSF perspective focused on revenue comparisons and opportunities to introduce profitability analysis in future versions.

These perspectives helped me evaluate the application beyond its technical functionality.

The detailed feedback, testing scenarios, predictions, actual results, and suggested improvements are documented in [`feedback.md`](feedback.md).

## How I know these numbers are right

I independently calculated the total number of units sold using Python and SQL.

For the Python calculation, I read the original `order_lines.csv` file using `csv.DictReader` and summed the quantity column using a loop.

For SQL, I used the `get_sales()` function with both filters set to All. This is the same function used to calculate the sales results displayed in the application.

| Method | Total Units Sold |
|---|---:|
| Python | 4,733 |
| SQL | 4,733 |
| Difference | 0 |
| Verification | PASSED |

Both methods returned the same result, confirming that the overall sales quantity displayed in the application is consistent with the original transaction data.

The verification runs directly in the application and displays PASSED or FAILED depending on whether the two calculations agree.

I also verified that the SQL joins did not duplicate or exclude any order lines.

| Verification | Row Count |
|---|---:|
| Original order lines | 2,387 |
| Joined rows | 2,387 |
| Unique order lines | 2,387 |

The three matching row counts confirm that the joins preserve the original transaction lines without introducing duplicate records in the tested dataset.

Relevant code:

- SQL join integrity check: `join_check` in `cafe_app.py`
- Independent Python calculation: `python_total_units` in `cafe_app.py`
- SQL calculation: `sql_total_units` in `cafe_app.py`
- Python and SQL verification results: `verification_passed` in `cafe_app.py`

## Your SQL join and your AI step

### SQL join

The `get_sales()` function in `cafe_app.py` joins four tables:

- `orders` and `order_lines` using `order_id`.
- `order_lines` and `products` using `product_id`.
- `orders` and `weather` using the order date.

The query uses `WHERE` to filter records, `GROUP BY` to aggregate sales by product and category, `SUM` to calculate quantities and revenue, and `ORDER BY` to rank products by units sold.

The selected product category is passed to the query using parameterized SQL.

The weather condition is selected from predefined SQL conditions stored in the `weather_conditions` Python dictionary.

The query aggregates product quantities and revenue based on the selected product category and weather condition. Product revenue excludes additional charges for drink options.

Relevant code:

- SQL joins and sales aggregation: `get_sales()` in `cafe_app.py`
- Weather condition definitions: `weather_conditions` in `cafe_app.py`

### AI step

The `interpret_question()` function in `cafe_app.py` uses OpenRouter to translate natural-language questions into structured product category and weather condition filters.

The application uses the course-authorized model:

`deepseek/deepseek-v4.1-flash-1017`

The model receives the user's question and returns a JSON object containing two fields: `category` and `condition`.

The returned values are validated against predefined categories and weather conditions before being passed to the `get_sales()` function.

The AI interprets the user's question, while SQL performs the calculations. This allows café managers to explore sales without needing to understand SQL or manually select the appropriate filters.

During development, the AI Assistant initially returned an API error because the application was using an automatic model router that was not supported by the course's OpenRouter API key.

I corrected the model configuration and added error logging to make API issues easier to diagnose. After redeploying the application, I tested the AI Assistant and confirmed that it returned the expected results.

Relevant code:

- OpenRouter API connection: `ai_client` in `cafe_app.py`
- AI prompt, interpretation and validation: `interpret_question()` in `cafe_app.py`
- Execution of AI-generated filters through SQL: `ai_output` in `cafe_app.py`

## The verification question

### Verification of AI-generated code

I verified the SQL code generated with the assistance of my coding agent by checking whether joining the four tables duplicated or excluded transaction records.

The original `order_lines` table contained 2,387 rows. After joining the tables, there were still 2,387 rows and 2,387 unique order lines.

I also independently calculated total units sold using a Python loop and compared the result with the application's SQL output. Both methods returned 4,733 units, with a difference of zero.

These checks allowed me to verify the accuracy of the generated code rather than accepting its results without testing.

### Verification of the AI Assistant

I tested the AI Assistant using the following question:

"Which coffee products sold the most on cold days?"

The expected filters were:

- Product category: coffee
- Weather condition: Cold

The AI correctly interpreted the question and returned both filters.

The SQL query identified the following best-selling coffee products during cold weather:

| Product | Units Sold |
|---|---:|
| Mocha | 61 |
| Cappuccino | 55 |
| Espresso | 53 |

I then manually selected Coffee and Cold in the dashboard and confirmed that the results matched those returned by the AI Assistant.

The filtered dashboard displayed 447 units sold and $1,972.04 in product revenue.

This confirmed that the AI correctly interpreted the natural-language question and passed the appropriate filters to the SQL function.

It also demonstrated that the AI Assistant and the main dashboard used consistent underlying calculations.

Relevant code:

- SQL join integrity check: `join_check` in `cafe_app.py`
- Independent Python calculation: `python_total_units` in `cafe_app.py`
- Python and SQL verification results: `verification_passed` in `cafe_app.py`
- AI Assistant interpretation: `interpret_question()` in `cafe_app.py`
- AI Assistant results: `ai_output` in `cafe_app.py`

## Going further

I extended the application by integrating a seven-day weather forecast for Wellesley using the Open-Meteo Forecast API.

The `get_weather_forecast()` function requests daily maximum temperature, minimum temperature, and precipitation probability.

Initially, the application attempted to retrieve the forecast automatically when it loaded.

During testing, the weather service returned an HTTP 429 error because its daily API request limit had been exceeded.

I modified the application to include a Load Weather Forecast button so users can request the forecast when needed rather than automatically triggering requests on startup.

I also improved the error handling so the application displays a clear message when the daily request limit has been reached.

This reduced unnecessary automatic requests and allowed the rest of the application to continue operating even when the external weather service was unavailable.

The forecast feature is dependent on Open-Meteo's availability and request limits. During the final test, the forecast itself could not be displayed because the daily limit had been reached, although the button and error handling worked correctly.

### Visual Design Improvements

I also improved the application's visual presentation using a custom CSS file, `cafe_theme.css`.

The updated design includes:

- A warm coffee-and-cream background.
- A dark brown header with the Babson Bean Café branding.
- Coffee-inspired colors throughout the application.
- Consistent typography and clearer visual organization.
- Improved styling for inputs, buttons, and dashboard sections.

The design changes were intended to make the application easier to navigate and more visually appealing without modifying the underlying database or sales calculations.

### Future Improvements

There are several ways I could extend the application further.

I would want to introduce daily sales forecasting using historical transactions and weather information.

I would want to add product-level profitability analysis by combining sales revenue with product costs.

I would want to expand the AI Assistant to answer more detailed business questions beyond the current product-category and weather filters.

I would want to introduce caching for the weather forecast to reduce repeated API requests.

An important limitation is that the café transactions are simulated. Although the historical weather data is real, the application cannot establish causal relationships between weather conditions and actual customer purchasing behavior or reliably predict future café demand without further development and validation.

The detailed user-testing feedback and additional development improvements are documented in [`feedback.md`](feedback.md).
