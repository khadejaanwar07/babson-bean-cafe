
# Babson Bean Café Sales Explorer

## The Plan

I plan to build an interactive application for a café manager to explore product sales across different weather conditions. The user will be able to select a product category and weather condition and view the best-selling products, quantities sold and average daily sales through tables and charts.

I will build on my existing Babson Bean Café database and add a new weather table containing historical weather data for Wellesley, Massachusetts, from November 2, 2025, to November 1, 2026. The data will be retrieved using Python from the Open-Meteo Historical Weather API (https://open-meteo.com/en/docs/historical-weather-api). The café transactions are simulated, while the weather data is real.

The application will join the orders and weather tables using the order date, the orders and order_lines tables using order_id, and the order_lines and products tables using product_id.

The AI step will allow users to ask questions in natural language, such as "Which coffee products sell the most on cold days?" The model will extract the relevant filters, which will be validated and passed to the SQL query. This will allow users to explore the data without knowing SQL.

I plan to have someone outside the course, preferably with experience in business operations or retail, test the application and provide feedback on its usability and the usefulness of the information presented.

## How to use it

Live application: [Babson Bean Café Sales Explorer](https://babson-bean-cafe.onrender.com)

The application allows users to explore simulated café sales alongside real historical weather data for Wellesley, Massachusetts.

1. Select a product category and weather condition from the dropdown menus.
2. Review the total units sold, product revenue, average daily units and best-selling product.
3. Explore the top 10 products in the bar chart and view all matching products in the detailed sales table.
4. Enter a natural language question in the AI Sales Assistant and click Analyze Question.
5. View the upcoming seven-day weather forecast for Wellesley.

Product revenue excludes additional charges for drink add-ons.

To run the application locally, execute the following commands from the project folder:

```bash
uv sync
uv run python db/build.py
uv run marimo run cafe_app.py
```

A valid OpenRouter API key must be configured as `OPENROUTER_API_KEY` in the local `.env` file to use the AI functionality.

The hosted application uses Render's free instance, so the initial loading time may be longer after a period of inactivity.

## The person who tried it


## The person who tried it

I shared the application with my roommate, Eiman, who has a master's degree in Bioengineering and is not enrolled in this course.

She explored the application by selecting different product categories and weather conditions. She wanted to understand which coffee products sold the most on cold days, so she selected coffee as the product category and Cold as the weather condition.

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

The three matching row counts confirm that the joins preserve the original transaction lines without introducing duplicate records.

Relevant notebook cells:

- [SQL join integrity check](cafe_app.py#L451-L483)
- [Independent Python calculation](cafe_app.py#L486-L502)
- [SQL calculation](cafe_app.py#L505-L511)
- [Python and SQL verification results](cafe_app.py#L514-L528)

## Your SQL join and your AI step

### SQL join

The `get_sales()` function in `cafe_app.py` joins four tables:

- `orders` and `order_lines` using `order_id`.
- `order_lines` and `products` using `product_id`.
- `orders` and `weather` using the order date.

The query uses WHERE to filter records, GROUP BY to aggregate sales by product and category, SUM to calculate quantities and revenue, and ORDER BY to rank products by units sold.

The selected product category is passed to the query using parameterized SQL.

The weather condition is selected from predefined SQL conditions stored in a Python dictionary.

The query aggregates product quantities and revenue based on the selected product category and weather condition. Product revenue excludes additional charges for drink options.

Relevant notebook cells:

- [SQL joins and sales aggregation](cafe_app.py#L94-L119)
- [Weather condition definitions](cafe_app.py#L81-L91)

### AI step

The `interpret_question()` function in `cafe_app.py` uses OpenRouter to translate natural language questions into structured product category and weather condition filters.

The model receives the user's question and returns a JSON object containing the two filters.

The returned values are validated against predefined categories and weather conditions before being passed to the `get_sales()` function.

The AI interprets the user's question, while SQL performs the calculations. This allows café managers to explore sales without needing to understand SQL or manually identify the appropriate filters.

Relevant notebook cells:

- [OpenRouter API connection](cafe_app.py#L276-L291)
- [AI prompt, interpretation and validation](cafe_app.py#L294-L342)
- [Execution of AI-generated filters through SQL](cafe_app.py#L345-L388)

## The verification question

### Verification of AI-generated code

I verified the SQL code generated by my coding agent by checking whether joining the four tables duplicated or excluded transaction records.

The original order_lines table contained 2,387 rows. After joining the tables, there were still 2,387 rows and 2,387 unique order lines.

I also independently calculated total units sold using a Python loop and compared the result with the application's SQL output. Both methods returned 4,733 units, with a difference of zero.

These checks allowed me to verify the accuracy of the generated code rather than accepting its results without testing.

### Verification of the AI assistant

I tested the AI assistant using the following question:

"Which coffee product sells the most?"

The expected filters were:

- Product category: coffee
- Weather condition: All

The AI returned both filters correctly. The SQL query identified Cappuccino as the best-selling coffee product, with 225 units sold.

This confirmed that the AI correctly interpreted the question and passed the appropriate filters to the SQL function.

Relevant notebook cells:

- [SQL join integrity check](cafe_app.py#L451-L483)
- [Independent Python calculation](cafe_app.py#L486-L502)
- [Python and SQL verification results](cafe_app.py#L514-L528)
- [AI assistant results](cafe_app.py#L345-L388)

## Going further

I extended the application by adding a seven-day weather forecast for Wellesley using the Open-Meteo Forecast API.

The `get_weather_forecast()` function retrieves daily maximum temperature, minimum temperature and precipitation probability. The results are displayed in an interactive table.

This feature allows users to review upcoming weather conditions alongside historical café sales patterns.

An important limitation is that the café transactions are simulated. Although the weather data is real, the application cannot establish actual relationships between weather and customer purchasing behavior or reliably forecast future demand.

Relevant notebook cells:

- [Open-Meteo forecast API integration](cafe_app.py#L391-L420)
- [Seven-day weather forecast display](cafe_app.py#L423-L448)
