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
3. Explore the detailed sales table and bar chart.
4. Enter a natural language question in the AI Sales Assistant and click Analyze Question.
5. View the upcoming seven-day weather forecast.

To run the application locally, execute the following commands from the project folder:

```bash
uv sync
uv run python db/build.py
uv run marimo run cafe_app.py
```

A valid OpenRouter API key must be configured as `OPENROUTER_API_KEY` in the local `.env` file to use the AI functionality.

The hosted application uses Render's free instance, so the initial loading time may be longer after a period of inactivity.

## The person who tried it

I shared the application with my roommate, Eiman, who has a master's degree in Bioengineering and is not enrolled in this course.

She explored the application by selecting different product categories and weather conditions. She confirmed that the filters worked correctly and was generally happy with the application.

Her main suggestion was to make the dashboard more visually appealing. While the application was functional, she felt that the overall presentation could be improved.

Based on her feedback, I identified dashboard formatting, visual consistency and the presentation of key sales metrics as areas for improvement. Her feedback helped me recognize the importance of visual design alongside functionality and analytical accuracy.

I retained the current dashboard design because the core functionality worked as intended, but identified visual presentation as an area for future improvement.

## How I know these numbers are right

I independently calculated the total number of units sold using Python and SQL. For the Python calculation, I read the original `order_lines.csv` file using `csv.DictReader` and summed the quantity column using a loop. For SQL, I used the `get_sales()` function with both filters set to All.

| Method | Total Units Sold |
|---|---:|
| Python | 4,733 |
| SQL | 4,733 |
| Difference | 0 |

Both methods returned the same result, confirming that the overall sales quantity displayed in the application is consistent with the original transaction data.

I also verified that the SQL joins did not duplicate or exclude any order lines.

| Verification | Row Count |
|---|---:|
| Original order lines | 2,387 |
| Joined rows | 2,387 |
| Unique order lines | 2,387 |

Relevant notebook cells:

- [SQL join integrity check](cafe_app.py#L411-L426)
- [Independent Python calculation](cafe_app.py#L429-L445)
- [SQL calculation](cafe_app.py#L448-L454)
- [Python and SQL verification results](cafe_app.py#L457-L471)

## Your SQL join and your AI step
Relevant notebook cells:

- [SQL joins and sales aggregation](cafe_app.py#L89-L114)
- [Weather condition definitions](cafe_app.py#L76-L86)
- [OpenRouter API connection](cafe_app.py#L247-L262)
- [AI prompt, interpretation and validation](cafe_app.py#L265-L313)
- [Execution of AI-generated filters through SQL](cafe_app.py#L316-L352)


### SQL join

The `get_sales()` function in `cafe_app.py` joins four tables:

- `orders` and `order_lines` using `order_id`.
- `order_lines` and `products` using `product_id`.
- `orders` and `weather` using the order date.

The query aggregates product quantities and revenue based on the selected product category and weather condition. Product revenue excludes additional charges for drink options.

### AI step

The `interpret_question()` function in `cafe_app.py` uses OpenRouter to translate natural language questions into structured product category and weather condition filters.

The returned values are validated against predefined categories and weather conditions before being passed to the `get_sales()` function. The AI interprets the user's question, while SQL performs the calculations.

The AI interpretation and subsequent SQL results can be reviewed in the [AI verification cell](cafe_app.py#L316-L352).

## The verification question

I tested the AI assistant using the following question:

"Which coffee products sell the most on cold days?"

The expected filters were:

- Product category: coffee
- Weather condition: Cold

The AI returned both filters correctly. The SQL query identified Mocha as the best-selling coffee product on cold days, with 61 units sold.

This verified that the AI correctly interpreted the question and passed the relevant filters to the SQL function.



## Going further

I extended the application by adding a seven-day weather forecast for Wellesley using the Open-Meteo Forecast API.

The `get_weather_forecast()` function retrieves daily maximum temperature, minimum temperature and precipitation probability. The results are displayed in an interactive table.

This feature allows users to review upcoming weather conditions alongside historical café sales patterns.

An important limitation is that the café transactions are simulated. Although the weather data is real, the application cannot establish actual relationships between weather and customer purchasing behavior or reliably forecast future demand.

Relevant notebook cells:

- [Open-Meteo forecast API integration](cafe_app.py#L355-L384)
- [Seven-day weather forecast display](cafe_app.py#L387-L408)