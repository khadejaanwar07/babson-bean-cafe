# Babson Bean Café Sales Explorer

## The Plan

I plan to build an interactive application for a café manager to explore product sales across different weather conditions. The user will be able to select a product category and weather condition and view the best-selling products, quantities sold and average daily sales through tables and charts.

I will build on my existing Babson Bean Café database and add a new weather table containing historical weather data for Wellesley, Massachusetts, from November 2, 2025, to November 1, 2026. The data will be retrieved using Python from the Open-Meteo Historical Weather API (https://open-meteo.com/en/docs/historical-weather-api). The café transactions are simulated, while the weather data is real.

The application will join the orders and weather tables using the order date, the orders and order_lines tables using order_id, and the order_lines and products tables using product_id.

The AI step will allow users to ask questions in natural language, such as "Which coffee products sell the most on cold days?" The model will extract the relevant filters, which will be validated and passed to the SQL query. This will allow users to explore the data without knowing SQL.

I plan to have someone outside the course, preferably with experience in business operations or retail, test the application and provide feedback on its usability and the usefulness of the information presented.

## How to use it

1. Open this folder in a terminal.
2. `uv sync`
3. `uv run marimo run <your-notebook>.py`, with the path to your notebook in place of `<your-notebook>.py`, angle brackets included.
